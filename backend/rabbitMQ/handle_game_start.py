from backend.api.schemas import StartGameRequest
from backend.data import _repo

def handle_game_start(payload: dict):
    try:
        # Build request model (validates + applies defaults)
        req = StartGameRequest(**payload)

        svc = _repo.create(
            game_id=req.game_id,
            vs_cpu=req.vs_cpu,
            player_mark=req.player_mark,
            cpu_skill=req.cpu_skill,
            online_pick=req.online_pick,
            player_id=req.X_player_id or None,
            player_name=req.X_player_name or None,
            opponent_id=req.O_player_id or None,
            opponent_name=req.O_player_name or None
        )

        print(f"[✓] Game {req.game_id} started")

    except Exception as e:
        print(f"[✗] Failed to start game: {e}")