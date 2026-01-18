"""Tool for profiling and analyzing datasets."""

import re
from typing import Any, Dict, List

import pandas as pd

from app.agent.tools.base import BaseTool


class ProfileTool(BaseTool):
    """Tool for profiling datasets to understand structure and quality."""
    
    async def execute(self, context: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """Profile the parsed dataset."""
        parse_result = context.get("parse_result")
        if not parse_result:
            raise ValueError("No parse result found in context")
        
        df = parse_result["dataframe"]
        
        # Basic statistics
        profile = {
            "shape": df.shape,
            "columns": self._profile_columns(df),
            "data_types": self._analyze_data_types(df),
            "missing_data": self._analyze_missing_data(df),
            "patterns": self._detect_patterns(df),
            "quality_issues": self._detect_quality_issues(df),
        }
        
        return profile
    
    def _profile_columns(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Profile each column in the dataset."""
        columns = []
        
        for col in df.columns:
            series = df[col]
            
            column_profile = {
                "name": col,
                "dtype": str(series.dtype),
                "non_null_count": series.count(),
                "null_count": series.isnull().sum(),
                "null_percentage": (series.isnull().sum() / len(series)) * 100,
                "unique_count": series.nunique(),
                "unique_percentage": (series.nunique() / len(series)) * 100,
            }
            
            # Add type-specific statistics
            if pd.api.types.is_numeric_dtype(series):
                column_profile.update({
                    "min": series.min(),
                    "max": series.max(),
                    "mean": series.mean(),
                    "median": series.median(),
                    "std": series.std(),
                })
            elif pd.api.types.is_string_dtype(series) or series.dtype == 'object':
                non_null_series = series.dropna()
                if len(non_null_series) > 0:
                    column_profile.update({
                        "min_length": non_null_series.astype(str).str.len().min(),
                        "max_length": non_null_series.astype(str).str.len().max(),
                        "avg_length": non_null_series.astype(str).str.len().mean(),
                        "most_common": non_null_series.value_counts().head(5).to_dict(),
                    })
            
            columns.append(column_profile)
        
        return columns
    
    def _analyze_data_types(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze and suggest better data types."""
        suggestions = {}
        
        for col in df.columns:
            series = df[col]
            current_type = str(series.dtype)
            suggested_type = self._suggest_data_type(series)
            
            suggestions[col] = {
                "current": current_type,
                "suggested": suggested_type,
                "confidence": self._get_type_confidence(series, suggested_type),
            }
        
        return suggestions
    
    def _suggest_data_type(self, series: pd.Series) -> str:
        """Suggest appropriate data type for a series."""
        # Skip if mostly null
        if series.isnull().sum() / len(series) > 0.8:
            return "string"
        
        non_null_series = series.dropna()
        if len(non_null_series) == 0:
            return "string"
        
        # Convert to string for pattern matching
        str_series = non_null_series.astype(str)
        
        # Check for year pattern
        if self._is_year_column(str_series):
            return "int"
        
        # Check for monetary values
        if self._is_monetary_column(str_series):
            return "float"
        
        # Check for percentage
        if self._is_percentage_column(str_series):
            return "float"
        
        # Check for boolean
        if self._is_boolean_column(str_series):
            return "boolean"
        
        # Check for date
        if self._is_date_column(str_series):
            return "datetime"
        
        # Check for numeric
        if self._is_numeric_column(str_series):
            if self._is_integer_column(str_series):
                return "int"
            else:
                return "float"
        
        return "string"
    
    def _is_year_column(self, series: pd.Series) -> bool:
        """Check if column contains years."""
        # Check if most values match year pattern (1900-2100)
        year_pattern = re.compile(r'^(19|20|21)\d{2}$')
        matches = series.str.match(year_pattern).sum()
        return matches / len(series) > 0.8
    
    def _is_monetary_column(self, series: pd.Series) -> bool:
        """Check if column contains monetary values."""
        # Look for currency symbols and number patterns
        money_pattern = re.compile(r'^[£$€¥]?[\d,]+\.?\d*[kmb]?$', re.IGNORECASE)
        matches = series.str.match(money_pattern).sum()
        return matches / len(series) > 0.7
    
    def _is_percentage_column(self, series: pd.Series) -> bool:
        """Check if column contains percentages."""
        pct_pattern = re.compile(r'^\d+\.?\d*%?$')
        matches = series.str.match(pct_pattern).sum()
        return matches / len(series) > 0.8
    
    def _is_boolean_column(self, series: pd.Series) -> bool:
        """Check if column contains boolean values."""
        bool_values = {'true', 'false', 'yes', 'no', '1', '0', 'y', 'n'}
        unique_lower = set(series.str.lower().unique())
        return unique_lower.issubset(bool_values) and len(unique_lower) <= 2
    
    def _is_date_column(self, series: pd.Series) -> bool:
        """Check if column contains dates."""
        # Try to parse as dates
        try:
            pd.to_datetime(series.head(10))
            return True
        except:
            return False
    
    def _is_numeric_column(self, series: pd.Series) -> bool:
        """Check if column is numeric."""
        # Remove common non-numeric characters and try conversion
        cleaned = series.str.replace(r'[£$€¥,\s%]', '', regex=True)
        try:
            pd.to_numeric(cleaned)
            return True
        except:
            return False
    
    def _is_integer_column(self, series: pd.Series) -> bool:
        """Check if numeric column should be integer."""
        cleaned = series.str.replace(r'[£$€¥,\s%]', '', regex=True)
        try:
            numeric = pd.to_numeric(cleaned)
            return (numeric % 1 == 0).all()
        except:
            return False
    
    def _get_type_confidence(self, series: pd.Series, suggested_type: str) -> float:
        """Get confidence score for suggested type."""
        # This is a simplified confidence calculation
        non_null_count = series.count()
        if non_null_count == 0:
            return 0.0
        
        # Higher confidence for more data
        data_ratio = non_null_count / len(series)
        return min(data_ratio * 1.2, 1.0)
    
    def _analyze_missing_data(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze missing data patterns."""
        missing_counts = df.isnull().sum()
        total_missing = missing_counts.sum()
        
        return {
            "total_missing_values": int(total_missing),
            "missing_percentage": (total_missing / (len(df) * len(df.columns))) * 100,
            "columns_with_missing": missing_counts[missing_counts > 0].to_dict(),
            "completely_empty_columns": list(missing_counts[missing_counts == len(df)].index),
        }
    
    def _detect_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Detect common data patterns."""
        patterns = {}
        
        # Look for region/geography columns
        geo_columns = self._find_geography_columns(df)
        if geo_columns:
            patterns["geography_columns"] = geo_columns
        
        # Look for time columns
        time_columns = self._find_time_columns(df)
        if time_columns:
            patterns["time_columns"] = time_columns
        
        # Look for value columns
        value_columns = self._find_value_columns(df)
        if value_columns:
            patterns["value_columns"] = value_columns
        
        # Detect wide vs long format
        patterns["format"] = self._detect_format_type(df)
        
        return patterns
    
    def _find_geography_columns(self, df: pd.DataFrame) -> List[str]:
        """Find columns that likely contain geographic data."""
        geo_keywords = ['region', 'country', 'area', 'location', 'geography', 'nuts', 'local', 'authority']
        geo_columns = []
        
        for col in df.columns:
            col_lower = col.lower()
            if any(keyword in col_lower for keyword in geo_keywords):
                geo_columns.append(col)
        
        return geo_columns
    
    def _find_time_columns(self, df: pd.DataFrame) -> List[str]:
        """Find columns that likely contain time data."""
        time_keywords = ['year', 'date', 'time', 'period', 'quarter', 'month']
        time_columns = []
        
        for col in df.columns:
            col_lower = col.lower()
            if any(keyword in col_lower for keyword in time_keywords):
                time_columns.append(col)
            elif self._is_year_column(df[col].dropna().astype(str)):
                time_columns.append(col)
        
        return time_columns
    
    def _find_value_columns(self, df: pd.DataFrame) -> List[str]:
        """Find columns that likely contain numeric values."""
        value_columns = []
        
        for col in df.columns:
            if pd.api.types.is_numeric_dtype(df[col]):
                value_columns.append(col)
        
        return value_columns
    
    def _detect_format_type(self, df: pd.DataFrame) -> str:
        """Detect if data is in wide or long format."""
        # Simple heuristic: if there are many numeric columns, likely wide format
        numeric_cols = len([col for col in df.columns if pd.api.types.is_numeric_dtype(df[col])])
        total_cols = len(df.columns)
        
        if numeric_cols / total_cols > 0.5:
            return "wide"
        else:
            return "long"
    
    def _detect_quality_issues(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Detect potential data quality issues."""
        issues = []
        
        # Check for duplicate rows
        duplicate_count = df.duplicated().sum()
        if duplicate_count > 0:
            issues.append({
                "type": "duplicate_rows",
                "count": int(duplicate_count),
                "description": f"{duplicate_count} duplicate rows found",
            })
        
        # Check for columns with all missing values
        empty_cols = df.columns[df.isnull().all()].tolist()
        if empty_cols:
            issues.append({
                "type": "empty_columns",
                "columns": empty_cols,
                "description": f"Columns with all missing values: {', '.join(empty_cols)}",
            })
        
        # Check for mixed data types in object columns
        for col in df.select_dtypes(include=['object']).columns:
            types = df[col].dropna().apply(type).unique()
            if len(types) > 1:
                issues.append({
                    "type": "mixed_types",
                    "column": col,
                    "types": [t.__name__ for t in types],
                    "description": f"Column {col} has mixed data types",
                })
        
        return issues