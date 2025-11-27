import {motion} from "framer-motion";
import {useState} from "react";

export default function DifficultyPicker({onPick}: { onPick: (lvl: "easy" | "medium" | "hard") => void }) {
    const [isGone, setIsGone] = useState(false);

    const [hovered, setHovered] = useState<"easy" | "medium" | "hard">("medium");

    const bigStyle = {
        backgroundColor: "rgba(255, 255, 255, 0.1)",
        boxShadow: "0 0 15px rgba(255, 255, 255, 0.6)",
        color: "#fff0f5",
        width: "20vw",
        height: "13vh",
        zIndex: 1
    };

    const smallStyle = {
        width: "18vw",
        height: "11vh",
        boxShadow: "none",
        backgroundColor: "rgba(255, 182, 193, 0.5)",
        zIndex: 1
    };

    return (
        <div
            style={{
                position: "absolute",
                bottom: 120,
                display: "flex",
                flexDirection: "column",
                alignItems: "center",
                gap: "7vh",
                zIndex: 20
            }}
        >
            {["easy", "medium", "hard"].map(level => (
                <motion.div
                    key={level}
                    style={{
                        display: "flex",
                        justifyContent: "center",
                        alignItems: "center",
                        fontSize: "2rem",
                        borderRadius: 30,
                        border: "none",
                        cursor: "pointer",
                        userSelect: "none",
                        transformOrigin: "center",

                        ...(hovered === level
                            ? bigStyle
                            : hovered === null
                                ? bigStyle
                                : smallStyle)
                    }}
                    initial={{ opacity: 0, scale: 0.5, y: 30 }}
                    animate={
                        isGone
                            ? { opacity: 0, scale: 1.4, y: -50 }
                            : { opacity: 1, scale: 1, y: 0 }
                    }
                    whileHover={{
                        backgroundColor: "rgba(255, 255, 255, 0.1)",
                        boxShadow: "0 0 15px rgba(255, 255, 255, 0.6)",
                        scale: 1.05,
                    }}
                    transition={{
                        duration: 0.7,
                        type: "spring",
                        stiffness: 180,
                        damping: 14
                    }}
                    onHoverStart={() => setHovered(level as any)}
                    onClick={() => {
                        setHovered(level as any);
                        setIsGone(true);
                    }}
                    onAnimationComplete={() => {
                        if (isGone) onPick(hovered);
                    }}
                >
                    {level.toUpperCase()}
                </motion.div>
            ))}
        </div>
    );
}