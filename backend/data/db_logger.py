import psycopg2
from psycopg2.extras import Json
from typing import Optional, List, Union
import os


class DatabaseLogger:
    def __init__(self):
        is_docker = os.path.exists('/.dockerenv')

        if is_docker:
            # Inside Docker container
            host = os.getenv("POSTGRES_HOST", "postgres")
            port = os.getenv("POSTGRES_PORT", "5432")
        else:
            # Local development
            host = os.getenv("POSTGRES_HOST", "localhost")
            port = os.getenv("POSTGRES_PORT", "5434")

        self.conn = psycopg2.connect(
            host=host,
            port=int(port),
            database=os.getenv("POSTGRES_DB", "tictactoe"),
            user=os.getenv("POSTGRES_USER", "spring"),
            password=os.getenv("POSTGRES_PASSWORD", "spring")
        )
        self.conn.autocommit = True

    def log_game_start(self, game_id: str, mode: str, cpu_skill: Optional[Union[str, dict]], started_at, cpu_player_mark: Optional[str] = None):
        """
        Accepts:
         - cpu_skill = 'medium' (legacy single skill => store as X)
         - cpu_skill = {'X': 'medium', 'O': 'hard'} (new per-player)
         - None
        Inserts into cpu_x_skill and cpu_o_skill.
        """
        cpu_x = None
        cpu_o = None

        if isinstance(cpu_skill, dict):
            cpu_x = cpu_skill.get('X')
            cpu_o = cpu_skill.get('O')
        elif isinstance(cpu_skill, str):
            # If caller tells which mark the CPU is, store in the correct column.
            if cpu_player_mark == 'O':
                cpu_o = cpu_skill
            else:
                # default to X for backward compatibility
                cpu_x = cpu_skill

        with self.conn.cursor() as cur:
            cur.execute("""
                    INSERT INTO games (game_id, mode, cpu_x_skill, cpu_o_skill, started_at, game_status)
                    VALUES (%s, %s, %s, %s, %s, 'in_progress')
                """, (game_id, mode, cpu_x, cpu_o, started_at))

    def log_move(self, game_id: str, move_number: int, player_mark: str,
                 player_type: str, row: int, col: int, board_before: List,
                 board_after: List, time_taken_ms: int):
        with self.conn.cursor() as cur:
            cur.execute("""
                INSERT INTO game_moves
                (game_id, move_number, player_mark, player_type, row_position,
                 col_position, board_state_before, board_state_after, time_taken_ms)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (game_id, move_number, player_mark, player_type, row, col,
                  Json(board_before), Json(board_after), time_taken_ms))

            # Also log state snapshot
            self._log_game_state(game_id, move_number, board_after, player_mark)

    def _log_game_state(self, game_id: str, move_number: int, board: List, current_player: str):
        x_count = sum(row.count('X') for row in board)
        o_count = sum(row.count('O') for row in board)
        empty_count = sum(row.count(' ') for row in board)
        center_occupied = board[1][1] != ' '
        corners = [board[0][0], board[0][2], board[2][0], board[2][2]]
        corners_occupied = sum(1 for c in corners if c != ' ')

        with self.conn.cursor() as cur:
            cur.execute("""
                INSERT INTO game_states
                (game_id, move_number, board_state, current_player, x_piece_count,
                 o_piece_count, empty_cell_count, center_occupied, corners_occupied)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (game_id, move_number, Json(board), current_player, x_count,
                  o_count, empty_count, center_occupied, corners_occupied))

    def log_game_end(self, game_id: str, winner: Optional[str], is_tie: bool,
                     total_moves: int, duration_seconds: int, ended_at):
        with self.conn.cursor() as cur:
            cur.execute("""
                UPDATE games
                SET winner = %s, is_tie = %s, total_moves = %s,
                    duration_seconds = %s, ended_at = %s, game_status = 'completed'
                WHERE game_id = %s
            """, (winner, is_tie, total_moves, duration_seconds, ended_at, game_id))

    def update_move_outcomes(self, game_id: str, winner: Optional[str], is_tie: bool):
        """Retroactively update all moves with game outcome"""
        with self.conn.cursor() as cur:
            # Update game_moves
            cur.execute("""
                UPDATE game_moves
                SET resulted_in_win = (player_mark = %s),
                    resulted_in_loss = (player_mark != %s AND %s IS NOT NULL),
                    resulted_in_tie = %s,
                    moves_until_game_end = (
                        SELECT COUNT(*) FROM game_moves gm2
                        WHERE gm2.game_id = game_moves.game_id
                        AND gm2.move_number >= game_moves.move_number
                    )
                WHERE game_id = %s
            """, (winner, winner, winner, is_tie, game_id))

            # Update game_states with final outcomes
            cur.execute("""
                UPDATE game_states
                SET final_winner = %s, is_final_tie = %s
                WHERE game_id = %s
            """, (winner, is_tie, game_id))

    def log_move_with_ml_metadata(
            self, game_id: str, move_number: int, player_mark: str,
            player_type: str, row: int, col: int, board_before: List,
            board_after: List, time_taken_ms: int,
            skill_level: Optional[str] = None, epsilon: Optional[float] = None,
            agent_simulations: Optional[int] = None,
            agent_policy: Optional[List] = None,
            best_move_row: Optional[int] = None,
            best_move_col: Optional[int] = None,
            best_visits: Optional[int] = None,
            best_q_value: Optional[float] = None,
            best_policy: Optional[List] = None
    ):
        """Log move with additional ML training metadata"""
        # First log the standard move
        self.log_move(
            game_id, move_number, player_mark, player_type,
            row, col, board_before, board_after, time_taken_ms
        )

        # Store ML-specific metadata only if provided
        if skill_level is not None:
            with self.conn.cursor() as cur:
                agent_pol = Json(agent_policy) if (agent_policy and len(agent_policy) > 0) else None
                best_pol = Json(best_policy) if (best_policy and len(best_policy) > 0) else None
                cur.execute("""
                    INSERT INTO ml_training_metadata
                    (game_id, move_number, skill_level, epsilon, agent_simulations,
                     agent_policy, best_move_row, best_move_col, best_visits,
                     best_q_value, best_policy)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    game_id, move_number, skill_level, epsilon, agent_simulations,
                    agent_pol, best_move_row, best_move_col,
                    best_visits, best_q_value, best_pol
                ))

    def close(self):
        if self.conn:
            self.conn.close()
