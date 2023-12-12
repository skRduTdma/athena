import time
import asyncio
import logging
from models import *
from utils import get_recent_image, get_recent_text, get_encoded_image_from_path
from llm_manager import LLMManager
from frontend_utils import FrontendUtils
from fastapi.responses import FileResponse, JSONResponse
from audio_processing import process_audio_chunk
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from game_status_manager import GameStatusManager

logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)

# Initialize these as None, to be set via the init_app function
llm_manager = None
graph_manager = None
enable_llm = None
last_active = {}
audio_buffers = {}
game_status_manager = GameStatusManager()


# Function to initialize the FastAPI app with configurations
def init_app(config):
    global llm_manager, graph_manager, enable_llm, last_active, audio_buffers, game_status_manager

    llm_manager = LLMManager(
        api_key=config["openai_api_key"],
        uid_list=config["uid_list"],
        metric_list=config["metric_list"],
    )
    enable_llm = config["enable_llm"]

    app = FastAPI()
    frontend_utils = FrontendUtils()

    # ---------- Backend ---------- #
    @app.post("/upload_audio")
    async def process_audio_upload(audio_data: AudioData):
        try:
            process_result = process_audio_chunk(
                last_active, audio_data.UserId, audio_data.AudioChunk, audio_buffers
            )
            if enable_llm and process_result["transcript"]:
                print("putting dialogue after transcription")
                llm_manager.put_dialogue(
                    process_result["transcript"],
                    audio_data.UserId,
                    process_result["timestamp"],
                )
            return {"message": process_result["message"]}
        except Exception as e:
            logger.error(f"upload_audio :: An error occurred: {e}")
            raise HTTPException(status_code=500, detail=str(e))

    @app.post("/fetch_status")
    async def fetch_status(status_request: StatusRequest):
        try:
            if enable_llm:
                # encoded_status = get_recent_image(status_request.UserId, "hat_status")
                # encoded_variations = get_recent_image(
                #     status_request.UserId, "hat_variation"
                # )
                encoded_status = get_encoded_image_from_path(
                    "status_test/radar_sample.png"
                )
                encoded_variations = get_encoded_image_from_path(
                    "status_test/radar_sample.png"
                )
                summary_text = get_recent_text(
                    status_request.UserId, file_type="summary"
                )
                recommend_text = get_recent_text(
                    status_request.UserId, file_type="recommend"
                )
            else:
                encoded_status = get_encoded_image_from_path(
                    "status_test/radar_sample.png"
                )
                encoded_variations = get_encoded_image_from_path(
                    "status_test/radar_sample.png"
                )
                summary_text = "Sample summary text"
                recommend_text = "Sample recommendation text"

            return {
                "StatusImage": encoded_status,
                "VariationImage": encoded_variations,
                "SummaryText": summary_text,
                "RecommendText": recommend_text,
            }
        except Exception as e:
            return JSONResponse(content={"error": str(e)}, status_code=500)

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
        return game_status_manager.get_current_status()

    @app.post("/update_hat")
    def update_hat():
        game_status_manager.update_hat()
        return {"message": "Hat color updated"}

    @app.post("/set_scenario")
    def set_scenario(scenario: str):
        game_status_manager.set_scenario(scenario)
        return {"message": "Scenario set"}

    return app
