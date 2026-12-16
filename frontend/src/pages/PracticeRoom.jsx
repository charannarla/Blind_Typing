
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import './PracticeRoom.css'

const randomPassages = [
  'Technology continues to transform the way people learn, communicate and work. Consistent practice helps students improve their typing speed and accuracy.',
  'Success is not achieved in a single day. Regular effort, patience and dedication help us develop valuable skills and reach our goals.',
  'Programming is the art of solving problems through logical thinking. Every small improvement builds confidence and helps us become better developers.',
  'The future belongs to those who keep learning, exploring and adapting. Knowledge becomes powerful when we use it to create something meaningful.',
  'Great achievements begin with simple actions. Stay focused, practise consistently and remember that progress matters more than perfection.'
]

function PracticeRoom() {
  const navigate = useNavigate()

  const [mode, setMode] = useState('solo')
  const [startMode, setStartMode] = useState('individual')
  const [contentMode, setContentMode] = useState('random')
  const [passage, setPassage] = useState('')
  const [duration, setDuration] = useState('1')
  const [password, setPassword] = useState('')
  const [roomId, setRoomId] = useState('')
  const [created, setCreated] = useState(false)
  const [finalPassage, setFinalPassage] = useState('')
  const [error, setError] = useState('')

  function generateRoomId() {
    return `BLIND${Math.floor(100000 + Math.random() * 900000)}`
  }

  function getSelectedPassage() {
    if (contentMode === 'custom') {
      return passage.trim()
    }

    const randomIndex = Math.floor(Math.random() * randomPassages.length)
    return randomPassages[randomIndex]
  }

  function createRoom(e) {
    e.preventDefault()
    setError('')

    const selectedPassage = getSelectedPassage()

    if (!selectedPassage) {
      setError('Please enter a passage before continuing.')
      return
    }

    if (Number(duration) < 1 || Number(duration) > 30) {
      setError('Duration must be between 1 and 30 minutes.')
      return
    }

    if (mode === 'group' && password.trim().length < 4) {
      setError('Group room password must contain at least 4 characters.')
      return
    }

    const generatedId = mode === 'group' ? generateRoomId() : ''

    setRoomId(generatedId)
    setFinalPassage(selectedPassage)
    setCreated(true)
  }

 function startPractice() {
  navigate('/typing-competition', {
    state: {
      competitionType: 'practice',
      practiceMode: mode,
      startMode: mode === 'group' ? startMode : 'individual',
      roomId,
      password: mode === 'group' ? password : '',
      passage: finalPassage,
      duration: Number(duration),

      // Added fields
      isConductor: true,
      status: 'Waiting'
    }
  })
}

  function resetForm() {
    setMode('solo')
    setStartMode('individual')
    setContentMode('random')
    setPassage('')
    setDuration('1')
    setPassword('')
    setRoomId('')
    setFinalPassage('')
    setCreated(false)
    setError('')
  }

  if (created) {
    return (
      <div className="practice-page">
        <div className="practice-card practice-success">
          <div className="practice-heading">
            <span className="practice-tag">PRACTICE ROOM</span>
            <h1>Room Created Successfully!</h1>
            <p>Your practice session is ready. Get set to type.</p>
          </div>

          {mode === 'group' && (
            <div className="practice-room-details">
              <p className="practice-hint">Share this room ID with your friends</p>
              <div className="practice-room-id">{roomId}</div>
              <p className="practice-hint">
                They can use this ID to join your practice room.
              </p>
            </div>
          )}

          <div className="practice-summary">
            <div>
              <span>Practice Mode</span>
              <strong>{mode === 'solo' ? 'Solo Practice' : 'Group Practice'}</strong>
            </div>

            <div>
              <span>Duration</span>
              <strong>{duration} minute(s)</strong>
            </div>

            {mode === 'group' && (
              <div>
                <span>Start Mode</span>
                <strong>
                  {startMode === 'together' ? 'Start Together' : 'Individual Start'}
                </strong>
              </div>
            )}
          </div>

          <div className="practice-passage">
            <h3>Selected Passage</h3>
            <p>{finalPassage}</p>
          </div>

          <button
            type="button"
            className="practice-submit"
            onClick={startPractice}
          >
            Start Typing
          </button>

          <button
            type="button"
            className="practice-secondary"
            onClick={resetForm}
          >
            Create Another Room
          </button>

          <Link to="/dashboard" className="practice-back">
            Back to Dashboard
          </Link>
        </div>
      </div>
    )
  }
  

  return (
    <div className="practice-page">
      <div className="practice-card">
        <div className="practice-heading">
          <span className="practice-tag">BLIND TYPE</span>
          <h1>Create Practice Room</h1>
          <p>Set up your typing session and improve your speed.</p>
        </div>

        <form onSubmit={createRoom}>
          <div className="practice-section">
            <h3>01. Choose Practice Mode</h3>

            <div className="practice-options">
              <label className={`practice-option ${mode === 'solo' ? 'active' : ''}`}>
                <input
                  type="radio"
                  name="practiceMode"
                  value="solo"
                  checked={mode === 'solo'}
                  onChange={() => setMode('solo')}
                />
                <span className="option-icon">⌨️</span>
                <span>
                  <strong>Solo Practice</strong>
                  <small>Practise independently</small>
                </span>
              </label>

              <label className={`practice-option ${mode === 'group' ? 'active' : ''}`}>
                <input
                  type="radio"
                  name="practiceMode"
                  value="group"
                  checked={mode === 'group'}
                  onChange={() => setMode('group')}
                />
                <span className="option-icon">👥</span>
                <span>
                  <strong>Group Practice</strong>
                  <small>Practise with friends</small>
                </span>
              </label>
            </div>
          </div>

          {mode === 'group' && (
            <div className="practice-section">
              <h3>02. Choose Starting Method</h3>

              <div className="practice-options">
                <label className={`practice-option ${startMode === 'individual' ? 'active' : ''}`}>
                  <input
                    type="radio"
                    name="startMode"
                    value="individual"
                    checked={startMode === 'individual'}
                    onChange={() => setStartMode('individual')}
                  />
                  <span>
                    <strong>Individual Start</strong>
                    <small>Each participant starts separately</small>
                  </span>
                </label>

                <label className={`practice-option ${startMode === 'together' ? 'active' : ''}`}>
                  <input
                    type="radio"
                    name="startMode"
                    value="together"
                    checked={startMode === 'together'}
                    onChange={() => setStartMode('together')}
                  />
                  <span>
                    <strong>Start Together</strong>
                    <small>Everyone starts at the same time</small>
                  </span>
                </label>
              </div>

              <label className="practice-label" htmlFor="roomPassword">
                Room Password
              </label>
              <input
                id="roomPassword"
                type="password"
                placeholder="Create a room password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                minLength={4}
                required
              />
              <p className="practice-hint">
                Share the password only with people you want to join.
              </p>
            </div>
          )}

          <div className="practice-section">
            <h3>{mode === 'group' ? '03' : '02'}. Choose Typing Content</h3>

            <div className="practice-options">
              <label className={`practice-option ${contentMode === 'random' ? 'active' : ''}`}>
                <input
                  type="radio"
                  name="contentMode"
                  value="random"
                  checked={contentMode === 'random'}
                  onChange={() => setContentMode('random')}
                />
                <span>
                  <strong>Random Passage</strong>
                  <small>Get a randomly selected passage</small>
                </span>
              </label>

              <label className={`practice-option ${contentMode === 'custom' ? 'active' : ''}`}>
                <input
                  type="radio"
                  name="contentMode"
                  value="custom"
                  checked={contentMode === 'custom'}
                  onChange={() => setContentMode('custom')}
                />
                <span>
                  <strong>Custom Passage</strong>
                  <small>Type or paste your own content</small>
                </span>
              </label>
            </div>

            {contentMode === 'custom' && (
              <>
                <label className="practice-label" htmlFor="customPassage">
                  Your Passage
                </label>
                <textarea
                  id="customPassage"
                  rows="5"
                  placeholder="Enter your typing passage here..."
                  value={passage}
                  onChange={(e) => setPassage(e.target.value)}
                  required
                />
                <p className="practice-hint">
                  Use a passage with enough text for your practice session.
                </p>
              </>
            )}
          </div>

      
<div className="practice-section">
  <h3>{mode === 'group' ? '04' : '03'}. Set Duration</h3>

  <label className="practice-label" htmlFor="duration">
    Practice Duration
  </label>

  <input
    id="duration"
    type="number"
    min="1"
    max="60"
    value={duration}
    onChange={(e) => setDuration(e.target.value)}
    required
  />
</div>


          {error && (
            <p className="practice-error" role="alert">
              {error}
            </p>
          )}

          <button type="submit" className="practice-submit">
            Create Practice Room
          </button>
        </form>

        <Link to="/dashboard" className="practice-back">
          ← Back to Dashboard
        </Link>
      </div>
    </div>
  )
}

export default PracticeRoom
