from typing import Optional
from uuid import uuid4
from backend.domain.player import Player, Computer
from backend.core.tictactoe import winner_on_board, other_player

class GameService:
    def __init__(self, game_id: Optional[str] = None):
        self.game_id = game_id or str(uuid4())
        self.board = [[" "] * 3 for _ in range(3)]
        self.clicks = 0
        self.winner: Optional[str] = None
        self.tie = False
        self.vs_cpu = True
        self.cpu_skill = "medium"
        self.main_player: Player | Computer
        self.challenger: Player | Computer
        self.current_player: Player | Computer

    def new_game(self, vs_cpu: bool, player_mark: str, cpu_skill: str):
        self.board = [[" "] * 3 for _ in range(3)]
        self.clicks = 0
        self.winner = None
        self.tie = False
        self.vs_cpu = vs_cpu
        self.cpu_skill = cpu_skill

        pm = player_mark.upper()
        if vs_cpu:
            self.main_player = Player(pm, alias="human")
            self.challenger = Computer(other_player(pm), skill=cpu_skill)
        else:
            self.main_player = Player("X", alias="player1")
            self.challenger = Player("O", alias="player2")

        self.current_player = self.main_player if self.main_player.mark == "X" else self.challenger

        if self.vs_cpu and self.current_player.type == "computer":
            self._cpu_turn()

    def human_move(self, row: int, col: int):
        if self.current_player.type == "computer":
            raise ValueError("Not human turn")
        if not (0 <= row <= 2 and 0 <= col <= 2):
            raise ValueError("Out of bounds")
        if not self.current_player.place_mark(self.board, row, col):
            raise ValueError("Cell occupied")
        self.clicks += 1
        if self._check():
            return
        self._swap()
        if self.vs_cpu and self.current_player.type == "computer":
            self._cpu_turn()

    def _cpu_turn(self):
        r, c = self.current_player.choose_move(self.board)  # type: ignore[attr-defined]
        if not self.current_player.place_mark(self.board, r, c):  # type: ignore[attr-defined]
            raise ValueError("AI chose invalid move")
        self.clicks += 1
        if self._check():
            return
        self._swap()

    def state(self) -> dict:
        return {
            "game_id": self.game_id,
            "board": self.board,
            "current_player": self.current_player.mark if self.current_player else None,
            "winner": self.winner,
            "tie": self.tie,
        }

    def _swap(self):
        self.current_player = self.challenger if self.current_player == self.main_player else self.main_player

    def _check(self) -> bool:
        w = winner_on_board(self.board)
        if w:
            self.winner = w
            return True
        if self.clicks >= 9:
            self.tie = True
            return True
        return False
