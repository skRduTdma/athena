import re
import json
import torch
from faster_whisper import WhisperModel

device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"STTManager :: using device {device}")

class STTManager:
    def __init__(self):
        model_size = "large-v2"
        self.model = WhisperModel(model_size, device=device, compute_type="float16")

    def transcribe_audio(self, audio_file_path):
        # Transcribe the audio
        segments, _ = self.model.transcribe(audio=audio_file_path, language='ko')
        result = ""
        for segment in segments:
            result += segment.text + "\n"

        # Extract user ID and timestamp from the file path
        user_id, timestamp = self.extract_details_from_path(audio_file_path)

        # Return the result in a similar format
        return {
            "timestamp": timestamp,
            "user_id": user_id,
            "transcript": result
        }
    
    def extract_details_from_path(self, path):
        # Regex to match the pattern "user_id/timestamp" in the file path
        match = re.search(r'discussion_\d+_\d+\\(\d+)\\audio\\audio_(\d+_\d+)\.wav$', path)
        if match:
            user_id = match.group(1)
            timestamp = match.group(2)
            return user_id, timestamp
        else:
            raise ValueError("File path does not contain the expected user_id/audio/timestamp pattern.")