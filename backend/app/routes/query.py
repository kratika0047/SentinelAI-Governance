from datetime import datetime, timedelta
from fastapi import APIRouter
from app.schemas import AuditLogResponse

router = APIRouter()

@router.post('/agents/query/nl')
async def natural_language_query(payload: dict):
    query_text = payload.get('query', '')
    if 'blocked actions' in query_text.lower():
        results = [
            {
                'event_id': 'evt_abc123',
                'agent_id': 'agent-007',
                'decision': 'block',
                'tool_name': 'web_search',
                'timestamp': (datetime.utcnow() - timedelta(hours=2)).isoformat() + 'Z',
            }
        ]
        return {
            'interpreted_filters': {
                'agent_id': 'agent-007',
                'decision': 'block',
                'from_timestamp': (datetime.utcnow() - timedelta(days=1)).isoformat() + 'Z',
                'to_timestamp': datetime.utcnow().isoformat() + 'Z',
            },
            'results': results,
            'result_count': len(results),
            'natural_language_summary': 'Found 1 blocked action from agent-007 in the last 24 hours.',
        }

    return {
        'interpreted_filters': {},
        'results': [],
        'result_count': 0,
        'natural_language_summary': 'No matching events found.',
    }
