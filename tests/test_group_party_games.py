from nexora.games import GroupPartyGames


def test_party_game_requires_join_and_scopes_groups():
    games = GroupPartyGames()
    start = games.handle(10, 100, "start math")
    assert "بازی math شروع شد" in start
    assert games.handle(11, 200, "status").startswith("بازی فعالی نیست")
    assert "ابتدا .party join" in games.handle(10, 200, "answer 4")
    assert "وارد بازی شدی" in games.handle(10, 200, "join")


def test_party_game_correct_answer_finishes_session():
    games = GroupPartyGames()
    games.handle(20, 1, "start quiz")
    session = games.sessions[20]
    correct = session["answers"][0]
    games.handle(20, 2, "join")
    result = games.handle(20, 2, "answer " + correct)
    assert "پاسخ درست بود" in result
    assert 20 not in games.sessions


def test_party_game_only_creator_can_stop():
    games = GroupPartyGames()
    games.handle(30, 5, "start word")
    assert "فقط سازنده" in games.handle(30, 6, "stop")
    assert "متوقف شد" in games.handle(30, 5, "stop")
