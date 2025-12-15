import psycopg2
import pandas as pd
import os
from datetime import datetime


def export_to_parquet(output_path: str, version: str, num_games: int = None):
    """Export training dataset from Postgres to Parquet"""

    conn = psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", "5434")),
        database=os.getenv("POSTGRES_DB", "tictactoe"),
        user=os.getenv("POSTGRES_USER", "spring"),
        password=os.getenv("POSTGRES_PASSWORD", "spring")
    )

    # First, get the game_ids to include (limit by number of games)
    game_ids_query = """
        SELECT game_id 
        FROM games 
        WHERE game_status = 'completed'
        ORDER BY started_at
    """

    if num_games:
        game_ids_query += f" LIMIT {num_games}"

    print(f"Selecting up to {num_games} games..." if num_games else "Selecting all games...")
    game_ids_df = pd.read_sql(game_ids_query, conn)
    selected_game_ids = tuple(game_ids_df['game_id'].tolist())

    if not selected_game_ids:
        print("No completed games found")
        conn.close()
        return

    print(f"Selected {len(selected_game_ids)} games")

    # Now fetch all moves for those games
    placeholders = ','.join(['%s'] * len(selected_game_ids))
    query = f"""
        SELECT 
            g.game_id,
            g.mode,
            g.cpu_x_skill,
            g.cpu_o_skill,
            g.winner,
            g.is_tie,
            g.total_moves,
            g.duration_seconds,

            m.move_number,
            m.player_mark,
            m.row_position,
            m.col_position,
            m.board_state_before,
            m.board_state_after,
            m.time_taken_ms,
            m.resulted_in_win,
            m.resulted_in_loss,
            m.resulted_in_tie,

            ml.skill_level,
            ml.epsilon,
            ml.agent_simulations,
            ml.agent_policy,
            ml.best_move_row,
            ml.best_move_col,
            ml.best_visits,
            ml.best_q_value,
            ml.best_policy

        FROM game_moves m
        JOIN games g ON m.game_id = g.game_id
        LEFT JOIN ml_training_metadata ml ON m.game_id = ml.game_id 
            AND m.move_number = ml.move_number
        WHERE g.game_id IN ({placeholders})
        ORDER BY g.started_at, m.move_number
    """

    print(f"Fetching all moves for those games...")
    df = pd.read_sql(query, conn, params=selected_game_ids)
    conn.close()

    print(f"Loaded {len(df)} moves from {df['game_id'].nunique()} games")

    # Create output directory
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # Save to parquet
    df.to_parquet(output_path, engine='pyarrow', compression='snappy')
    print(f"✅ Exported to {output_path}")

    # Print dataset summary
    print("\nDataset Summary:")
    print(f"  Total moves: {len(df)}")
    print(f"  Total games: {df['game_id'].nunique()}")
    print(f"\nOutcome distribution:")
    outcome_counts = df.groupby('game_id').first()[['winner', 'is_tie']].apply(
        lambda row: 'draw' if row['is_tie'] else f"{row['winner']}_wins", axis=1
    ).value_counts()
    print(outcome_counts)
    print(f"\nSkill levels:")
    print(df['skill_level'].value_counts())
    print(f"\nMoves per game: min={df.groupby('game_id').size().min()} "
          f"max={df.groupby('game_id').size().max()} "
          f"avg={df.groupby('game_id').size().mean():.1f}")
    print(f"\nVersion: {version}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True, help="Dataset version (e.g., v1, v2)")
    parser.add_argument("--games", type=int, help="Number of games to export (e.g., 1000 for v1, 5000 for v2)")
    parser.add_argument("--output", default="backend/data/datasets")
    args = parser.parse_args()

    output_file = f"{args.output}/{args.version}_games.parquet"
    export_to_parquet(output_file, args.version, args.games)
