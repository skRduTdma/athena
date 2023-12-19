class WebSocketsManager:
    def __init__(self):
        self.dashboard_sockets = {}
        self.recommendation_sockets = {}

    def register_dashboard_socket(self, user_id: str, websocket):
        self.dashboard_sockets[user_id] = websocket

    def register_recommendation_socket(self, user_id: str, websocket):
        self.recommendation_sockets[user_id] = websocket

    async def send_dashboard_update(self, user_id: str, data):
        websocket = self.dashboard_sockets.get(user_id)
        if websocket:
            await websocket.send_text(data)  # Assuming data is text for dashboard

    async def send_recommendation_update(self, user_id: str, data):
        websocket = self.recommendation_sockets.get(user_id)
        if websocket:
            await websocket.send_json(data)  # Assuming data is JSON for recommendation

    def unregister_socket(self, user_id: str):
        self.dashboard_sockets.pop(user_id, None)
        self.recommendation_sockets.pop(user_id, None)

# Global instance of the manager
websockets_manager = WebSocketsManager()