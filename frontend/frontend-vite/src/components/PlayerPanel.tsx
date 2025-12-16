interface Player {
    name: string | null;
    mark: "X" | "O";
    isTurn: boolean;
}

interface PlayerPanelProps {
    player: Player;
    position: "left" | "right";
    label: string;
}

export default function PlayerPanel({ player, position, label }: PlayerPanelProps) {
    return (
        <div
            style={{
                position: "absolute",
                top: "20px",
                [position]: "20px",
                display: "flex",
                flexDirection: "column",
                alignItems: position === "left" ? "flex-start" : "flex-end",
                padding: "1rem",
                color: "#fff",
                backgroundColor: "rgba(0,0,0,0.3)",
                borderRadius: "12px",
                minWidth: "150px",
            }}
        >
            <span style={{ fontSize: "1.2rem", fontWeight: "bold" }}>{player.name ? player.name : "player"}</span>
            <span style={{ fontSize: "2rem", margin: "0.5rem 0" }}>{player.mark}</span>
            <span
                style={{
                    fontStyle: "italic",
                    fontSize: "0.9rem",
                    color: label.includes("Your") || label.includes("Opponent's") ? "#0f0" : "#aaa",
                }}
            >
                {label}
            </span>
        </div>
    );
}