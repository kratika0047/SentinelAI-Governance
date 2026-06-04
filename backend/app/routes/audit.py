import hashlib
import json
from fastapi import APIRouter
from app.schemas import AuditLogRequest, AuditLogResponse
from app.services.broadcast import broadcast_threat

router = APIRouter()

@router.post('/agents/audit/log', response_model=AuditLogResponse)
async def log_audit(payload: AuditLogRequest):
    event_payload = {
        'event_id': payload.event_id,
        'agent_id': payload.agent_id,
        'tool_name': payload.tool_name,
        'decision': payload.decision,
        'risk_score': payload.risk_score,
        'reason': payload.reason,
        'timestamp': payload.timestamp.isoformat(),
    }
    if payload.decision == 'block' or payload.risk_score > 40:
        await broadcast_threat(event_payload)

    return AuditLogResponse(logged=True, event_id=payload.event_id, published_to_channel='threats:live')
