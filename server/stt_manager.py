import re
import json
import torch
import whisperx

class STTManager:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"STTManager :: using device {self.device}")
        self.model = whisperx.load_model("large-v2", self.device, compute_type="float16")

    def transcribe_audio(self, audio_file_path):
        # Load and transcribe the audio using whisperx
        audio = whisperx.load_audio(audio_file_path)
        result = self.model.transcribe(audio, batch_size=1, language="ko")
        transcribed_text = ""
        for segment in result["segments"]:
            transcribed_text += segment['text'] + "\n"

        return transcribed_text

    def extract_details_from_path(self, path):
        # Regex to match the pattern "user_id/timestamp" in the file path
        match = re.search(
            r"discussion_\d+_\d+\\(\d+)\\audio\\audio_(\d+_\d+)\.wav$", path
        )
        if match:
            user_id = match.group(1)
            timestamp = match.group(2)
            return user_id, timestamp
        else:
            raise ValueError(
                "File path does not contain the expected user_id/audio/timestamp pattern."
            )
