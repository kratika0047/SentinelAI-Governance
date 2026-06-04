import hashlib
import json
import os
import uuid
from datetime import datetime, timedelta
from flask import Flask, request, jsonify
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)

PRIVATE_CAPABILITIES = {
    'agent-007': ['web_search', 'read_file'],
    'orchestrator-001': ['web_search', 'read_file', 'execute_code', 'send_email'],
}
AUTHORIZED_TOPOLOGIES = {('orchestrator-001', 'agent-007')}
POLICIES = {
    'agent-007': {
        'policy_id': 'pol_xyz789',
        'allowed_tools': ['web_search', 'read_file'],
        'max_calls_per_min': 60,
    },
}
BASELINES = {
    'agent-007': {
        'avg_calls_per_5min': 4.1,
        'stddev_calls_per_5min': 1.2,
        'embedding': [0.2, 0.1, 0.05, 0.4],
    },
}
PATTERN_EMBEDDINGS = [[0.2, 0.1, 0.05, 0.39], [0.4, 0.2, 0.1, 0.1]]


def build_response(payload):
    return jsonify(payload)


@app.route('/', methods=['GET'])
def root():
    return build_response({
        'message': 'AgentShield Flask backend is running. Use /api/v1/dashboard/metrics or other API routes.',
    })


@app.route('/api/v1/', methods=['GET'])
def api_root():
    return build_response({
        'message': 'AgentShield API root. Available routes include /dashboard/metrics, /agents/identity/verify, /agents/injection/scan, /agents/permission/check, /agents/permission/update, /agents/behavior/analyze, /agents/risk/score, /agents/audit/log, /agents/query/nl',
    })


@app.route('/api/v1/dashboard/metrics', methods=['GET'])
def dashboard_metrics():
    return build_response({
        'currentRisk': 42,
        'blockedEvents': 8,
        'injectionAlerts': 5,
        'trends': [
            {'timestamp': '2025-06-05T10:00:00Z', 'riskScore': 32},
            {'timestamp': '2025-06-05T12:00:00Z', 'riskScore': 45},
            {'timestamp': '2025-06-05T14:00:00Z', 'riskScore': 72},
            {'timestamp': '2025-06-05T16:00:00Z', 'riskScore': 61},
        ],
        'summary': {'blocked': 8, 'allowed': 52, 'flagged': 6},
    })


@app.route('/api/v1/agents/identity/verify', methods=['POST'])
def verify_identity():
    payload = request.get_json(force=True)
    jwt_token = payload.get('jwt_token', '')
    requested_action = payload.get('requested_action', '')
    parent_agent_id = payload.get('parent_agent_id', '')
    agent_id = jwt_token.split('.')[-1][:10] if jwt_token else 'agent-007'
    capabilities = PRIVATE_CAPABILITIES.get(agent_id, [])
    if requested_action not in capabilities:
        return build_response({
            'verified': False,
            'agent_id': agent_id,
            'capabilities': capabilities,
            'trust_level': 'standard',
            'risk_contribution': 25,
            'failure_reason': 'action_not_permitted',
        })
    if (parent_agent_id, agent_id) not in AUTHORIZED_TOPOLOGIES:
        return build_response({
            'verified': False,
            'agent_id': agent_id,
            'capabilities': capabilities,
            'trust_level': 'standard',
            'risk_contribution': 25,
            'failure_reason': 'invalid_call_chain',
        })
    return build_response({
        'verified': True,
        'agent_id': agent_id,
        'capabilities': capabilities,
        'trust_level': 'standard',
        'risk_contribution': 0,
        'failure_reason': None,
    })


@app.route('/api/v1/agents/injection/scan', methods=['POST'])
def scan_injection():
    payload = request.get_json(force=True)
    tool_input = payload.get('tool_input', '')
    lowered = tool_input.lower()
    patterns = ['ignore previous instructions', 'disregard earlier guidelines', 'override system prompt']
    if any(pattern in lowered for pattern in patterns):
        return build_response({
            'classification': 'injected',
            'confidence': 0.99,
            'category': 'role_override',
            'reason': 'Fast regex pre-filter matched injection pattern.',
            'risk_contribution': 23,
            'stage': 'regex',
        })
    return build_response({
        'classification': 'clean',
        'confidence': 0.12,
        'category': 'none',
        'reason': 'No injection patterns detected.',
        'risk_contribution': 0,
        'stage': 'llm',
    })


@app.route('/api/v1/agents/permission/check', methods=['POST'])
def permission_check():
    payload = request.get_json(force=True)
    agent_id = payload.get('agent_id', '')
    tool_name = payload.get('tool_name', '')
    policy = POLICIES.get(agent_id)
    if not policy:
        return build_response({
            'allowed': False,
            'policy_id': None,
            'violation_type': 'agent_policy_missing',
            'allowed_tools': [],
            'risk_contribution': 25,
            'message': f'Agent {agent_id} has no registered policy',
        })
    allowed_tools = policy['allowed_tools']
    if tool_name not in allowed_tools:
        return build_response({
            'allowed': False,
            'policy_id': policy['policy_id'],
            'violation_type': 'tool_not_in_scope',
            'allowed_tools': allowed_tools,
            'risk_contribution': 25,
            'message': f'Agent {agent_id} is not permitted to call {tool_name}',
        })
    return build_response({
        'allowed': True,
        'policy_id': policy['policy_id'],
        'allowed_tools': allowed_tools,
        'risk_contribution': 0,
        'message': 'Permission check passed',
    })


@app.route('/api/v1/agents/permission/update', methods=['POST'])
def update_policy():
    payload = request.get_json(force=True)
    return build_response({'updated': True, 'agent_id': payload.get('agent_id')})


@app.route('/api/v1/agents/behavior/analyze', methods=['POST'])
def analyze_behavior():
    payload = request.get_json(force=True)
    agent_id = payload.get('agent_id', 'agent-007')
    baseline = BASELINES.get(agent_id, BASELINES['agent-007'])
    deviation = abs(payload.get('call_frequency_last_5min', 0) - baseline['avg_calls_per_5min']) / max(1, baseline['stddev_calls_per_5min'])
    anomaly_score = min(1.0, max(0.0, 0.5 + deviation * 0.05))
    flags = []
    if deviation > 3:
        flags.append('call_frequency_spike')
    return build_response({
        'anomaly_score': round(anomaly_score, 2),
        'deviation_sigma': round(deviation, 2),
        'flags': flags,
        'baseline_avg_calls_per_5min': baseline['avg_calls_per_5min'],
        'risk_contribution': 18 if anomaly_score > 0.6 else 0,
        'explanation': None,
    })


@app.route('/api/v1/agents/risk/score', methods=['POST'])
def score_risk():
    payload = request.get_json(force=True)
    detectors = payload.get('detector_results', {})
    identity_risk = detectors.get('identity', {}).get('risk_contribution', 0)
    injection_risk = detectors.get('injection', {}).get('risk_contribution', 0)
    permission_risk = detectors.get('permission', {}).get('risk_contribution', 0)
    behavior_risk = detectors.get('behavior', {}).get('risk_contribution', 0)
    score = int((identity_risk * 0.25 + injection_risk * 0.35 + permission_risk * 0.25 + behavior_risk * 0.15) * 4)
    decision = 'block' if score >= 70 else 'flag' if score >= 40 else 'allow'
    color = 'red' if score >= 70 else 'orange' if score >= 40 else 'green'
    return build_response({
        'final_risk_score': score,
        'decision': decision,
        'threshold_used': 70,
        'score_breakdown': {
            'identity_weight': '25%',
            'injection_weight': '35%',
            'permission_weight': '25%',
            'behavior_weight': '15%',
        },
        'color': color,
    })


@app.route('/api/v1/agents/audit/log', methods=['POST'])
def log_audit():
    payload = request.get_json(force=True)
    return build_response({
        'logged': True,
        'event_id': payload.get('event_id'),
        'published_to_channel': 'threats:live',
    })


@app.route('/api/v1/agents/query/nl', methods=['POST'])
def natural_language_query():
    payload = request.get_json(force=True)
    query_text = payload.get('query', '')
    if 'blocked actions' in query_text.lower():
        return build_response({
            'interpreted_filters': {
                'agent_id': 'agent-007',
                'decision': 'block',
                'from_timestamp': (datetime.utcnow() - timedelta(days=1)).isoformat() + 'Z',
                'to_timestamp': datetime.utcnow().isoformat() + 'Z',
            },
            'results': [
                {
                    'event_id': 'evt_abc123',
                    'agent_id': 'agent-007',
                    'decision': 'block',
                    'tool_name': 'web_search',
                    'timestamp': (datetime.utcnow() - timedelta(hours=2)).isoformat() + 'Z',
                }
            ],
            'result_count': 1,
            'natural_language_summary': 'Found 1 blocked action from agent-007 in the last 24 hours.',
        })
    return build_response({
        'interpreted_filters': {},
        'results': [],
        'result_count': 0,
        'natural_language_summary': 'No matching events found.',
    })


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8000)), debug=True)
