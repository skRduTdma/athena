import time
import base64
import logging
import numpy as np
from pydub import AudioSegment
from utils import get_file_path
from stt_manager import STTManager
from datetime import datetime

logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)

RECORD_INTERVAL = 15  # Record interval in seconds
stt_manager = STTManager()


def process_audio_chunk(last_active, user_id: str, audio_data_chunk: bytes, audio_buffers: dict):
    # Update the last_active time for the user
    last_active[user_id] = datetime.now()
    # Decode the Base64 audio chunk back to binary
    raw_data = base64.b64decode(audio_data_chunk)

    # Append new audio data to the user's buffer
    append_to_audio_buffer(user_id, raw_data, audio_buffers)

    # Check if it's time to process the buffer
    current_time = time.time()

    if current_time - audio_buffers.get(user_id + "_last_save", 0) >= RECORD_INTERVAL:
        # It's time to process the buffer for this user

        audio_buffers[user_id + "_last_save"] = current_time
        process_result = process_audio_buffer(user_id, audio_buffers)
        return {
            "message": "Audio data processed.",
            "transcript": process_result["transcript"],
            "timestamp": process_result["timestamp"],
        }
    else:
        # Acknowledge the received data, but do not process yet
        return {
            "message": "Audio data received and buffered; awaiting next interval.",
            "transcript": None,
            "timestamp": -1,
        }


# Function to append audio data to the user's buffer
def append_to_audio_buffer(user_id: str, audio_data_chunk: bytes, audio_buffers: dict):
    if user_id not in audio_buffers:
        # If this is the first chunk of audio from this user, create a new buffer
        audio_buffers[user_id] = np.array([], dtype=np.float32)
        audio_buffers[user_id + "_last_save"] = time.time()

    # Convert the audio data chunk to an array and append it to the user's buffer
    audio_array = np.frombuffer(audio_data_chunk, dtype=np.float32)
    audio_buffers[user_id] = np.concatenate((audio_buffers[user_id], audio_array))


# Function to process and clear the buffer
def process_audio_buffer(user_id: str, audio_buffers: dict):
    # Scale the floating-point audio data to the full range of 16-bit PCM for this user
    scaled_audio_array = np.int16((audio_buffers[user_id] + 1.0) * 32767.5 - 32768)

    # Create an audio segment with the scaled array
    audio_segment = AudioSegment(
        scaled_audio_array.tobytes(), frame_rate=48000, sample_width=2, channels=1
    )
    last_save_time = audio_buffers[user_id + "_last_save"]
    file_path = get_file_path(user_id, last_save_time, "audio")
    audio_segment.export(file_path, format="wav")
    logger.warning(f"Processed audio data and saved as {file_path}")

    # Reset the buffer and update the last save time for this user
    audio_buffers[user_id] = np.array([], dtype=np.float32)

    transcript = stt_manager.transcribe_audio(file_path)
    transcript_file_path = get_file_path(user_id, last_save_time, "transcript")
    with open(transcript_file_path, "w", encoding="utf-8") as f:
        f.write(transcript)
    return {"transcript": transcript, "timestamp": last_save_time}
