"""
Pydantic data models for HLD workflow state management
Type-safe state structures for all stages of HLD generation
"""

# Import Pydantic BaseModel, Field, and validators
from typing import Dict, List, Optional, Any, Literal

# Import datetime for timestamp tracking
from datetime import datetime
from pydantic import BaseModel, Field, conint, validator
from pathlib import Path
# Define ProcessingStatus model
#       - status: str (pending, processing, completed, failed)
#       - message: Optional[str]
#       - timestamp: Optional[datetime]

# Define ExtractedContent model
#       - markdown: str (extracted PDF content as markdown)
#       - meta: Dict[str, Any] (title, version, date)
#       - schema_version: str (version of this model)
#       - generated_at: str (ISO format timestamp)
#       - source: Dict[str, Any] (PDF path and metadata)
# Define AuthenticationData model
#       - actors: List[str] (authentication actors/users)
#       - flows: List[str] (authentication flows like OAuth, JWT)
#       - idp_options: List[str] (identity provider options)
#       - threats: List[str] (security threats)

# Define IntegrationData model
#       - system: str (external system name)
#       - purpose: str (integration purpose)
#       - protocol: str (communication protocol)
#       - auth: str (authentication method)
#       - endpoints: List[str] (API endpoints)
#       - data_contract: Dict[str, List[str]] (inputs, outputs)
class IntegrationData(BaseModel):
    system: str = Field("", description="External system name")
    purpose: Optional[str] = None
    protocol: Optional[str] = None
    auth: Optional[str] = None
    endpoints: List[str] = Field(default_factory=list)
    data_contract: Dict[str, List[str]] = Field(default_factory=dict)


# Define EntityData model
#       - name: str (entity name)
#       - attributes: List[str] (entity properties/fields)

# Define APIData model
#       - name: str (API name/endpoint)
#       - description: Optional[str]
#       - request: Dict[str, str] (request field schemas)
#       - response: Dict[str, str] (response field schemas)


# Define DomainData model
#       - entities: List[EntityData]
#       - apis: List[APIData]
#       - diagram_plan: Dict[str, Any] (class diagram plan)

# Define RiskData model
#       - id: str (risk identifier)
#       - desc: str (description)
#       - assumption: str (related assumption)
#       - mitigation: str (mitigation strategy)
#       - impact: int (1-5 scale)
#       - likelihood: int (1-5 scale)


# Define BehaviorData model
#       - use_cases: List[str]
#       - nfrs: Dict[str, List[str]] (security, reliability, performance, operability)
#       - risks: List[RiskData]
#       - diagram_plan: Dict[str, Any] (sequence diagram plan)


# Define DiagramData model
#       - class_text: str (Mermaid class diagram code)
#       - sequence_texts: List[str] (Mermaid sequence diagram codes)
#       - class_img_path: Optional[str] (rendered class diagram path)
#       - seq_img_paths: List[str] (rendered sequence diagram paths)

# Define OutputData model
#       - output_dir: str (output directory path)
#       - hld_md_path: str (path to HLD.md)
#       - hld_html_path: str (path to HLD.html)
#       - diagrams_html_path: str (path to Diagrams.html)
#       - risk_heatmap_path: Optional[str] (path to risk heatmap image)

# Define HLDState model (main workflow state)
#       - pdf_path: str (input PDF path)
#       - requirement_name: str (requirement identifier)
#       - config: Dict[str, Any] (workflow configuration)
#       - status: Dict[str, ProcessingStatus] (status for each stage)
#       - extracted: Optional[ExtractedContent]
#       - authentication: Optional[AuthenticationData]
#       - integrations: List[IntegrationData]
#       - domain: Optional[DomainData]
#       - behavior: Optional[BehaviorData]
#       - diagrams: Optional[DiagramData]
#       - output: Optional[OutputData]
#       - errors: List[str]
#       - warnings: List[str]

# Add validation methods to HLDState
#       - has_errors() -> bool
#       - add_error(msg: str) -> None
#       - add_warning(msg: str) -> None
#       - update_status(stage: str, status: str, message: str, error: str) -> None


# Implement dict() method for model conversion

# Add Pydantic validators for data validation


# Consider model versioning for schema evolution

"""
LangGraph State Models for HLD Generation
"""

from typing import Dict, List, Optional, Any, Literal
from pydantic import BaseModel, Field
from datetime import datetime
from pathlib import Path

class ProcessingStatus(BaseModel):
    """Track processing status for each stage"""
    stage: str
    status: Literal["pending", "processing", "completed", "failed"] = "pending"
    message: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)
    error: Optional[str] = None

class ExtractedContent(BaseModel):
    """PDF extraction results"""
    markdown: str = ""
    meta: Dict[str, Any] = Field(default_factory=dict)
    schema_version: str = "1.1"
    generated_at: str = ""
    source: Dict[str, str] = Field(default_factory=dict)
    error: Optional[str] = None

class AuthenticationData(BaseModel):
    """Authentication analysis results"""
    actors: List[str] = Field(default_factory=list)
    flows: List[str] = Field(default_factory=list)
    idp_options: List[str] = Field(default_factory=list)
    threats: List[str] = Field(default_factory=list)

class IntegrationData(BaseModel):
    """Integration system data"""
    system: str = ""
    purpose: str = ""
    protocol: str = ""
    auth: str = ""
    endpoints: List[str] = Field(default_factory=list)
    data_contract: Dict[str, List[str]] = Field(default_factory=dict)

class EntityData(BaseModel):
    """Domain entity data"""
    name: str = ""
    attributes: List[str] = Field(default_factory=list)

class APIData(BaseModel):
    """API specification data"""
    name: str = ""
    description: str = ""
    request: Dict[str, str] = Field(default_factory=dict)
    response: Dict[str, str] = Field(default_factory=dict)

class DomainData(BaseModel):
    """Domain and API design results"""
    entities: List[EntityData] = Field(default_factory=list)
    apis: List[APIData] = Field(default_factory=list)
    diagram_plan: Dict[str, Any] = Field(default_factory=dict)

class RiskData(BaseModel):
    """Risk assessment data"""
    id: str = ""
    desc: str = ""
    assumption: str = ""
    mitigation: str = ""
    impact: int = 3
    likelihood: int = 3

class BehaviorData(BaseModel):
    """Behavior and quality results"""
    use_cases: List[str] = Field(default_factory=list)
    nfrs: Dict[str, List[str]] = Field(default_factory=dict)
    risks: List[RiskData] = Field(default_factory=list)
    diagram_plan: Dict[str, Any] = Field(default_factory=dict)

class DiagramData(BaseModel):
    """Generated diagram information"""
    class_text: str = ""
    sequence_texts: List[str] = Field(default_factory=list)
    class_img_path: Optional[str] = None
    seq_img_paths: List[Optional[str]] = Field(default_factory=list)
    mermaid_map: Dict[str, str] = Field(default_factory=dict)

class OutputData(BaseModel):
    """Final output paths and metadata"""
    requirement_name: str = ""
    output_dir: str = ""
    hld_md_path: Optional[str] = None
    hld_html_path: Optional[str] = None
    diagrams_html_path: Optional[str] = None
    risk_heatmap_path: Optional[str] = None

class HLDState(BaseModel):
    """Main LangGraph state for HLD generation workflow"""
    
    # Input
    pdf_path: str = ""
    requirement_name: str = ""
    config: Dict[str, Any] = Field(default_factory=dict)
    
    # Processing status
    status: Dict[str, ProcessingStatus] = Field(default_factory=dict)
    
    # Stage results
    extracted: Optional[ExtractedContent] = None
    authentication: Optional[AuthenticationData] = None
    integrations: List[IntegrationData] = Field(default_factory=list)
    domain: Optional[DomainData] = None
    behavior: Optional[BehaviorData] = None
    diagrams: Optional[DiagramData] = None
    output: Optional[OutputData] = None
    
    # Error handling
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    
    # Metadata
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    
    def update_status(self, stage: str, status: str, message: str = None, error: str = None):
        """Update processing status for a stage"""
        self.status[stage] = ProcessingStatus(
            stage=stage,
            status=status,
            message=message,
            error=error
        )
        self.updated_at = datetime.now()
    
    def update_state_status(self, stage:str,status:str,message:str=None,error:str=None):
        return self.update_status(stage,status,message,error)
    
    def add_error(self, error: str):
        """Add error to the state"""
        self.errors.append(error)
        self.updated_at = datetime.now()
    
    def add_warning(self, warning: str):
        """Add warning to the state"""
        self.warnings.append(warning)
        self.updated_at = datetime.now()
    
    def is_stage_completed(self, stage: str) -> bool:
        """Check if a stage is completed successfully"""
        return (stage in self.status and 
                self.status[stage].status == "completed")
    
    def has_errors(self) -> bool:
        """Check if there are any errors"""
        return len(self.errors) > 0 or any(
            status.status == "failed" for status in self.status.values()
        )







