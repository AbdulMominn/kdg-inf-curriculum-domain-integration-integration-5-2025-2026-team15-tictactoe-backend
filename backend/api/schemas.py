from pydantic import BaseModel
from uuid import uuid4
from typing import Literal
from pydantic import BaseModel, Field, ConfigDict, field_validator

class StartGameRequest(BaseModel):
    model_config = ConfigDict(extra='ignore')

    game_id: str | None = None
    vs_cpu: bool = True
    player_mark: str = Field(default='X') # If youre playing against cpu else doesnt matter
    cpu_skill: Literal['easy', 'medium', 'hard'] = 'easy'
    online_pick: str = "online" # local | online
    X_player_id: str | None = None
    X_player_name: str | None = None
    O_player_id: str | None = None
    O_player_name: str | None = None

    @field_validator('player_mark', mode='before')
    @classmethod
    def normalize_mark(cls, v):
        if v is None or v == '':
            return 'X'
        v = str(v).upper()
        if v not in ('X', 'O'):
            raise ValueError('Invalid mark')
        return v

class Move(BaseModel):
    game_id: str
    row: int
    col: int

    @field_validator('row', 'col', mode='before')
    @classmethod
    def coerce_int(cls, v):
        if isinstance(v, str):
            try:
                return int(v)
            except ValueError:
                raise ValueError(f"Invalid integer: {v}")
        return v

class GameState(BaseModel):
    game_id: str
    board: list[list[str]]
    current_player: str
    winner: str | None
    tie: bool
    X_player_id: str | None = None
    X_player_name: str | None = None
    O_player_id: str | None = None
    O_player_name: str | None = None
