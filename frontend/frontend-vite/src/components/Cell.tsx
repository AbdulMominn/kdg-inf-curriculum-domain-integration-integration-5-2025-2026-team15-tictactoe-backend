import React from "react";
import { motion } from "framer-motion";

interface CellProps {
    value: string;
    row: number;
    col: number;
    player1Mark: string;
    player2Mark: string;
    onClick: (row: number, col: number) => void;
}

export default function Cell({ value, row, col, player1Mark, player2Mark, onClick }: CellProps) {
    let cellColor = "#fff";
    let fontSize = "3rem";

    if (value === player1Mark) {
        cellColor = "#fff0f5"; // pinkish white
        fontSize = "3.5rem";
    } else if (value === player2Mark) {
        cellColor = "#C291FF"; // purplish white
        fontSize = "3.5rem";
    }

    return (
        <motion.div
            style={{
                border: "1px solid rgba(200,200,200,0.2)",
                display: "flex",
                justifyContent: "center",
                alignItems: "center",
                fontSize,
                color: cellColor,
                userSelect: "none",
            }}
            whileHover={{
                backgroundColor: "rgba(255, 255, 255, 0.1)",
                boxShadow: "0 0 15px rgba(255, 255, 255, 0.6)",
                scale: 1.05,
            }}
            transition={{ duration: 0.2 }}
            onClick={() => onClick(row, col)}
        >
            {value}
        </motion.div>
    );
}