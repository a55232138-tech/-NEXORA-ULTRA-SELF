"""Optional speech tools: Edge TTS output and offline Vosk transcription."""
from __future__ import annotations

import asyncio
import json
import wave
import threading
from pathlib import Path


async def _edge_tts_save(text: str, output: Path, voice: str, rate: str) -> Path:
    import edge_tts
    communicate = edge_tts.Communicate(text, voice=voice, rate=rate)
    await communicate.save(str(output))
    return output


def text_to_speech(text: str, output: str | Path, voice: str = "fa-IR-DilaraNeural",
                   rate: str = "+0%") -> Path:
    if not text.strip() or len(text) > 5000:
        raise ValueError("متن باید بین ۱ تا ۵۰۰۰ نویسه باشد.")
    target = Path(output).expanduser()
    if target.suffix.lower() != ".mp3":
        raise ValueError("پسوند خروجی باید mp3 باشد.")
    target.parent.mkdir(parents=True, exist_ok=True)
    result: dict[str, object] = {}
    def worker() -> None:
        try:
            asyncio.run(_edge_tts_save(text, target, voice, rate))
        except BaseException as exc:
            result["error"] = exc
    thread = threading.Thread(target=worker, daemon=True)
    thread.start()
    thread.join()
    error = result.get("error")
    if error is not None:
        if isinstance(error, ImportError):
            raise RuntimeError("ابتدا نصب کن: pip install -r requirements-audio.txt") from error
        raise error
    return target


def speech_to_text(audio_path: str | Path, model_path: str | Path) -> str:
    audio = Path(audio_path).expanduser()
    model_dir = Path(model_path).expanduser()
    if not model_dir.is_dir():
        raise FileNotFoundError(f"پوشه مدل Vosk پیدا نشد: {model_dir}")
    try:
        from vosk import Model, KaldiRecognizer
    except ImportError as exc:
        raise RuntimeError("ابتدا نصب کن: pip install -r requirements-audio.txt") from exc
    with wave.open(str(audio), "rb") as wav:
        if wav.getnchannels() != 1 or wav.getsampwidth() != 2:
            raise ValueError("فایل WAV باید mono و PCM شانزده‌بیتی باشد.")
        model = Model(str(model_dir))
        recognizer = KaldiRecognizer(model, wav.getframerate())
        chunks = []
        while True:
            data = wav.readframes(4000)
            if not data:
                break
            if recognizer.AcceptWaveform(data):
                result = json.loads(recognizer.Result())
                if result.get("text"):
                    chunks.append(result["text"])
        final = json.loads(recognizer.FinalResult())
        if final.get("text"):
            chunks.append(final["text"])
    return " ".join(chunks).strip()
