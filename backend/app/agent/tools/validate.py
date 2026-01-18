"""Tool for validating data quality."""

from typing import Any, Dict, List

import pandas as pd
import pandera as pa
from pandera import Column, DataFrameSchema

from app.agent.tools.base import BaseTool


class ValidateTool(BaseTool):
    """Tool for validating data quality using pandera."""
    
    async def execute(self, context: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """Validate normalized data."""
        normalise_result = context.get("normalise_result")
        schema_result = context.get("propose_schema_result")
        
        if not normalise_result:
            raise ValueError("Normalise result required")
        
        df = normalise_result["dataframe"]
        proposed_schema = schema_result.get("proposed_schema", {}) if schema_result else {}
        
        # Create validation schema
        validation_schema = self._create_validation_schema(df, proposed_schema)
        
        # Run validation
        validation_results = self._validate_dataframe(df, validation_schema)
        
        # Generate quality report
        quality_report = self._generate_quality_report(df, validation_results)
        
        return {
            "validation_results": validation_results,
            "quality_report": quality_report,
            "pass_rate": validation_results["pass_rate"],
            "is_valid": validation_results["is_valid"],
        }
    
    def _create_validation_schema(
        self, df: pd.DataFrame, proposed_schema: Dict[str, Any]
    ) -> DataFrameSchema:
        """Create pandera validation schema."""
        columns = {}
        data_types = proposed_schema.get("data_types", {})
        
        for col in df.columns:
            col_dtype = data_types.get(col, "string")
            
            # Create column schema based on type
            if col_dtype == "int":
                columns[col] = Column(
                    pa.Int64,
                    nullable=True,
                    checks=[
                        pa.Check.greater_than_or_equal_to(0, ignore_na=True),
                    ]
                )
            elif col_dtype == "float":
                columns[col] = Column(
                    pa.Float64,
                    nullable=True,
                    checks=[
                        pa.Check.greater_than_or_equal_to(0, ignore_na=True),
                    ]
                )
            elif col_dtype == "boolean":
                columns[col] = Column(pa.Bool, nullable=True)
            elif col_dtype == "datetime":
                columns[col] = Column(pa.DateTime, nullable=True)
            else:  # string
                columns[col] = Column(
                    pa.String,
                    nullable=True,
                    checks=[
                        pa.Check.str_length(min_val=0, max_val=1000),
                    ]
                )
            
            # Add specific checks for known column types
            if col == "year":
                columns[col] = Column(
                    pa.Int64,
                    nullable=True,
                    checks=[
                        pa.Check.greater_than_or_equal_to(1900),
                        pa.Check.less_than_or_equal_to(2100),
                    ]
                )
            elif "percentage" in col or "rate" in col:
                columns[col] = Column(
                    pa.Float64,
                    nullable=True,
                    checks=[
                        pa.Check.greater_than_or_equal_to(0),
                        pa.Check.less_than_or_equal_to(100),
                    ]
                )
        
        return DataFrameSchema(columns, strict=False)
    
    def _validate_dataframe(
        self, df: pd.DataFrame, schema: DataFrameSchema
    ) -> Dict[str, Any]:
        """Validate dataframe against schema."""
        try:
            # Validate the dataframe
            validated_df = schema.validate(df, lazy=True)
            
            return {
                "is_valid": True,
                "pass_rate": 1.0,
                "total_rows": len(df),
                "passed_rows": len(df),
                "failed_rows": 0,
                "errors": [],
            }
        
        except pa.errors.SchemaErrors as e:
            # Handle validation errors
            error_details = []
            failed_rows = set()
            
            for error in e.failure_cases:
                error_details.append({
                    "column": error.get("column"),
                    "check": error.get("check"),
                    "failure_case": str(error.get("failure_case")),
                    "index": error.get("index"),
                })
                
                # Track failed row indices
                if error.get("index") is not None:
                    if isinstance(error["index"], list):
                        failed_rows.update(error["index"])
                    else:
                        failed_rows.add(error["index"])
            
            failed_count = len(failed_rows)
            passed_count = len(df) - failed_count
            pass_rate = passed_count / len(df) if len(df) > 0 else 0
            
            return {
                "is_valid": False,
                "pass_rate": pass_rate,
                "total_rows": len(df),
                "passed_rows": passed_count,
                "failed_rows": failed_count,
                "errors": error_details,
            }
    
    def _generate_quality_report(
        self, df: pd.DataFrame, validation_results: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate comprehensive quality report."""
        report = {
            "summary": {
                "total_rows": len(df),
                "total_columns": len(df.columns),
                "pass_rate": validation_results["pass_rate"],
                "is_valid": validation_results["is_valid"],
            },
            "completeness": self._check_completeness(df),
            "uniqueness": self._check_uniqueness(df),
            "consistency": self._check_consistency(df),
            "validity": validation_results,
            "recommendations": self._generate_recommendations(df, validation_results),
        }
        
        return report
    
    def _check_completeness(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Check data completeness."""
        missing_counts = df.isnull().sum()
        total_cells = len(df) * len(df.columns)
        total_missing = missing_counts.sum()
        
        completeness_by_column = {}
        for col in df.columns:
            missing_count = missing_counts[col]
            completeness = (len(df) - missing_count) / len(df) * 100
            completeness_by_column[col] = {
                "completeness_percentage": completeness,
                "missing_count": int(missing_count),
                "non_null_count": int(len(df) - missing_count),
            }
        
        return {
            "overall_completeness": (total_cells - total_missing) / total_cells * 100,
            "total_missing_values": int(total_missing),
            "by_column": completeness_by_column,
        }
    
    def _check_uniqueness(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Check data uniqueness."""
        uniqueness_by_column = {}
        
        for col in df.columns:
            total_count = len(df[col].dropna())
            unique_count = df[col].nunique()
            uniqueness_percentage = (unique_count / total_count * 100) if total_count > 0 else 0
            
            uniqueness_by_column[col] = {
                "uniqueness_percentage": uniqueness_percentage,
                "unique_count": unique_count,
                "total_count": total_count,
                "duplicate_count": total_count - unique_count,
            }
        
        # Check for duplicate rows
        duplicate_rows = df.duplicated().sum()
        
        return {
            "duplicate_rows": int(duplicate_rows),
            "unique_rows": int(len(df) - duplicate_rows),
            "by_column": uniqueness_by_column,
        }
    
    def _check_consistency(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Check data consistency."""
        consistency_issues = []
        
        # Check for mixed data types in object columns
        for col in df.select_dtypes(include=['object']).columns:
            non_null_series = df[col].dropna()
            if len(non_null_series) > 0:
                types = non_null_series.apply(type).unique()
                if len(types) > 1:
                    consistency_issues.append({
                        "type": "mixed_data_types",
                        "column": col,
                        "data_types": [t.__name__ for t in types],
                    })
        
        # Check for outliers in numeric columns
        for col in df.select_dtypes(include=['number']).columns:
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            outliers = df[(df[col] < lower_bound) | (df[col] > upper_bound)][col]
            if len(outliers) > 0:
                consistency_issues.append({
                    "type": "outliers",
                    "column": col,
                    "outlier_count": len(outliers),
                    "outlier_percentage": len(outliers) / len(df) * 100,
                })
        
        return {
            "issues": consistency_issues,
            "issue_count": len(consistency_issues),
        }
    
    def _generate_recommendations(
        self, df: pd.DataFrame, validation_results: Dict[str, Any]
    ) -> List[str]:
        """Generate recommendations for data quality improvements."""
        recommendations = []
        
        # Check pass rate
        if validation_results["pass_rate"] < 0.95:
            recommendations.append(
                f"Data quality is below 95% ({validation_results['pass_rate']:.1%}). "
                "Review validation errors and consider data cleaning."
            )
        
        # Check completeness
        missing_percentage = df.isnull().sum().sum() / (len(df) * len(df.columns)) * 100
        if missing_percentage > 10:
            recommendations.append(
                f"High percentage of missing values ({missing_percentage:.1f}%). "
                "Consider imputation strategies or data source improvements."
            )
        
        # Check duplicates
        duplicate_count = df.duplicated().sum()
        if duplicate_count > 0:
            recommendations.append(
                f"Found {duplicate_count} duplicate rows. Consider deduplication."
            )
        
        # Check for empty columns
        empty_columns = df.columns[df.isnull().all()].tolist()
        if empty_columns:
            recommendations.append(
                f"Columns with all missing values: {', '.join(empty_columns)}. "
                "Consider removing these columns."
            )
        
        if not recommendations:
            recommendations.append("Data quality looks good! No major issues detected.")
        
        return recommendations