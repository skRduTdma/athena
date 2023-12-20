import asyncio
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
from websockets_manager import websockets_manager
from async_queue import async_queue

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
                websockets_manager.register_dashboard_socket(user_id, websocket)
                dashboard = discussion_manager.get_encoded_image_from_path("status_test/radar_sample.png")
                await websockets_manager.send_dashboard_update(user_id, dashboard)
        except Exception as e:
            logger.error(f"WebSocket Status Panel Error: {e}")
        finally:
            websockets_manager.unregister_socket(user_id)

    @app.websocket("/ws/recommendation")
    async def websocket_recommendation(websocket: WebSocket):
        await websocket.accept()
        try:
            while True:
                data = await websocket.receive_text()
                recommendation_request = RecommendationRequest.parse_raw(data)
                user_id = recommendation_request.UserId
                websockets_manager.register_recommendation_socket(user_id, websocket)
        except Exception as e:
            logger.error(f"WebSocket Recommendation Error: {e}")
        finally:
            websockets_manager.unregister_socket(user_id)

    async def process_task_queue():
        while True:
            task = await async_queue.get()
            await task  # assuming 'task' is a coroutine
            async_queue.task_done()
    asyncio.create_task(process_task_queue())
    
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
