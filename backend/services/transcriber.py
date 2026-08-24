import os
from groq import Groq

def transcribe_audio_file(file_path: str, api_key: str) -> str:
    """
    Transcribes an audio file using Groq's Hosted Whisper API (whisper-large-v3).
    """
    if not api_key or api_key == "YOUR_GROQ_API_KEY_HERE":
        raise ValueError("Groq API Key is missing. Please set GROQ_API_KEY in the .env file.")

    client = Groq(api_key=api_key)

    with open(file_path, "rb") as file:
        transcription = client.audio.transcriptions.create(
            file=(os.path.basename(file_path), file.read()),
            model="whisper-large-v3",
            response_format="verbose_json",
        )
    
    return transcription.text
