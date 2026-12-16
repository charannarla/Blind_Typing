
import { useState, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import './CreateOfficialCompetition.css'
import { apiRequest } from '../services/api'
// import {
//   saveRoom,
//   getRoom,
//   removeRoom
// } from '../utils/competitionStorage'
// import { apiRequest } from '../services/api'  =>We can remove this,
//I am removing this due to making this as store in django database instead store on local storage

function CreateOfficialCompetition() {
  const [competitionName, setCompetitionName] = useState('')
  const [passage, setPassage] = useState('')
  const [duration, setDuration] = useState(5)
  const [accuracyLimit, setAccuracyLimit] = useState(85)
  const [password, setPassword] = useState('')
  const [roomId, setRoomId] = useState('')
  const [created, setCreated] = useState(false)
  const [participants, setParticipants] = useState([])
  const [startMode, setStartMode] = useState('together')

  const navigate = useNavigate()

  useEffect(() => {
  if (!created || !roomId) return

  const refresh = async () => {
    try {
      const data = await apiRequest(
        `/competitions/${roomId}/participants/`
      )

      setParticipants(data.participants || [])
    } catch (error) {
      console.error('Participant refresh error:', error)
    }
  }

  refresh()

  const interval = setInterval(refresh, 2000)

  return () => clearInterval(interval)
}, [created, roomId])

    

  async function createCompetition(e) {
  e.preventDefault()

  if (passage.trim().length < 20) {
    alert('Passage must contain at least 20 characters.')
    return
  }

  if (password.trim().length < 4) {
    alert('Password must contain at least 4 characters.')
    return
  }

  try {
    const userData = localStorage.getItem('blindTypeUser')

    if (!userData) {
      alert('Please login first.')
      navigate('/login')
      return
    }

    const user = JSON.parse(userData)

const fullName =
  user.fullName ||
  user.full_name

if (!fullName) {
  alert('User name not found. Please update your profile.')
  return
}

    const data = await apiRequest('/competitions/create/', {
      method: 'POST',
      body: JSON.stringify({
        room_name: competitionName.trim(),
      host_name: fullName,
        password: password,
        passage: passage.trim(),
       duration: Number(duration) * 60,
       start_mode: startMode
      })
    })

    const room = data.room

    setRoomId(room.room_code)
    setCreated(true)

    alert('Official competition created successfully!')

  } catch (error) {
    console.error('Competition creation error:', error)
    alert(error.message || 'Unable to create competition.')
  }
}

  async function copyText(value, label) {
    try {
      await navigator.clipboard.writeText(value)
      alert(label + ' copied successfully!')
    } catch {
      alert('Unable to copy. Please copy it manually.')
    }
  }

  // function startCompetition() {


async function startCompetition() {
  if (participants.length === 0) {
    alert('No participants have joined yet.')
    return
  }

  // Individual mode: enter the typing screen first.
  // Each participant starts their own attempt there.
  if (startMode === 'individual') {
    navigate('/typing-competition', {
      state: {
        roomCode: roomId,
        competitionName,
        passage,
        duration: Number(duration),
        accuracyThreshold: Number(accuracyLimit),
        startMode: 'individual',
        status: 'Waiting',
        startedAt: null,
        competitionType: 'official',
        isConductor: true,
        participantId:
          participants.find(p => p.is_host)?.id
      }
    })
    return
  }

  // Together mode: conductor starts the entire room.
  const confirmed = window.confirm(
    'Start this competition for all participants?'
  )

  if (!confirmed) return

  try {
    const data = await apiRequest('/competitions/start/', {
      method: 'POST',
      body: JSON.stringify({
        room_code: roomId.trim().toUpperCase()
      })
    })

    navigate('/typing-competition', {
      state: {
        roomCode: roomId,
        competitionName,
        passage,
        duration: Number(duration),
        accuracyThreshold: Number(accuracyLimit),
        startMode: 'together',
        status: 'In Progress',
        startedAt: data.started_at,
        competitionType: 'official',
        isConductor: true,
        participantId:
          participants.find(p => p.is_host)?.id
      }
    })

  } catch (error) {
    console.error('Competition start error:', error)
    alert(error.message || 'Unable to start competition.')
  }
}



  //}

 
function cancelCompetition() {
  const confirmed = window.confirm(
    'Are you sure you want to leave this waiting room?'
  )

  if (!confirmed) return

  setCreated(false)
  setRoomId('')
  setPassword('')
  setParticipants([])
  setCompetitionName('')
  setPassage('')
}


  return (
    <div className="create-official-page">
      <div className="create-official-container">

        <div className="create-official-header">
          <span className="create-official-tag">CONDUCTOR PANEL</span>
          <h1>Official Competition</h1>
          <p>
            Create, manage, and launch your official typing competition.
          </p>
        </div>

        {!created ? (
          <form
            className="create-official-form"
            onSubmit={createCompetition}
          >
            <div className="create-form-section">
              <h3><span>01</span> Competition Details</h3>

              <label>Competition Name</label>
              <input
                type="text"
                placeholder="Enter competition name"
                value={competitionName}
                onChange={e => setCompetitionName(e.target.value)}
                required
              />
            </div>

            <div className="create-form-section">
              <h3><span>02</span> Typing Passage</h3>

              <label>Official Passage</label>
              <textarea
                placeholder="Paste the official typing passage here..."
                value={passage}
                onChange={e => setPassage(e.target.value)}
                rows={7}
                required
              />

              <p className="create-form-hint">
                Minimum 20 characters required.
              </p>
            </div>

            <div className="create-form-section">
              <h3><span>03</span> Competition Settings</h3>

              <div className="create-settings-grid">
                <div>
                  <label>Duration (minutes)</label>
                  <input
                    type="number"
                    min="1"
                    max="60"
                    value={duration}
                    onChange={e => setDuration(e.target.value)}
                    required
                  />
                </div>

                <div>
                  <label>Minimum Accuracy (%)</label>
                  <input
                    type="number"
                    min="1"
                    max="100"
                    value={accuracyLimit}
                    onChange={e => setAccuracyLimit(e.target.value)}
                    required
                  />
                </div>
              </div>

              <p className="create-form-hint">
                Participants must meet this accuracy requirement to qualify
                for speed points.
              </p>
            </div>
            <div className="create-form-section">
  <h3><span>04</span> Competition Start Mode</h3>

  <label>
    <input
      type="radio"
      name="startMode"
      value="together"
      checked={startMode === 'together'}
      onChange={() => setStartMode('together')}
    />
    Start Together
  </label>

  <p className="create-form-hint">
    The conductor starts the competition for everyone.
  </p>

  <label>
    <input
      type="radio"
      name="startMode"
      value="individual"
      checked={startMode === 'individual'}
      onChange={() => setStartMode('individual')}
    />
    Individual Start
  </label>

  <p className="create-form-hint">
    Each participant starts their own attempt independently.
  </p>
</div>

            <div className="create-form-section">
              <h3><span>04</span> Room Security</h3>

              <label>Competition Password</label>
              <input
                type="password"
                placeholder="Create a room password"
                value={password}
                onChange={e => setPassword(e.target.value)}
                minLength={4}
                required
              />
            </div>

            <button
              type="submit"
              className="create-official-submit"
            >
              Create Competition <span>→</span>
            </button>
          </form>
        ) : (
          <div className="official-waiting-room">

            <div className="waiting-room-heading">
              <span className="waiting-status">
                <span className="status-dot"></span>
                WAITING FOR PARTICIPANTS
              </span>
              <h2>Competition Waiting Room</h2>
              <p>Your competition has been created successfully.</p>
            </div>

            <div className="waiting-summary">
              <h3>{competitionName}</h3>
              <div className="waiting-summary-grid">
                <div>
                  <span>Duration</span>
                  <strong>{duration} minutes</strong>
                </div>
                <div>
                  <span>Accuracy Requirement</span>
                  <strong>{accuracyLimit}%</strong>
                </div>
              </div>
            </div>

            <div className="credential-item">
     <div>
    <span>START MODE</span>
    <strong>
      {startMode === 'together'
        ? 'Start Together'
        : 'Individual Start'}     {/*start without modify by user*/} 
    </strong>
     </div>


              <div className="credential-item">
                <div>
                  <span>ROOM ID</span>
                  <strong>{roomId}</strong>
                </div>
                
                <button
                  type="button"
                  onClick={() => copyText(roomId, 'Room ID')}
                >
                  Copy ID
                </button>
              </div>
              <div className="create-form-section">
  <h3><span>04</span> Competition Start Mode</h3>

  <label>
    <input
      type="radio"
      name="startMode"
      value="together"
      checked={startMode === 'together'}
      onChange={() => setStartMode('together')}
    />
    Start Together
  </label>

  <p className="create-form-hint">
    The conductor starts the competition. All participants
    receive the same start time.
  </p>

  <label>
    <input
      type="radio"
      name="startMode"
      value="individual"
      checked={startMode === 'individual'}
      onChange={() => setStartMode('individual')}
    />
    Individual Start
    </label>

    <p className="create-form-hint">
      Each participant starts their own timer independently.
    </p>
  </div>

              <div className="credential-item">
                <div>
                  <span>ROOM PASSWORD</span>
                  <strong>••••••••</strong>
                </div>
                <button
                  type="button"
                  onClick={() => copyText(password, 'Password')}
                >
                  Copy Password
                </button>
              </div>
            </div>

            <div className="participant-section">
              <div className="participant-heading">
                <h3>Participant Waiting Area</h3>
                <span>{participants.length} Joined</span>
              </div>

              {participants.length === 0 ? (
                <div className="empty-participants">
                  <span>⌛</span>
                  <p>Waiting for participants to join...</p>
                  <small>This list refreshes automatically.</small>
                </div>
              ) : (
                <div className="participant-list">
                  {participants.map((participant, index) => (
                    <div
       className="participant-item"
       key={participant.id || index}
  >
    <div className="participant-avatar">
    {(participant.participant_name || 'P')
      .charAt(0)
      .toUpperCase()}
    </div>

    <div>
    <strong>{participant.participant_name}</strong>
    <span>{participant.is_host ? 'Conductor' : 'Participant'}</span>
  </div>

  <span className="participant-joined">
    Joined
  </span>
</div>
                  ))}
                </div>
              )}
            </div>

            <div className="official-passage-preview">
              <h3>Official Typing Passage</h3>
              <div>{passage}</div>
            </div>

            <div className="conductor-controls">
              <h3>Conductor Controls</h3>

              <button
                type="button"
                className="start-official-btn"
                onClick={startCompetition}
                disabled={participants.length === 0}
              >
               {startMode === 'together'
  ? 'Start Competition'
  : 'Start My Individual Attempt'}
<span>→</span>
              </button>

              <button
                type="button"
                className="cancel-official-btn"
                onClick={cancelCompetition}
              >
                Cancel Competition
              </button>
            </div>
          </div>
        )}

        <Link to="/dashboard" className="create-official-back">
          ← Back to Dashboard
        </Link>

      </div>
    </div>
  )
}

export default CreateOfficialCompetition
