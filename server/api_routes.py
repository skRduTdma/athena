import time
import asyncio
import logging
from models import *
from utils import get_recent_status
from llm_manager import LLMManager
from graph_manager import GraphManager
from frontend_utils import FrontendUtils
from fastapi.responses import FileResponse
from audio_processing import process_audio_chunk
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)

# Initialize these as None, to be set via the init_app function
llm_manager = None
graph_manager = None
TRACKING_INTERVAL = None
enable_llm = None
last_active = {}


# Function to initialize the FastAPI app with configurations
def init_app(config):
    global llm_manager, graph_manager, TRACKING_INTERVAL, enable_llm

    llm_manager = LLMManager(
        api_key=config["openai_api_key"],
        uid_list=config["uid_list"],
        metric_list=config["metric_list"],
    )
    graph_manager = GraphManager(
        uid_list=config["uid_list"],
        llm_manager=llm_manager,
    )
    TRACKING_INTERVAL = config["tracking_interval"]
    enable_llm = config["enable_llm"]

    app = FastAPI()
    frontend_utils = FrontendUtils()

    # ---------- App ---------- #
    @app.on_event("startup")
    async def startup_event():
        asyncio.create_task(trigger_periodic_trackings())

    async def trigger_periodic_trackings():
        while True and enable_llm:
            logger.warning("Period Checking")
            await asyncio.sleep(TRACKING_INTERVAL)
            connectivity_check = frontend_utils.check_connectivity(last_active)
            print("connectivity_check :: ", connectivity_check)
            for uid in config["uid_list"]:
                if uid in connectivity_check.keys():
                    graph_manager.save_graph("hat", uid, time.time())

    # ---------- Backend ---------- #
    @app.post("/upload_audio")
    async def process_audio_upload(audio_data: AudioData):
        try:
            process_result = process_audio_chunk(
                last_active, audio_data.UserId, audio_data.AudioChunk
            )
            if enable_llm and process_result["transcription"]:
                print("putting dialogue after transcription")
                llm_manager.put_dialogue(
                    process_result["transcription"], audio_data.UserId
                )
            return {"message": process_result["message"]}
        except Exception as e:
            logger.error(f"upload_audio :: An error occurred: {e}")
            raise HTTPException(status_code=500, detail=str(e))

    @app.post("/fetch_status_image")
    async def fetch_status_image(status_request: StatusRequest):
        if enable_llm:
            file_path = get_recent_status(status_request.UserId)
        else:
            file_path = "status_test/radar_sample.png"
        return FileResponse(file_path, media_type="image/png")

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

    return app
