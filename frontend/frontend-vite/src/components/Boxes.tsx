import {useState} from "react";
import ModeSelection from "./ModeSelection";
import DifficultyPicker from "./DifficultyPicker";
import MarkPicker from "./MarkPicker";
import Game from "./Game"

export default function Boxes() {
    const [step, setStep] = useState<"mode" | "difficulty" | "mark" | "game">("mode");

    const [vsCpu, setVsCpu] = useState<boolean | null>(null);
    const [cpuSkill, setCpuSkill] = useState<"easy" | "medium" | "hard" | null>(null);
    const [playerMark, setPlayerMark] = useState<"X" | "O" | null>(null);

    function handleModePick(cpu: boolean) {
        setVsCpu(cpu);
        if (cpu) {
            setStep("difficulty");
        } else {
            // Human-vs-human
            setPlayerMark("X");
            setStep("game");
        }
    }

    function handleSkillPick(skill: "easy" | "medium" | "hard") {
        setCpuSkill(skill);
        setStep("mark");
    }

    function handleMarkPick(mark: "X" | "O") {
        setPlayerMark(mark);
        setStep("game");
    }

    return (
        <>
            {step === "mode" && <ModeSelection onPick={handleModePick}/>}
            {step === "difficulty" && <DifficultyPicker onPick={handleSkillPick}/>}
            {step === "mark" && <MarkPicker onPick={handleMarkPick}/>}
            {step === "game" && vsCpu !== null && playerMark !== null && (
                <Game
                    vsCpu={vsCpu}
                    cpuSkill={cpuSkill ?? "medium"}
                    userMark={playerMark}
                    onGoToMenu={() => {
                        setVsCpu(null);
                        setCpuSkill("medium");
                        setPlayerMark(null);
                        setStep("mode")
                    }}
                />
            )}
        </>
    );
}