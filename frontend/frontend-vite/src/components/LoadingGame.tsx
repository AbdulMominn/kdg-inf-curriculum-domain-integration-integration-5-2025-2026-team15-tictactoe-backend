import { useEffect } from "react";
import { motion } from "framer-motion";

interface LoadingGameProps {
    vsCpu: boolean;
    cpuSkill?: "easy" | "medium" | "hard";
    userMark: "X" | "O";
    onGameReady: (data: {
        game_id: string;
        board: string[][];
        current_player: "X" | "O";
        winner: string | null;
        tie: boolean;
    }) => void;
}

interface GameState {
    game_id: string;
    board: string[][];
    current_player: "X" | "O";
    winner: string | null;
    tie: boolean;
}

export default function LoadingGame({ vsCpu, cpuSkill, userMark, onGameReady }: LoadingGameProps) {

    const apiUrl = import.meta.env.VITE_API_URL;

    useEffect(() => {
        async function startGame() {
            try {
                const res = await fetch(apiUrl + "/start", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        vs_cpu: vsCpu,
                        player_mark: userMark,
                        cpu_skill: cpuSkill ?? "medium",
                    }),
                });

                const data: GameState = await res.json();

                onGameReady({
                    game_id: data.game_id,
                    board: data.board,
                    current_player: data.current_player,
                    winner: data.winner,
                    tie: data.tie,
                });
            } catch (err) {
                console.error("Failed to start game:", err);
            }
        }

        startGame();
    }, [vsCpu, cpuSkill, userMark, onGameReady]);

    return (
        <div
            style={{
                position: "fixed",
                top: 0,
                left: 0,
                width: "100vw",
                height: "100vh",
                display: "flex",
                justifyContent: "center",
                alignItems: "center",
                backgroundColor: "rgba(0,0,0,0.5)",
                color: "#fff",
                flexDirection: "column",
                textAlign: "center",
            }}
        >
            <motion.div
                animate={{ scale: [1, 1.1, 1] }}
                transition={{ repeat: Infinity, duration: 1.5, ease: "easeInOut" }}
                style={{ fontSize: "3rem", fontWeight: "bold" }}
            >
                Starting Game...
            </motion.div>
            <motion.div
                animate={{ opacity: [0.3, 1, 0.3] }}
                transition={{ repeat: Infinity, duration: 1.2 }}
                style={{ fontSize: "2rem", marginTop: 15 }}
            >
                (๑'ᵕ'๑)⸝*
            </motion.div>
        </div>
    );
}