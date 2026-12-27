from nexora.games import GroupPartyGames


def test_party_leaderboard_survives_restart(tmp_path):
    path = tmp_path / "scores.sqlite3"
    first = GroupPartyGames(path)
    first.handle(100, 10, "start math")
    first.handle(100, 20, "join")
    answer = first.sessions[100]["answers"][0]
    result = first.handle(100, 10, "answer " + answer)
    assert "برنده: 10" in result

    reopened = GroupPartyGames(path)
    board = reopened.handle(100, 99, "top")
    assert "10: 1" in board
    assert "20" not in board


def test_party_scores_are_isolated_by_group(tmp_path):
    path = tmp_path / "scores.sqlite3"
    manager = GroupPartyGames(path)
    manager.handle(1, 10, "start math")
    manager.handle(1, 20, "join")
    answer = manager.sessions[1]["answers"][0]
    manager.handle(1, 10, "answer " + answer)
    assert "10: 1" in manager.handle(1, 99, "top")
    assert "هنوز امتیازی ثبت نشده" in manager.handle(2, 99, "top")
