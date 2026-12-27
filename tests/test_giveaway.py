import hashlib
import pytest

from nexora.giveaway import GiveawayManager


def test_giveaway_requires_opt_in_and_draw_is_verifiable(tmp_path):
    manager = GiveawayManager(tmp_path / "data.sqlite3")
    commitment = manager.create(10, 1, "جایزه")
    assert len(commitment) == 64
    assert manager.join(10, 20) is True
    assert manager.join(10, 20) is False
    assert manager.join(10, 21) is True
    result = manager.draw(10, 1)
    assert result["winner_id"] in {20, 21}
    assert hashlib.sha256(result["seed"].encode("ascii")).hexdigest() == result["commitment"]
    assert result["commitment"] == commitment
    assert manager.status(10)["status"] == "drawn"


def test_giveaway_persists_and_only_owner_can_draw(tmp_path):
    path = tmp_path / "data.sqlite3"
    manager = GiveawayManager(path)
    manager.create(10, 1, "جایزه")
    manager.join(10, 20)
    reopened = GiveawayManager(path)
    with pytest.raises(PermissionError):
        reopened.draw(10, 2)
    assert reopened.status(10)["entrants"] == 1
    assert reopened.cancel(10, 1) is True
    assert reopened.join(10, 30) is False


def test_giveaway_rejects_empty_prize_and_empty_draw(tmp_path):
    manager = GiveawayManager(tmp_path / "data.sqlite3")
    with pytest.raises(ValueError):
        manager.create(10, 1, " ")
    manager.create(10, 1, "جایزه")
    with pytest.raises(ValueError):
        manager.draw(10, 1)
