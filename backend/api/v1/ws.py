from typing import Dict, List , Optional

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query

from backend.core.logging import logger
from backend.schemas.events import AgentEvent
from backend.core.auth import verify_ws_auth


router = APIRouter()


class ConnectionManager:
    """Manages active WebSocket connections grouped by scan ID."""

    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, scan_id: str, websocket: WebSocket):
        await websocket.accept()

        if scan_id not in self.active_connections:
            self.active_connections[scan_id] = []

        self.active_connections[scan_id].append(websocket)

        logger.info(
            f"WebSocket client connected to scan channel: {scan_id}"
        )

    def disconnect(self, scan_id: str, websocket: WebSocket):
        if scan_id in self.active_connections:
            if websocket in self.active_connections[scan_id]:
                self.active_connections[scan_id].remove(websocket)

            if not self.active_connections[scan_id]:
                del self.active_connections[scan_id]

        logger.info(
            f"WebSocket client disconnected from scan channel: {scan_id}"
        )

    async def broadcast_event(self, event: AgentEvent):
        """Sends an event to all subscribers listening to the specific scan."""

        scan_id = event.scan_id

        if scan_id not in self.active_connections:
            return

        payload = event.model_dump_json()
        disconnected_sockets = []

        for socket in self.active_connections[scan_id]:
            try:
                await socket.send_text(payload)
            except Exception as e:
                logger.warning(
                    f"Failed to stream to socket, "
                    f"marking for disconnect: {e}"
                )
                disconnected_sockets.append(socket)

        for dead_socket in disconnected_sockets:
            self.disconnect(scan_id, dead_socket)


ws_manager = ConnectionManager()


# In backend/api/v1/ws.py
@router.websocket("/ws/scans/{scan_id}")
async def websocket_scan_feed(
    websocket: WebSocket,
    scan_id: str,
    token: Optional[str] = Query(None),
):
    authorized = await verify_ws_auth(websocket, token)
    if not authorized:
        return  # Connection closed cleanly by verify_ws_auth

    await ws_manager.connect(scan_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(scan_id, websocket)