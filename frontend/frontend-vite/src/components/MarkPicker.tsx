import {motion} from "framer-motion";
import {useState} from "react";

export default function MarkPicker({onPick}: { onPick: (mark: "X" | "O") => void }) {
    const [isGone, setIsGone] = useState(false);
    const [hovered, setHovered] = useState<"X" | "O">("X");

    const bigStyle = {
        backgroundColor: "rgba(255, 255, 255, 0.1)",
        boxShadow: "0 0 15px rgba(255, 255, 255, 0.6)",
        color: "#fff0f5",
        zIndex: 1
    };

    const smallStyle = {
        width: "30vw",
        height: "30vh",
        boxShadow: "none",
        backgroundColor: "rgba(255, 182, 193, 0.5)",
        zIndex: 1
    };

    return (
        <div
            style={{
                position: "absolute",
                bottom: 200,
                display: "flex",
                flexDirection: "row",
                gap: "30px",
                zIndex: 20,
                justifyContent: "center",
                width: "100%",
            }}
        >
            {["X", "O"].map(mark => (
                <motion.div
                    key={mark}
                    style={{
                        display: "flex",
                        justifyContent: "center",
                        alignItems: "center",
                        fontSize: "3rem",
                        borderRadius: 20,
                        cursor: "pointer",
                        width: "30vw",
                        height: "30vh",
                        ...(hovered === mark
                            ? bigStyle
                            : hovered === null
                                ? bigStyle
                                : smallStyle)
                    }}
                    initial={{opacity: 0, scale: 0.5, y: 30}}
                    animate={isGone ? {opacity: 0, scale: 1.4, y: -50} : {opacity: 1, scale: 1, y: 0}}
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
                    onHoverStart={() => setHovered(mark as "X" | "O")}
                    onClick={() => {
                        setHovered(mark as "X" | "O")
                        setIsGone(true)
                    }}
                    onAnimationComplete={() => {
                        if (isGone) onPick(hovered);
                    }}
                >
                    {mark}
                </motion.div>
            ))}
        </div>
    );
}