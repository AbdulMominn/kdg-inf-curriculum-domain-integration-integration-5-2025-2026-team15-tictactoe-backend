# TicTacToe

A simple Tic-Tac-Toe game with a basic AI.

## AI Logic
The AI follows this decision order:

1. Block if the user is about to win
2. Win if there is a possible winning row
3. Otherwise make a random move

---

## Documentation

### Used libraries
- FastAPI - REST controller endpoints  
- Uvicorn - runs the API server  
- Pydantic - JSON schema definitions  

---

## JSON Structures

### Move
Represents the data needed to make a move.

```
{
  "row": (int),
  "col": (int)
}
```

### GameState
Represents the state returned by the API.

```
{
  "board": (list[list[str]], e.g. [[" ", " ", " "], [" ", " ", " "], [" ", " ", " "]] ),
  "current_player": (str (X or O)),
  "winner": (str (X or O) |None),
  "tie": (boolean)
}
```

---

## Classes

### Player
General player information.

Variables:
- mark: (str (X or O))  
- alias: (str = "") 
- type: (str = "player") 

Methods:
- place_mark(board, row, col) - places the mark on the map (x or o) = makes a move

---

### Computer (extends Player)
Represents the AI opponent.

Variables:
- mark: (str (X or O))  
- alias: (str = "cpu")  
- type: (str = "computer")  

Methods:
- apply_logic(board, opponent_mark) - applies the logic for the AI move (defensive, offensive, or random)
- find_block_or_win(board, mark) - finds if there is any possible defence or offence move

---

### Game
Represents a single game instance.

Variables:
- board: (list[list[str]])
- clicks: (int) - how many moves were made  
- winner: (str (X or O) |None)  
- tie: (bool)  
- vs_cpu: (bool) - if playing against AI  
- main_player: (Player)  
- challenger: (Player|Computer)  
- current_player: (Player|Computer)  

Methods:
- swap_turn() - swaps turns between the players
- check_game() - checks if the game was won or ended in a draw
- get_state() - returns the current state of the game (board; current player; winner; tie)

---

# API Routes

## POST /start
Starts a new game.

Parameters:
- vs_cpu: boolean  
- player_mark: X or O - is ignored if the player plays against another player, but still needs to be specified in the request

---

## GET /state
Returns the current game state.

---

## POST /move
Submit a player move.

Required JSON:
```
{
  "row": 0,
  "col": 1
}
```

Row and column must be 0, 1, or 2.

---

## Prompt Log:
https://drive.google.com/file/d/1pkKrMoL7M6yeSPMR-nAthxch6mBuNGGK/view?usp=sharing