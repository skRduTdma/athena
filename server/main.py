import logging
from fastapi import FastAPI, Request
from pydub import AudioSegment
import numpy as np
import time

app = FastAPI()

# Configure logging
logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)

# Buffer to accumulate audio data
audio_data_buffer = np.array([], dtype=np.float32)
last_save_time = time.time()

@app.post("/upload_audio")
async def upload_audio(request: Request):
    global audio_data_buffer, last_save_time
    logger.warning('Received upload request')
    raw_data = await request.body()
    logger.warning(f"Received raw data of length: {len(raw_data)}")

    try:
        # Assume the incoming float data is in 32-bit floats, and the range is -1.0 to 1.0
        audio_array = np.frombuffer(raw_data, dtype=np.float32)

        # Append new audio data to the buffer
        audio_data_buffer = np.concatenate((audio_data_buffer, audio_array))

        current_time = time.time()
        if current_time - last_save_time >= 5:  # Save every 5 seconds
            # Scale the floating-point audio data to the full range of 16-bit PCM
            scaled_audio_array = np.int16((audio_data_buffer + 1.0) * 32767.5 - 32768)

            # Create an audio segment with the scaled array
            audio_segment = AudioSegment(
                scaled_audio_array.tobytes(),
                frame_rate=48000,
                sample_width=2,  # 16-bit PCM
                channels=1  # Replace with the number of channels
            )

            # Save the data as a WAV file
            filename = f"audio_{int(current_time)}.wav"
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
        return {"error": str(e)}