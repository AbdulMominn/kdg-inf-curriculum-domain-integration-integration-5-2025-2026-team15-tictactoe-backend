import React from "react";
import Cell from "./Cell";

interface BoardProps {
    board: string[][];
    player1Mark: string;
    player2Mark: string;
    onCellClick: (row: number, col: number) => void;
}

export default function Board({ board, player1Mark, player2Mark, onCellClick }: BoardProps) {
    return (
        <div
            style={{
                display: "grid",
                gridTemplateColumns: "repeat(3, 1fr)",
                gridTemplateRows: "repeat(3, 1fr)",
                width: "35vw",
                height: "35vw",
                backgroundColor: "rgba(150,150,150,0.15)",
                borderRadius: "20px",
                backdropFilter: "blur(2px)",
            }}
        >
            {board.map((row, rowIndex) =>
                row.map((cell, colIndex) => (
                    <Cell
                        key={`${rowIndex}-${colIndex}`}
                        value={cell}
                        row={rowIndex}
                        col={colIndex}
                        player1Mark={player1Mark}
                        player2Mark={player2Mark}
                        onClick={onCellClick}
                    />
                ))
            )}
        </div>
    );
}