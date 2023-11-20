import os
import re
import json
import torch
import whisper
import requests

device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Using device: {device}")

class STTManager:
    def __init__(self):
        # Load the model / if not using whisper, just remove the script
        self.whisper_model = whisper.load_model("medium").to(device)
        with open('credential.json') as f:
            self.credential = json.load(f)

    def transcribe_audio(self, audio_file_path):
        # Transcribe the audio
        result = self.whisper_model.transcribe(audio_file_path, language='ko')

        # Extract user ID and timestamp from the file path
        user_id, timestamp = self.extract_details_from_path(audio_file_path)

        # Return the result in a similar format
        return {
            "timestamp": timestamp,
            "user_id": user_id,
            "transcript": result['text']
        }
    
    def extract_details_from_path(self, path):
        # Regex to match the pattern "user_id/timestamp" in the file path
        match = re.search(r'conversation_\d+_\d+\\(\d+)\\audio_(\d+_\d+)\.wav$', path)
        if match:
            user_id = match.group(1)
            timestamp = match.group(2)
            return user_id, timestamp
        else:
            raise ValueError("File path does not contain the expected user_id/timestamp pattern.")