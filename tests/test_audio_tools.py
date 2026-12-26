from pathlib import Path
import pytest

from nexora.audio_tools import text_to_speech, speech_to_text


def test_tts_validates_output_extension(tmp_path: Path):
    with pytest.raises(ValueError):
        text_to_speech("سلام", tmp_path / "voice.wav")


def test_stt_requires_model_directory(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        speech_to_text(tmp_path / "audio.wav", tmp_path / "missing-model")
