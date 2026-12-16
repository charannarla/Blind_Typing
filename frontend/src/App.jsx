
import { Routes, Route } from 'react-router-dom'
import Home from './Home'
import JoinCompetition from './pages/JoinCompetition'
import Register from './pages/Register'
import Login from './pages/Login'
import Dashboard from './pages/Dashboard'
import OfficialCompetition from './pages/OfficialCompetition'
import PracticeRoom from './pages/PracticeRoom'
import JoinPracticeRoom from './pages/JoinPracticeRoom'
import TypingCompetition from './pages/TypingCompetition'
import CreateOfficialCompetition from './pages/CreateOfficialCompetition'
import HowToPlay from "./pages/HowToPlay";
import Profile from './pages/Profile'
import Performance from './pages/Performance'

function App() {
  return (
    <Routes>
      <Route path="/" element={<Home />} />
      <Route path="/join" element={<JoinCompetition />} />
      <Route path="/register" element={<Register />} />
      <Route path="/login" element={<Login />} />
      <Route path="/dashboard" element={<Dashboard />} />
      <Route path="/official-competition" element={<OfficialCompetition />} />
      <Route path="/practice-room" element={<PracticeRoom />} />
      <Route path="/join-practice" element={<JoinPracticeRoom />} />
      <Route path="/typing-competition" element={<TypingCompetition />} />
      <Route path="/how-to-play" element={<HowToPlay />} />
      <Route path="/profile" element={<Profile />} />
<Route path="/performance" element={<Performance />} />
<Route path="/profile" element={<Profile />} />
      <Route
  path="/create-official-competition"
  element={<CreateOfficialCompetition />}
/>
    </Routes>
  )
}

export default App
