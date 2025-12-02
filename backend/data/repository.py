# backend/data/repository.py
from typing import Dict, Optional
from uuid import uuid4
from backend.services.game_service import GameService

class GameRepository:
    def __init__(self):
        self._games: Dict[str, GameService] = {}

    def create(self, game_id: Optional[str], vs_cpu: bool, player_mark: str, cpu_skill: str) -> GameService:
        gid = game_id or str(uuid4())
        svc = GameService(game_id=gid)  # Pass the game_id to constructor
        svc.new_game(vs_cpu, player_mark, cpu_skill)
        self.put(gid, svc)
        return svc

    def put(self, game_id: str, service: GameService) -> None:
        self._games[game_id] = service

    def get(self, game_id: str) -> GameService | None:
        return self._games.get(game_id)

    def delete(self, game_id: str):
        self._games.pop(game_id, None)
