import openai
import tempfile
import os


def transcribe_audio(audio_bytes: bytes, language: str = "en") -> str:
    """
    Transcribe audio bytes using OpenAI Whisper API.

    Args:
        audio_bytes: Raw audio bytes from st.audio_input()
        language: ISO 639-1 language code.
                  "en" for English, "ur" for Urdu.
                  Pass None for auto-detection.

    Returns:
        Transcribed text as a string.

    Raises:
        Exception: If transcription fails (bad audio, API error, etc.)
    """
    client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    # Write bytes to a temp .wav file — Whisper API needs a file object
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp.write(audio_bytes)
        tmp_path = tmp.name

    try:
        with open(tmp_path, "rb") as audio_file:
            kwargs = {
                "model": "whisper-1",
                "file": audio_file,
            }
            # Only pass language if specified — omit for auto-detect
            if language:
                kwargs["language"] = language

            transcript = client.audio.transcriptions.create(**kwargs)

        return transcript.text.strip()

    finally:
        # Always clean up temp file
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
