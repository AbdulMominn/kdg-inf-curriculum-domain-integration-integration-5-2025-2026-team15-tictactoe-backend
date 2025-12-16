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

## Other Events

### Exchange: gameExchange

#### Start Game
#### Routing key: game.started

```
{
"game_id": "fb2bb31b-29fb-49be-ac1b-41b523e8b02f", 
"vs_cpu": true, 
"player_mark": "X", 
"current_mark": "X", 
"cpu_skill": "easy", 
"X_player_id": null, 
"X_player_name": null, 
"O_player_id": null, 
"O_player_name": null, 
"started_at": 1765888624.771047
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