"""
Output Composition Node - Generates final HLD documentation
"""

# Implement OutputCompositionNode extending BaseNode
# Import OutputAgent from agent module
# Implement __init__ to initialize with agent instance
# Implement execute(state) method:
#       - Create OutputAgent instance
#       - Call agent.process(state)
#       - Validate output files were created
#       - Update state.output with OutputData
#       - Update stage status to completed
#       - Return updated state
# Create interactive viewers
#       - Build Diagrams.html interactive viewer
#       - Include diagram filters and search
#       - Add diagram metadata and descriptions
# Generate visualizations
#       - Create risk heatmap matrix
#       - Generate architecture diagram
#       - Create data flow diagrams
# Implement file management
#       - Create output directory structure
#       - Save all artifacts with proper naming
#       - Create index files and README
#       - Organize files by type (json, diagrams, hld)
# Error handling
#       - Handle file write failures
#       - Validate all output paths
#       - Create backup of important files
# Log output metrics
#       - Output file sizes and counts
#       - Generation time for each artifact
#       - Quality assessment scores

import os 
import json 
import markdown
import shutil
import logging
from datetime import date, datetime
from typing import Any,Dict,List

from .base_node import BaseNode
from agent.output_agent import OutputAgent
from state.schema import HLDState

try:
    import matplotlib.pyplot as plt 
except ImportError:
    plt = None

class OutputCompositionNode(BaseNode):
    def __init__(self,node_name: str="output_composition", agent:Any = None):
        super().__init__(node_name=node_name)
        self.agent = OutputAgent()

 # Generate HTML output
#       - Convert Markdown to HTML
#       - Add CSS styling and formatting
#       - Embed diagram images
#       - Create navigation and links   

    
    def execute(self,state:HLDState)->HLDState:
        output_dir = self._get_output_dir(state)
        self.logger.info(f"Composing final HLD output in: {output_dir}")

        state = self._run_with_monitoring(self.agent.process,state)

        try:
            markdown_content = self._compose_markdown(state)
            html_content = self._convert_to_html(markdown_content)
            diagrams_html = self._generate_interactive_viewer(state,output_dir)
            self._generate_visualizations(state, output_dir)

            self._save_artifacts(output_dir, markdown_content, html_content, diagrams_html, state)

            self._validate_outputs(output_dir)

            state.output = {
                "markdown":os.path.join(output_dir,"HLD.md"),
                "html": os.path.join(output_dir, "HLD.html"),
                "diagrams_html": os.path.join(output_dir, "Diagrams.html"),
            }
            state.stage_status[self.node_name] = "completed"

            self._log_output_metrics(output_dir)


# Error handling
#       - Handle file write failures
#       - Validate all output paths
#       - Create backup of important files
        except Exception as e:
            self.logger.error(f"Output composition failed: {e}")
            state.errors.append({"node": self.node_name, "error": str(e)})
            state.stage_status[self.node_name] = "failed"
        return state
        

def hld_to_markdown(state: HLDState) -> str:
    def to_serializable(obj):
        """Recursively convert objects (including Pydantic models) to serializable types."""
        if hasattr(obj, "model_dump"):  # Pydantic v2
            return to_serializable(obj.model_dump())
        elif hasattr(obj, "dict"):  # Pydantic v1 fallback
            return to_serializable(obj.dict())
        elif isinstance(obj, dict):
            return {k: to_serializable(v) for k, v in obj.items()}
        elif isinstance(obj, (list, tuple, set)):
            return [to_serializable(v) for v in obj]
        else:
            # Base case (int, str, float, None, etc.)
            return obj

    def safe_dump(obj):
        """Safely dump JSON no matter what data type it is."""
        try:
            serializable = to_serializable(obj)
            return json.dumps(serializable, indent=2, ensure_ascii=False)
        except Exception as e:
            return f"Serialization error: {e}"

    # Extract data safely
    pdf_data = getattr(state, "pdf_data", {})
    auth = getattr(state, "auth", {})
    domain = getattr(state, "domain", {})
    behavior = getattr(state, "behavior", {})
    quality = getattr(state, "quality", {})
    diagram = getattr(state, "diagram", {})
    risks = getattr(state, "risks", {})
    errors = getattr(state, "errors", [])
    pdf_data = getattr(state, "pdf_data", {})
    auth = getattr(state, "auth", {})
    domain = getattr(state, "domain", {})
    behavior = getattr(state, "behavior", {})
    quality = getattr(state, "quality", {})
    diagram = getattr(state, "diagram", {})
    risks = getattr(state, "risks", {})
    errors = getattr(state, "errors", [])

    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    markdown_sections = [
        f"#  High-Level Design Document",
        f"_Generated on {timestamp}_\n",
        
        "##  Table of Contents",
        "- [Overview](#overview)",
        "- [Functional Requirements](#functional-requirements)",
        "- [Authentication and Integrations](#authentication-and-integrations)",
        "- [Domain APIs](#domain-apis)",
        "- [Behavior and Quality Analysis](#behavior-and-quality-analysis)",
        "- [System Diagrams](#system-diagrams)",
        "- [Risks and Quality Metrics](#risks-and-quality-metrics)",
        "- [Error Summary](#error-summary)",
        "\n---\n",

        "##  Overview",
        f"**Project Title:** {getattr(state, 'project_name', 'Untitled System')}\n\n"
        "This document provides a comprehensive High-Level Design (HLD) "
        "of the system, covering its architecture, components, and interactions.",

        "##  Functional Requirements",
        #f"```json\n{json.dumps(pdf_data, indent=2, ensure_ascii=False)}\n```",
        f"```json\n{safe_dump(pdf_data)}\n```",


        "##  Authentication and Integrations",
        "Details of integrated authentication methods, APIs, and security modules.\n"
        #f"```json\n{json.dumps(auth, indent=2, ensure_ascii=False)}\n```",
        f"```json\n{safe_dump(auth)}\n```",


        "##  Domain APIs",
        "Defines domain-specific modules, endpoints, and request/response flows.\n"
        #f"```json\n{json.dumps(domain, indent=2, ensure_ascii=False)}\n```",
        f"```json\n{safe_dump(domain)}\n```",
        

        "##  Behavior and Quality Analysis",
        "Summarizes behavioral patterns, performance scores, and code quality metrics.\n"
        # f"**Behavior Summary:**\n```json\n{json.dumps(behavior, indent=2, ensure_ascii=False)}\n```\n"
        # f"**Quality Metrics:**\n```json\n{json.dumps(quality, indent=2, ensure_ascii=False)}\n```",
        f"**Behavior Summary:**\n```json\n{safe_dump(behavior)}\n```\n"
        f"**Quality Metrics:**\n```json\n{safe_dump(quality)}\n```",


        "##  System Diagrams",
        "Includes use case diagrams, sequence flows, and architecture visualizations.\n"
        # f"```json\n{json.dumps(diagram, indent=2, ensure_ascii=False)}\n```",
        f"```json\n{safe_dump(diagram)}\n```",

        "##  Risks and Quality Metrics",
        "Evaluates system risks and provides risk mitigation insights.\n"
        # f"```json\n{json.dumps(risks, indent=2, ensure_ascii=False)}\n```",
        f"```json\n{safe_dump(risks)}\n```",

        "##  Error Summary",
        "Lists any errors or warnings encountered during workflow execution.\n"
        # f"```json\n{json.dumps(errors, indent=2, ensure_ascii=False)}\n```",
        f"```json\n{safe_dump(errors)}\n```",

        "\n---\n",
        f"**Generated by OutputCompositionNode at {timestamp}**"
    ]

# Implement HLD composition
#       - Call hld_to_markdown() with all state data
#       - Generate comprehensive Markdown documentation
#       - Create table of contents
    
    def _compose_markdown(self,state:HLDState) -> str:
        sections = []
        def section(title: str, content: str) -> str:
            return f"## {title}\n\n{content.strip()}\n\n"

        sections.append(f"#{state.project_name} - High-Level Design\n")
        sections.append(f"**Generated on:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

        toc = "- [Architecture Overview](#architecture-overview)\n"
        toc += "- [Domain Model](#domain-node)\n"
        toc += "- [APIs](#apis)\n"
        toc += "- [Risks](#risks)\n"
        toc += "- [Diagrams](#diagrams)\n"
        sections.append("## Table of Contents\n\n"+ toc+ "\n")

        if hasattr(state,"architecture"):
            sections.append(section("Architecture Overview", json.dumps(state.architecture,indent=2)))

        domain = getattr(state,"domain", None)
