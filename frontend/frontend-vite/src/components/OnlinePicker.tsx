import {motion} from "framer-motion";
import {useState} from "react";

export default function OnlinePicker({onPick}: { onPick: (pick: "local" | "online") => void }) {
    const [isGone, setIsGone] = useState(false);

    const [hovered, setHovered] = useState<"local" | "online">("online");

    const bigStyle = {
        backgroundColor: "rgba(255, 255, 255, 0.1)",
        boxShadow: "0 0 15px rgba(255, 255, 255, 0.6)",
        color: "#fff0f5",
        width: "30vw",
        height: "23vh",
        zIndex: 1
    };

    const smallStyle = {
        width: "28vw",
        height: "21vh",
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
            {["local", "online"].map(pick => (
                <motion.div
                    key={pick}
                    style={{
                        display: "flex",
                        justifyContent: "center",
                        alignItems: "center",
                        fontSize: "2.5rem",
                        borderRadius: 30,
                        border: "none",
                        cursor: "pointer",
                        userSelect: "none",
                        transformOrigin: "center",

                        ...(hovered === pick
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
                    onHoverStart={() => setHovered(pick as any)}
                    onClick={() => {
                        setHovered(pick as any);
                        setIsGone(true);
                    }}
                    onAnimationComplete={() => {
                        if (isGone) onPick(hovered);
                    }}
                >
                    {pick == "local" ? "Play locally" : "Find a mate online"}
                </motion.div>
            ))}
        </div>
    );
}