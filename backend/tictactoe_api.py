from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import random
import uvicorn
import math
from typing import Optional
from uuid import uuid4
from datetime import datetime, timedelta, timezone

from database import get_session, GameDB, MoveDB

app = FastAPI(title="Tic Tac Toe API")

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or "*" for all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ======== MODELS ========

class Move(BaseModel):
    game_id: str
    row: int
    col: int

class GameState(BaseModel):
    game_id: str
    board: list[list[str]]
    current_player: str
    winner: str | None
    tie: bool

class StartGameRequest(BaseModel):
    vs_cpu: bool = True
    player_mark: str = "X"
    cpu_skill: str = "medium"

# ======== MCTS (TicTacToe) ========

def other_player(mark: str) -> str:
    return "O" if mark == "X" else "X"

def legal_moves(board):
    return [(r, c) for r in range(3) for c in range(3) if board[r][c] == " "]

def winner_on_board(board) -> str | None:
    lines = [
        [(0,0),(0,1),(0,2)],[(1,0),(1,1),(1,2)],[(2,0),(2,1),(2,2)],
        [(0,0),(1,0),(2,0)],[(0,1),(1,1),(2,1)],[(0,2),(1,2),(2,2)],
        [(0,0),(1,1),(2,2)],[(0,2),(1,1),(2,0)]
    ]
    for line in lines:
        a,b,c = line
        v1 = board[a[0]][a[1]]
        if v1 != " " and v1 == board[b[0]][b[1]] == board[c[0]][c[1]]:
            return v1
    return None

def terminal(board):
    w = winner_on_board(board)
    if w:
        return True, w, False
    if not legal_moves(board):
        return True, None, True
    return False, None, False

def apply_move(board, move, mark):
    r, c = move
    nb = [row[:] for row in board]
    nb[r][c] = mark
    return nb

class MCTSNode:
    def __init__(self, board, to_move: str, parent=None, move=None):
        self.board = board
        self.to_move = to_move
        self.parent = parent
        self.move = move
        self.children: list[MCTSNode] = []
        self.untried = legal_moves(board)
        self.visits = 0
        self.wins = 0.0  # count 1 for win, 0.5 for draw, 0 for loss (from parent perspective)

    def uct_select(self, c=math.sqrt(2.0)):
        # Upper Confidence bound for Trees
        return max(
            self.children,
            key=lambda n: (n.wins / (n.visits + 1e-9)) + c * math.sqrt(math.log(self.visits + 1) / (n.visits + 1e-9))
        )

    def expand(self):
        move = self.untried.pop()
        child_board = apply_move(self.board, move, self.to_move)
        child = MCTSNode(child_board, other_player(self.to_move), parent=self, move=move)
        self.children.append(child)
        return child

    def backprop(self, result_for_parent: float):
        node = self
        val = result_for_parent
        while node is not None:
            node.visits += 1
            node.wins += val
            # flip perspective each level up the tree
            val = 1.0 - val
            node = node.parent

def rollout_policy(board, to_move: str):
    # uniform random playout
    moves = legal_moves(board)
    if not moves:
        return None
    return random.choice(moves)

def simulate(board, to_move: str, target_mark: str):
    # return result from target_mark perspective: 1 win, 0.5 draw, 0 loss
    b = [row[:] for row in board]
    tm = to_move
    while True:
        done, w, is_tie = terminal(b)
        if done:
            if is_tie:
                return 0.5
            return 1.0 if w == target_mark else 0.0
        m = rollout_policy(b, tm)
        b = apply_move(b, m, tm)
        tm = other_player(tm)

def mcts_search(board, to_move: str, simulations: int) -> tuple[int,int]:
    root = MCTSNode([row[:] for row in board], to_move)
    for _ in range(simulations):
        node = root
        # Selection
        while not node.untried and node.children:
            node = node.uct_select()
        # Expansion
        done, _, _ = terminal(node.board)
        if node.untried and not done:
            node = node.expand()
        # Simulation
        result = simulate(node.board, node.to_move, target_mark=other_player(node.to_move))
        # Backpropagation (result is from parent-to-move perspective)
        node.backprop(result)
    # pick the child with most visits
    if not root.children:
        # no moves, return anything valid
        moves = legal_moves(board)
        return random.choice(moves) if moves else (0, 0)
    best = max(root.children, key=lambda n: n.visits)
    return best.move


# ======== PLAYER CLASSES ========

class Player:
    def __init__(self, mark: str, alias: str = ""):
        self.mark = mark
        self.alias = alias
        self.type = "player"

    def place_mark(self, board, row, col):
        if board[row][col] != " ":
            return False
        board[row][col] = self.mark
        return True

class Computer(Player):
    def __init__(self, mark: str, skill = "medium", simulations: Optional[int] = None):
        super().__init__(mark, alias="cpu")
        self.type = "computer"
        skill_map = {
            "easy": 200,
            "medium": 1000,
            "hard": 4000
        }
        self.simulations = simulations if simulations is not None else skill_map.get(skill, 1000)

    def apply_logic(self, board, _main_mark_unused=None):
        # Use MCTS to pick the move
        return mcts_search(board, self.mark, simulations=self.simulations)


# ======== GAME CLASS ========

class Game:
    def __init__(self, vs_cpu=True, player_mark="O", cpu_skill="medium"):
        self.board = [[" "] * 3 for _ in range(3)]
        self.clicks = 0
        self.winner = None
        self.tie = False
        self.vs_cpu = vs_cpu

        # assign marks
        if vs_cpu:
            self.main_player = Player(player_mark, alias="human")
            cpu_mark = "O" if player_mark.upper() == "X" else "X"
            self.challenger = Computer(cpu_mark, skill=cpu_skill)
        else:
            self.main_player = Player("X", alias="player1")
            self.challenger = Player("O", alias="player2")

        # X always starts
        self.current_player = self.main_player if self.main_player.mark.upper() == "X" else self.challenger

        if self.current_player.type == "computer":
            r, c = self.current_player.apply_logic(self.board)
            self.current_player.place_mark(self.board, r, c)
            self.clicks += 1
            self.swap_turn()

    def swap_turn(self):
        self.current_player = self.challenger if self.current_player == self.main_player else self.main_player

    def check_game(self):
        w = winner_on_board(self.board)
        if w:
            self.winner = w
            return True
        if self.clicks >= 9:
            self.tie = True
            return True
        return False

    def get_state(self, game_id: str):
        return {
            "game_id": game_id,
            "board": self.board,
            "current_player": self.current_player.mark,
            "winner": self.winner,
            "tie": self.tie
        }
# ========= database helpesr ===========

def serialize_state(game: Game) -> dict:
    """ json-serializable snapchot of current game state"""
    return {
        "board": game.board,
        "current_player": game.current_player.mark,
        "winner": game.winner,
        "tie": game.tie,
        "vs_cpu": game.vs_cpu
    }

def create_game_in_db(game_id: str, game: Game):
    """insert row into games when a game starts"""
    session = get_session()
    try:
        if game.vs_cpu:
            if game.main_player.mark.upper() == "X":
                player_x_type = "human"
                player_x_type = "computer"
                player_x_skill = None
                player_o_skill = getattr(game.challenger,"simulations", None)
            else:
                player_x_type = "computer"
                player_o_type = "human"
                player_x_skill = getattr(game.challenger,"simulations", None)
                player_o_skill = None
        else:
            player_x_type = "human"
            player_o_type = "human"
            player_x_skill = None
            player_o_skill = None

        db_game = GameDB(
            game_id=game_id,
            player_x_type=player_x_type,
            player_o_type=player_o_type,
            player_x_skill=player_x_skill,
            player_o_skill=player_o_skill,
            started_at=datetime.now(timezone.utc),
            finished_at=None,
            result=None,
            total_moves=0
        )
        session.add(db_game)
        session.commit()
    finally:
        session.close()

def safe_move_to_db(
    game_id:str,
    move_number:int,
    player_mark:str,
    player_type:str,
    ai_skill:str | None,
    row:int,
    col:int,
    state_before:dict,
    state_after:dict,
    legal_actions:list[tuple[[int], [int]]] | None,
    evaluation_value:float | None = None,
    ):
    session = get_session()
    try:
       db_move = MoveDB(
       game_id=game_id,
       move_number=move_number,
       player_mark=player_mark,
       player_type=player_type,
        ai_skill=ai_skill,
        row=row,
           col=col,
           state_before=state_before,
           state_after=state_after,
           legal_actions=legal_actions,
           evaluation_value=evaluation_value
    )
       session.add(db_move)
       session.commit()
    finally:
        session.close()

def finish_game_in_db(game_id: str, result: str | None, total_moves: int):
    session = get_session()
    try:
        db_game = session.get(GameDB, game_id)
        if db_game:
            db_game.finished_at= datetime.utcnow()
            db_game.result= result if result is not None else "draw"
            db_game.total_moves = total_moves
            session.commit()
    finally:
        session.close()

# ======== GLOBAL GAME INSTANCE ========

games: dict[str, tuple[Game, datetime]] = {}

def cleanup_old_games():
    now = datetime.utcnow()
    expired = [gid for gid, (_, ts) in games.items() if now - ts > timedelta(minutes=5)]
    for gid in expired:
        del games[gid]

# ======== API ROUTES ========

@app.post("/start", response_model=GameState)
def start_game(req: StartGameRequest):
    cleanup_old_games()

    if req.player_mark.upper() not in ["X", "O"]:
        raise HTTPException(status_code=400, detail="Mark must be X or O")

    game_id = str(uuid4())
    game = Game(
        vs_cpu=req.vs_cpu,
        player_mark=req.player_mark.upper(),
        cpu_skill=req.cpu_skill
    )

    games[game_id] = (game, datetime.utcnow())

    game, created_at = games[game_id]
    create_game_in_db(game_id, game)

    return game.get_state(game_id)

@app.get("/state", response_model=GameState)
def get_state(game_id: str):
    if game_id not in games:
        raise HTTPException(404, "Game not found")

    game, created_at = games[game_id]
    return game.get_state(game_id)

@app.post("/move", response_model=GameState)
def make_move(move: Move):
    if move.game_id not in games:
        raise HTTPException(404, "Game not found")

    game, created_at = games[move.game_id]

    r, c = move.row, move.col

    if not (0 <= r <= 2 and 0 <= c <= 2):
        raise HTTPException(status_code=400, detail="Row and col must be 0,1,2")

    if game.current_player.type == "computer":
        raise HTTPException(status_code=400, detail="It's not the human's turn")

    #humand move
    state_before=serialize_state(game)
    legal_before=legal_moves(game.board)
    move_number=game.clicks +1

    if not game.current_player.place_mark(game.board, r, c):
        raise HTTPException(status_code=400, detail="Cell already taken")

    game.clicks += 1
    state_after = serialize_state(game)

    #safe human move
    safe_move_to_db(
        game_id=move.game_id,
        move_number=move_number,
        player_mark=game.current_player.mark,
        player_type="human",
        ai_skill=None,
        row=r,
        col=c,
        state_before=state_before,
        state_after=state_after,
        legal_actions=legal_before
    )

    if game.check_game():
        finish_game_in_db(move.game_id, result=game.winner, total_moves=game.clicks)
        result_state=game.get_state(move.game_id)
        del games[move.game_id]
        return result_state

    # switch to next player
    game.swap_turn()

    # CPU move if vs CPU and it's CPU's turn
    if game.vs_cpu and game.current_player.type == "computer":
        state_before_cpu=serialize_state(game)
        legal_before_cpu=legal_moves(game.board)
        move_number_cpu=game.clicks +1

        r_cpu, c_cpu = game.challenger.apply_logic(game.board)
        game.challenger.place_mark(game.board, r_cpu, c_cpu)
        game.clicks += 1
        state_after_cpu = serialize_state(game)

        ai_skill_str = str(game.challenger.simulations)

        safe_move_to_db(
            game_id=move.game_id,
            move_number=move_number_cpu,
            player_mark=game.challenger.mark,
            player_type="computer",
            ai_skill=ai_skill_str,
            row=r_cpu,
            col=c_cpu,
            state_before=state_before_cpu,
            state_after=state_after_cpu,
            legal_actions=legal_before_cpu
        )

        if game.check_game():
            finish_game_in_db(move.game_id, result=game.winner, total_moves=game.clicks)
            result_state=game.get_state(move.game_id)
            del games[move.game_id]
            return result_state

        game.swap_turn()

    state = game.get_state(move.game_id)

    # delete the game if finished
    if state["winner"] or state["tie"]:
        finish_game_in_db(move.game_id, result=state["winner"], total_moves=game.clicks)
        del games[move.game_id]

    return state

# this for testing without docker
if __name__ == "__main__":
    uvicorn.run("__main__:app", host="127.0.0.1", port=8000, reload=True)