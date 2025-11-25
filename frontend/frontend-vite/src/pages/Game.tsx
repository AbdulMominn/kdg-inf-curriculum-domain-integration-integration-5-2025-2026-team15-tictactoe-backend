import {useState, useEffect} from "react";
import {useNavigate} from "react-router-dom";
import {useLocation} from "react-router-dom";
import PlayerPanel from "../components/PlayerPanel";
import Board from "../components/Board";
import GameOverOverlay from "../components/GameOverOverlay.tsx";
import bgImage from "../assets/background_tictactoe.jpg";

interface GameState {
    board: string[][];
    current_player: "X" | "O";
    winner: string | null;
    tie: boolean;
}

export default function GamePage() {
    const location = useLocation();
    const {vs_cpu: vsCpu, cpu_skill: cpuSkill, player_mark: userMark} = location.state as {
        vs_cpu: boolean,
        cpu_skill?: "easy" | "medium" | "hard",
        player_mark?: "X" | "O"
    };

    const navigate = useNavigate();

    const player1 = {
        name: vsCpu ? "You" : "Player 1",
        mark: vsCpu ? userMark : "X",
        isTurn: true
    };
    const player2 = {
        name: vsCpu ? "Opponent" : "Player 2",
        mark: vsCpu ? (userMark == "X" ? "O" : "X") : "O",
        isTurn: false
    };

    const [board, setBoard] = useState<string[][]>([["", "", ""], ["", "", ""], ["", "", ""]]);
    const [currentPlayer, setCurrentPlayer] = useState<"X" | "O">("X");
    const [winner, setWinner] = useState<string | null>(null);
    const [tie, setTie] = useState(false);


    function startGame(vs_cpu: boolean, player_mark: string, cpu_skill: string) {
        fetch("http://localhost:8000/start", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({vs_cpu: vs_cpu, player_mark: player_mark, cpu_skill: cpu_skill}),
        })
            .then(res => res.json())
            .then((data: GameState) => {
                setBoard(data.board);
                setCurrentPlayer(data.current_player);
                setWinner(data.winner);
                setTie(data.tie);
            })
    }

    useEffect(() => {
        startGame(
            vsCpu,
            userMark == "X" ? "X" : "O",
            cpuSkill == null ? "medium" : cpuSkill.toString())
    }, []);

    async function makeMove(row: number, col: number) {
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
        setCurrentPlayer(player2.mark); //ignore the error

        // Call backend
        const res = await fetch("http://127.0.0.1:8000/move", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({row, col}),
        });
        const data: GameState = await res.json();

        // Delay CPU move
        await new Promise(resolve => setTimeout(resolve, 1000 + Math.random() * 1000));

        // Apply CPU move
        setBoard(data.board);
        setCurrentPlayer(data.current_player);
        setWinner(data.winner);
        setTie(data.tie);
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
            {/* ignore the error */}

            <GameOverOverlay
                winner={winner}
                tie={tie}
                vsCpu={vsCpu}
                userMark={player1.mark}
                onRestart={() => {
                    // reset board & state
                    setBoard([["", "", ""], ["", "", ""], ["", "", ""]]);
                    setCurrentPlayer(player1.mark);
                    {/* ignore the error */
                    }
                    setWinner(null);
                    setTie(false);

                    startGame(
                        vsCpu,
                        userMark == "X" ? "X" : "O",
                        cpuSkill == null ? "medium" : cpuSkill.toString())
                }}
                onGoToMenu={() => {
                    navigate("/")
                }}
            />
        </div>
    );
}