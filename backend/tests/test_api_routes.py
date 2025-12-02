def test_start_defaults(client):
    resp = client.post("/start", json={"game_id": "g1"})
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["board"]) == 3
    assert data["current_player"] in ("X", "O")
    assert data["winner"] is None
    assert data["tie"] is False

def test_invalid_mark(client):
    resp = client.post("/start", json={"game_id": "bad", "player_mark": "Z"})
    assert resp.status_code == 400
    assert "Invalid mark" in resp.json()["detail"]

def test_two_player_cell_taken(client):
    client.post("/start", json={"game_id": "tp", "vs_cpu": False})
    r1 = client.post("/move", json={"game_id": "tp", "row": 0, "col": 0})
    assert r1.status_code == 200
    r2 = client.post("/move", json={"game_id": "tp", "row": 0, "col": 0})
    assert r2.status_code == 400
    assert "Cell occupied" in r2.json()["detail"]

def test_move_out_of_bounds(client):
    client.post("/start", json={"game_id": "oob", "vs_cpu": False})
    r = client.post("/move", json={"game_id": "oob", "row": 3, "col": 0})
    assert r.status_code == 400
    assert "Out of bounds" in r.json()["detail"]

def test_vs_cpu_human_then_cpu_reply(client):
    client.post("/start", json={"game_id": "cpu1", "player_mark": "X", "vs_cpu": True, "cpu_skill": "easy"})
    r = client.post("/move", json={"game_id": "cpu1", "row": 0, "col": 0})
    assert r.status_code == 200
    board = r.json()["board"]
    assert board[0][0] == "X"
    flat = [c for row in board for c in row]
    assert flat.count("O") >= 1

def test_cpu_opens_when_human_is_O(client):
    resp = client.post("/start", json={"game_id": "cpu_open", "player_mark": "O", "vs_cpu": True})
    data = resp.json()
    flat = [c for row in data["board"] for c in row]
    # CPU (X) should have made first move
    assert flat.count("X") == 1

def test_multiple_games_independent(client):
    client.post("/start", json={"game_id": "gA", "vs_cpu": False})
    client.post("/start", json={"game_id": "gB", "vs_cpu": False})
    client.post("/move", json={"game_id": "gA", "row": 0, "col": 0})
    client.post("/move", json={"game_id": "gB", "row": 1, "col": 1})
    sA = client.get("/state/gA").json()["board"]
    sB = client.get("/state/gB").json()["board"]
    assert sA[0][0] == "X"
    assert sB[1][1] == "X"
    assert sA != sB

def test_game_not_found(client):
    r = client.get("/state/unknown")
    assert r.status_code == 404
    assert "Game not found" in r.json()["detail"]
