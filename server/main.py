import os
import json
import time
import base64
import asyncio
import logging
import numpy as np
from pathlib import Path
from datetime import datetime, timedelta
from pydub import AudioSegment
from fastapi import FastAPI, HTTPException, Request, BackgroundTasks
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field
from stt_manager import STTManager
from llm_manager import LLMManager
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
with open('credential.json') as f:
    credential = json.load(f)

# Configure logging
logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)

stt_manager = STTManager()
llm_manager = LLMManager(api_key=credential['openai_api_key'])

# Define the path for the log file
SUMMARY_LOG = "summary_log.txt"
REDWHITE_LOG = "redwhite_log.txt"
TRANSCRIPT_LOG = "transcript_log.txt"
CONVERSATION_INTERVAL = 15 * 60  # 15 minutes in seconds
RECORD_INTERVAL = 10  # Record interval in seconds
AUDIO_DATA_PATH = "./audio_data"

class AudioData(BaseModel):
    UserId: str = Field(..., alias='UserId')
    AudioChunk: str = Field(..., alias='AudioChunk')
    Timestamp: int = Field(..., alias='Timestamp')

audio_data_buffer = np.array([], dtype=np.float32)  # Buffer to accumulate audio data

# Initialize a dictionary to hold the audio buffers for each user
audio_buffers = {}

# ---------- Frontend ---------- #
# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

# Dictionary to keep track of the last timestamp for each user
last_active = {}
TIMEOUT = timedelta(seconds=10)

def get_recent_conversation_directory(current_timestamp: int):
    # Get all conversation directories
    all_conversation_dirs = [d for d in Path(AUDIO_DATA_PATH).iterdir() if d.is_dir() and 'conversation_' in d.name]

    # Check each directory for the most recent one within the 15-minute interval
    for conversation_dir in sorted(all_conversation_dirs, reverse=True):
        # Extract the timestamp from the directory name
        dir_timestamp_str = conversation_dir.name.split('_')[1] + '_' + conversation_dir.name.split('_')[2]
        dir_timestamp = datetime.strptime(dir_timestamp_str, '%y%m%d_%H%M').timestamp()

        # If the directory's timestamp is within the last 15 minutes, return it
        if current_timestamp - dir_timestamp < CONVERSATION_INTERVAL:
            return conversation_dir

    # If no recent directory is found, create a new one
    new_dir_timestamp_str = datetime.fromtimestamp(current_timestamp).strftime('%y%m%d_%H%M')
    new_conversation_dir = Path(AUDIO_DATA_PATH) / f"conversation_{new_dir_timestamp_str}"
    new_conversation_dir.mkdir(parents=True, exist_ok=True)
    return new_conversation_dir

def get_file_path(user_id: str, timestamp: int) -> str:
    try:
        # Format the timestamp for the audio file name
        formatted_time_audio = datetime.fromtimestamp(timestamp).strftime('%y%m%d_%H%M%S')

        # Determine the correct conversation directory
        conversation_directory = get_recent_conversation_directory(timestamp)
        user_specific_directory = conversation_directory / user_id

        # Use pathlib to handle file paths
        user_specific_directory.mkdir(parents=True, exist_ok=True)

        # Return the full path for the audio file
        file_path = user_specific_directory / f"audio_{formatted_time_audio}.wav"
        logger.info(f"Generated file path: {file_path}")

        return str(file_path)  # Convert from Path object to string
    except Exception as e:
        logger.error(f"An error occurred while creating file path: {e}")
        raise

# Function to append audio data to the user's buffer
def append_to_audio_buffer(user_id: str, audio_data_chunk: bytes):
    if user_id not in audio_buffers:
        # If this is the first chunk of audio from this user, create a new buffer
        audio_buffers[user_id] = np.array([], dtype=np.float32)
        audio_buffers[user_id + '_last_save'] = time.time()
    
    # Convert the audio data chunk to an array and append it to the user's buffer
    audio_array = np.frombuffer(audio_data_chunk, dtype=np.float32)
    audio_buffers[user_id] = np.concatenate((audio_buffers[user_id], audio_array))

# Function to process and clear the buffer
def process_audio_buffer(user_id: str):
    # Scale the floating-point audio data to the full range of 16-bit PCM for this user
    scaled_audio_array = np.int16((audio_buffers[user_id] + 1.0) * 32767.5 - 32768)

    # Create an audio segment with the scaled array
    audio_segment = AudioSegment(
        scaled_audio_array.tobytes(),
        frame_rate=48000,
        sample_width=2,
        channels=1
    )
    last_save_time = audio_buffers[user_id + '_last_save']
    file_path = get_file_path(user_id, last_save_time)
    audio_segment.export(file_path, format="wav")
    logger.warning(f'Processed audio data and saved as {file_path}')
    
    # Reset the buffer and update the last save time for this user
    audio_buffers[user_id] = np.array([], dtype=np.float32)

    logger.warning("file_path: "+file_path)
    transcription = stt_manager.transcribe_audio(file_path)
    append_log_with_timestamp(TRANSCRIPT_LOG, f"{transcription}")
    llm_manager.put_dialogue(str(transcription))

# New function to append logs with a timestamp
def append_log_with_timestamp(LOG_NAME, message: str):
    with open(LOG_NAME, "a", encoding='utf-8') as log_file:
        # Write the current timestamp and the message to the log file
        log_file.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - {message}\n")

async def get_redwhite_periodically():
    while True:
        logger.warning("Period Checking")
        await asyncio.sleep(10)  # Wait for 10 seconds before the next call
        summary_response = llm_manager.get_summary()
        redwhite_response = llm_manager.get_redwhite()

        # Log the response with the new logging function
        append_log_with_timestamp(SUMMARY_LOG, f"{summary_response}")
        append_log_with_timestamp(REDWHITE_LOG, f"{redwhite_response}")

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(get_redwhite_periodically())

@app.post("/upload_audio")
async def upload_audio(audio_data: AudioData):
    # Update the last_active time for the user
    last_active[audio_data.UserId] = datetime.now()
    return
    try:
        # Decode the Base64 audio chunk back to binary
        raw_data = base64.b64decode(audio_data.AudioChunk)
        
        # Append new audio data to the user's buffer
        append_to_audio_buffer(audio_data.UserId, raw_data)

        # Check if it's time to process the buffer
        current_time = time.time()
        
        if current_time - audio_buffers.get(audio_data.UserId+'_last_save', 0) >= RECORD_INTERVAL:
            # It's time to process the buffer for this user
            process_audio_buffer(audio_data.UserId)
            audio_buffers[audio_data.UserId+'_last_save'] = current_time
            # Return some response
            return {"message": "Audio data processed."}
        else:
            # Acknowledge the received data, but do not process yet
            return {"message": "Audio data received and buffered; awaiting next interval."}
    except Exception as e:
        logger.error(f"An error occurred: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/fetch_status_image")
async def fetch_status_image():
    file_path = 'status_test/radar_sample.png'  # Path to your .png file
    return FileResponse(file_path, media_type='image/png')

# ---------- Frontend ---------- #

@app.get("/check_connectivity")
def check_connectivity():
    current_time = datetime.now()
    statuses = {
        user_id: (current_time - last_time) < TIMEOUT
        for user_id, last_time in last_active.items()
    }
    return statuses