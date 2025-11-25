import {motion} from "framer-motion";

interface GameOverOverlayProps {
    winner: string | null;
    tie: boolean;
    vsCpu: boolean;
    userMark: "X" | "O";
    onRestart: () => void;
    onGoToMenu: () => void;
}

export default function GameOverOverlay({winner, tie, vsCpu, userMark, onRestart, onGoToMenu}: GameOverOverlayProps) {
    if (!winner && !tie) return null; // only show when game ends

    const message = tie
        ? "It's a tie!"
        : vsCpu
            ? winner === userMark
                ? "You win!"
                : "You lose!"
            : winner === userMark
                ? "Player 1 won!"
                : "Player 2 won!";

    return (
        <motion.div
            initial={{opacity: 0}}
            animate={{opacity: 1}}
            exit={{opacity: 0}}
            style={{
                position: "fixed",
                top: 0,
                left: 0,
                width: "100vw",
                height: "100vh",
                backgroundColor: "rgba(0,0,0,0.7)",
                display: "flex",
                justifyContent: "center",
                alignItems: "center",
                flexDirection: "column",
                zIndex: 9999,
                color: "#fff",
                textAlign: "center",
            }}
        >
            <motion.h1
                initial={{scale: 0}}
                animate={{scale: 1}}
                transition={{type: "spring", stiffness: 300}}
                style={{fontSize: "3rem", marginBottom: "2rem"}}
            >
                {message}
            </motion.h1>

            <div style={{display: "flex", gap: "1rem"}}>
                <button
                    onClick={onGoToMenu}
                    style={{padding: "1rem 2rem", fontSize: "1.2rem", cursor: "pointer"}}
                >
                    Menu
                </button>
                <button
                    onClick={onRestart}
                    style={{padding: "1rem 2rem", fontSize: "1.2rem", cursor: "pointer"}}
                >
                    Play Again
                </button>
            </div>
        </motion.div>
    );
}