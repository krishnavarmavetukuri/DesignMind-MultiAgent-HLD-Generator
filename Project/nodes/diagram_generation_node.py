"""
Diagram Generation Node - Converts design plans to visual diagrams
"""

# Implement DiagramGenerationNode extending BaseNode
# Import DiagramAgent from agent module
# Implement __init__ to initialize with agent instance
# Implement execute(state) method:
#       - Create DiagramAgent instance
#       - Call agent.process(state)
#       - Validate diagram data (Mermaid syntax)
#       - Update state.diagrams with DiagramData
#       - Update stage status to completed
#       - Return updated state
# Add Mermaid syntax validation
#       - Validate class diagram syntax
#       - Validate sequence diagram syntax
#       - Check for common Mermaid errors
# Implement diagram rendering
#       - Convert Mermaid to SVG or PNG based on config
#       - Use configured renderer (kroki or mmdc)
#       - Handle rendering failures gracefully
# Output directory management
#       - Create diagrams/ subdirectory
#       - Save Mermaid source files
#       - Save rendered image files
# Error handling
#       - Catch Mermaid syntax errors
#       - Handle renderer failures
#       - Provide fallback Mermaid text if rendering fails
# Image processing
#       - Optimize image sizes
#       - Generate thumbnails if needed
#       - Embed images in output
# Log diagram metrics
#       - Diagram file sizes
#       - Mermaid syntax validation results
#       - Rendering success/failure rates


import os 
import logging
from typing import Any
from .base_node import BaseNode 
from agent.diagram_agent import DiagramAgent
from state.models import HLDState, DiagramData, ProcessingStatus
from pathlib import Path

logger = logging.getLogger(__name__)

class DiagramGenerationNode(BaseNode):
    def __init__(self):
        super().__init__(node_name="diagram_generation")
        self.agent = DiagramAgent()
        self.output_dir = "diagrams"
        os.makedirs(self.output_dir,exist_ok = True)

    def execute(self,state:HLDState)->HLDState:
        try:
            logger.info("Starting DiagramGenerationNode...")
            result = self.agent.process(state)

            self._validate_mermaid(result)
            self._save_and_render(result)

            state.diagrams = DiagramData(**result)
            state.status.stages["diagram_generation"] = ProcessingStatus.COMPLETED

            self._log_metrics(result)
            logger.info("Diagram generation completed successfully")
            return state
        except Exception as e:
            msg= f"Diagram generation failed: {e}"
            logger.exception(msg)
            state.status.stages["diagram_generation"] = ProcessingStatus.FAILED
            state.status.errors.append(msg)
            return state



# TODO: Add Mermaid syntax validation
#       - Validate class diagram syntax
#       - Validate sequence diagram syntax
#       - Check for common Mermaid errors
    def _validate_mermaid_syntax(self, text: str, diagram_type: str) -> bool:
        """Basic Mermaid syntax validation."""
        if not text or "classDiagram" not in text and "sequenceDiagram" not in text:
            logger.warning(f"[Warning] {diagram_type} diagram seems invalid or empty.")
            return False
        if re.search(r"[^a-zA-Z0-9_:\-\> \n\[\]\(\)]", text):
            logger.warning(f"[Warning] {diagram_type} diagram contains unexpected characters.")
        return True

# Implement diagram rendering
#       - Convert Mermaid to SVG or PNG based on config
#       - Use configured renderer (kroki or mmdc)
#       - Handle rendering failures gracefully
    def _render_diagram(self, mermaid_text: str, output_path: Path, renderer: str = "kroki", fmt: str = "svg") -> bool:
        """Render Mermaid text to an image using configured renderer."""
        try:
            if renderer == "mmdc":
                cmd = ["mmdc", "-i", "-", "-o", str(output_path), "-t", "default", "-b", "transparent"]
                subprocess.run(cmd, input=mermaid_text.encode("utf-8"), check=True)
            elif renderer == "kroki":
                with open(output_path.with_suffix(".mmd"), "w", encoding="utf-8") as f:
                    f.write(mermaid_text)
            logger.info(f"Rendered {output_path.name} successfully using {renderer}.")
            return True
        except Exception as e:
            logger.info(f"[Error] Rendering failed for {output_path.name}: {e}")
            return False

# Image processing
#       - Optimize image sizes
#       - Generate thumbnails if needed
#       - Embed images in output
    def _optimize_image(self, image_path: Path):
        try:
            if image_path.suffix.lower() == ".svg":
                # SVG can't be resized easily without rasterization — skip
                return
            img = Image.open(image_path)
            img.thumbnail((800, 800))  # basic downscale if large
            img.save(image_path, optimize=True, quality=85)
            logger.info(f"Optimized image {image_path.name}")
        except Exception as e:
            logger.info(f"[Warning] Could not optimize {image_path.name}: {e}")

    
# Error handling
#       - Catch Mermaid syntax errors
#       - Handle renderer failures
#       - Provide fallback Mermaid text if rendering fails
    def _save_fallback(self, mermaid_text: str, output_path: Path):
        """Fallback if rendering fails — saves raw Mermaid text."""
        fallback_path = output_path.with_suffix(".txt")
        with open(fallback_path, "w", encoding="utf-8") as f:
            f.write(mermaid_text or "// Empty Mermaid diagram")
        logger.info(f"[Fallback] Saved Mermaid source to {fallback_path}")

# Log diagram metrics
#       - Diagram file sizes
#       - Mermaid syntax validation results
#       - Rendering success/failure rates
    def _log_metrics(self, diagrams: DiagramData):
        """Log file sizes and validation results."""
        logger.info("---- Diagram Metrics ----")
        files = [diagrams.class_img_path] + (diagrams.seq_img_paths or [])
        for f in files:
            if f and os.path.exists(f):
                size_kb = os.path.getsize(f) / 1024
                logger.info(f"{Path(f).name}: {size_kb:.2f} KB")
        logger.info("--------------------------")
