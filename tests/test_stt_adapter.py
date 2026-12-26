import asyncio
import sys
import types
from pathlib import Path

from nexora import audio_tools
from nexora import soroush_adapter
from nexora.soroush_adapter import run_soroush


def test_stt_command_transcribes_replied_wav_and_cleans_file(monkeypatch, tmp_path):
    captured = {}
    class FakeClient:
        def __init__(self, _session):
            self.handlers = captured.setdefault("handlers", {})
        def on_message(self, filter_value):
            def decorator(fn):
                self.handlers[filter_value] = fn
                return fn
            return decorator
        def start(self):
            pass
        def run_until_disconnected(self):
            pass

    me_filter = object()
    fake_module = types.ModuleType("spluspy")
    fake_module.SoroushClient = FakeClient
    fake_module.filters = types.SimpleNamespace(me=me_filter, group=object(), private=object(), new_chat_members=object(), left_chat_member=object())
    monkeypatch.setitem(sys.modules, "spluspy", fake_module)
    model_dir = tmp_path / "vosk-fa"
    model_dir.mkdir()
    monkeypatch.setattr(soroush_adapter, "MODEL_DIR", model_dir)
    monkeypatch.setattr(soroush_adapter, "MEDIA_DIR", tmp_path)

    calls = []
    def fake_stt(path, model):
        calls.append((Path(path).read_bytes(), Path(model).name))
        return "سلام، صدای شما دریافت شد"
    monkeypatch.setattr(audio_tools, "speech_to_text", fake_stt)

    run_soroush("test-session", ".", lambda _raw: None)
    replies = []
    class Reply:
        async def download(self, file=None):
            Path(file).write_bytes(b"wav-data")
            return file
    class Message:
        chat_id = 1234
        id = 91
        raw_text = ".stt"
        async def get_reply_message(self):
            return Reply()
        async def edit(self, text):
            replies.append(text)
        async def reply(self, text):
            replies.append(text)

    asyncio.run(captured["handlers"][me_filter](None, Message()))
    assert calls == [(b"wav-data", "vosk-fa")]
    assert "سلام، صدای شما" in replies[-1]
    assert not (tmp_path / "stt_1234_91.wav").exists()
