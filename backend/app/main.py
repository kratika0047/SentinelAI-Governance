import asyncio
import json
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter
from slowapi.util import get_remote_address
from fastapi.responses import JSONResponse
from starlette.websockets import WebSocketState
from app.core.config import settings
from app.db.session import engine
from app.db import models
from app.routes.gateway import router as gateway_router
from app.routes.identity import router as identity_router
from app.routes.injection import router as injection_router
from app.routes.permission import router as permission_router
from app.routes.behavior import router as behavior_router
from app.routes.risk import router as risk_router
from app.routes.audit import router as audit_router
from app.routes.query import router as query_router
from app.services.broadcast import active_connections

models.Base.metadata.create_all(bind=engine.sync_engine)

limiter = Limiter(key_func=get_remote_address)
app = FastAPI(title=settings.app_name, debug=settings.debug)
app.add_middleware(CORSMiddleware, allow_origins=['http://localhost:5173'], allow_credentials=True, allow_methods=['*'], allow_headers=['*'])
app.state.limiter = limiter

app.include_router(gateway_router, prefix=settings.api_prefix)
app.include_router(identity_router, prefix=settings.api_prefix)
app.include_router(injection_router, prefix=settings.api_prefix)
app.include_router(permission_router, prefix=settings.api_prefix)
app.include_router(behavior_router, prefix=settings.api_prefix)
app.include_router(risk_router, prefix=settings.api_prefix)
app.include_router(audit_router, prefix=settings.api_prefix)
app.include_router(query_router, prefix=settings.api_prefix)

@app.on_event('startup')
async def startup_event():
    pass

@app.get('/api/v1/dashboard/metrics')
async def dashboard_metrics():
    return {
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
    }

@app.websocket('/ws/threats')
async def websocket_threats(websocket: WebSocket):
    await websocket.accept()
    active_connections.append(websocket)
    try:
        while websocket.client_state == WebSocketState.CONNECTED:
            await websocket.receive_text()
    except WebSocketDisconnect:
        active_connections.remove(websocket)

@app.exception_handler(Exception)
async def generic_exception_handler(request, exc):
    return JSONResponse(status_code=500, content={'detail': str(exc)})
