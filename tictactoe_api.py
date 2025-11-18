from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import random

app = FastAPI(title="Tic Tac Toe API")

# ======== MODELS ========

class Move(BaseModel):
    row: int
    col: int

class GameState(BaseModel):
    board: list[list[str]]
    current_player: str
    winner: str | None
    tie: bool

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
    def __init__(self, mark: str):
        super().__init__(mark, alias="cpu")
        self.type = "computer"

    def apply_logic(self, board, main_mark):
        # Defensive: block if human has 2 in a row
        move = self.find_block_or_win(board, main_mark)
        if move:
            return move
        # Offensive: win if possible
        move = self.find_block_or_win(board, self.mark)
        if move:
            return move
        # Random move
        empty = [(r, c) for r in range(3) for c in range(3) if board[r][c] == " "]
        return random.choice(empty)

    def find_block_or_win(self, board, mark):
        lines = [
            # rows
            [(0,0),(0,1),(0,2)],[(1,0),(1,1),(1,2)],[(2,0),(2,1),(2,2)],
            # cols
            [(0,0),(1,0),(2,0)],[(0,1),(1,1),(2,1)],[(0,2),(1,2),(2,2)],
            # diagonals
            [(0,0),(1,1),(2,2)],[(0,2),(1,1),(2,0)]
        ]
        for line in lines:
            values = [board[r][c] for r,c in line]
            if values.count(mark) == 2 and values.count(" ") == 1:
                return line[values.index(" ")]
        return None

# ======== GAME CLASS ========

class Game:
    def __init__(self, vs_cpu=True, player_mark="X"):
        self.board = [[" "] * 3 for _ in range(3)]
        self.clicks = 0
        self.winner = None
        self.tie = False
        self.vs_cpu = vs_cpu

        # assign marks
        if vs_cpu:
            self.main_player = Player(player_mark, alias="human")
            cpu_mark = "O" if player_mark.upper() == "X" else "X"
            self.challenger = Computer(cpu_mark)
        else:
            self.main_player = Player("X", alias="player1")
            self.challenger = Player("O", alias="player2")

        # X always starts
        self.current_player = self.main_player if self.main_player.mark.upper() == "X" else self.challenger

    def swap_turn(self):
        self.current_player = self.challenger if self.current_player == self.main_player else self.main_player

    def check_game(self):
        lines = [
            # rows
            [(0,0),(0,1),(0,2)],[(1,0),(1,1),(1,2)],[(2,0),(2,1),(2,2)],
            # cols
            [(0,0),(1,0),(2,0)],[(0,1),(1,1),(2,1)],[(0,2),(1,2),(2,2)],
            # diagonals
            [(0,0),(1,1),(2,2)],[(0,2),(1,1),(2,0)]
        ]
        for line in lines:
            marks = {self.board[r][c] for r,c in line}
            if len(marks) == 1 and " " not in marks:
                self.winner = self.current_player.mark
                return True
        if self.clicks == 9:
            self.tie = True
            return True
        return False

    def get_state(self):
        return {
            "board": self.board,
            "current_player": self.current_player.mark,
            "winner": self.winner,
            "tie": self.tie
        }

# ======== GLOBAL GAME INSTANCE ========

game: Game | None = None

# ======== API ROUTES ========

@app.post("/start", response_model=GameState)
def start_game(vs_cpu: bool = True, player_mark: str = "X"):
    global game
    if player_mark.upper() not in ["X","O"]:
        raise HTTPException(status_code=400, detail="Mark must be X or O")
    game = Game(vs_cpu=vs_cpu, player_mark=player_mark.upper())
    return game.get_state()

@app.get("/state", response_model=GameState)
def get_state():
    if not game:
        raise HTTPException(status_code=400, detail="No active game")
    return game.get_state()

@app.post("/move", response_model=GameState)
def make_move(move: Move):
    global game
    if not game:
        raise HTTPException(status_code=400, detail="No active game")
    r, c = move.row, move.col
    if not (0 <= r <= 2 and 0 <= c <= 2):
        raise HTTPException(status_code=400, detail="Row and col must be 0,1,2")
    if game.current_player.type == "computer":
        raise HTTPException(status_code=400, detail="It's not the human's turn")
    if not game.current_player.place_mark(game.board, r, c):
        raise HTTPException(status_code=400, detail="Cell already taken")
    game.clicks += 1
    if game.check_game():
        return game.get_state()
    # CPU move if vs CPU
    if game.vs_cpu:
        r, c = game.challenger.apply_logic(game.board, game.main_player.mark)
        game.challenger.place_mark(game.board, r, c)
        game.clicks += 1
        game.swap_turn()
        if game.check_game():
            return game.get_state()
    game.swap_turn()
    return game.get_state()

# this for testing without docker
#if __name__ == "__main__":
#    uvicorn.run("__main__:app", host="127.0.0.1", port=8000, reload=True)