# backend/core/tictactoe.py
from typing import List, Tuple, Optional

Board = List[List[str]]

def other_player(mark: str) -> str:
    return "O" if mark == "X" else "X"

def legal_moves(board: Board) -> List[Tuple[int, int]]:
    return [(r, c) for r in range(3) for c in range(3) if board[r][c] == " "]

def winner_on_board(board: Board) -> Optional[str]:
    lines = [
        [(0,0),(0,1),(0,2)],[(1,0),(1,1),(1,2)],[(2,0),(2,1),(2,2)],
        [(0,0),(1,0),(2,0)],[(0,1),(1,1),(2,1)],[(0,2),(1,2),(2,2)],
        [(0,0),(1,1),(2,2)],[(0,2),(1,1),(2,0)]
    ]
    for a,b,c in lines:
        v = board[a[0]][a[1]]
        if v != " " and v == board[b[0]][b[1]] == board[c[0]][c[1]]:
            return v
    return None

def terminal(board: Board) -> tuple[bool, Optional[str], bool]:
    w = winner_on_board(board)
    if w:
        return True, w, False
    if not legal_moves(board):
        return True, None, True
    return False, None, False

def apply_move(board: Board, move: Tuple[int,int], mark: str) -> Board:
    r, c = move
    nb = [row[:] for row in board]
    nb[r][c] = mark
    return nb
