import {motion} from "framer-motion";
import {useEffect, useRef} from "react";

interface LoadingGameProps {
    vsCpu: boolean;
    cpuSkill?: "easy" | "medium" | "hard";
    userMark: "X" | "O";
    userName: string;
    onGameReady: (data: {
        opponent_name: string,
        game_id: string;
        board: string[][];
        current_player: "X" | "O";
        winner: string | null;
        tie: boolean;
    }) => void;
    onCancel: () => void;
}

export default function MatchmakingWaiting({
                                               vsCpu,
                                               cpuSkill,
                                               userMark,
                                               userName,
                                               onGameReady,
                                               onCancel
                                           }: LoadingGameProps) {

    const pollerRef = useRef<number | null>(null);

    const matchmakingUrl = import.meta.env.VITE_MATCHMAKING_URL;

    useEffect(() => {

        async function startOnlineMatchmaking() {
            console.log("Joining matchmaking queue...");

            const res = await fetch(`${matchmakingUrl}/matchmake`, {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({
                    username: userName,
                    mark: userMark
                })
            });

            const data = await res.json();

            // If instantly matched
            if (data.status === "found") {
                onGameReady({
                    opponent_name: data.opponent_name,
                    game_id: data.game_id,
                    board: data.board,
                    current_player: data.current_player,
                    winner: data.winner,
                    tie: data.tie,
                });
                return;
            }

            // Otherwise poll every second
            pollerRef.current = window.setInterval(async () => {
                const pollRes = await fetch(
                    `${matchmakingUrl}/match-status/${data.session_id}`
                );
                const poll = await pollRes.json();

                if (poll.status === "found") {
                    if (pollerRef.current) clearInterval(pollerRef.current);

                    onGameReady({
                        opponent_name: poll.opponent_name,
                        game_id: poll.game_id,
                        board: poll.board,
                        current_player: poll.current_player,
                        winner: poll.winner,
                        tie: poll.tie,
                    });
                }
            }, 1000);
        }

        startOnlineMatchmaking();

        return () => {
            if (pollerRef.current) clearInterval(pollerRef.current);
        };
    }, [vsCpu, cpuSkill, userMark, onGameReady])

    return (
        <motion.div
            initial={{opacity: 0}}
            animate={{opacity: 1}}
            exit={{opacity: 0}}
            transition={{duration: 0.6}}
            style={{
                position: "fixed",
                top: 0,
                left: 0,
                height: "100vh",
                width: "100vw",
                display: "flex",
                justifyContent: "center",
                alignItems: "center",
                backdropFilter: "blur(5px)",
                backgroundColor: "rgba(0,0,0,0.4)",
            }}
        >
            {/* MAIN BOX */}
            <motion.div
                initial={{scale: 0.6, opacity: 0}}
                animate={{scale: 1, opacity: 1}}
                transition={{duration: 0.8, type: "spring", stiffness: 120}}
                style={{
                    width: "45vw",
                    height: "25vh",
                    backgroundColor: "rgba(255, 182, 193, 0.5)",
                    borderRadius: 30,
                    display: "flex",
                    flexDirection: "column",
                    alignItems: "center",
                    justifyContent: "center",
                    color: "#fff0f5",
                    textAlign: "center",
                    padding: "20px",
                }}
            >
                <motion.div
                    animate={{scale: [1, 1.1, 1]}}
                    transition={{
                        repeat: Infinity,
                        duration: 1.8,
                        ease: "easeInOut"
                    }}
                    style={{fontSize: "3rem", fontWeight: "bold"}}
                >
                    Finding Opponent...
                </motion.div>

                <motion.div
                    animate={{opacity: [0.3, 1, 0.3]}}
                    transition={{
                        repeat: Infinity,
                        duration: 1.4
                    }}
                    style={{fontSize: "2rem", marginTop: 15}}
                >
                    (￣﹃￣)
                </motion.div>

                {/* CANCEL BUTTON */}
                <motion.button
                    whileHover={{scale: 1.15}}
                    whileTap={{scale: 0.9}}
                    onClick={onCancel}
                    style={{
                        marginTop: 25,
                        padding: "10px 25px",
                        borderRadius: 20,
                        border: "none",
                        fontSize: "1.6rem",
                        backgroundColor: "rgba(176, 79, 110, 0.7)",
                        color: "#fff0f5",
                        cursor: "pointer",
                        fontWeight: "bold"
                    }}
                >
                    Cancel
                </motion.button>
            </motion.div>
        </motion.div>
    );
}