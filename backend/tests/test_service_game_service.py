from backend.services.game_service import GameService

def test_service_new_game_cpu_open():
    svc = GameService()
    svc.new_game(vs_cpu=True, player_mark="O", cpu_skill="easy")
    flat = [c for row in svc.board for c in row]
    assert flat.count("X") == 1  # CPU opened

def test_service_human_move_and_cpu_reply():
    svc = GameService()
    svc.new_game(vs_cpu=True, player_mark="X", cpu_skill="easy")
    svc.human_move(0,0)
    flat = [c for row in svc.board for c in row]
    assert flat.count("X") == 1
    assert flat.count("O") == 1

def test_service_win_detection():
    svc = GameService()
    svc.board = [
        ["X","X"," "],
        ["O","O"," "],
        [" "," "," "],
    ]
    svc.current_player = svc.main_player = svc.challenger = type("P", (), {"mark":"X","type":"player","place_mark":lambda s,b,r,c: (b.__setitem__(r, b[r]), b[r].__setitem__(c,"X")) or True})()  # minimal stub
    svc.human_move(0,2)
    assert svc.winner == "X"

def test_service_tie():
    svc = GameService()
    svc.board = [
        ["X","O","X"],
        ["X","O","O"],
        ["O","X"," "],
    ]
    svc.clicks = 8
    svc.current_player = svc.main_player = type("P", (), {"mark":"X","type":"player","place_mark":lambda s,b,r,c: (b.__setitem__(r, b[r]), b[r].__setitem__(c,"X")) or True})()
    svc.human_move(2,2)
    assert svc.tie is True
    assert svc.winner is None
