from nexora.group_games import TwoPlayerDuel


def test_two_player_rps_waits_for_both_and_declares_winner():
    game = TwoPlayerDuel()
    assert "نفر دوم" in game.handle(7, 10, "start rps")
    assert "وارد شد" in game.handle(7, 20, "join")
    assert "حرکتت ثبت شد" in game.handle(7, 10, "play rock")
    result = game.handle(7, 20, "play scissors")
    assert "برنده: 10" in result
    assert "rock" in result and "scissors" in result


def test_two_player_guess_is_private_per_chat_and_validates_turns():
    game = TwoPlayerDuel()
    game.handle(7, 10, "start guess")
    game.handle(7, 20, "join")
    target = game.games[7]["target"]
    assert "عدد باید" in game.handle(7, 10, "play 99") if target < 50 else True
    first = max(1, min(50, target - 1))
    second = target
    assert "حرکتت ثبت شد" in game.handle(7, 10, f"play {first}")
    result = game.handle(7, 20, f"play {second}")
    assert "برنده: 20" in result
    assert "عدد هدف" in result
    assert "بازی فعالی نیست" in game.handle(8, 10, "status")


def test_duel_rejects_non_players_and_duplicate_moves():
    game = TwoPlayerDuel()
    game.handle(1, 1, "start rps")
    game.handle(1, 2, "join")
    assert "فقط دو بازیکن" in game.handle(1, 3, "play rock")
    game.handle(1, 1, "play rock")
    assert "حرکتت ثبت شده" in game.handle(1, 1, "play paper")
