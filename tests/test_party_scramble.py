from nexora.games import GroupPartyGames


def test_group_scramble_accepts_answer_from_joined_player():
    games = GroupPartyGames()
    start = games.handle(10, 1, "start scramble")
    assert "حروف به‌هم‌ریخته" in start
    answer = games.sessions[10]["answers"][0]
    assert "وارد بازی شدی" in games.handle(10, 2, "join")
    result = games.handle(10, 2, "answer " + answer)
    assert "برنده: 2" in result


def test_party_status_restores_persisted_leaderboard(tmp_path):
    path = tmp_path / "scores.sqlite3"
    first = GroupPartyGames(path)
    first.handle(1, 10, "start math")
    first.handle(1, 20, "join")
    answer = first.sessions[1]["answers"][0]
    first.handle(1, 10, "answer " + answer)
    reopened = GroupPartyGames(path)
    assert "10: 1" in reopened.handle(1, 2, "status")
