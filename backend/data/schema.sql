-- Game metadata and lifecycle
CREATE TABLE games (
    game_id UUID PRIMARY KEY,
    mode VARCHAR(20) NOT NULL CHECK (mode IN ('vs_cpu', 'vs_human')),
    cpu_x_skill VARCHAR(20) CHECK (cpu_x_skill IN ('easy', 'medium', 'hard')),
    cpu_o_skill VARCHAR(20) CHECK (cpu_o_skill IN ('easy', 'medium', 'hard')),
    started_at TIMESTAMP NOT NULL DEFAULT NOW(),
    ended_at TIMESTAMP,
    winner VARCHAR(1) CHECK (winner IN ('X', 'O')),
    is_tie BOOLEAN DEFAULT FALSE,
    total_moves INTEGER DEFAULT 0,
    duration_seconds INTEGER,
    game_status VARCHAR(20) DEFAULT 'in_progress' CHECK (game_status IN ('in_progress', 'completed', 'abandoned'))
);

-- Player information
CREATE TABLE players (
    player_id SERIAL PRIMARY KEY,
    player_type VARCHAR(20) NOT NULL CHECK (player_type IN ('human', 'computer')),
    mark CHAR(1) NOT NULL CHECK (mark IN ('X', 'O')),
    alias VARCHAR(50),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Link players to games
CREATE TABLE game_players (
    game_id UUID REFERENCES games(game_id) ON DELETE CASCADE,
    player_id INTEGER REFERENCES players(player_id),
    role VARCHAR(20) CHECK (role IN ('main_player', 'challenger')),
    PRIMARY KEY (game_id, player_id)
);

-- Core training data: each move with full state context
CREATE TABLE game_moves (
    move_id SERIAL PRIMARY KEY,
    game_id UUID REFERENCES games(game_id) ON DELETE CASCADE,
    move_number INTEGER NOT NULL,
    player_mark CHAR(1) NOT NULL,
    player_type VARCHAR(20) NOT NULL,
    row_position INTEGER NOT NULL CHECK (row_position BETWEEN 0 AND 2),
    col_position INTEGER NOT NULL CHECK (col_position BETWEEN 0 AND 2),

    -- Board state BEFORE this move (JSON for flexibility)
    board_state_before JSONB NOT NULL,

    -- Board state AFTER this move
    board_state_after JSONB NOT NULL,

    -- Move metadata
    move_timestamp TIMESTAMP DEFAULT NOW(),
    time_taken_ms INTEGER,

    -- Outcome features (filled retroactively after game ends)
    resulted_in_win BOOLEAN,
    resulted_in_loss BOOLEAN,
    resulted_in_tie BOOLEAN,
    moves_until_game_end INTEGER,

    -- Constraints
    UNIQUE (game_id, move_number)
);

-- Game state snapshots for win-probability modeling
CREATE TABLE game_states (
    state_id SERIAL PRIMARY KEY,
    game_id UUID REFERENCES games(game_id) ON DELETE CASCADE,
    move_number INTEGER NOT NULL,
    board_state JSONB NOT NULL,
    current_player CHAR(1) NOT NULL,

    -- Features for ML
    x_piece_count INTEGER NOT NULL,
    o_piece_count INTEGER NOT NULL,
    empty_cell_count INTEGER NOT NULL,
    x_two_in_row_count INTEGER DEFAULT 0,
    o_two_in_row_count INTEGER DEFAULT 0,
    center_occupied BOOLEAN,
    corners_occupied INTEGER DEFAULT 0,

    -- Target variables (filled after game ends)
    final_winner CHAR(1),
    is_final_tie BOOLEAN,
    x_win_probability FLOAT,
    o_win_probability FLOAT,

    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE (game_id, move_number)
);

-- Model predictions (for evaluation and analysis)
CREATE TABLE model_predictions (
    prediction_id SERIAL PRIMARY KEY,
    model_name VARCHAR(100) NOT NULL,
    model_version VARCHAR(50) NOT NULL,
    game_id UUID REFERENCES games(game_id),
    move_number INTEGER,

    -- For policy model
    predicted_move JSONB, -- {row: int, col: int}
    actual_move JSONB,
    policy_confidence FLOAT,

    -- For win-probability model
    predicted_x_win_prob FLOAT,
    predicted_o_win_prob FLOAT,
    predicted_tie_prob FLOAT,
    actual_outcome VARCHAR(10),

    prediction_timestamp TIMESTAMP DEFAULT NOW()
);

-- MLflow experiment tracking integration
CREATE TABLE ml_experiments (
    experiment_id SERIAL PRIMARY KEY,
    mlflow_experiment_id VARCHAR(100) UNIQUE NOT NULL,
    experiment_name VARCHAR(200) NOT NULL,
    model_type VARCHAR(50) NOT NULL CHECK (model_type IN ('policy', 'win_probability', 'other')),
    description TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE ml_runs (
    run_id SERIAL PRIMARY KEY,
    mlflow_run_id VARCHAR(100) UNIQUE NOT NULL,
    experiment_id INTEGER REFERENCES ml_experiments(experiment_id),
    model_version VARCHAR(50),

    -- Hyperparameters (stored as JSONB for flexibility)
    hyperparameters JSONB,

    -- Metrics
    train_accuracy FLOAT,
    val_accuracy FLOAT,
    test_accuracy FLOAT,
    train_loss FLOAT,
    val_loss FLOAT,

    -- Training metadata
    training_samples INTEGER,
    validation_samples INTEGER,
    epochs INTEGER,
    training_duration_seconds INTEGER,

    status VARCHAR(20) DEFAULT 'running' CHECK (status IN ('running', 'completed', 'failed')),
    started_at TIMESTAMP DEFAULT NOW(),
    completed_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS ml_training_metadata (
    metadata_id SERIAL PRIMARY KEY,
    game_id UUID NOT NULL,
    move_number INTEGER NOT NULL,

    -- Self-play configuration
    skill_level VARCHAR(20),
    epsilon FLOAT,

    -- Agent's actual choice
    agent_simulations INTEGER,
    agent_policy JSONB,

    -- Strong evaluator's recommendation
    best_move_row INTEGER,
    best_move_col INTEGER,
    best_visits INTEGER,
    best_q_value FLOAT,
    best_policy JSONB,

    created_at TIMESTAMP DEFAULT NOW(),

    FOREIGN KEY (game_id, move_number)
        REFERENCES game_moves(game_id, move_number) ON DELETE CASCADE
);


-- Indexes for ML queries
CREATE INDEX idx_game_moves_game_id ON game_moves(game_id);
CREATE INDEX idx_game_moves_player_type ON game_moves(player_type);
CREATE INDEX idx_game_states_game_id ON game_states(game_id);
CREATE INDEX idx_games_ended_at ON games(ended_at) WHERE ended_at IS NOT NULL;
CREATE INDEX idx_games_status ON games(game_status);
CREATE INDEX idx_model_predictions_model ON model_predictions(model_name, model_version);
CREATE INDEX idx_game_moves_board_state_before ON game_moves USING GIN (board_state_before);
CREATE INDEX idx_ml_metadata_game ON ml_training_metadata(game_id);
CREATE INDEX idx_ml_metadata_skill ON ml_training_metadata(skill_level);
