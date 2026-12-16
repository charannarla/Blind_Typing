
import { useState } from 'react'
import { Link } from 'react-router-dom'
import './JoinPracticeRoom.css'

function JoinPracticeRoom() {
  const [roomId, setRoomId] = useState('')
  const [password, setPassword] = useState('')

  function handleJoin(e) {
    e.preventDefault()

    alert('Practice room verification will be connected next.')
  }

  return (
    <div className="practice-join-page">
      <div className="practice-join-card">

        <div className="practice-join-heading">
          <span>PARTICIPANT ZONE</span>
          <h1>JOIN PRACTICE ROOM</h1>
          <p>
            Connect with your friends and improve your
            typing skills together.
          </p>
        </div>

        <div className="practice-join-icon">
          ⌨
        </div>

        <form
          className="practice-join-form"
          onSubmit={handleJoin}
        >
          <label>Practice Room ID</label>

          <input
            type="text"
            placeholder="Enter your Room ID"
            value={roomId}
            onChange={e => setRoomId(e.target.value)}
            required
          />

          <label>Room Password</label>

          <input
            type="password"
            placeholder="Enter Room Password"
            value={password}
            onChange={e => setPassword(e.target.value)}
            required
          />

          <button type="submit">
            Join Practice Room →
          </button>
        </form>

        <div className="practice-join-note">
          <span>ⓘ</span>
          Enter the credentials shared by the person
          who created the practice room.
        </div>

        <Link
          to="/dashboard"
          className="practice-join-back"
        >
          ← Back to Dashboard
        </Link>

      </div>
    </div>
  )
}

export default JoinPracticeRoom
