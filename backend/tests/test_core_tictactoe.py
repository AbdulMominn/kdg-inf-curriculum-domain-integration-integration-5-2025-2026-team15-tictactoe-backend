from backend.core.tictactoe import legal_moves, apply_move, winner_on_board, terminal

def test_initial_legal_moves():
    b = [[" "]*3 for _ in range(3)]
    assert len(legal_moves(b)) == 9

def test_apply_move_does_not_mutate_original():
    b = [[" "]*3 for _ in range(3)]
    nb = apply_move(b, (1,1), "X")
    assert b[1][1] == " "
    assert nb[1][1] == "X"

def test_winner_row():
    b = [
        ["X","X","X"],
        [" "," "," "],
        [" "," "," "],
    ]
    assert winner_on_board(b) == "X"

def test_terminal_tie():
    b = [
        ["X","O","X"],
        ["X","O","O"],
        ["O","X","X"],
    ]
    done, w, tie = terminal(b)
    assert done and tie and w is None
