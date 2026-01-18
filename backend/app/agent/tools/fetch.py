"""Tool for fetching data from URLs."""

import os
import tempfile
import zipfile
from pathlib import Path
from typing import Any, Dict, List
from urllib.parse import urlparse

import httpx

from app.agent.tools.base import BaseTool
from app.core.config import get_settings

settings = get_settings()


class FetchTool(BaseTool):
    """Tool for downloading files from URLs."""
    
    async def execute(self, context: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """Fetch file from URL."""
        url = kwargs.get("url") or context.get("source_url")
        if not url:
            raise ValueError("No URL provided")
        
        allow_zip = kwargs.get("allow_zip", True)
        
        # Check domain allowlist
        if settings.allowed_domains_list:
            domain = urlparse(url).netloc
            if not any(allowed in domain for allowed in settings.allowed_domains_list):
                raise ValueError(f"Domain {domain} not in allowed list")
        
        # Create temp directory for downloads
        temp_dir = Path(tempfile.mkdtemp())
        
        async with httpx.AsyncClient(
            timeout=30.0,
            follow_redirects=True,
        ) as client:
            try:
                response = await client.get(url)
                response.raise_for_status()
                
                # Check file size
                content_length = response.headers.get("content-length")
                if content_length:
                    size_mb = int(content_length) / (1024 * 1024)
                    if size_mb > settings.max_fetch_size_mb:
                        raise ValueError(f"File too large: {size_mb:.1f}MB > {settings.max_fetch_size_mb}MB")
                
                # Determine filename
                filename = self._get_filename_from_response(response, url)
                file_path = temp_dir / filename
                
                # Save file
                with open(file_path, "wb") as f:
                    f.write(response.content)
                
                # Handle ZIP files
                if allow_zip and filename.lower().endswith('.zip'):
                    extracted_paths = self._extract_zip(file_path, temp_dir)
                    return {
                        "paths": extracted_paths,
                        "temp_dir": str(temp_dir),
                        "is_zip": True,
                    }
                else:
                    return {
                        "paths": [str(file_path)],
                        "temp_dir": str(temp_dir),
                        "is_zip": False,
                    }
            
            except httpx.HTTPError as e:
                raise ValueError(f"Failed to fetch URL: {e}")
    
    def _get_filename_from_response(self, response: httpx.Response, url: str) -> str:
        """Extract filename from response or URL."""
        # Try Content-Disposition header
        content_disposition = response.headers.get("content-disposition")
        if content_disposition and "filename=" in content_disposition:
            filename = content_disposition.split("filename=")[1].strip('"')
            return filename
        
        # Fall back to URL path
        path = urlparse(url).path
        if path and "/" in path:
            return path.split("/")[-1]
        
        # Default filename
        return "downloaded_file"
    
    def _extract_zip(self, zip_path: Path, extract_dir: Path) -> List[str]:
        """Extract ZIP file and return list of extracted file paths."""
        extracted_paths = []
        
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            for file_info in zip_ref.infolist():
                if not file_info.is_dir():
                    # Extract file
                    extracted_path = zip_ref.extract(file_info, extract_dir)
                    extracted_paths.append(extracted_path)
        
        return extracted_paths