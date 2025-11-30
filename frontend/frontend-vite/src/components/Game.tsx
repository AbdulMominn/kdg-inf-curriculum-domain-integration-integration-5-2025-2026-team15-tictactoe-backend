import {useState, useEffect} from "react";
import PlayerPanel from "./PlayerPanel.tsx";
import Board from "./Board.tsx";
import GameOverOverlay from "./GameOverOverlay.tsx";
import bgImage from "../assets/background_tictactoe.jpg";

interface GameState {
    game_id: string;
    board: string[][];
    current_player: "X" | "O";
    winner: string | null;
    tie: boolean;
}

interface GamePageProps {
    vsCpu: boolean;
    cpuSkill?: "easy" | "medium" | "hard";
    userMark: "X" | "O";
    onGoToMenu: () => void;
}

export default function GamePage({vsCpu, cpuSkill, userMark, onGoToMenu}: GamePageProps) {

    const player1Mark = vsCpu && userMark ? userMark as "X" | "O" : "X" as "X" | "O";
    const player2Mark = vsCpu
        ? (userMark === "X" ? "O" : "X") as "X" | "O"
        : "O" as "X" | "O";

    const player1 = {
        name: vsCpu ? "You" : "Player 1",
        mark: player1Mark,
        isTurn: true
    };
    const player2 = {
        name: vsCpu ? "Opponent" : "Player 2",
        mark: player2Mark,
        isTurn: false
    };

    const [board, setBoard] = useState<string[][]>([["", "", ""], ["", "", ""], ["", "", ""]]);
    const [currentPlayer, setCurrentPlayer] = useState<"X" | "O">("X");
    const [winner, setWinner] = useState<string | null>(null);
    const [tie, setTie] = useState(false);
    const [gameId, setGameId] = useState<string | null>(null);

    const apiUrl = import.meta.env.VITE_API_URL;
    console.log("log: ", apiUrl);


    function startGame(vs_cpu: boolean, player_mark: string, cpu_skill: string) {
        fetch(apiUrl + "/start", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({vs_cpu: vs_cpu, player_mark: player_mark, cpu_skill: cpu_skill}),
        })
            .then(res => res.json())
            .then((data: GameState) => {
                setGameId(data.game_id)
                setBoard(data.board);
                setCurrentPlayer(data.current_player);
                setWinner(data.winner);
                setTie(data.tie);
            })
    }

    useEffect(() => {
        startGame(vsCpu, userMark, cpuSkill ?? "medium");
    }, [vsCpu, userMark, cpuSkill]);

    async function makeMove(row: number, col: number) {
        if (!gameId) return;

        if (winner || tie) return;

        if (board[row][col].toString().toUpperCase() == "X" || board[row][col].toString().toUpperCase() == "O") return;

        if (vsCpu) {
            if (currentPlayer !== player1.mark) return;
        }

        if (vsCpu) {
            //Immediate human move
            setBoard(prev => {
                const newBoard = [["", "", ""], ["", "", ""], ["", "", ""]];
                for (let r = 0; r < prev.length; r++) {
                    newBoard[r] = []; // create a new row
                    for (let c = 0; c < prev[r].length; c++) {
                        if (r === row && c === col) {
                            // apply the human move
                            newBoard[r][c] = player1.mark; //ignore the error
                        } else {
                            // copy existing cell
                            newBoard[r][c] = prev[r][c];
                        }
                    }
                }

                return [...newBoard];
            });
            setCurrentPlayer(player2.mark as "X" | "O"); //ignore the error

            // Call backend
            const res = await fetch(apiUrl + "/move", {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({game_id: gameId, row, col}),
            });
            const data: GameState = await res.json();

            // Delay CPU move
            await new Promise(resolve => setTimeout(resolve, 1000 + Math.random() * 1000));

            // Apply CPU move
            setBoard(data.board);
            setCurrentPlayer(data.current_player);
            setWinner(data.winner);
            setTie(data.tie);
        } else {
            const res = await fetch(apiUrl + "/move", {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({game_id: gameId, row, col}),
            });
            const data: GameState = await res.json();

            setBoard(data.board);
            setCurrentPlayer(data.current_player);
            setWinner(data.winner);
            setTie(data.tie);
        }
    }

    function getPlayerLabels() {
        if (vsCpu) {
            if (currentPlayer === player1.mark) {
                return ["Your turn", "Waiting"];
            } else {
                return ["Opponent's turn", "Thinking..."];
            }
        } else {
            // vs human
            if (currentPlayer === player1.mark) {
                return ["Your turn", "Opponent's turn"];
            } else {
                return ["Opponent's turn", "Your turn"];
            }
        }
    }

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
            <div
                style={{
                    position: "absolute",
                    top: 0,
                    left: 0,
                    width: "100%",
                    height: "100%",
                    backgroundColor: "rgba(0,0,0,0.5)",
                    zIndex: 0,
                }}
            />

            <PlayerPanel player={player1} position="left" label={getPlayerLabels()[0]}/> {/* ignore the error */}
            <PlayerPanel player={player2} position="right" label={getPlayerLabels()[1]}/> {/* ignore the error */}

            <Board board={board} player1Mark={player1.mark} player2Mark={player2.mark} onCellClick={makeMove}/>

            <GameOverOverlay
                winner={winner}
                tie={tie}
                vsCpu={vsCpu}
                userMark={player1.mark}
                onRestart={() => {
                    // reset board & state
                    setGameId(null);
                    setCurrentPlayer("X")
                    setBoard([["", "", ""], ["", "", ""], ["", "", ""]]);
                    setWinner(null);
                    setTie(false);

                    startGame(
                        vsCpu,
                        userMark == "X" ? "X" : "O",
                        cpuSkill == null ? "medium" : cpuSkill.toString())
                }}
                onGoToMenu={onGoToMenu}
            />
        </div>
    );
}