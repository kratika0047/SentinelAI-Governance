from fastapi import APIRouter
from numpy import mean, std
from sklearn.metrics.pairwise import cosine_similarity
from app.schemas import BehaviorAnalyzeRequest, BehaviorAnalyzeResponse

router = APIRouter()

BASELINES = {
    'agent-007': {
        'avg_calls_per_5min': 4.1,
        'stddev_calls_per_5min': 1.2,
        'embedding': [0.2, 0.1, 0.05, 0.4],
    },
}

PATTERN_EMBEDDINGS = [[0.2, 0.1, 0.05, 0.39], [0.4, 0.2, 0.1, 0.1]]

def mock_embed(sequence: list[str]) -> list[float]:
    return [len(sequence) * 0.05, 0.1, 0.15, 0.2]

@router.post('/agents/behavior/analyze', response_model=BehaviorAnalyzeResponse)
async def analyze_behavior(payload: BehaviorAnalyzeRequest):
    baseline = BASELINES.get(payload.agent_id, BASELINES['agent-007'])
    deviation_sigma = abs(payload.call_frequency_last_5min - baseline['avg_calls_per_5min']) / max(1, baseline['stddev_calls_per_5min'])
    action_embedding = mock_embed(payload.action_sequence)
    similarity = float(cosine_similarity([action_embedding], [baseline['embedding']])[0][0])
    anomaly_score = min(1.0, max(0.0, 0.5 + deviation_sigma * 0.05 - similarity * 0.1))
    flags = []
    if deviation_sigma > 3:
        flags.append('call_frequency_spike')
    if similarity < 0.75:
        flags.append('unusual_tool_combination')

    return BehaviorAnalyzeResponse(
        anomaly_score=round(anomaly_score, 2),
        deviation_sigma=round(deviation_sigma, 2),
        flags=flags,
        baseline_avg_calls_per_5min=baseline['avg_calls_per_5min'],
        risk_contribution=18 if anomaly_score > 0.6 else 0,
        explanation=None,
    )
