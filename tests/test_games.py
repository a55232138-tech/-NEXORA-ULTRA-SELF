from nexora.games import TicTacToe

def test_ttt_win():
    game=TicTacToe()
    game.move("1"); game.move("4"); game.move("2"); game.move("5")
    result=game.move("3")
    assert "برنده: X" in result
    assert game.finished

def test_ttt_invalid():
    game=TicTacToe()
    assert "۱ تا ۹" in game.move("x")
