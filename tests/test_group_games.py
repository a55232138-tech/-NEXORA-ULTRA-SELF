from nexora.group_games import GroupTicTacToe


def test_group_ttt_requires_two_players_and_enforces_turns():
    game = GroupTicTacToe()
    assert "بازیکن دوم" in game.handle(1, 10, "start")
    assert "بازیکن دوم" in game.handle(1, 10, "move 1")
    assert "وارد بازی شدی" in game.handle(1, 20, "join")
    assert "نوبت بازیکن دیگری" in game.handle(1, 20, "move 1")
    game.handle(1, 10, "move 1")
    game.handle(1, 20, "move 4")
    game.handle(1, 10, "move 2")
    game.handle(1, 20, "move 5")
    result = game.handle(1, 10, "move 3")
    assert "برنده: 10" in result


def test_group_ttt_isolated_per_chat_and_stop_is_owner_only():
    game = GroupTicTacToe()
    game.handle(1, 10, "start")
    assert "بازی فعالی نیست" in game.handle(2, 10, "status")
    assert "فقط سازنده" in game.handle(1, 20, "stop")
    assert "متوقف شد" in game.handle(1, 10, "stop")
