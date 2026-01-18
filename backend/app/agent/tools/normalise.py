"""Tool for normalizing and transforming data."""

import re
from typing import Any, Dict, List

import pandas as pd

from app.agent.tools.base import BaseTool


class NormaliseTool(BaseTool):
    """Tool for normalizing data according to proposed schema."""
    
    def __init__(self):
        # Load region mapping data
        self.region_mappings = self._load_region_mappings()
    
    async def execute(self, context: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """Normalize data according to proposed schema."""
        parse_result = context.get("parse_result")
        schema_result = context.get("propose_schema_result")
        
        if not parse_result or not schema_result:
            raise ValueError("Parse and schema results required")
        
        df = parse_result["dataframe"].copy()
        schema = schema_result["proposed_schema"]
        
        # Apply transformations
        df = self._apply_column_mappings(df, schema.get("column_mappings", {}))
        df = self._clean_headers(df)
        df = self._handle_missing_values(df)
        df = self._convert_data_types(df, schema.get("data_types", {}))
        df = self._normalize_monetary_values(df, schema.get("units", {}))
        df = self._normalize_regions(df)
        
        # Convert format if needed
        target_format = schema.get("target_format", "long")
        if target_format == "long" and self._is_wide_format(df):
            df = self._convert_wide_to_long(df)
        
        # Final cleanup
        df = self._final_cleanup(df)
        
        return {
            "dataframe": df,
            "applied_transformations": self._get_applied_transformations(),
            "shape": df.shape,
            "columns": list(df.columns),
        }
    
    def _apply_column_mappings(self, df: pd.DataFrame, mappings: Dict[str, str]) -> pd.DataFrame:
        """Apply column name mappings."""
        if not mappings:
            return df
        
        # Rename columns according to mappings
        df = df.rename(columns=mappings)
        return df
    
    def _clean_headers(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean column headers."""
        # Convert to lowercase and replace spaces/special chars with underscores
        new_columns = []
        for col in df.columns:
            clean_col = str(col).lower().strip()
            clean_col = re.sub(r'[^\w\s]', '', clean_col)  # Remove special chars
            clean_col = re.sub(r'\s+', '_', clean_col)     # Replace spaces with underscores
            clean_col = re.sub(r'_+', '_', clean_col)      # Remove multiple underscores
            clean_col = clean_col.strip('_')               # Remove leading/trailing underscores
            new_columns.append(clean_col)
        
        df.columns = new_columns
        return df
    
    def _handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Handle various missing value representations."""
        # Define missing value patterns
        missing_patterns = ['', 'NA', 'N/A', 'null', 'NULL', '..', '—', '-', 'n/a', '#N/A']
        
        # Replace missing patterns with NaN
        for pattern in missing_patterns:
            df = df.replace(pattern, pd.NA)
        
        return df
    
    def _convert_data_types(self, df: pd.DataFrame, data_types: Dict[str, str]) -> pd.DataFrame:
        """Convert columns to specified data types."""
        for col, dtype in data_types.items():
            if col not in df.columns:
                continue
            
            try:
                if dtype == 'int':
                    # Handle monetary values first
                    if df[col].dtype == 'object':
                        df[col] = self._clean_numeric_column(df[col])
                    df[col] = pd.to_numeric(df[col], errors='coerce').astype('Int64')
                
                elif dtype == 'float':
                    if df[col].dtype == 'object':
                        df[col] = self._clean_numeric_column(df[col])
                    df[col] = pd.to_numeric(df[col], errors='coerce')
                
                elif dtype == 'boolean':
                    df[col] = self._convert_to_boolean(df[col])
                
                elif dtype == 'datetime':
                    df[col] = pd.to_datetime(df[col], errors='coerce')
                
                elif dtype == 'string':
                    df[col] = df[col].astype('string')
            
            except Exception as e:
                print(f"Warning: Could not convert column {col} to {dtype}: {e}")
        
        return df
    
    def _clean_numeric_column(self, series: pd.Series) -> pd.Series:
        """Clean numeric column by removing currency symbols and formatting."""
        # Convert to string first
        cleaned = series.astype(str)
        
        # Remove currency symbols
        cleaned = cleaned.str.replace(r'[£$€¥]', '', regex=True)
        
        # Handle parentheses for negative numbers
        cleaned = cleaned.str.replace(r'\(([^)]+)\)', r'-\1', regex=True)
        
        # Remove thousands separators (commas)
        cleaned = cleaned.str.replace(',', '')
        
        # Remove extra whitespace
        cleaned = cleaned.str.strip()
        
        # Handle unit suffixes (k, m, b for thousands, millions, billions)
        def expand_units(value):
            if pd.isna(value) or value == '':
                return value
            
            value = str(value).lower()
            if value.endswith('k'):
                return str(float(value[:-1]) * 1000)
            elif value.endswith('m'):
                return str(float(value[:-1]) * 1000000)
            elif value.endswith('b'):
                return str(float(value[:-1]) * 1000000000)
            return value
        
        cleaned = cleaned.apply(expand_units)
        
        return cleaned
    
    def _convert_to_boolean(self, series: pd.Series) -> pd.Series:
        """Convert series to boolean."""
        # Define true/false mappings
        true_values = {'true', 'yes', 'y', '1', 'on', 'enabled'}
        false_values = {'false', 'no', 'n', '0', 'off', 'disabled'}
        
        def to_bool(value):
            if pd.isna(value):
                return None
            
            str_val = str(value).lower().strip()
            if str_val in true_values:
                return True
            elif str_val in false_values:
                return False
            else:
                return None
        
        return series.apply(to_bool)
    
    def _normalize_monetary_values(self, df: pd.DataFrame, units: Dict[str, str]) -> pd.DataFrame:
        """Normalize monetary values to specified units."""
        for col, unit in units.items():
            if col not in df.columns:
                continue
            
            if 'million' in unit.lower():
                # Convert to millions
                df[col] = df[col] / 1000000
            elif 'thousand' in unit.lower():
                # Convert to thousands
                df[col] = df[col] / 1000
            elif 'billion' in unit.lower():
                # Convert to billions
                df[col] = df[col] / 1000000000
        
        return df
    
    def _normalize_regions(self, df: pd.DataFrame) -> pd.DataFrame:
        """Normalize region names to standard codes."""
        region_columns = [col for col in df.columns if 'region' in col.lower()]
        
        for col in region_columns:
            if col in df.columns:
                df[col] = df[col].apply(self._map_region_name)
        
        return df
    
    def _map_region_name(self, region_name):
        """Map region name to standard format."""
        if pd.isna(region_name):
            return region_name
        
        region_str = str(region_name).strip()
        
        # Check if it's already a code
        if region_str in self.region_mappings.values():
            return region_str
        
        # Try to find mapping
        for name, code in self.region_mappings.items():
            if name.lower() in region_str.lower() or region_str.lower() in name.lower():
                return code
        
        # Return original if no mapping found
        return region_str
    
    def _is_wide_format(self, df: pd.DataFrame) -> bool:
        """Check if dataframe is in wide format."""
        # Look for year columns (indicating wide format)
        year_columns = [col for col in df.columns if re.match(r'^\d{4}$', str(col))]
        return len(year_columns) > 1
    
    def _convert_wide_to_long(self, df: pd.DataFrame) -> pd.DataFrame:
        """Convert wide format to long format."""
        # Identify year columns
        year_columns = [col for col in df.columns if re.match(r'^\d{4}$', str(col))]
        
        if not year_columns:
            return df
        
        # Identify ID columns (non-year columns)
        id_columns = [col for col in df.columns if col not in year_columns]
        
        # Melt the dataframe
        df_long = df.melt(
            id_vars=id_columns,
            value_vars=year_columns,
            var_name='year',
            value_name='value'
        )
        
        # Convert year to integer
        df_long['year'] = pd.to_numeric(df_long['year'], errors='coerce')
        
        return df_long
    
    def _final_cleanup(self, df: pd.DataFrame) -> pd.DataFrame:
        """Final cleanup operations."""
        # Remove completely empty rows
        df = df.dropna(how='all')
        
        # Remove duplicate rows
        df = df.drop_duplicates()
        
        # Reset index
        df = df.reset_index(drop=True)
        
        # Sort by logical columns if present
        sort_columns = []
        if 'region' in df.columns:
            sort_columns.append('region')
        if 'year' in df.columns:
            sort_columns.append('year')
        
        if sort_columns:
            df = df.sort_values(sort_columns)
        
        return df
    
    def _load_region_mappings(self) -> Dict[str, str]:
        """Load region name to code mappings."""
        # This would typically load from a file or database
        # For now, return a basic mapping for UK regions
        return {
            'North East': 'UKC',
            'North West': 'UKD',
            'Yorkshire and The Humber': 'UKE',
            'East Midlands': 'UKF',
            'West Midlands': 'UKG',
            'East of England': 'UKH',
            'London': 'UKI',
            'South East': 'UKJ',
            'South West': 'UKK',
            'Wales': 'UKL',
            'Scotland': 'UKM',
            'Northern Ireland': 'UKN',
        }
    
    def _get_applied_transformations(self) -> List[str]:
        """Get list of applied transformations."""
        return [
            'column_mapping',
            'clean_headers',
            'handle_missing_values',
            'convert_data_types',
            'normalize_monetary_values',
            'normalize_regions',
            'wide_to_long_conversion',
            'final_cleanup',
        ]