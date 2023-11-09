import os
import re
import json
import whisper
import requests
from google.cloud import speech

class STTManager:
    def __init__(self):
        self.client = speech.SpeechClient()
        # Load the model / if not using whisper, just remove the script
        self.whisper_model = whisper.load_model("medium")
        with open('credential.json') as f:
            self.credential = json.load(f)

    def transcribe_audio(self, audio_file_path):
        # Extract user ID and timestamp from the file path
        user_id, timestamp = self.extract_details_from_path(audio_file_path)
        
        with open(audio_file_path, "rb") as audio_file:
            audio_content = audio_file.read()
        
        audio = speech.RecognitionAudio(content=audio_content)
        config = speech.RecognitionConfig(
            encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
            sample_rate_hertz=48000,
            language_code="ko-KR",
        )

        response = self.client.recognize(config=config, audio=audio)
        transcript = " ".join(result.alternatives[0].transcript for result in response.results)
        
        return {
            "timestamp": timestamp,
            "user_id": user_id,
            "transcript": transcript
        }
    
    def transcribe_test(self, service_name, audio_file_path):
        with open(audio_file_path, "rb") as audio_file:
            audio_content = audio_file.read()

        if service_name == 'google':
            audio = speech.RecognitionAudio(content=audio_content)
            config = speech.RecognitionConfig(
                encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
                sample_rate_hertz=48000,
                language_code="ko-KR",
            )

            response = self.client.recognize(config=config, audio=audio)
            transcript = " ".join(result.alternatives[0].transcript for result in response.results)
        elif service_name == 'clova':
            # Naver API URL
            url = "https://naveropenapi.apigw.ntruss.com/recog/v1/stt?lang=Kor"
            headers = {
                "Content-Type": "application/octet-stream",
                "X-NCP-APIGW-API-KEY-ID": self.credential['clova_client_id'],
                "X-NCP-APIGW-API-KEY": self.credential['clova_client_secret'],
            }
            
            # Make the POST request
            response = requests.post(url, headers=headers, data=audio_content)
            result = json.loads(response.text)
            transcript = result['text']
        
        elif service_name == 'whisper':
            result = self.whisper_model.transcribe(audio_file_path, language='ko')
            transcript = result['text']
        return {
            "transcript": transcript
        }

    def transcribe_audio_google(self, audio_file_path):
        return self.transcribe_audio(audio_file_path)
    
    def transcribe_audio_whisper(self, audio_file_path):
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
    
    def transcribe_audio_clova(self, audio_file_path):
        # Naver API URL
        url = "https://naveropenapi.apigw.ntruss.com/recog/v1/stt?lang=Kor"
        headers = {
            "Content-Type": "application/octet-stream",
            "X-NCP-APIGW-API-KEY-ID": self.credential['clova_client_id'],
            "X-NCP-APIGW-API-KEY": self.credential['clova_client_secret'],
        }

        # Read audio file
        with open(audio_file_path, "rb") as audio_file:
            audio_content = audio_file.read()

        # Make the POST request
        response = requests.post(url, headers=headers, data=audio_content)
        result = json.loads(response.text)
        # Extract user ID and timestamp from the file path
        user_id, timestamp = self.extract_details_from_path(audio_file_path)

        # Assuming the result's transcript is in result['text']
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