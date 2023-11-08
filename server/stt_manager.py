from google.cloud import speech

class STTManager:
    def __init__(self):
        self.client = speech.SpeechClient()

    def transcribe_audio(self, audio_file_dir):
        with open(audio_file_dir, "rb") as audio_file:
            audio_content = audio_file.read()
        audio = speech.RecognitionAudio(content=audio_content)
        config = speech.RecognitionConfig(
            encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
            sample_rate_hertz=48000,
            language_code="ko-KR",
        )

        response = self.client.recognize(config=config, audio=audio)
        transcript = " ".join(result.alternatives[0].transcript for result in response.results)
        return transcript