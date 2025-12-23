from typing import Optional, TYPE_CHECKING
from uuid import uuid4
from backend.data.db_logger import DatabaseLogger
import os

if TYPE_CHECKING:
    from backend.services.game_service import GameService


class GameRepository:
    def __init__(self):
        self._games: dict[str, "GameService"] = {}

        # Initialize database logger if env vars are set
        self.db_logger = None
        if os.getenv("POSTGRES_HOST"):
            try:
                self.db_logger = DatabaseLogger()
            except Exception as e:
                print(f"Warning: Could not initialize database logger: {e}")

    def create(self, game_id: Optional[str], vs_cpu: bool, player_mark: str, cpu_skill: str,
               online_pick: str,
               player_id: str | None, player_name: str | None,
               opponent_id: str | None, opponent_name: str | None) -> "GameService":
        from backend.services.game_service import GameService  # Import here to break circular dependency

        if online_pick != "local" and online_pick != "online":
            online_pick = "local"

        gid = game_id or str(uuid4())
        svc = GameService(game_id=gid, db_logger=self.db_logger)
        svc.new_game(vs_cpu, player_mark, cpu_skill, online_pick, player_id, player_name, opponent_id, opponent_name)
        self.put(gid, svc)
        return svc

    def put(self, game_id: str, service: "GameService") -> None:
        self._games[game_id] = service

    def get(self, game_id: str) -> Optional["GameService"]:
        return self._games.get(game_id)

    def delete(self, game_id: str) -> None:
        self._games.pop(game_id, None)
