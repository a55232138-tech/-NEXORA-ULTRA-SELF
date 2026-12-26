import asyncio
import sys
import types
from pathlib import Path

from nexora.soroush_adapter import run_soroush


def test_local_media_send_uses_file_and_caption(monkeypatch, tmp_path):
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
        async def send_file(self, chat_id, file, **kwargs):
            sent.append((chat_id, file, kwargs))

    me_filter = object()
    fake_module = types.ModuleType("spluspy")
    fake_module.SoroushClient = FakeClient
    fake_module.filters = types.SimpleNamespace(me=me_filter, group=object(), private=object(), new_chat_members=object(), left_chat_member=object())
    monkeypatch.setitem(sys.modules, "spluspy", fake_module)
    source = tmp_path / "voice.ogg"
    source.write_bytes(b"voice")

    run_soroush("test-session", ".", lambda _raw: None)
    responses = []
    class Message:
        chat_id = 555
        raw_text = f".sendvoice {source}|سلام"
        async def edit(self, text):
            responses.append(text)
        async def reply(self, text):
            responses.append(text)

    asyncio.run(captured["handlers"][me_filter](None, Message()))
    assert sent[0][0:2] == (555, str(source))
    assert sent[0][2]["voice_note"] is True
    assert sent[0][2]["caption"] == "سلام"
    assert "ارسال شد" in responses[-1]
