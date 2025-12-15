import os
from typing import Optional, Tuple
import httpx

AI_SERVICE_URL = os.getenv("AI_SERVICE_URL", "http://localhost:8080")

class Player:
    def __init__(self, mark: str, alias: str = "human", player_id: str | None = None):
        self.mark = mark
        self.alias = alias
        self.type = "player"
        self.player_id = player_id

    def place_mark(self, board, row: int, col: int) -> bool:
        if board[row][col] != " ":
            return False
        board[row][col] = self.mark
        return True

class Computer(Player):
    def __init__(self, mark: str, skill: str = "medium", simulations: Optional[int] = None):
        super().__init__(mark, alias="cpu")
        self.type = "computer"
        self.skill = skill
        self.last_stats: dict | None = None
        self.simulations = simulations  # retained for compatibility (not sent unless provided)

    def choose_move(self, board) -> Tuple[int, int]:
        payload = {
            "board": board,
            "mark": self.mark,
            "skill": self.skill
        }
        with httpx.Client(timeout=5.0) as client:
            r = client.post(f"{AI_SERVICE_URL}/v1/move", json=payload)
        r.raise_for_status()
        data = r.json()
        self.last_stats = data.get("stats")
        return data["row"], data["col"]
