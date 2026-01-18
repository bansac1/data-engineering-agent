"""Tool for proposing canonical schema mappings."""

from typing import Any, Dict, List

import pandas as pd

from app.agent.tools.base import BaseTool
from app.services.llm_client import LLMClient


class ProposeSchemaTools(BaseTool):
    """Tool for proposing canonical schema mappings using LLM."""
    
    def __init__(self):
        self.llm_client = LLMClient()
    
    async def execute(self, context: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """Propose canonical schema mapping."""
        parse_result = context.get("parse_result")
        profile_result = context.get("profile_result")
        
        if not parse_result or not profile_result:
            raise ValueError("Parse and profile results required")
        
        df = parse_result["dataframe"]
        user_prompt = context.get("user_prompt", "")
        
        # Get sample data for LLM analysis
        sample_data = self._prepare_sample_data(df, profile_result)
        
        # Use LLM to propose schema mapping
        schema_proposal = await self._llm_propose_schema(
            sample_data, user_prompt, **kwargs
        )
        
        return {
            "proposed_schema": schema_proposal,
            "column_mappings": schema_proposal.get("column_mappings", {}),
            "target_format": schema_proposal.get("target_format", "long"),
        }
    
    def _prepare_sample_data(self, df: pd.DataFrame, profile: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare sample data for LLM analysis."""
        # Get first few rows as sample
        sample_rows = df.head(5).to_dict('records')
        
        # Get column information from profile
        column_info = {}
        for col_profile in profile["columns"]:
            column_info[col_profile["name"]] = {
                "dtype": col_profile["dtype"],
                "null_percentage": col_profile["null_percentage"],
                "unique_count": col_profile["unique_count"],
                "sample_values": df[col_profile["name"]].dropna().head(3).tolist(),
            }
        
        return {
            "columns": list(df.columns),
            "sample_rows": sample_rows,
            "column_info": column_info,
            "shape": df.shape,
            "detected_patterns": profile.get("patterns", {}),
        }
    
    async def _llm_propose_schema(
        self, sample_data: Dict[str, Any], user_prompt: str, **kwargs
    ) -> Dict[str, Any]:
        """Use LLM to propose schema mapping."""
        
        system_prompt = """You are an expert data engineer specializing in UK government and statistical data.
        
        Your task is to analyze the provided dataset sample and propose a canonical schema mapping.
        
        Key considerations:
        - UK government data often uses ONS region names that should map to NUTS codes
        - Time periods may be in various formats (years, quarters, etc.)
        - Monetary values may use UK formatting (£, commas as thousands separators)
        - Missing values may be coded as "..", "—", "N/A", etc.
        - Wide format data (years as columns) should often be converted to long format
        
        Provide canonical column names following these patterns:
        - Geography: region, nuts1_code, nuts2_code, local_authority
        - Time: year, quarter, month, date, period
        - Values: value, count, rate, percentage, gdp_gbp_mn, population, etc.
        - Categories: category, sector, industry, demographic
        
        Return a JSON object with:
        - column_mappings: {original_name: canonical_name}
        - data_types: {canonical_name: type} (string, int, float, datetime, boolean)
        - target_format: "wide" or "long"
        - transformations: list of required transformations
        - units: {canonical_name: unit} for numeric columns
        """
        
        user_message = f"""
        User Request: {user_prompt}
        
        Dataset Sample:
        Columns: {sample_data['columns']}
        Shape: {sample_data['shape']}
        
        Sample Rows:
        {sample_data['sample_rows']}
        
        Column Details:
        {sample_data['column_info']}
        
        Detected Patterns:
        {sample_data['detected_patterns']}
        
        Please propose a canonical schema mapping for this dataset.
        """
        
        try:
            response = await self.llm_client.completion(
                system_prompt=system_prompt,
                user_prompt=user_message,
            )
            
            # Parse JSON response
            import json
            schema_proposal = json.loads(response)
            
            return schema_proposal
        
        except Exception as e:
            # Fallback to rule-based mapping if LLM fails
            return self._fallback_schema_mapping(sample_data, user_prompt)
    
    def _fallback_schema_mapping(
        self, sample_data: Dict[str, Any], user_prompt: str
    ) -> Dict[str, Any]:
        """Fallback rule-based schema mapping."""
        columns = sample_data['columns']
        column_mappings = {}
        data_types = {}
        units = {}
        
        for col in columns:
            col_lower = col.lower().strip()
            
            # Geography mappings
            if any(geo in col_lower for geo in ['region', 'area', 'geography']):
                column_mappings[col] = 'region'
                data_types['region'] = 'string'
            elif 'nuts' in col_lower:
                column_mappings[col] = 'nuts_code'
                data_types['nuts_code'] = 'string'
            elif any(loc in col_lower for loc in ['local', 'authority', 'council']):
                column_mappings[col] = 'local_authority'
                data_types['local_authority'] = 'string'
            
            # Time mappings
            elif 'year' in col_lower:
                column_mappings[col] = 'year'
                data_types['year'] = 'int'
            elif any(time in col_lower for time in ['date', 'period']):
                column_mappings[col] = 'period'
                data_types['period'] = 'string'
            
            # Value mappings
            elif any(val in col_lower for val in ['gdp', 'gross domestic product']):
                column_mappings[col] = 'gdp_gbp_mn'
                data_types['gdp_gbp_mn'] = 'float'
                units['gdp_gbp_mn'] = 'GBP_million'
            elif 'population' in col_lower:
                column_mappings[col] = 'population'
                data_types['population'] = 'int'
            elif any(val in col_lower for val in ['value', 'amount', 'total']):
                column_mappings[col] = 'value'
                data_types['value'] = 'float'
            
            # Default mapping
            else:
                # Keep original name but clean it
                clean_name = col_lower.replace(' ', '_').replace('-', '_')
                column_mappings[col] = clean_name
                data_types[clean_name] = 'string'
        
        # Detect target format
        numeric_cols = len([col for col in columns if any(char.isdigit() for char in col)])
        target_format = "wide" if numeric_cols > 2 else "long"
        
        return {
            "column_mappings": column_mappings,
            "data_types": data_types,
            "target_format": target_format,
            "transformations": ["clean_headers", "handle_missing"],
            "units": units,
        }