from backend.domain.player import Player, Computer

def test_player_place_mark():
    b = [[" "]*3 for _ in range(3)]
    p = Player("X")
    assert p.place_mark(b, 2, 2) is True
    assert b[2][2] == "X"
    assert p.place_mark(b, 2, 2) is False

def test_computer_choose_move_remote():
    b = [[" "]*3 for _ in range(3)]
    cpu = Computer("X", skill="easy")
    r, c = cpu.choose_move(b)
    assert b[r][c] == " "  # board not mutated until place_mark
    assert 0 <= r <= 2 and 0 <= c <= 2
