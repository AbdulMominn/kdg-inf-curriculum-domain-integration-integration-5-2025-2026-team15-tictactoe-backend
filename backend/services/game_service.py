from typing import Optional
from uuid import uuid4
from datetime import datetime
from backend.domain.player import Player, Computer
from backend.core.tictactoe import winner_on_board, other_player
from backend.data.repository import GameRepository


class GameService:
    def __init__(self, game_id: Optional[str] = None, db_logger=None):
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
        self.db_logger = db_logger
        self.started_at = datetime.now()
        self.move_history = []

    def new_game(self, vs_cpu: bool, player_mark: str, cpu_skill: str):
        self.board = [[" "] * 3 for _ in range(3)]
        self.clicks = 0
        self.winner = None
        self.tie = False
        self.vs_cpu = vs_cpu
        self.cpu_skill = cpu_skill
        self.started_at = datetime.now()
        self.move_history = []

        pm = player_mark.upper()
        if vs_cpu:
            self.main_player = Player(pm, alias="human")
            self.challenger = Computer(other_player(pm), skill=cpu_skill)
        else:
            self.main_player = Player("X", alias="player1")
            self.challenger = Player("O", alias="player2")

        self.current_player = self.main_player if self.main_player.mark == "X" else self.challenger

        # Log game start to database
        if self.db_logger:
            self.db_logger.log_game_start(
                game_id=self.game_id,
                mode='vs_cpu' if vs_cpu else 'vs_human',
                cpu_skill=cpu_skill if vs_cpu else None,
                started_at=self.started_at,
                cpu_player_mark=self.challenger.mark if vs_cpu else None
            )

        if self.vs_cpu and self.current_player.type == "computer":
            self._cpu_turn()

    def human_move(self, row: int, col: int):
        if self.current_player.type == "computer":
            raise ValueError("Not human turn")
        if not (0 <= row <= 2 and 0 <= col <= 2):
            raise ValueError("Out of bounds")

        board_before = [r[:] for r in self.board]
        move_start = datetime.now()

        if not self.current_player.place_mark(self.board, row, col):
            raise ValueError("Cell occupied")

        self.clicks += 1
        board_after = [r[:] for r in self.board]

        # Log move to database
        if self.db_logger:
            self.db_logger.log_move(
                game_id=self.game_id,
                move_number=self.clicks,
                player_mark=self.current_player.mark,
                player_type=self.current_player.type,
                row=row,
                col=col,
                board_before=board_before,
                board_after=board_after,
                time_taken_ms=int((datetime.now() - move_start).total_seconds() * 1000)
            )

        if self._check():
            self._finalize_game()
            return

        self._swap()

        if self.vs_cpu and self.current_player.type == "computer":
            self._cpu_turn()

    def _cpu_turn(self):
        board_before = [r[:] for r in self.board]
        move_start = datetime.now()

        r, c = self.current_player.choose_move(self.board)
        if not self.current_player.place_mark(self.board, r, c):
            raise ValueError("AI chose invalid move")

        self.clicks += 1
        board_after = [r[:] for r in self.board]

        # Log CPU move
        if self.db_logger:
            self.db_logger.log_move(
                game_id=self.game_id,
                move_number=self.clicks,
                player_mark=self.current_player.mark,
                player_type=self.current_player.type,
                row=r,
                col=c,
                board_before=board_before,
                board_after=board_after,
                time_taken_ms=int((datetime.now() - move_start).total_seconds() * 1000)
            )

        if self._check():
            self._finalize_game()
            return

        self._swap()

    def _finalize_game(self):
        """Called when game ends - updates database with final outcomes"""
        if self.db_logger:
            ended_at = datetime.now()
            duration_seconds = int((ended_at - self.started_at).total_seconds())

            self.db_logger.log_game_end(
                game_id=self.game_id,
                winner=self.winner,
                is_tie=self.tie,
                total_moves=self.clicks,
                duration_seconds=duration_seconds,
                ended_at=ended_at
            )

            # Retroactively update all moves with outcome information
            self.db_logger.update_move_outcomes(
                game_id=self.game_id,
                winner=self.winner,
                is_tie=self.tie
            )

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

