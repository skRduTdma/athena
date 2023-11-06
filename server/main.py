import os
import time
import base64
import logging
import numpy as np
from pathlib import Path
from datetime import datetime
from pydub import AudioSegment
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field

app = FastAPI()
CONVERSATION_INTERVAL = 15 * 60  # 15 minutes in seconds
RECORD_INTERVAL = 10  # Record interval in seconds
AUDIO_DATA_PATH = "./audio_data"

# Configure logging
logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)

class AudioData(BaseModel):
    UserId: str = Field(..., alias='UserId')
    AudioChunk: str = Field(..., alias='AudioChunk')
    Timestamp: int = Field(..., alias='Timestamp')

audio_data_buffer = np.array([], dtype=np.float32)  # Buffer to accumulate audio data
last_save_time = time.time()  # Track the last save time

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

@app.post("/upload_audio")
async def upload_audio(audio_data: AudioData):
    logger.warning('Received upload request')
    global audio_data_buffer, last_save_time

    try:
        # Decode the Base64 audio chunk back to binary
        raw_data = base64.b64decode(audio_data.AudioChunk)
        audio_array = np.frombuffer(raw_data, dtype=np.float32)
        
        # Append new audio data to the buffer
        audio_data_buffer = np.concatenate((audio_data_buffer, audio_array))

        current_time = time.time()
        if current_time - last_save_time >= RECORD_INTERVAL:  # Check if it's time to save
            # Scale the floating-point audio data to the full range of 16-bit PCM
            scaled_audio_array = np.int16((audio_data_buffer + 1.0) * 32767.5 - 32768)

            # Create an audio segment with the scaled array
            audio_segment = AudioSegment(
                scaled_audio_array.tobytes(),
                frame_rate=48000,
                sample_width=2,  # 16-bit PCM
                channels=1  # Mono channel
            )

            timestamp = audio_data.Timestamp / 1000 # Convert to seconds
            # Get the full path to save the audio file
            file_path = get_file_path(audio_data.UserId, timestamp)
            audio_segment.export(file_path, format="wav")
            logger.warning(f'Processed audio data and saved as {file_path}')
            
            # Reset the buffer and update the last save time
            audio_data_buffer = np.array([], dtype=np.float32)
            last_save_time = current_time

            return {"message": f"Audio data processed and saved as {file_path}"}
        else:
            # Acknowledge the received data, but do not save yet
            return {"message": "Audio data received and buffered; awaiting next interval."}
    except Exception as e:
        logger.error(f"An error occurred: {e}")
        raise HTTPException(status_code=500, detail=str(e))