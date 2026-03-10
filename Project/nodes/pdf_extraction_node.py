"""
PDF Extraction Node - Orchestrates PDF extraction stage
"""

# Implement PDFExtractionNode extending BaseNode
# Import PDFExtractionAgent from agent module
# Implement __init__ to initialize with agent instance
# Implement execute(state) method:
#       - Create PDFExtractionAgent instance
#       - Call agent.process(state)
#       - Validate extracted content
#       - Update state.extracted with ExtractedContent
#       - Update stage status to completed
#       - Return updated state
# Add content validation
#       - Check markdown is not empty
#       - Validate metadata fields (title, date, version)
#       - Ensure schema_version is set
# Implement error handling
#       - Catch file not found errors
#       - Handle PDF parsing failures
#       - Add meaningful error messages to state
# Consider content preprocessing
#       - Trim excessive whitespace
#       - Normalize markdown formatting
#       - Remove binary artifacts if any
# Log extraction metrics
#       - PDF file size
#       - Extracted markdown length
#       - Metadata details

from pathlib import Path
from typing import Any, Dict
from datetime import datetime

from .base_node import BaseNode
from agent.pdf_agent import PDFExtractionAgent
from state.models import HLDState, ExtractedContent

class PDFExtractionNode(BaseNode):
    def __init__(self):
        super().__init__(node_name="pdf_extraction")
        self.agent = PDFExtractionAgent()

    def execute(self,state:HLDState) -> HLDState:
        stage = self.node_name
        self.update_state_status(state,stage,"processing","Starting PDF extraction...")

        try:
            result = self.agent.process(state)
            if not result.get("success"):
                raise ValueError(result.get("error", "Unknown PDF extraction failure"))
            data = result.get("data",{})
            extracted = ExtractedContent(**data)

            self._validate_extracted_content(extracted,state)
            extracted.markdown = self._clean_markdown(extracted.markdown)
            state.extracted = extracted
            self.update_state_status(state,stage,"completed","PDF extraction successful")
            self._log_metrics(state,extracted)

            return state
        except FileNotFoundError as e:
            msg = f"PDF file not found: {str(e)}"
            self.update_state_status(state,stage,"failed",error=msg)
            state.add_error(msg)

        except ValueError as e:
            msg = f"Validation on parsing error : {str(e)}"
            self.update_state_status(state,stage,"failed",error=msg)
            state.add_error(msg)

        return state
    
    def _validate_extracted_content(self,content:ExtractedContent,state:HLDState) -> None:
        errors = []
        if not content.markdown.strip():
            errors.append("Extracted markdown is empty")
        
        meta = content.meta or {}

        for field in ("title","version","date"):
            if not meta.get(field):
                errors.append("missing metadata field: {field}")
        
        if not content.schema_version:
            content.schema_version="1.1"

        if errors:
            raise ValueError("; ".join(errors))
        
    def _clean_markdown(self,text: str) -> str:
        text = text.replace("\x00", "")
        text = text.strip()
        lines = [ln.rstrip() for ln in text.splitlines()]
        return "\n".join(lines)

    def _log_metrics(self,state:HLDState, content:ExtractedContent)->None:
        pdf_path = Path(state.pdf_path)
        pdf_size = pdf_path.stat().st_size if pdf_path.exists() else 0
        md_len = len(content.markdown)
        meta = content.meta or {}

        metrics = {
            "pdf_size_bytes": pdf_size,
            "markdown_length": md_len,
            "title":meta.get("version"),
            "date": meta.get("date"),
            "timestamp": datetime.utcnow().isoformat()
        }
        state.add_metric("pdf_extraction",metrics)
