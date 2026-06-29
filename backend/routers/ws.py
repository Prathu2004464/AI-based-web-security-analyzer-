from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from scanners.scanner_manager import ws_manager

router = APIRouter()

@router.websocket("/{scan_id}")
async def websocket_endpoint(websocket: WebSocket, scan_id: str):
    await ws_manager.connect(scan_id, websocket)
    try:
        while True:
            # Keep alive loop
            data = await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(scan_id)
