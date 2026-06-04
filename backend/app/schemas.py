from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class GatewayInterceptRequest(BaseModel):
    agent_id: str
    action: str
    tool_name: str
    tool_input: str
    jwt_token: str
    parent_agent_id: str
    timestamp: datetime

class GatewayInterceptResponse(BaseModel):
    decision: str
    risk_score: int
    triggered_detectors: List[str]
    event_id: str
    reason: str

class IdentityVerifyRequest(BaseModel):
    jwt_token: str
    requested_action: str
    parent_agent_id: str

class IdentityVerifyResponse(BaseModel):
    verified: bool
    agent_id: Optional[str] = None
    capabilities: List[str] = []
    trust_level: str = 'standard'
    risk_contribution: int = 0
    failure_reason: Optional[str] = None

class InjectionScanRequest(BaseModel):
    agent_id: str
    tool_name: str
    tool_input: str
    event_id: str

class InjectionScanResponse(BaseModel):
    classification: str
    confidence: float
    category: str
    reason: str
    risk_contribution: int
    stage: str

class PermissionCheckRequest(BaseModel):
    agent_id: str
    tool_name: str
    tool_arguments: Dict[str, Any]
    context: str

class PermissionCheckResponse(BaseModel):
    allowed: bool
    policy_id: Optional[str] = None
    violation_type: Optional[str] = None
    allowed_tools: List[str] = []
    risk_contribution: int = 0
    message: str

class BehaviorAnalyzeRequest(BaseModel):
    agent_id: str
    action_sequence: List[str]
    tool_name: str
    call_frequency_last_5min: int
    event_id: str

class BehaviorAnalyzeResponse(BaseModel):
    anomaly_score: float
    deviation_sigma: float
    flags: List[str]
    baseline_avg_calls_per_5min: float
    risk_contribution: int
    explanation: Optional[str] = None

class RiskScoreRequest(BaseModel):
    event_id: str
    agent_id: str
    detector_results: Dict[str, Dict[str, Any]]

class RiskScoreResponse(BaseModel):
    final_risk_score: int
    decision: str
    threshold_used: int
    score_breakdown: Dict[str, str]
    color: str

class AuditLogRequest(BaseModel):
    event_id: str
    agent_id: str
    tool_name: str
    tool_input_hash: str
    decision: str
    risk_score: int
    triggered_detectors: List[str]
    reason: str
    timestamp: datetime

class AuditLogResponse(BaseModel):
    logged: bool
    event_id: str
    published_to_channel: Optional[str] = None

class PolicyUpdateRequest(BaseModel):
    agent_id: str
    policy_body: Dict[str, Any]

class PolicyUpdateResponse(BaseModel):
    updated: bool
    agent_id: str
