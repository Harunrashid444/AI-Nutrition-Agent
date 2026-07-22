"""
IBM Watson Speech-to-Text transcription service.
"""
import base64
from ibm_watson import SpeechToTextV1
from ibm_cloud_sdk_core.authenticators import IAMAuthenticator
from backend.config import get_settings

settings = get_settings()


def transcribe_audio(audio_base64: str) -> str:
    """Transcribe a base64-encoded audio clip, return text."""
    authenticator = IAMAuthenticator(settings.STT_API_KEY)
    stt = SpeechToTextV1(authenticator=authenticator)
    stt.set_service_url(settings.STT_URL)

    audio_bytes = base64.b64decode(audio_base64)
    result = stt.recognize(
        audio=audio_bytes,
        content_type="audio/mp3",
        model="en-US_BroadbandModel",
        smart_formatting=True,
    ).get_result()

    transcripts = result.get("results", [])
    if not transcripts:
        return ""
    return " ".join(
        r["alternatives"][0]["transcript"] for r in transcripts
    ).strip()
