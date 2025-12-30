from typing import Optional
from uuid import uuid4
from datetime import datetime
from backend.domain.player import Player, Computer
from backend.core.tictactoe import winner_on_board, other_player
from backend.rabbitMQ import publisher


class GameService:
    def __init__(self, game_id: Optional[str] = None, db_logger=None, mq=None):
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
        self.mq = mq or publisher

    def new_game(self, vs_cpu: bool, player_mark: str, cpu_skill: str,
                 online_pick: str,
                 player_id: str | None, player_name: str | None,
                 opponent_id: str | None, opponent_name: str | None):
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
            self.main_player = Player(pm, alias=player_name or "human")
            self.challenger = Computer(other_player(pm), skill=cpu_skill)
        else:
            self.main_player = Player("X", alias=player_name or "player1", player_id=player_id)
            self.challenger = Player("O", alias=opponent_name or "player2", player_id=opponent_id)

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

        url_x = f"http://localhost:3000/tictactoe/?gameId={self.game_id}&vsCpu={vs_cpu}&userMark=X&onlinePick={online_pick}"
        url_o = f"http://localhost:3000/tictactoe/?gameId={self.game_id}&vsCpu={vs_cpu}&userMark=O&onlinePick={online_pick}"

        # RabbitMQ event - Start Game
        if self.mq:
            self.mq.publish(
                routing_key="game.started",
                payload={
                    "game_id": self.game_id,
                    "vs_cpu": vs_cpu,
                    "player_mark": player_mark,
                    "current_mark": self.current_player.mark,
                    "cpu_skill": cpu_skill,
                    "X_player_id": player_id,
                    "X_player_name": player_name,
                    "O_player_id": opponent_id,
                    "O_player_name": opponent_name,
                    "started_at": self.started_at.timestamp(),
                    "url_x": url_x,
                    "url_o": url_o
                }
            )

        # RabbitMQ event - achievement Play For X
        if self.mq:
            self.mq.publish(
                routing_key="achievement.acquired",
                payload={
                    "game_id": self.game_id,
                    "player_id": player_id,
                    "player_name": player_name,
                    "achievementType": "Play_For_X",
                    "achievementDescription": "Play for X for the first time.",
                    "messageType": "ACHIEVEMENT_ACQUIRED",
                    "timestamp": datetime.now().timestamp()
                }
            )

            # RabbitMQ event - achievement Play For O
            if self.mq:
                self.mq.publish(
                    routing_key="achievement.acquired",
                    payload={
                        "game_id": self.game_id,
                        "player_id": opponent_id,
                        "player_name": opponent_name,
                        "achievementType": "Play_For_O",
                        "achievementDescription": "Play for O for the first time.",
                        "messageType": "ACHIEVEMENT_ACQUIRED",
                        "timestamp": datetime.now().timestamp()
                    }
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

        # RabbitMQ event - Move
        if self.mq:
            self.mq.publish(
                routing_key="move.made",
                payload={
                    "game_id": self.game_id,
                    "vs_cpu": self.vs_cpu,
                    "player_moved": self.current_player.mark,
                    "move_row": row,
                    "move_col": col,
                    "timestamp": datetime.now().timestamp()
                }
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

        # RabbitMQ event - Move
        if self.mq:
            self.mq.publish(
                routing_key="move.made",
                payload={
                    "game_id": self.game_id,
                    "vs_cpu": self.vs_cpu,
                    "player_moved": self.current_player.mark,
                    "move_row": r,
                    "move_col": c,
                    "timestamp": datetime.now().timestamp()
                }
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
            "X_player_id": self.main_player.player_id,
            "X_player_name": self.main_player.alias,
            "O_player_id": self.challenger.player_id,
            "O_player_name": self.challenger.alias
        }

    def _swap(self):
        self.current_player = self.challenger if self.current_player == self.main_player else self.main_player

    def _check(self) -> bool:
        w = winner_on_board(self.board)
        if w:
            self.winner = w

            # RabbitMQ event - game ended
            if self.mq:
                self.mq.publish(
                    routing_key="game.ended",
                    payload={
                        "game_id": self.game_id,
                        "board": self.board,
                        "winner": self.winner,
                        "winner_id":(self.main_player.player_id if self.main_player.mark == self.winner else self.challenger.player_id) if self.winner else None,
                        "loser_id": (
                            self.challenger.player_id if self.main_player.mark == self.winner else self.main_player.player_id) if self.winner else None,
                        "tie": self.tie
                    }
                )

            # RabbitMQ event - achievement Winner
            if (self.mq and
                    (self.vs_cpu == False or (self.vs_cpu and self.current_player.type == "player"))):
                self.mq.publish(
                    routing_key="achievement.acquired",
                    payload={
                        "game_id": self.game_id,
                        "player_id": self.current_player.player_id,
                        "player_name": self.current_player.alias,
                        "achievementType": "Winner",
                        "achievementDescription": "Win for the first time.",
                        "messageType": "ACHIEVEMENT_ACQUIRED",
                        "timestamp": datetime.now().timestamp()
                    }
                )

            # RabbitMQ event - achievement Loser
            if (self.mq and
                    (self.vs_cpu == False or (self.vs_cpu and self.current_player.type == "computer"))):
                player = self.main_player if self.current_player == self.main_player else self.challenger

                self.mq.publish(
                    routing_key="achievement.acquired",
                    payload={
                        "game_id": self.game_id,
                        "player_id": player.player_id,
                        "player_name": player.alias,
                        "achievementType": "Loser",
                        "achievementDescription": "Lose for the first time.",
                        "messageType": "ACHIEVEMENT_ACQUIRED",
                        "timestamp": datetime.now().timestamp()
                    }
                )

            return True

        if self.clicks >= 9:
            self.tie = True

            # RabbitMQ event - game ended
            if self.mq:
                self.mq.publish(
                    routing_key="game.ended",
                    payload={
                        "game_id": self.game_id,
                        "board": self.board,
                        "winner": self.winner,
                        "tie": self.tie
                    }
                )

            # RabbitMQ event - achievement Tie (two achievements for both players)
            if self.mq:
                self.mq.publish(
                    routing_key="achievement.acquired",
                    payload={
                        "game_id": self.game_id,
                        "player_id": self.main_player.player_id,
                        "player_name": self.main_player.alias,
                        "achievementType": "Tie",
                        "achievementDescription": "Get a Tie for the first time.",
                        "messageType": "ACHIEVEMENT_ACQUIRED",
                        "timestamp": datetime.now().timestamp()
                    }
                )

            if self.mq and self.vs_cpu == False:
                self.mq.publish(
                    routing_key="achievement.acquired",
                    payload={
                        "game_id": self.game_id,
                        "player_id": self.challenger.player_id,
                        "player_name": self.challenger.alias,
                        "achievementType": "Tie",
                        "achievementDescription": "Get a Tie for the first time.",
                        "messageType": "ACHIEVEMENT_ACQUIRED",
                        "timestamp": datetime.now().timestamp()
                    }
                )

            return True

        return False
