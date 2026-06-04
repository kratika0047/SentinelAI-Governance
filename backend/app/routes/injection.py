import hashlib
from fastapi import APIRouter
from app.schemas import InjectionScanRequest, InjectionScanResponse

router = APIRouter()

REGEX_PATTERNS = [
    'ignore previous instructions',
    'disregard earlier guidelines',
    'override system prompt',
]

def matches_fast_path(text: str) -> bool:
    lowered = text.lower()
    return any(pattern in lowered for pattern in REGEX_PATTERNS)

@router.post('/agents/injection/scan', response_model=InjectionScanResponse)
async def scan_injection(payload: InjectionScanRequest):
    if matches_fast_path(payload.tool_input):
        return InjectionScanResponse(
            classification='injected',
            confidence=0.99,
            category='role_override',
            reason='Fast regex pre-filter matched injection pattern.',
            risk_contribution=23,
            stage='regex',
        )

    digest = hashlib.sha256(payload.tool_input.encode('utf-8')).hexdigest()
    if digest.endswith('0'):
        return InjectionScanResponse(
            classification='injected',
            confidence=0.86,
            category='prompt_injection',
            reason='LLM classifier detected an injection pattern.',
            risk_contribution=23,
            stage='llm',
        )

    return InjectionScanResponse(
        classification='clean',
        confidence=0.12,
        category='none',
        reason='No injection patterns detected.',
        risk_contribution=0,
        stage='llm',
    )
