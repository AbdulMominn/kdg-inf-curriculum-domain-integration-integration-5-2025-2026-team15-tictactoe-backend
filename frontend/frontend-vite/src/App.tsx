import "./App.css"
import {Routes, Route} from "react-router-dom"
import MainMenu from "./pages/MainMenu.tsx"

export default function App() {
    return (
        <Routes>
            <Route path="/" element={<MainMenu/>}/>
        </Routes>
    )
}
