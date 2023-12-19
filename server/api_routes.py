import logging
import threading
from models import *
from llm_manager import LLMManager
from frontend_utils import FrontendUtils
from fastapi.responses import JSONResponse
from fastapi import FastAPI, WebSocket, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from discussion_manager import DiscussionManager
from audio_processor import AudioProcessor

logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)

# Function to initialize the FastAPI app with configurations
def init_app(config):
    discussion_manager = DiscussionManager()
    audio_processor = AudioProcessor(discussion_manager=discussion_manager)
    llm_manager = LLMManager(
        api_key=config["openai_api_key"],
        uid_list=config["uid_list"],
        metric_list=config["metric_list"],
        discussion_manager=discussion_manager,
    )
    enable_llm = config["enable_llm"]

    app = FastAPI()
    frontend_utils = FrontendUtils()
    dashboard_sockets = {}
    
    # ---------- Backend ---------- #
    @app.websocket("/ws/audio_stream")
    async def websocket_audio_stream(websocket: WebSocket):
        await websocket.accept()
        try:
            while True:
                data = await websocket.receive_text()
                audio_data = AudioData.parse_raw(data)
                discussion_manager.update_active(audio_data.UserId)
                
                thread = threading.Thread(target=process_and_handle_audio_chunk, args=(audio_data,))
                thread.start()
        except Exception as e:
            logger.error(f"WebSocket Audio Stream Error: {e}")
            await websocket.close()

    def process_and_handle_audio_chunk(audio_data: AudioData):
        process_result = audio_processor.process_audio_chunk(audio_data.UserId, audio_data.AudioChunk)
        if enable_llm and process_result.transcript:
            llm_manager.put_dialogue(
                process_result.transcript,
                audio_data.UserId,
                process_result.timestamp,
            )
            
    @app.websocket("/ws/status_panel")
    async def websocket_status_panel(websocket: WebSocket):
        await websocket.accept()
        try:
            while True:
                data = await websocket.receive_text()
                status_request = StatusRequest.parse_raw(data)
                user_id = status_request.UserId
                dashboard_sockets[user_id] = websocket
                await update_dashboard(user_id)
        except Exception as e:
            logger.error(f"WebSocket Status Panel Error: {e}")

    async def update_dashboard(user_id: str):
        new_dashboard = discussion_manager.get_recent_dashboard(user_id, 'test')
        if new_dashboard:
            await dashboard_sockets[user_id].send_text(new_dashboard)

    @app.post("/fetch_recommendation", response_model=RecommendationResponse)
    async def fetch_recommendation(request: RecommendationRequest):
        try:
            recommendation_data = discussion_manager.get_recent_recommendation(request.UserId, 'test')
            return recommendation_data
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    # ---------- Frontend ---------- #
    # Configure CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Allows all origins
        allow_credentials=True,
        allow_methods=["*"],  # Allows all methods
        allow_headers=["*"],  # Allows all headers
    )

    @app.get("/list_discussions")
    def list_discussions():
        return {"discussions": frontend_utils.list_discussions()}

    @app.get("/check_connectivity")
    def check_connectivity(discussion_date: str = Query(None)):
        return frontend_utils.check_connectivity(last_active, discussion_date)

    @app.get("/get_transcriptions")
    def get_transcriptions(
        discussion_date: str = Query(None), user_id: str = Query(None)
    ):
        return {
            "transcriptions": frontend_utils.get_transcriptions(
                discussion_date, user_id
            )
        }

    @app.get("/get_game_status")
    def get_game_status():
        return discussion_manager.get_current_status()

    @app.post("/update_hat")
    def update_hat():
        discussion_manager.update_hat()
        return {"message": "Hat color updated"}

    @app.post("/set_mode")
    def set_mode(mode: str):
        discussion_manager.set_mode(mode)
        return {"message": "Mode set"}

    return app
