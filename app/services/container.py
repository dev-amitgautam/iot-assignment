from app.services.iot_service import IoTService
from app.services.ws_manager import WebSocketManager

ws_manager = WebSocketManager()
iot_service = IoTService(ws_manager=ws_manager)
