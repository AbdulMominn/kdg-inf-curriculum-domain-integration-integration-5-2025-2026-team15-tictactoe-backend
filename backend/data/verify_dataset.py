import pandas as pd
import sys


def verify_dataset(parquet_path: str):
    df = pd.read_parquet(parquet_path)

    print(f"\n📊 Dataset: {parquet_path}")
    print(f"=" * 60)

    # Basic stats
    total_games = df['game_id'].nunique()
    total_moves = len(df)
    print(f"✅ Total games: {total_games}")
    print(f"✅ Total moves: {total_moves}")
    print(f"✅ Avg moves/game: {total_moves / total_games:.1f}")

    # Outcome distribution
    print(f"\n📈 Outcome Distribution:")
    outcomes = df.groupby('game_id').first()[['winner', 'is_tie']].apply(
        lambda row: 'draw' if row['is_tie'] else f"{row['winner']}_wins", axis=1
    ).value_counts()
    for outcome, count in outcomes.items():
        pct = (count / total_games) * 100
        print(f"   {outcome}: {count} ({pct:.1f}%)")

    # Skill distribution
    print(f"\n🎯 Skill Level Distribution:")
    skills = df['skill_level'].value_counts()
    for skill, count in skills.items():
        pct = (count / total_moves) * 100
        print(f"   {skill}: {count} ({pct:.1f}%)")

    # Game duration
    durations = df.groupby('game_id')['duration_seconds'].first()
    print(f"\n⏱️  Game Duration:")
    print(f"   Min: {durations.min()}s")
    print(f"   Max: {durations.max()}s")
    print(f"   Avg: {durations.mean():.1f}s")

    # Moves per game
    moves_per_game = df.groupby('game_id').size()
    print(f"\n🎲 Moves per Game:")
    print(f"   Min: {moves_per_game.min()}")
    print(f"   Max: {moves_per_game.max()}")
    print(f"   Avg: {moves_per_game.mean():.1f}")

    # ML metadata quality
    print(f"\n🤖 ML Metadata Quality:")
    print(f"   best_visits > 0: {(df['best_visits'] > 0).sum()}/{total_moves} ({(df['best_visits'] > 0).sum() / total_moves * 100:.1f}%)")
    print(f"   best_q_value non-zero: {(df['best_q_value'] != 0).sum()}/{total_moves} ({(df['best_q_value'] != 0).sum() / total_moves * 100:.1f}%)")
    print(f"   agent_policy not null: {df['agent_policy'].notna().sum()}/{total_moves} ({df['agent_policy'].notna().sum() / total_moves * 100:.1f}%)")
    print(f"   best_policy not null: {df['best_policy'].notna().sum()}/{total_moves} ({df['best_policy'].notna().sum() / total_moves * 100:.1f}%)")

    # Check for issues
    print(f"\n⚠️  Data Quality Checks:")
    nulls = df[['board_state_before', 'board_state_after', 'best_move_row', 'best_move_col']].isnull().sum()
    if nulls.sum() > 0:
        print(f"   ❌ Null values found in critical columns:")
        print(nulls[nulls > 0])
    else:
        print(f"   ✅ No nulls in critical columns")

    if (df['best_visits'] == 0).sum() > total_moves * 0.2:  # More than 20% zeros
        print(f"   ⚠️  High percentage of zero best_visits (might indicate epsilon exploration)")
    else:
        print(f"   ✅ Visit counts look good")

    print(f"\n{'=' * 60}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python verify_dataset.py <parquet_file>")
        sys.exit(1)

    verify_dataset(sys.argv[1])
