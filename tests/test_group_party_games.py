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



def test_party_leaderboard_persists_after_round_and_accepts_persian_digits():
    games = GroupPartyGames()
    games.handle(40, 10, "start math")
    session = games.sessions[40]
    answer = session["answers"][0]
    persian_answer = answer.translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹"))
    result = games.handle(40, 10, "answer " + persian_answer)
    assert "پاسخ درست بود" in result
    assert "10: 1" in games.handle(40, 10, "top")
