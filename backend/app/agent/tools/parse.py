"""Tool for parsing different file formats."""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd
from bs4 import BeautifulSoup

from app.agent.tools.base import BaseTool


class ParseTool(BaseTool):
    """Tool for parsing files based on detected format."""
    
    async def execute(self, context: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """Parse file based on detected format."""
        detect_result = context.get("detect_format_result")
        if not detect_result:
            raise ValueError("No format detection result found in context")
        
        primary_file = detect_result["primary_file"]
        if not primary_file:
            raise ValueError("No primary file detected")
        
        file_path = primary_file["path"]
        format_type = primary_file["format"]["type"]
        
        # Parse based on format
        if format_type == "csv":
            df = await self._parse_csv(file_path, **kwargs)
        elif format_type == "excel":
            df = await self._parse_excel(file_path, **kwargs)
        elif format_type == "ods":
            df = await self._parse_ods(file_path, **kwargs)
        elif format_type == "json":
            df = await self._parse_json(file_path, **kwargs)
        elif format_type == "html_table":
            df = await self._parse_html_table(file_path, **kwargs)
        else:
            raise ValueError(f"Unsupported format: {format_type}")
        
        return {
            "dataframe": df,
            "format": format_type,
            "path": file_path,
            "shape": df.shape,
            "columns": list(df.columns),
        }
    
    async def _parse_csv(self, file_path: str, **kwargs) -> pd.DataFrame:
        """Parse CSV file with intelligent parameter detection."""
        # Try different encodings
        encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
        
        for encoding in encodings:
            try:
                # First, read a sample to detect parameters
                sample = pd.read_csv(file_path, encoding=encoding, nrows=10)
                
                # Detect delimiter
                delimiter = kwargs.get('delimiter') or self._detect_delimiter(file_path, encoding)
                
                # Read full file
                df = pd.read_csv(
                    file_path,
                    encoding=encoding,
                    delimiter=delimiter,
                    thousands=kwargs.get('thousands', ','),
                    decimal=kwargs.get('decimal', '.'),
                    na_values=['', 'NA', 'N/A', 'null', 'NULL', '..', '—', '-'],
                )
                
                # Clean column names
                df.columns = df.columns.str.strip()
                
                return df
            
            except Exception as e:
                continue
        
        raise ValueError("Could not parse CSV file with any encoding")
    
    async def _parse_excel(self, file_path: str, **kwargs) -> pd.DataFrame:
        """Parse Excel file with multi-header handling."""
        sheet_name = kwargs.get('sheet_name', 0)  # Default to first sheet
        header_rows = kwargs.get('header_rows', [0])
        
        # Read Excel file
        df = pd.read_excel(
            file_path,
            sheet_name=sheet_name,
            header=header_rows,
            na_values=['', 'NA', 'N/A', 'null', 'NULL', '..', '—', '-'],
        )
        
        # Handle multi-level headers
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = self._flatten_multiindex_columns(df.columns)
        
        # Clean column names
        df.columns = df.columns.astype(str).str.strip()
        
        # Remove rows that are likely footnotes or sources
        df = self._remove_footer_rows(df)
        
        return df
    
    async def _parse_ods(self, file_path: str, **kwargs) -> pd.DataFrame:
        """Parse OpenDocument Spreadsheet."""
        sheet_name = kwargs.get('sheet_name', 0)
        
        df = pd.read_excel(
            file_path,
            sheet_name=sheet_name,
            engine='odf',
            na_values=['', 'NA', 'N/A', 'null', 'NULL', '..', '—', '-'],
        )
        
        # Clean column names
        df.columns = df.columns.astype(str).str.strip()
        
        return df
    
    async def _parse_json(self, file_path: str, **kwargs) -> pd.DataFrame:
        """Parse JSON file."""
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Handle different JSON structures
        if isinstance(data, list):
            df = pd.DataFrame(data)
        elif isinstance(data, dict):
            # Try to find the main data array
            for key, value in data.items():
                if isinstance(value, list) and len(value) > 0:
                    df = pd.DataFrame(value)
                    break
            else:
                # Flatten the dict
                df = pd.json_normalize(data)
        else:
            raise ValueError("Unsupported JSON structure")
        
        return df
    
    async def _parse_html_table(self, file_path: str, **kwargs) -> pd.DataFrame:
        """Parse HTML table."""
        with open(file_path, 'r', encoding='utf-8') as f:
            soup = BeautifulSoup(f.read(), 'html.parser')
        
        # Find all tables
        tables = soup.find_all('table')
        if not tables:
            raise ValueError("No tables found in HTML")
        
        # Select table with most data
        best_table = max(tables, key=lambda t: len(t.find_all('tr')))
        
        # Convert to DataFrame
        df = pd.read_html(str(best_table))[0]
        
        return df
    
    def _detect_delimiter(self, file_path: str, encoding: str) -> str:
        """Detect CSV delimiter."""
        with open(file_path, 'r', encoding=encoding) as f:
            first_line = f.readline()
        
        # Count potential delimiters
        delimiters = [',', ';', '\t', '|']
        counts = {d: first_line.count(d) for d in delimiters}
        
        # Return delimiter with highest count
        return max(counts, key=counts.get)
    
    def _flatten_multiindex_columns(self, columns: pd.MultiIndex) -> List[str]:
        """Flatten MultiIndex columns."""
        flattened = []
        for col in columns:
            # Join non-empty parts with underscore
            parts = [str(part) for part in col if str(part) != 'nan' and str(part).strip()]
            flattened.append('_'.join(parts))
        return flattened
    
    def _remove_footer_rows(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove footer rows that contain source information or notes."""
        # Look for rows that start with common footer patterns
        footer_patterns = ['source:', 'note:', 'notes:', '©', 'copyright']
        
        for i in range(len(df) - 1, -1, -1):  # Iterate backwards
            row = df.iloc[i]
            first_cell = str(row.iloc[0]).lower().strip()
            
            if any(pattern in first_cell for pattern in footer_patterns):
                df = df.drop(df.index[i])
            elif first_cell == '' or first_cell == 'nan':
                # Remove empty rows at the end
                df = df.drop(df.index[i])
            else:
                # Stop when we hit actual data
                break
        
        return df