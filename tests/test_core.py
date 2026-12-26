from nexora.core import safe_calculate, build_registry
from nexora.games import GuessGame, play_rps
import pytest

def test_calculator():
    assert safe_calculate("12*8+4") == 100

def test_calculator_rejects_code():
    with pytest.raises(ValueError):
        safe_calculate("__import__('os').system('id')")

def test_registry_ping():
    registry = build_registry()
    assert registry.dispatch(".ping") == "🏓 Pong"

def test_guess_game():
    game = GuessGame()
    game.target = 42
    assert "بالاتر" in game.guess("12")
    assert "درست" in game.guess("42")

def test_rps_invalid():
    assert "روش استفاده" in play_rps("invalid")


def test_panel_and_tools_commands():
    registry = build_registry()
    context = {"registry": registry}
    assert "NEXORA ULTRA" in registry.dispatch(".panel", context)
    assert ".count متن" in registry.dispatch(".tools", context)
    assert "راهنمای" in registry.dispatch(".help", context)
