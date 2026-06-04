import json
from fastapi import WebSocket
from starlette.websockets import WebSocketState

active_connections: list[WebSocket] = []

async def broadcast_threat(payload: dict) -> None:
    message = json.dumps(payload)
    for connection in active_connections.copy():
        if connection.client_state == WebSocketState.CONNECTED:
            await connection.send_text(message)
