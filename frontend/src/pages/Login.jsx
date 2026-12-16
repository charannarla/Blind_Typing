
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import './Login.css'
import { loginParticipant } from '../services/api'

function Login() {
  const [participantId, setParticipantId] = useState('')
  const [password, setPassword] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const navigate = useNavigate()

  async function handleLogin(e) {
    e.preventDefault()
    setError('')
    setLoading(true)

    // Clear previous session before a new login
    localStorage.removeItem('blindTypeToken')
    localStorage.removeItem('blindTypeUser')

    try {
      const data = await loginParticipant({
        participant_id: participantId.trim(),
        password
      })

      // Validate login response
      if (!data.token || !data.participant) {
        throw new Error('Invalid login response from server.')
      }

      // Save authentication token
      localStorage.setItem('blindTypeToken', data.token)

      // Save participant information
      localStorage.setItem(
        'blindTypeUser',
        JSON.stringify(data.participant)
      )

      // Navigate after successful login
      navigate('/dashboard')

    } catch (err) {
      setError(err.message || 'Login failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="login-container">
      <div className="login-card">
        <h1>PARTICIPANT LOGIN</h1>
        <p>Login to access your BLIND TYPE account.</p>

        <form onSubmit={handleLogin}>
          <input
            type="text"
            placeholder="Participant ID"
            value={participantId}
            onChange={(e) => setParticipantId(e.target.value)}
            required
          />

          <input
            type="password"
            placeholder="Personal Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />

          {error && (
            <p className="login-error" role="alert">
              {error}
            </p>
          )}

          <button type="submit" disabled={loading}>
            {loading ? 'Logging in...' : 'Login →'}
          </button>
        </form>

        <p>
          Don't have an account? <Link to="/register">Register</Link>
        </p>

        <Link to="/">← Back to Home</Link>
      </div>
    </div>
  )
}

export default Login
