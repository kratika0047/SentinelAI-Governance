from fastapi import APIRouter, HTTPException
from jose import jwt
from app.schemas import IdentityVerifyRequest, IdentityVerifyResponse

router = APIRouter()

PRIVATE_CAPABILITIES = {
    'agent-007': ['web_search', 'read_file'],
    'orchestrator-001': ['web_search', 'read_file', 'execute_code', 'send_email'],
}

AUTHORIZED_TOPOLOGIES = {
    ('orchestrator-001', 'agent-007'),
}

@router.post('/agents/identity/verify', response_model=IdentityVerifyResponse)
async def verify_identity(payload: IdentityVerifyRequest):
    try:
        decoded = jwt.decode(payload.jwt_token, 'public-key-placeholder', algorithms=['RS256'], options={'verify_signature': False})
    except Exception as exc:
        return IdentityVerifyResponse(verified=False, risk_contribution=25, failure_reason='invalid_jwt_signature')

    agent_id = decoded.get('sub') or payload.jwt_token[:10]
    capabilities = PRIVATE_CAPABILITIES.get(agent_id, [])
    if payload.requested_action not in capabilities:
        return IdentityVerifyResponse(
            verified=False,
            agent_id=agent_id,
            capabilities=capabilities,
            risk_contribution=25,
            failure_reason='action_not_permitted',
        )

    if (payload.parent_agent_id, agent_id) not in AUTHORIZED_TOPOLOGIES:
        return IdentityVerifyResponse(
            verified=False,
            agent_id=agent_id,
            capabilities=capabilities,
            risk_contribution=25,
            failure_reason='invalid_call_chain',
        )

    return IdentityVerifyResponse(
        verified=True,
        agent_id=agent_id,
        capabilities=capabilities,
        trust_level='standard',
        risk_contribution=0,
    )
