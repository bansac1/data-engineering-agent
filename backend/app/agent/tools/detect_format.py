"""Tool for detecting file formats."""

import mimetypes
from pathlib import Path
from typing import Any, Dict

import magic

from app.agent.tools.base import BaseTool


class DetectFormatTool(BaseTool):
    """Tool for detecting file formats."""
    
    def __init__(self):
        # Initialize python-magic
        try:
            self.mime = magic.Magic(mime=True)
        except:
            self.mime = None
    
    async def execute(self, context: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """Detect format of downloaded files."""
        fetch_result = context.get("fetch_result")
        if not fetch_result:
            raise ValueError("No fetch result found in context")
        
        paths = fetch_result["paths"]
        detected_formats = []
        
        for path_str in paths:
            path = Path(path_str)
            format_info = self._detect_file_format(path)
            detected_formats.append({
                "path": path_str,
                "format": format_info,
            })
        
        # Select primary file (largest data file)
        primary_file = self._select_primary_file(detected_formats)
        
        return {
            "detected_formats": detected_formats,
            "primary_file": primary_file,
        }
    
    def _detect_file_format(self, path: Path) -> Dict[str, Any]:
        """Detect format of a single file."""
        # Get file extension
        extension = path.suffix.lower()
        
        # Get MIME type
        mime_type = None
        if self.mime:
            try:
                mime_type = self.mime.from_file(str(path))
            except:
                pass
        
        if not mime_type:
            mime_type, _ = mimetypes.guess_type(str(path))
        
        # Determine format type
        format_type = self._classify_format(extension, mime_type)
        
        return {
            "type": format_type,
            "extension": extension,
            "mime_type": mime_type,
            "confidence": self._get_confidence(extension, mime_type, format_type),
        }
    
    def _classify_format(self, extension: str, mime_type: str) -> str:
        """Classify file format based on extension and MIME type."""
        # CSV files
        if extension == ".csv" or mime_type == "text/csv":
            return "csv"
        
        # Excel files
        if extension in [".xlsx", ".xls"] or mime_type in [
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            "application/vnd.ms-excel"
        ]:
            return "excel"
        
        # OpenDocument Spreadsheet
        if extension == ".ods" or mime_type == "application/vnd.oasis.opendocument.spreadsheet":
            return "ods"
        
        # JSON files
        if extension == ".json" or mime_type == "application/json":
            return "json"
        
        # PDF files
        if extension == ".pdf" or mime_type == "application/pdf":
            return "pdf_table"
        
        # HTML files
        if extension in [".html", ".htm"] or mime_type == "text/html":
            return "html_table"
        
        # ZIP files
        if extension == ".zip" or mime_type == "application/zip":
            return "zip"
        
        # Default to unknown
        return "unknown"
    
    def _get_confidence(self, extension: str, mime_type: str, format_type: str) -> float:
        """Get confidence score for format detection."""
        if format_type == "unknown":
            return 0.0
        
        # High confidence if both extension and MIME type match
        if extension and mime_type:
            return 0.9
        
        # Medium confidence if only one matches
        if extension or mime_type:
            return 0.7
        
        return 0.5
    
    def _select_primary_file(self, detected_formats: list) -> Dict[str, Any]:
        """Select the primary file to process."""
        # Filter out unknown formats
        known_formats = [f for f in detected_formats if f["format"]["type"] != "unknown"]
        
        if not known_formats:
            # Fall back to first file if no known formats
            return detected_formats[0] if detected_formats else None
        
        # Prefer data formats over others
        data_formats = ["csv", "excel", "ods", "json"]
        data_files = [f for f in known_formats if f["format"]["type"] in data_formats]
        
        if data_files:
            # Return highest confidence data file
            return max(data_files, key=lambda x: x["format"]["confidence"])
        
        # Fall back to first known format
        return known_formats[0]