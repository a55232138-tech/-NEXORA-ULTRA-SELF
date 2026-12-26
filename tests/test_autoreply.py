import pytest

from nexora.autoreply import AutoReplyManager


def test_auto_reply_enable_disable_and_per_sender_cooldown():
    manager = AutoReplyManager(cooldown_seconds=60)
    with pytest.raises(ValueError):
        manager.enable("")
    manager.enable("فعلاً در دسترس نیستم")
    assert manager.response_for(10, now=100) == "فعلاً در دسترس نیستم"
    assert manager.response_for(10, now=120) is None
    assert manager.response_for(11, now=120) == "فعلاً در دسترس نیستم"
    assert manager.response_for(10, now=161) == "فعلاً در دسترس نیستم"
    manager.disable()
    assert manager.response_for(12, now=200) is None
