import os
import time
import base64
import logging
import numpy as np
from pydub import AudioSegment
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field

app = FastAPI()
RECORD_INTERVAL = 10

class AudioData(BaseModel):
    UserId: str = Field(..., alias='UserId')
    AudioChunk: str = Field(..., alias='AudioChunk')

# Configure logging
logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)

# Buffer to accumulate audio data
audio_data_buffer = np.array([], dtype=np.float32)
last_save_time = time.time()

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    # Log the errors
    logger.error(f"Validation error: {exc.errors()}")
    logger.error(f"Body received: {await request.body()}")
    # Now, construct the JSONResponse, including the error details
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors(), "body": exc.body},
    )

@app.post("/upload_audio")
async def upload_audio(audio_data: AudioData):
    logger.warning('Received upload request')
    global audio_data_buffer, last_save_time
    try:
        raw_data = base64.b64decode(audio_data.AudioChunk)
        audio_array = np.frombuffer(raw_data, dtype=np.float32)
        # Decode the Base64 audio chunk back to binary
        # Assume the incoming float data is in 32-bit floats, and the range is -1.0 to 1.0
        raw_data = base64.b64decode(audio_data.AudioChunk)
        audio_array = np.frombuffer(raw_data, dtype=np.float32)

        # Append new audio data to the buffer
        audio_data_buffer = np.concatenate((audio_data_buffer, audio_array))

        current_time = time.time()
        if current_time - last_save_time >= RECORD_INTERVAL:  # Save every RECORD_INTERVAL seconds
            # Scale the floating-point audio data to the full range of 16-bit PCM
            scaled_audio_array = np.int16((audio_data_buffer + 1.0) * 32767.5 - 32768)

            # Create an audio segment with the scaled array
            audio_segment = AudioSegment(
                scaled_audio_array.tobytes(),
                frame_rate=48000,
                sample_width=2,  # 16-bit PCM
                channels=1  # Replace with the number of channels
            )

            # Create a directory for the user if it doesn't exist
            user_directory = f"./audio_data/{audio_data.UserId}"
            if not os.path.exists(user_directory):
                os.makedirs(user_directory)

            # Save the data as a WAV file inside the user's directory
            filename = f"{user_directory}/audio_{int(current_time)}.wav"
            audio_segment.export(filename, format="wav")
            logger.warning(f'Processed audio data and saved as {filename}')

            # Reset the buffer and update the last save time
            audio_data_buffer = np.array([], dtype=np.float32)
            last_save_time = current_time

            return {"message": f"Audio data processed and saved as {filename}"}
        else:
            # Acknowledge the received data, but do not save yet
            return {"message": "Audio data received and buffered."}
    except Exception as e:
        logger.error(f"An error occurred: {e}")
        # Add the full payload to the log for debugging
        logger.error(f"Payload received: {audio_data.json()}")
        raise HTTPException(status_code=422, detail=f"An error occurred: {str(e)}")