# python
import argparse
import json
import logging
import os
import random
import sys
import time
from datetime import datetime
from typing import Optional, Tuple, Any, Dict
import httpx
import uuid
import asyncio

try:
    from tqdm import tqdm
except Exception:
    tqdm = None

from backend.core.tictactoe import (
    legal_moves,
    apply_move,
    other_player,
    terminal,
)
from backend.data.db_logger import DatabaseLogger
from backend.utils.config import SKILL_TO_SIMS, sims_for_skill, EVAL_SIMS_DEFAULT

logger = logging.getLogger("self_play_collect")


def board_to_str(board):
    return "".join("".join(row) for row in board)


async def call_ai_service(board, to_move: str, skill: str, simulations: int, retries: int = 2, backoff: float = 0.5) -> \
Tuple[Tuple[int, int], Dict[str, Any]]:
    """Call the AI service API to get move and statistics. Retries on transient errors."""
    ai_service_url = os.getenv("AI_SERVICE_URL", "http://localhost:8080")
    payload = {
        "board": board,
        "mark": to_move,
        "skill": skill,
    }

    for attempt in range(retries + 1):
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                resp = await client.post(f"{ai_service_url}/v1/move", json=payload)
                resp.raise_for_status()
                data = resp.json()
                move = (int(data["row"]), int(data["col"]))

                # ✅ Extract stats from nested 'stats' object
                stats_obj = data.get("stats", {})
                children = stats_obj.get("children", [])

                # ✅ Find the chosen move in children to get its visits/q
                chosen_child = None
                if children:
                    for child in children:
                        child_move = child.get("move", [])
                        if len(child_move) == 2 and child_move[0] == move[0] and child_move[1] == move[1]:
                            chosen_child = child
                            break

                # ✅ Extract visits and q from the chosen move
                best_visits = chosen_child.get("visits", 0) if chosen_child else 0
                best_q = chosen_child.get("q", 0.0) if chosen_child else 0.0

                # ✅ Build policy array from children (9 positions for 3x3 board)
                policy = [0.0] * 9
                total_visits = sum(c.get("visits", 0) for c in children)
                if total_visits > 0:
                    for child in children:
                        child_move = child.get("move", [])
                        if len(child_move) == 2:
                            row, col = child_move
                            idx = row * 3 + col
                            if 0 <= idx < 9:
                                policy[idx] = child.get("visits", 0) / total_visits

                stats = {
                    "simulations": simulations,  # Not returned by API, use input
                    "policy": policy if sum(policy) > 0 else [],
                    "best_visits": best_visits,
                    "best_q": best_q,
                    "children": children,
                }

                # ✅ Debug log to verify extraction
                logger.debug(
                    f"AI response: move={move}, visits={stats['best_visits']}, "
                    f"q={stats['best_q']:.3f}, policy_len={len(stats['policy'])}, "
                    f"children_count={len(children)}"
                )

                return move, stats

        except (httpx.RequestError, httpx.HTTPStatusError) as e:
            logger.warning("AI service request failed (attempt %s/%s): %s", attempt + 1, retries + 1, e)
            if attempt < retries:
                await asyncio.sleep(backoff * (2 ** attempt))
                continue
            # fallback to random legal move if possible
            moves = legal_moves(board)
            if moves:
                logger.info("Falling back to random move due to AI failure")
                return random.choice(moves), {"policy": [], "simulations": 0, "best_visits": 0, "best_q": 0.0,
                                              "children": []}
            raise


async def choose_move(board, to_move, skill: str, epsilon: float):
    """Choose move with epsilon-greedy exploration"""
    moves = legal_moves(board)
    if not moves:
        return None, {"policy": [], "children": [], "simulations": 0}

    if random.random() < epsilon:
        mv = random.choice(moves)
        return mv, {"policy": [], "children": [], "simulations": 0}

    sims = SKILL_TO_SIMS.get(skill, 1000)
    mv, stats = await call_ai_service(board, to_move, skill, sims)
    return mv, stats


async def evaluate_best_move(board, to_move, eval_sims: int):
    """Use strong AI to evaluate best move"""
    mv, stats = await call_ai_service(board, to_move, "hard", eval_sims)
    return mv, stats


async def play_game(
        game_id: str,
        skill_p1: str,
        skill_p2: str,
        epsilon: float,
        eval_sims: int,
        db_logger: DatabaseLogger,
        seed: Optional[int] = None,
):
    if seed is not None:
        random.seed(seed)

    board = [[" "] * 3 for _ in range(3)]
    to_move = "X"
    move_idx = 0
    started_at = datetime.now()

    # Log game start
    db_logger.log_game_start(
        game_id=game_id,
        mode='vs_cpu',
        cpu_skill={'X': skill_p1, 'O': skill_p2},
        started_at=started_at,
        cpu_player_mark=None
    )

    while True:
        done, winner, tie = terminal(board)
        if done:
            duration_seconds = int((datetime.now() - started_at).total_seconds())

            # Log game end
            db_logger.log_game_end(
                game_id=game_id,
                winner=winner,
                is_tie=bool(tie),
                total_moves=move_idx,
                duration_seconds=duration_seconds,
                ended_at=datetime.now()
            )

            # Update move outcomes
            db_logger.update_move_outcomes(
                game_id=game_id,
                winner=winner,
                is_tie=bool(tie)
            )

            return {
                "total_moves": move_idx,
                "winner": winner,
                "tie": bool(tie),
                "outcome": "draw" if tie else f"{winner}_wins",
                "duration_seconds": duration_seconds,
            }

        skill = skill_p1 if to_move == "X" else skill_p2

        try:
            # Evaluate strong best move
            strong_mv, strong_stats = await evaluate_best_move(board, to_move, eval_sims)

            # Agent picks move with epsilon-greedy
            chosen_mv, agent_stats = await choose_move(board, to_move, skill, epsilon)
            if chosen_mv is None:
                chosen_mv = strong_mv
        except Exception:
            logger.exception(
                "move selection failed at ply=%s to_move=%s board=%s",
                move_idx, to_move, board_to_str(board)
            )
            raise

        # Store board state before move
        board_before = [row[:] for row in board]
        move_start = time.time()

        # Apply move
        board = apply_move(board, chosen_mv, to_move)
        time_taken_ms = int((time.time() - move_start) * 1000)

        # Log move to database with ML metadata
        # Align argument names to the SQL schema / ml_training_metadata table
        best_row, best_col = (None, None)
        if strong_mv is not None:
            best_row, best_col = int(strong_mv[0]), int(strong_mv[1])

        db_logger.log_move_with_ml_metadata(
            game_id=game_id,
            move_number=move_idx + 1,
            player_mark=to_move,
            player_type="computer",
            row=chosen_mv[0],
            col=chosen_mv[1],
            board_before=board_before,
            board_after=board,
            time_taken_ms=time_taken_ms,
            # ML-specific metadata (names match schema)
            skill_level=skill,
            epsilon=epsilon,
            agent_simulations=agent_stats.get("simulations", 0),
            agent_policy=agent_stats.get("policy", []),
            best_move_row=best_row,
            best_move_col=best_col,
            best_visits=strong_stats.get("best_visits", 0),
            best_q_value=strong_stats.get("best_q", 0.0),
            best_policy=strong_stats.get("policy", []),
        )

        move_idx += 1
        to_move = other_player(to_move)


def parse_pair_list(s: str):
    pairs = []
    for part in s.split(";"):
        if not part.strip():
            continue
        a_b = [x.strip() for x in part.split(",")]
        if len(a_b) != 2:
            raise ValueError(f"invalid pair spec: {part!r}")
        pairs.append((a_b[0], a_b[1]))
    return pairs


async def main_async():
    ap = argparse.ArgumentParser()
    ap.add_argument("--games", type=int, default=1000)
    ap.add_argument("--epsilon", type=float, default=0.10)
    ap.add_argument("--eval-sims", type=int, default=EVAL_SIMS_DEFAULT)
    ap.add_argument(
        "--pairs",
        type=str,
        default="easy,medium;medium,hard;hard,hard",
        help="semicolon-separated skill pairs 'X_skill,O_skill'",
    )
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--log-level", type=str, default="INFO")
    ap.add_argument("--progress", action="store_true")
    ap.add_argument("--log-every", type=int, default=50)
    ap.add_argument("--stop-on-error", action="store_true")
    args = ap.parse_args()

    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format="%(asctime)s %(levelname)s %(message)s",
        stream=sys.stdout,
        force=True,
    )

    if args.seed is not None:
        random.seed(args.seed)

    # Initialize database connection
    try:
        db_logger = DatabaseLogger()
        logger.info("connected to database successfully")
    except Exception as e:
        logger.error("failed to connect to database: %s", e)
        sys.exit(1)

    try:
        # Check AI service availability
        ai_service_url = os.getenv("AI_SERVICE_URL", "http://localhost:8080")
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{ai_service_url}/health")
                response.raise_for_status()
                logger.info(f"AI service available at {ai_service_url}")
        except Exception as e:
            logger.error(f"AI service not available at {ai_service_url}: {e}")
            logger.error("Make sure the AI service Docker container is running")
            db_logger.close()
            sys.exit(1)

        skill_pairs = parse_pair_list(args.pairs)
        ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")

        logger.info(
            "start self-play: games=%s pairs=%s epsilon=%.3f eval_sims=%s",
            args.games,
            skill_pairs,
            args.epsilon,
            args.eval_sims,
        )

        game_iter = range(args.games)
        if args.progress and tqdm is not None:
            game_iter = tqdm(range(args.games), desc="self-play games", unit="game")

        start_time = time.time()
        completed_games = 0

        for g in game_iter:
            p = random.choice(skill_pairs)
            game_id = str(uuid.uuid4())
            game_seed = None if args.seed is None else (args.seed + g)

            try:
                logger.debug("game %s/%s start: X=%s O=%s", g + 1, args.games, p[0], p[1])

                summary = await play_game(
                    game_id=game_id,
                    skill_p1=p[0],
                    skill_p2=p[1],
                    epsilon=args.epsilon,
                    eval_sims=args.eval_sims,
                    db_logger=db_logger,
                    seed=game_seed,
                )

                completed_games += 1

                logger.info(
                    "game %s/%s done: outcome=%s winner=%s moves=%s",
                    g + 1,
                    args.games,
                    summary["outcome"],
                    summary["winner"],
                    summary["total_moves"],
                )

            except Exception:
                logger.exception("game %s failed; X=%s O=%s", g + 1, p[0], p[1])
                if args.stop_on_error:
                    db_logger.close()
                    raise
                continue

            # Periodic progress
            if not (args.progress and tqdm is not None):
                if ((g + 1) % args.log_every == 0) or (g + 1 == args.games):
                    elapsed = time.time() - start_time
                    rate = (g + 1) / elapsed if elapsed > 0 else 0.0
                    logger.info(
                        "progress: %s/%s (%.2f%%) elapsed=%.1fs rate=%.2f games/s",
                        g + 1,
                        args.games,
                        ((g + 1) / args.games) * 100.0,
                        elapsed,
                        rate,
                    )

    finally:
        try:
            db_logger.close()
        except Exception:
            logger.exception("error closing db_logger")

    logger.info(
        "self-play complete: %s/%s games succeeded in %.1fs",
        completed_games,
        args.games,
        time.time() - start_time,
    )
    print(f"Generated {completed_games} games, data saved to PostgreSQL")


def main():
    import asyncio
    asyncio.run(main_async())


if __name__ == "__main__":
    main()
