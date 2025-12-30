# For all

### Exchange: gameExchange

### Type: topic

---

## Starting the game via event

### To start the game

#### Routing Key: game.start

#### Format:
```
{
  "game_id": "f9b8c1d2-3e4f-4a7b-9c2d-1e5f6a7b8c9d",  # uuid
  "vs_cpu": true,  # true/false - does the user play against the computer?
  "player_mark": "X",  # X/O - what mark does the user play for (unimportant if vs_cpu is false)
  "cpu_skill": "easy",  # easy/medium/hard
  "online_pick": "local"  # local/online - does the user play locally or with another person online (unimportant if vs_cpu is true)
  "X_player_id": "u1",  # uuid4 - Is not mandatory. Needed only for achievements.
  "X_player_name": "Alice",  # String - Is not mandatory. Will be used only in multiplayer.
  "O_player_id": "u2",
  "O_player_name": "Bob"
}
```

You can omit game id (just dont include it) and the random game_id will be generated

If the player is playing alone only include his id and name in the corresponding input (O_player_(id/name) or X_player(id/name)), the other player name/id you can omit.

### Receive response

#### Routing Key: game.started

#### Format:

```
{
"game_id": "27339405-f720-4177-99b2-6824ad073a4a", 
"vs_cpu": true, 
"player_mark": "X", 
"current_mark": "X", 
"cpu_skill": "easy", 
"X_player_id": "u1", 
"X_player_name": "Alice", 
"O_player_id": "u2", 
"O_player_name": "Bob", 
"started_at": 1766515641.709856, 
"url_x": "http://localhost:3000/tictactoe/?gameId=27339405-f720-4177-99b2-6824ad073a4a&vsCpu=True&userMark=X&onlinePick=online", 
"url_o": "http://localhost:3000/tictactoe/?gameId=27339405-f720-4177-99b2-6824ad073a4a&vsCpu=True&userMark=O&onlinePick=online"
}
```

Use the corresponding url for each user. If there is only one user use the url for his sign (O or X)

---

## Achievements

### Exchange: gameExchange

### Routing key: achievement.acquired

#### Lose
```
{
"game_id": "9740b024-74a7-438f-8e78-769433994d5f",
"player_id": null,
"player_name": "human",
"achievementType": "Loser",
"achievementDescription": "Lose for the first time.",
"messageType": "ACHIEVEMENT_ACQUIRED",
"timestamp": 1765887574.966151
}
```

#### Win
```
{
"game_id": "9740b024-74a7-438f-8e78-769433994d5f",
"player_id": null,
"player_name": "human",
"achievementType": "Winner",
"achievementDescription": "Win for the first time.",
"messageType": "ACHIEVEMENT_ACQUIRED",
"timestamp": 1765887574.966151
}
```

#### Tie
```
{
"game_id": "d57a53a2-da7e-4b06-a90b-96e03ed3ee48", 
"player_id": null, 
"player_name": "human", 
"achievementType": "Tie", 
"achievementDescription": "Get a Tie for the first time.", 
"messageType": "ACHIEVEMENT_ACQUIRED", 
"timestamp": 1765887599.902666
}
```

#### Play for X
```
{
"game_id": "bd75217d-6771-4ee2-9394-f853aa2e0fce",
"player_id": null,
"player_name": null,
"achievementType": "Play_For_X",
"achievementDescription": "Play for X for the first time.",
"messageType": "ACHIEVEMENT_ACQUIRED",
"timestamp": 1765887577.907609
}
```

#### Play for O
```
{
"game_id": "bd75217d-6771-4ee2-9394-f853aa2e0fce",
"player_id": null,
"player_name": null,
"achievementType": "Play_For_O",
"achievementDescription": "Play for O for the first time.",
"messageType": "ACHIEVEMENT_ACQUIRED",
"timestamp": 1765887577.907857
}
```

---

## Other Events

#### Start Game
#### Routing key: game.started

```
{
"game_id": "27339405-f720-4177-99b2-6824ad073a4a", 
"vs_cpu": true, 
"player_mark": "X", 
"current_mark": "X", 
"cpu_skill": "easy", 
"X_player_id": "u1", 
"X_player_name": "Alice", 
"O_player_id": "u2", 
"O_player_name": "Bob", 
"started_at": 1766515641.709856, 
"url_x": "http://localhost:3000/tictactoe/?gameId=27339405-f720-4177-99b2-6824ad073a4a&vsCpu=True&userMark=X&onlinePick=online", 
"url_o": "http://localhost:3000/tictactoe/?gameId=27339405-f720-4177-99b2-6824ad073a4a&vsCpu=True&userMark=O&onlinePick=online"
}
```

#### Move
#### Routing key: move.made

```
{
"game_id": "fb2bb31b-29fb-49be-ac1b-41b523e8b02f", 
"vs_cpu": true, 
"player_moved": "X", 
"move_row": 0, 
"move_col": 0, 
"timestamp": 1765888742.958358
}
```

#### Game End
#### Routing key: game.ended

```
{
"game_id": "99fa4239-f0f0-46c5-8694-d899b6317f33", 
"board": [["X", "X", " "], ["X", " ", " "], ["O", "O", "O"]], 
"winner": "O", 
"tie": false
}
```

#### GameRegisteredMessage
#### Routing key: game.registered

```
{
"registrationId": "ce5ede18-8ce9-45e5-8591-6d23ea9a283c", 
"frontendUrl": "http://localhost:3000/tictactoe", 
"pictureUrl": "https://drive.google.com/file/d/1U0N_E2jNrQ3zRK_u_AgTCcTgUyF98bUa/view?usp=sharing", 
"availableAchievements": 
[
{
"code": "Loser", 
"description": "Lose for the first time."
}, 
{
"code": "Winner", 
"description": "Win for the first time."
}, 
{
"code": "Tie", "description": 
"Get a Tie for the first time."
},
{
"code": "Play_For_X", 
"description": "Play for X for the first time."
}, 
{
"code": "Play_For_O", 
"description": "Play for O for the first time."
}
], 
"messageType": "GAME_REGISTERED", 
"timestamp": 1767066522.60638
}
```