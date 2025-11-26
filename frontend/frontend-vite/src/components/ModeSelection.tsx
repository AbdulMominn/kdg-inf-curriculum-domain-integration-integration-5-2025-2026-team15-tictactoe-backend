import {motion} from "framer-motion";
import {useState} from "react";

export default function ModeSelection({onPick}: { onPick: (cpu: boolean) => void }) {
    const [showSecondBox, setShowSecondBox] = useState(false);
    const [hovered, setHovered] = useState<"big" | "small" | null>(null);

    const [isGone, setIsGone] = useState(false);

    const bigBoxStyle = {
        width: "40vw",
        height: "20vh",
        backgroundColor: "rgba(255, 182, 193, 0.5)",
        zIndex: 1
    };

    const smallBoxStyle = {
        width: "35vw",
        height: "17vh",
        backgroundColor: "rgba(176, 79, 110, 0.5)",
        zIndex: 1
    };

    return (
        <>
            {/* VS HUMAN */}
            <motion.div
                style={{
                    position: "absolute",
                    cursor: "pointer",
                    bottom: 100,
                    borderRadius: 30,
                    display: "flex",
                    justifyContent: "center",
                    alignItems: "center",
                    ...(hovered === "big"
                        ? bigBoxStyle
                        : hovered === "small"
                            ? smallBoxStyle
                            : bigBoxStyle)
                }}
                initial={{opacity: 0, scale: 0.5}}
                animate={isGone
                    ? { opacity: 0, scale: 1.4, y: -50 }
                    : {opacity: 1, scale: 1, y: 0}}
                whileHover={{scale: 1.2, rotate: 5}}
                transition={{duration: 0.8, type: "spring", stiffness: 120}}
                onHoverStart={() => setHovered("big")}
                onUpdate={(latest) => {
                    const curr =
                        Array.isArray(latest.opacity)
                            ? latest.opacity.at(-1)
                            : latest.opacity;
                    if (!showSecondBox && curr >= 0.5) setShowSecondBox(true);
                }}
                onClick={() => {
                    setIsGone(true);
                    onPick(false);
                }}
            >
                <span
                    style={{color: "#fff0f5", fontSize: "3rem", fontWeight: "bold", textAlign: "center",}}> VS Human
                    <p style={{fontSize: "2rem", margin: 0, padding: 0}}>{"( ๑‾̀◡‾́)(‾̀◡‾́ ๑)"}</p>
                </span>
        </motion.div>

    {/* VS CPU */
    }
    <motion.div
        style={{
            position: "absolute",
                    cursor: "pointer",
                    bottom: 300,
                    borderRadius: 30,
                    display: "flex",
                    justifyContent: "center",
                    alignItems: "center",
                    ...(hovered === "small"
                        ? bigBoxStyle
                        : hovered === "big"
                            ? smallBoxStyle
                            : smallBoxStyle)
                }}
                initial={{opacity: 0, scale: 0.5, y: -50}}
                animate={
                    isGone
                        ? { opacity: 0, scale: 1.4, y: -50 }
                        : showSecondBox
                            ? {opacity: 1, scale: 1, y: 0}
                            : {opacity: 0, scale: 0.5, y: -50}
                }
                whileHover={{scale: 1.2, rotate: 5}}
                transition={{duration: 0.8, type: "spring", stiffness: 120}}
                onHoverStart={() => setHovered("small")}
                onClick={() => {
                    setIsGone(true);
                    onPick(true);
                }}
            >
                <span style={{color: "#fff0f5", fontSize: "3rem", fontWeight: "bold", textAlign: "center",}}> VS Computer
                    <p style={{fontSize: "2rem", margin: 0, padding: 0}}>{"<|°_°|>"}</p>
                </span>
            </motion.div>
        </>
    );
}