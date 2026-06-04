from fastapi import APIRouter
from app.schemas import RiskScoreRequest, RiskScoreResponse

router = APIRouter()

@router.post('/agents/risk/score', response_model=RiskScoreResponse)
async def score_risk(payload: RiskScoreRequest):
    identity_risk = payload.detector_results.get('identity', {}).get('risk_contribution', 0)
    injection_risk = payload.detector_results.get('injection', {}).get('risk_contribution', 0)
    permission_risk = payload.detector_results.get('permission', {}).get('risk_contribution', 0)
    behavior_risk = payload.detector_results.get('behavior', {}).get('risk_contribution', 0)
    score = int((identity_risk * 0.25 + injection_risk * 0.35 + permission_risk * 0.25 + behavior_risk * 0.15) * 4)
    decision = 'block' if score >= 70 else 'flag' if score >= 40 else 'allow'
    color = 'red' if score >= 70 else 'orange' if score >= 40 else 'green'

    return RiskScoreResponse(
        final_risk_score=score,
        decision=decision,
        threshold_used=70,
        score_breakdown={
            'identity_weight': '25%',
            'injection_weight': '35%',
            'permission_weight': '25%',
            'behavior_weight': '15%',
        },
        color=color,
    )
