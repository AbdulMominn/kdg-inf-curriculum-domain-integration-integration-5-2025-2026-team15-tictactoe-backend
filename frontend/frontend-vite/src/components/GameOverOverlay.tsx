import {motion} from "framer-motion";

interface GameOverOverlayProps {
    winner: string | null;
    winner_name: string | null;
    tie: boolean;
    vsCpu: boolean;
    userMark: "X" | "O";
}

export default function GameOverOverlay({winner, winner_name, tie, vsCpu, userMark}: GameOverOverlayProps) {
    if (!winner && !tie) return null; // only show when game ends

    const message = tie
        ? "It's a tie!"
        : vsCpu
            ? winner === userMark
                ? "You win!"
                : "You lose!"
            : winner === userMark
                ? (winner_name ? winner_name + " won!" : "Player 1 won!")
                : (winner_name ? winner_name + " won!" : "Player 2 won!");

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
                    onClick={() => {
                        window.location.href = "http://localhost:5173/user/games";
                    }}
                    style={{padding: "1rem 2rem", fontSize: "1.2rem", cursor: "pointer"}}
                >
                    Go Back To Menu
                </button>
                <button
                    onClick={() => {
                        window.location.href = "http://localhost:5173/user/profile";
                    }}
                    style={{padding: "1rem 2rem", fontSize: "1.2rem", cursor: "pointer"}}
                >
                    View Profile
                </button>
            </div>
        </motion.div>
    );
}