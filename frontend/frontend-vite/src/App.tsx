import "./App.css"
import {Routes, Route} from "react-router-dom"
import MainMenu from "./pages/MainMenu.tsx"
import Game from "./pages/Game.tsx";

export default function App() {
    return (
        <Routes>
            <Route path="/" element={<MainMenu/>}/>
            <Route path="/tictactoe" element={<Game/>}/>
        </Routes>
    )
}
