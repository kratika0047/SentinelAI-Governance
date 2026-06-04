from fastapi import APIRouter
from app.schemas import PermissionCheckRequest, PermissionCheckResponse

router = APIRouter()

POLICIES = {
    'agent-007': {
        'policy_id': 'pol_xyz789',
        'allowed_tools': ['web_search', 'read_file'],
        'max_calls_per_min': 60,
    },
}

@router.post('/agents/permission/check', response_model=PermissionCheckResponse)
async def permission_check(payload: PermissionCheckRequest):
    policy = POLICIES.get(payload.agent_id)
    if not policy:
        return PermissionCheckResponse(
            allowed=False,
            policy_id=None,
            violation_type='agent_policy_missing',
            allowed_tools=[],
            risk_contribution=25,
            message=f'Agent {payload.agent_id} has no registered policy',
        )

    allowed_tools = policy['allowed_tools']
    if payload.tool_name not in allowed_tools:
        return PermissionCheckResponse(
            allowed=False,
            policy_id=policy['policy_id'],
            violation_type='tool_not_in_scope',
            allowed_tools=allowed_tools,
            risk_contribution=25,
            message=f'Agent {payload.agent_id} is not permitted to call {payload.tool_name}',
        )

    return PermissionCheckResponse(
        allowed=True,
        policy_id=policy['policy_id'],
        allowed_tools=allowed_tools,
        risk_contribution=0,
        message='Permission check passed',
    )

@router.post('/agents/permission/update')
async def update_policy(payload: dict):
    return {'updated': True, 'agent_id': payload.get('agent_id')}
