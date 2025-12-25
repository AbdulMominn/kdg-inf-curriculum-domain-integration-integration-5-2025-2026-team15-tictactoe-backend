import {useState} from "react";
import ModeSelection from "./ModeSelection";
import DifficultyPicker from "./DifficultyPicker";
import MarkPicker from "./MarkPicker";
import OnlinePicker from "./OnlinePicker.tsx";
import MatchmakingWaiting from "./MatchMakingWaiting.tsx";
import LoadingGame from "./LoadingGame.tsx";
//import Game from "./Game";

interface BoxesProps {
    username: string;
}

interface GameState {
    game_id: string;
    board: string[][];
    current_player: "X" | "O";
    winner: string | null;
    tie: boolean;
}

export default function Boxes({ username }: BoxesProps) {
    const [step, setStep] = useState<"mode" | "difficulty" | "pickOnline" | "mark" | "loading" | "matchmaking" | "game">("mode");

    const userName = username;
    const [opponentName, setOpponentName] = useState<string>("");
    const [vsCpu, setVsCpu] = useState<boolean | null>(null);
    const [cpuSkill, setCpuSkill] = useState<"easy" | "medium" | "hard" | null>(null);
    const [playerMark, setPlayerMark] = useState<"X" | "O" | null>(null);
    const [onlinePick, setOnlinePick] = useState<"local" | "online" | null>(null);

    const [gameState, setGameState] = useState<GameState | null>(null);

    function handleModePick(cpu: boolean) {
        setVsCpu(cpu);
        if (cpu) {
            setStep("difficulty");
        } else {
            // Human-vs-human
            setPlayerMark("X");
            setStep("pickOnline");
        }

        //so it wont give a problem bcoz its not used
        opponentName;
        onlinePick;
        gameState;
    }

    function handleSkillPick(skill: "easy" | "medium" | "hard") {
        setCpuSkill(skill);
        setStep("mark");
    }

    function handleMarkPick(mark: "X" | "O") {
        setPlayerMark(mark);

        if (!vsCpu) {
            setStep("matchmaking")
        } else {
            setStep("loading");
        }
    }

    function handleOnlinePick(pick: "local" | "online") {
        setOnlinePick(pick);
        setStep(pick == "local" ? "loading" : "mark")
    }

    return (
        <>
            {step === "mode" && <ModeSelection onPick={handleModePick}/>}
            {step === "difficulty" && <DifficultyPicker onPick={handleSkillPick}/>}
            {step === "pickOnline" && <OnlinePicker onPick={handleOnlinePick}/>}
            {step === "mark" && <MarkPicker onPick={handleMarkPick}/>}
            {step === "matchmaking" && <MatchmakingWaiting
                vsCpu={vsCpu!}
                cpuSkill={cpuSkill ?? "medium"}
                userMark={playerMark!}
                userName={userName}
                onGameReady={(data) => {
                    setOpponentName(data.opponent_name);
                    setGameState({
                        game_id: data.game_id,
                        board: data.board,
                        current_player: data.current_player,
                        winner: data.winner,
                        tie: data.tie
                    });
                    setStep("game");
                }}
                onCancel={() => {
                    setStep("mode")
                }}
            />}
            {step === "loading" && (
                <LoadingGame
                    vsCpu={vsCpu!}
                    cpuSkill={cpuSkill ?? "medium"}
                    userMark={playerMark!}
                    onGameReady={(gameState) => {
                        setGameState(gameState);
                        setStep("game");
                    }}/>)}

            {/*{step === "game" && vsCpu !== null && playerMark !== null && (
                <Game
                    username={userName}
                    opponent_name={opponentName}
                    vsCpu={vsCpu}
                    userMark={playerMark}
                    onlinePick={onlinePick ?? "local"}
                    initialState={gameState!}
                    onRestart={() =>
                        onlinePick == "online" ? setStep("matchmaking") : setStep("loading")
                    }
                    onGoToMenu={() => {
                        setVsCpu(null);
                        setCpuSkill("medium");
                        setPlayerMark(null);
                        setOnlinePick(null);
                        setGameState(null);
                        setStep("mode");
                    }}/>)}*/}
        </>
    );
}