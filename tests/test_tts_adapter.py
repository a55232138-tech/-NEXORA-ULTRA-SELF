import asyncio
import sys
import types
from pathlib import Path

from nexora import audio_tools
from nexora import soroush_adapter
from nexora.soroush_adapter import run_soroush


def test_tts_command_sends_voice_and_cleans_temp_file(monkeypatch, tmp_path):
    captured = {}
    sent = []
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
        async def send_voice(self, chat_id, voice):
            sent.append((chat_id, voice, Path(voice).read_bytes()))

    me_filter = object()
    fake_module = types.ModuleType("spluspy")
    fake_module.SoroushClient = FakeClient
    fake_module.filters = types.SimpleNamespace(me=me_filter, group=object(), private=object(), new_chat_members=object(), left_chat_member=object())
    monkeypatch.setitem(sys.modules, "spluspy", fake_module)
    monkeypatch.setattr(soroush_adapter, "MEDIA_DIR", tmp_path)

    def fake_tts(text, target):
        Path(target).write_bytes(text.encode("utf-8"))
        return Path(target)
    monkeypatch.setattr(audio_tools, "text_to_speech", fake_tts)

    run_soroush("test-session", ".", lambda _raw: None)
    replies = []
    class Message:
        chat_id = 1234
        id = 88
        raw_text = ".tts سلام دنیا"
        async def edit(self, text):
            replies.append(text)
        async def reply(self, text):
            replies.append(text)

    asyncio.run(captured["handlers"][me_filter](None, Message()))
    assert sent == [(1234, str(tmp_path / "tts_1234_88.mp3"), "سلام دنیا".encode())]
    assert "ارسال شد" in replies[-1]
    assert not (tmp_path / "tts_1234_88.mp3").exists()
