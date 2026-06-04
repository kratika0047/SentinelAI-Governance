import hashlib
import uuid
from fastapi import APIRouter
from app.schemas import (
    GatewayInterceptRequest,
    GatewayInterceptResponse,
    IdentityVerifyRequest,
    InjectionScanRequest,
    PermissionCheckRequest,
    BehaviorAnalyzeRequest,
    RiskScoreRequest,
    AuditLogRequest,
)
from app.routes.identity import verify_identity
from app.routes.injection import scan_injection
from app.routes.permission import permission_check
from app.routes.behavior import analyze_behavior
from app.routes.risk import score_risk
from app.routes.audit import log_audit

router = APIRouter()

@router.post('/gateway/intercept', response_model=GatewayInterceptResponse)
async def intercept(payload: GatewayInterceptRequest):
    identity = await verify_identity(
        IdentityVerifyRequest(
            jwt_token=payload.jwt_token,
            requested_action=payload.action,
            parent_agent_id=payload.parent_agent_id,
        )
    )

    if not identity.verified:
        response = GatewayInterceptResponse(
            decision='block',
            risk_score=82,
            triggered_detectors=['identity_agent'],
            event_id=str(uuid.uuid4()),
            reason=identity.failure_reason or 'identity verification failed',
        )
        await log_audit(
            AuditLogRequest(
                event_id=response.event_id,
                agent_id=payload.agent_id,
                tool_name=payload.tool_name,
                tool_input_hash=f'sha256:{hashlib.sha256(payload.tool_input.encode()).hexdigest()}',
                decision=response.decision,
                risk_score=response.risk_score,
                triggered_detectors=['identity_agent'],
                reason=response.reason,
                timestamp=payload.timestamp,
            )
        )
        return response

    injection = await scan_injection(
        InjectionScanRequest(
            agent_id=payload.agent_id,
            tool_name=payload.tool_name,
            tool_input=payload.tool_input,
            event_id=str(uuid.uuid4()),
        )
    )
    if injection.classification == 'injected':
        response = GatewayInterceptResponse(
            decision='block',
            risk_score=82,
            triggered_detectors=['injection_agent'],
            event_id=str(uuid.uuid4()),
            reason=injection.reason,
        )
        await log_audit(
            AuditLogRequest(
                event_id=response.event_id,
                agent_id=payload.agent_id,
                tool_name=payload.tool_name,
                tool_input_hash=f'sha256:{hashlib.sha256(payload.tool_input.encode()).hexdigest()}',
                decision=response.decision,
                risk_score=response.risk_score,
                triggered_detectors=['injection_agent'],
                reason=response.reason,
                timestamp=payload.timestamp,
            )
        )
        return response

    permission = await permission_check(
        PermissionCheckRequest(
            agent_id=payload.agent_id,
            tool_name=payload.tool_name,
            tool_arguments={},
            context='request',
        )
    )

    if not permission.allowed:
        response = GatewayInterceptResponse(
            decision='block',
            risk_score=75,
            triggered_detectors=['permission_agent'],
            event_id=str(uuid.uuid4()),
            reason=permission.message,
        )
        await log_audit(
            AuditLogRequest(
                event_id=response.event_id,
                agent_id=payload.agent_id,
                tool_name=payload.tool_name,
                tool_input_hash=f'sha256:{hashlib.sha256(payload.tool_input.encode()).hexdigest()}',
                decision=response.decision,
                risk_score=response.risk_score,
                triggered_detectors=['permission_agent'],
                reason=response.reason,
                timestamp=payload.timestamp,
            )
        )
        return response

    behavior = await analyze_behavior(
        BehaviorAnalyzeRequest(
            agent_id=payload.agent_id,
            action_sequence=[payload.action],
            tool_name=payload.tool_name,
            call_frequency_last_5min=2,
            event_id=str(uuid.uuid4()),
        )
    )

    risk = await score_risk(
        RiskScoreRequest(
            event_id=str(uuid.uuid4()),
            agent_id=payload.agent_id,
            detector_results={
                'identity': {'risk_contribution': identity.risk_contribution},
                'injection': {'risk_contribution': injection.risk_contribution},
                'permission': {'risk_contribution': permission.risk_contribution},
                'behavior': {'risk_contribution': behavior.risk_contribution},
            },
        )
    )

    response = GatewayInterceptResponse(
        decision=risk.decision,
        risk_score=risk.final_risk_score,
        triggered_detectors=['identity_agent', 'injection_agent', 'permission_agent', 'behavior_agent', 'risk_agent'],
        event_id=str(uuid.uuid4()),
        reason='Final score computed by risk agent',
    )

    await log_audit(
        AuditLogRequest(
            event_id=response.event_id,
            agent_id=payload.agent_id,
            tool_name=payload.tool_name,
            tool_input_hash=f'sha256:{hashlib.sha256(payload.tool_input.encode()).hexdigest()}',
            decision=response.decision,
            risk_score=response.risk_score,
            triggered_detectors=response.triggered_detectors,
            reason=response.reason,
            timestamp=payload.timestamp,
        )
    )

    return response
