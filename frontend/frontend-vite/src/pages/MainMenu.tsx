import {motion} from "framer-motion"
import {useState} from "react";
//import { useSearchParams } from "react-router-dom";
import bgImage from "../assets/background-tictactoe-2.webp";
import Boxes from "../components/Boxes.tsx"

export default function HomePage() {
    const [showBoxes, setShowBoxes] = useState(false);

    //const [searchParams] = useSearchParams();



    return (
        <div
            style={{
                position: "fixed",
                top: 0,
                left: 0,
                height: "100vh",
                width: "100vw",
                display: "flex",
                justifyContent: "center",
                alignItems: "center",
                overflow: "visible",
                backgroundImage: `url(${bgImage})`,
                backgroundSize: "100% 100%",
                backgroundPosition: "center",
                backgroundRepeat: "no-repeat",
            }}
        >
            {/* Black overlay */}
            <div
                style={{
                    position: "absolute",
                    top: 0,
                    left: 0,
                    width: "100%",
                    height: "100%",
                    backgroundColor: "rgba(0,0,0,0.5)", // 50% transparent black
                    zIndex: 0,
                }}
            />

            {/* Shadow */}
            <motion.div
                style={{
                    position: "absolute",
                    bottom: 335,
                    width: 400,
                    height: 10,
                    borderRadius: "50%",
                    background: "rgba(255, 182, 193, 0.3)",
                }}
                initial={{scaleX: 1, opacity: 1}} // shadow visible from start
                animate={{
                    scaleX: [1, 1, 0.5, 1, 0.5], // smaller when jump, bigger on landing, then normal
                    opacity: [1, 1, 1, 1, 0],     // fade out when flying up
                }}
                transition={{duration: 2, times: [0, 0.1, 0.3, 0.5, 1]}}

                onUpdate={(latest) => {
                    const current = Array.isArray(latest.opacity) ? latest.opacity[latest.opacity.length - 1] : latest.opacity;
                    if (!showBoxes && latest && latest.opacity !== undefined && current <= 0.5) {
                        setShowBoxes(true);
                    }
                }}
            />

            {/* Heading */}
            <motion.h1
                style={{
                    color: "#B04F6E",
                    fontSize: "5.5rem",
                    textAlign: "center",
                    lineHeight: 1,
                    display: "inline-block",
                    overflow: "visible",
                }}
                initial={{y: 0}}
                animate={{
                    y: [0, 0, -130, 0, -250], // first 0-0 for pre-squash, then jump, land, fly up
                }}
                transition={{
                    type: "tween",
                    duration: 1.8,
                    times: [0, 0.1, 0.3, 0.5, 1],
                }}
            >
                <motion.span
                    style={{display: "inline-block"}}
                    initial={{scaleY: 1, scaleX: 1}}
                    animate={{
                        scaleY: [1, 0.7, 1, 0.7, 1], // squash before jump, normal mid-air, squash on landing
                        scaleX: [1, 1.3, 1, 1.3, 1], // stretch horizontally during squash
                    }}
                    transition={{duration: 2, times: [0, 0.1, 0.3, 0.5, 1]}}
                >
                    TicTacToe
                </motion.span>
            </motion.h1>

            {/* Boxes appear after heading animation */}
            {showBoxes && <Boxes username="Yoooo"/>}
        </div>
    );
}