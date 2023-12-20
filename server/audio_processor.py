import time
import base64
import logging
import numpy as np
from datetime import datetime
from pydub import AudioSegment

logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)

class AudioProcessResult:
    def __init__(self, message: str, transcript: str, timestamp: int):
        self.message = message
        self.transcript = transcript
        self.timestamp = timestamp

class AudioProcessor:
    def __init__(self, discussion_manager):
        self.record_interval = 15
        self.audio_buffers = {}
        self.discussion_manager = discussion_manager

    def process_audio_chunk(self, user_id, audio_data_chunk: bytes):
        # Decode the Base64 audio chunk back to binary
        raw_data = base64.b64decode(audio_data_chunk)
        self.append_to_audio_buffer(user_id, raw_data)

        current_time = time.time()
        if (
            current_time - self.audio_buffers.get(user_id + "_last_save", 0)
            >= self.record_interval
        ):
            # It's time to process the buffer for this user
            self.audio_buffers[user_id + "_last_save"] = current_time
            transcript = self.process_audio_buffer(user_id, current_time)
            return AudioProcessResult(
                "Audio data processed.",
                transcript,
                current_time,
            )
        else:
            return AudioProcessResult(
                "Audio data buffered; awaiting next interval.",
                None,
                -1,
            )

    # Function to append audio data to the user's buffer
    def append_to_audio_buffer(self, user_id: str, audio_data_chunk: bytes):
        if user_id not in self.audio_buffers:
            # If this is the first chunk of audio from this user, create a new buffer
            self.audio_buffers[user_id] = np.array([], dtype=np.float32)
            self.audio_buffers[user_id + "_last_save"] = time.time()

        # Convert the audio data chunk to an array and append it to the user's buffer
        audio_array = np.frombuffer(audio_data_chunk, dtype=np.float32)
        self.audio_buffers[user_id] = np.concatenate((self.audio_buffers[user_id], audio_array))

    def process_audio_buffer(self, user_id: str, last_save_time):
        # Scale the floating-point audio data to the full range of 16-bit PCM
        scaled_audio_array = np.int16((self.audio_buffers[user_id] + 1.0) * 32767.5 - 32768)

        # Create an audio segment with the scaled array
        audio_segment = AudioSegment(
            scaled_audio_array.tobytes(), frame_rate=48000, sample_width=2, channels=1
        )
        self.discussion_manager.save_audio(user_id, last_save_time, audio_segment)
        self.audio_buffers[user_id] = np.array([], dtype=np.float32)
        transcript = self.discussion_manager.save_trascript(user_id, last_save_time)
        return transcript