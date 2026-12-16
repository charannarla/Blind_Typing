import './OfficialCompetition.css'
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { apiRequest } from '../services/api'
function OfficialCompetition() {
  const [roomId, setRoomId] = useState('')
  const [password, setPassword] = useState('')
  const [loading, setLoading] = useState(false)

  const navigate = useNavigate()

 
async function handleJoin(e) {
  e.preventDefault()

  if (loading) return

  setLoading(true)

  try {
    const data = await apiRequest('/competitions/join/', {
      method: 'POST',
      body: JSON.stringify({
        room_code: roomId.trim().toUpperCase(),
        password: password
      })
    })

    const room = data.room
    const participant = data.participant

    alert('Successfully joined the competition!')

    navigate('/typing-competition', {
      state: {
        roomCode: room.room_code,
        competitionName: room.room_name,
        passage: room.passage,
        duration: room.duration / 60,
        startMode: room.start_mode,
        status: 'Waiting',
        startedAt: room.started_at,
        competitionType: 'official',
        isConductor: false,
        participantId: participant.id,
        participant
      }
    })

  } catch (error) {
    console.error('Joining error:', error)
    alert(error.message || 'Unable to join competition.')
  } finally {
    setLoading(false)
  }
}


  
  return (
    <div className="official-page">
      <div className="official-card">

        <div className="official-heading">
          <span>PARTICIPANT ZONE</span>
          <h1>OFFICIAL COMPETITION</h1>
          <p>
            Enter the credentials provided by your conductor.
          </p>
        </div>

        <form className="official-form" onSubmit={handleJoin}>

          <label>Competition Room ID</label>
          <input
            type="text"
            placeholder="Enter Competition Room ID"
            value={roomId}
            onChange={e => setRoomId(e.target.value)}
            required
          />

          <label>Competition Password</label>
          <input
            type="password"
            placeholder="Enter Competition Password"
            value={password}
            onChange={e => setPassword(e.target.value)}
            required
          />

          <button
            className="official-submit"
            type="submit"
            disabled={loading}
          >
            {loading ? 'Joining...' : 'Join Competition →'}
          </button>

        </form>

        <div className="official-note">
          Your registered participant details will automatically
          be associated with your competition submission.
        </div>

        <Link to="/dashboard" className="official-back">
          ← Back to Dashboard
        </Link>

      </div>
    </div>
  )
}

export default OfficialCompetition
