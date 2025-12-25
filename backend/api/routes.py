from fastapi import APIRouter, HTTPException, Body, Request
from backend.api.schemas import StartGameRequest, Move, GameState
from backend.data import _repo

router = APIRouter()


@router.post("/start", response_model=GameState)
async def start(request: Request):
    try:
        payload = await request.json()
    except Exception:
        payload = {}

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

    return svc.state()

@router.get("/state/{game_id}", response_model=GameState)
def state(game_id: str):
    svc = _repo.get(game_id)
    if not svc:
        raise HTTPException(status_code=404, detail="Game not found")
    return svc.state()


@router.post("/move", response_model=GameState)
async def move(request: Request):
    try:
        payload = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON")

    # Validate manually to catch type errors
    try:
        mv = Move(**payload)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid move data: {str(e)}")

    svc = _repo.get(mv.game_id)
    if not svc:
        raise HTTPException(status_code=404, detail="Game not found")
    try:
        svc.human_move(mv.row, mv.col)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return svc.state()

