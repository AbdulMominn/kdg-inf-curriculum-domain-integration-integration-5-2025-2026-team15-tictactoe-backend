from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from uuid import uuid4
from datetime import datetime, timedelta
import threading
import requests
import uvicorn
import os

app = FastAPI(title="TicTacToe MatchMaking")

TICTACTOE_API = os.getenv("API_URL", "http://127.0.0.1:8000")

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Request(BaseModel):
    username: str = "player"
    mark: str = "X"


class PollingState(BaseModel):
    status: str = "waiting"  # waiting/found
    opponent_name: str
    session_id: str
    mark: str = "X"
    game_id: str
    board: list[list[str]]
    current_player: str
    winner: str | None
    tie: bool


waiting_players = {
    "X": [],
    "O": []
}

games = {}

lock = threading.Lock()  # Only one thread will find a match (so there wont be multiple threads getting the same player)


@app.post("/matchmake", response_model=PollingState)
def matchmake(req: Request):
    username = req.username
    mark = req.mark.upper()
    opposite = "O" if mark == "X" else "X"
    session_id = str(uuid4())

    player_entry = {
        "username": username,
        "session_id": session_id,
        "mark": mark
    }

    with lock:
        # Check if opponent is waiting
        if waiting_players[opposite]:
            opponent = waiting_players[opposite].pop(0)

            # Create game
            start_payload = {
                "vs_cpu": False,
                "player_mark": "X",  # not used but required
                "cpu_skill": "easy"  # not used but required
            }

            tic_res = requests.post(f"{TICTACTOE_API}/start", json=start_payload)
            tic_state = tic_res.json()
            game_id = tic_state["game_id"]

            games[game_id] = {
                "session_ids": [session_id, opponent["session_id"]],
                "players": {
                    session_id: {"username": username, "mark": mark},
                    opponent["session_id"]: {"username": opponent["username"], "mark": opposite}
                },
                "state": tic_state
            }

            return PollingState(
                status="found",
                opponent_name=opponent["username"],
                session_id=session_id,
                mark=mark,
                game_id=game_id,
                board=tic_state["board"],
                current_player=tic_state["current_player"],
                winner=tic_state["winner"],
                tie=tic_state["tie"],
            )

        # No opponent → put player in queue
        waiting_players[mark].append(player_entry)

    # Tell frontend to start polling
    return PollingState(
        status="waiting",
        opponent_name="",
        session_id=session_id,
        mark=mark,
        game_id="",
        board=[["", "", ""], ["", "", ""], ["", "", ""]],
        current_player=mark,
        winner=None,
        tie=False
    )


@app.get("/match-status/{session_id}", response_model=PollingState)
def match_status(session_id: str):
    for game_id, game in games.items():
        if session_id in game["session_ids"]:
            st = game["state"]

            opponent_session = next(sid for sid in game["session_ids"] if sid != session_id)
            opponent_name = game["players"][opponent_session]["username"]

            return PollingState(
                status="found",
                opponent_name=opponent_name,
                session_id=session_id,
                mark=game["players"][session_id]["mark"],
                game_id=game_id,
                board=st["board"],
                current_player=st["current_player"],
                winner=st["winner"],
                tie=st["tie"],
            )

    return PollingState(
        status="waiting",
        opponent_name="",
        session_id=session_id,
        mark="",
        game_id="",
        board=[["", "", ""], ["", "", ""], ["", "", ""]],
        current_player="X",
        winner=None,
        tie=False
    )

if __name__ == "__main__":
    uvicorn.run("__main__:app", host="127.0.0.1", port=8001, reload=True)