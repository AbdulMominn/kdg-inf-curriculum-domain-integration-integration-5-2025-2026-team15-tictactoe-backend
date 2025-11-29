# python
from fastapi.testclient import TestClient
import random
import pytest

from backend.tictactoe_api import app, mcts_search, simulate

client = TestClient(app)

@pytest.fixture(autouse=True)
def deterministic_random_seed():
    random.seed(0)
    yield

def test_start_defaults():
    resp = client.post("/start", json={})
    assert resp.status_code == 200

    data = resp.json()

    assert data["game_id"] is not None
    assert "board" in data and len(data["board"]) == 3 and all(len(row) == 3 for row in data["board"])
    assert data["current_player"] in ("X", "O")
    assert data["winner"] is None
    assert data["tie"] is False

def test_invalid_mark():
    resp = client.post("/start", json={"player_mark": "Z"})
    assert resp.status_code == 400
    assert "Mark must be X or O" in resp.json().get("detail", "")

def test_two_player_cell_taken():
    # start two-player game
    resp = client.post("/start", json={"vs_cpu": "false"})
    assert resp.status_code == 200

    game_id = resp.json().get("game_id")

    # first player places at 0,0
    r1 = client.post("/move", json={"game_id": game_id, "row": 0, "col": 0})
    assert r1.status_code == 200

    # second player (other human) tries same cell -> should be rejected
    r2 = client.post("/move", json={"game_id": game_id, "row": 0, "col": 0})
    assert r2.status_code == 400
    assert "Cell already taken" in r2.json().get("detail", "")

def test_move_out_of_bounds():
    resp = client.post("/start", json={"vs_cpu": "false"})

    game_id = resp.json().get("game_id")

    r1 = client.post("/move", json={"game_id": game_id, "row": 3, "col": 0})
    assert r1.status_code == 400
    assert "Row and col must be 0,1,2" in r1.json().get("detail", "")

def test_vs_cpu_move_happens():
    # start vs CPU with easy skill for speed
    resp = client.post("/start", json={"vs_cpu": "true", "player_mark": "X", "cpu_skill": "easy"})
    assert resp.status_code == 200

    game_id = resp.json().get("game_id")

    # human plays at 0,0
    r = client.post("/move", json={"game_id": game_id, "row": 0, "col": 0})
    assert r.status_code == 200

    data = r.json()

    # human move applied
    assert data["board"][0][0] == "X"

    # CPU should have placed one O somewhere
    flat = [c for row in data["board"] for c in row]
    assert flat.count("O") >= 1

def test_mcts_search_returns_legal_move():
    board = [[" " for _ in range(3)] for _ in range(3)]
    move = mcts_search(board, "X", simulations=50)
    assert isinstance(move, (list, tuple))
    r, c = move
    assert 0 <= r <= 2 and 0 <= c <= 2
    assert board[r][c] == " "

def test_simulate_end_state():
    # X already won on row 0
    board = [
        ["X", "X", "X"],
        ["O", " ", " "],
        [" ", "O", " "],
    ]
    # if target is X, simulate should report a win (1.0)
    val_x = simulate(board, to_move="O", target_mark="X")
    assert val_x == 1.0
    # if target is O, simulate should report a loss (0.0)
    val_o = simulate(board, to_move="O", target_mark="O")
    assert val_o == 0.0
