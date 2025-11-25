import {useState} from "react";
import {useNavigate} from "react-router-dom";
import ModeSelection from "./ModeSelection";
import DifficultyPicker from "./DifficultyPicker";
import MarkPicker from "./MarkPicker";

export default function Boxes() {
    const [step, setStep] = useState<"mode" | "difficulty" | "mark">("mode");

    const [vsCpu, setVsCpu] = useState<boolean | null>(null);
    const [cpuSkill, setCpuSkill] = useState<"easy" | "medium" | "hard" | null>(null);
    const [playerMark, setPlayerMark] = useState<"X" | "O" | null>(null);

    const navigate = useNavigate();

    function handleModePick(cpu: boolean) {
        setVsCpu(cpu);
        if (cpu) {
            setStep("difficulty");
        } else {
            // Human-vs-human
            navigate("/tictactoe", {
                state: {
                    vs_cpu: false,
                    player_mark: "X",
                    cpu_skill: null,
                }
            });
        }
    }

    function handleSkillPick(skill: "easy" | "medium" | "hard") {
        setCpuSkill(skill);
        setStep("mark");
    }

    function handleMarkPick(mark: "X" | "O") {
        setPlayerMark(mark);
        navigate("/tictactoe", {
            state: {
                vs_cpu: vsCpu,
                player_mark: mark,
                cpu_skill: cpuSkill
            }
        });
    }

    return (
        <>
            {step === "mode" && <ModeSelection onPick={handleModePick}/>}
            {step === "difficulty" && <DifficultyPicker onPick={handleSkillPick}/>}
            {step === "mark" && <MarkPicker onPick={handleMarkPick}/>}
        </>
    );
}