import time
import asyncio
import logging
from fastapi import FastAPI, HTTPException, Query
from models import AudioData
from audio_processing import process_audio_chunk
from frontend_utils import FrontendUtils
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from llm_manager import LLMManager
from graph_manager import GraphManager
from config import load_config, load_credentials

logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)

app = FastAPI()
frontend_utils = FrontendUtils()

# Dictionary to keep track of the last timestamp for each user
last_active = {}
TRACKING_INTERVAL = 20

current_config = load_config()["dev_test"]
llm_manager = LLMManager(
    api_key=load_credentials()["openai_api_key"],
    uid_list=current_config["uid_list"],
    metric_list=current_config["metric_list"],
)
graph_manager = GraphManager(
    uid_list=current_config["uid_list"],
    llm_manager=llm_manager,
)


# ---------- App ---------- #
@app.on_event("startup")
async def startup_event():
    asyncio.create_task(trigger_periodic_trackings())


async def trigger_periodic_trackings():
    while True:
        logger.warning("Period Checking")
        await asyncio.sleep(TRACKING_INTERVAL)
        connectivity_check = frontend_utils.check_connectivity(last_active)
        for uid in current_config["uid_list"]:
            if connectivity_check[uid]:
                graph_manager.save_graph("hat", uid, time.time())


# ---------- Backend ---------- #
@app.post("/upload_audio")
async def process_audio_upload(audio_data: AudioData):
    try:
        process_result = process_audio_chunk(
            last_active, audio_data.UserId, audio_data.AudioChunk
        )
        if process_result["transcription"]:
            print("putting dialogue after transcription")
            llm_manager.put_dialogue(process_result["transcription"], audio_data.UserId)
        return {"message": process_result["message"]}
    except Exception as e:
        logger.error(f"upload_audio :: An error occurred: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/fetch_status_image")
async def fetch_status_image():
    file_path = "status_test/radar_sample.png"  # Path to your .png file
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
def get_transcriptions(discussion_date: str = Query(None), user_id: str = Query(None)):
    return {
        "transcriptions": frontend_utils.get_transcriptions(discussion_date, user_id)
    }
