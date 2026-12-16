
import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import {
  getParticipantProfile,
  updateParticipantProfile
} from '../services/api'
import './Profile.css'

function Profile() {
  const [participant, setParticipant] = useState(null)
  const [form, setForm] = useState({})
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [editing, setEditing] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  const navigate = useNavigate()

  useEffect(() => {
    async function loadProfile() {
      const token = localStorage.getItem('blindTypeToken')

      if (!token) {
        navigate('/login')
        return
      }

      try {
        const result = await getParticipantProfile(token)

        setParticipant(result.participant)
        setForm({
          full_name: result.participant.full_name || '',
          college_name: result.participant.college_name || '',
          email: result.participant.email || '',
          branch: result.participant.branch || '',
          section: result.participant.section || ''
        })

      } catch (err) {
        setError(err.message)
      } finally {
        setLoading(false)
      }
    }

    loadProfile()
  }, [navigate])

  function handleChange(e) {
    setForm({
      ...form,
      [e.target.name]: e.target.value
    })
  }

  async function handleSave(e) {
    e.preventDefault()

    const token = localStorage.getItem('blindTypeToken')

    setSaving(true)
    setError('')
    setSuccess('')

    try {
     const result = await updateParticipantProfile(token, form)

setParticipant(result.participant)

// Synchronize updated profile with localStorage
const existingUser = JSON.parse(
  localStorage.getItem('blindTypeUser') || '{}'
)

const updatedUser = {
  ...existingUser,
  fullName: result.participant.full_name,
  full_name: result.participant.full_name,
  email: result.participant.email,
  collegeName: result.participant.college_name,
  branch: result.participant.branch,
  section: result.participant.section
}

localStorage.setItem(
  'blindTypeUser',
  JSON.stringify(updatedUser)
)
      setForm({
        full_name: result.participant.full_name || '',
        college_name: result.participant.college_name || '',
        email: result.participant.email || '',
        branch: result.participant.branch || '',
        section: result.participant.section || ''
      })

      setEditing(false)
      setSuccess('Profile updated successfully!')

    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  function cancelEditing() {
    setForm({
      full_name: participant.full_name || '',
      college_name: participant.college_name || '',
      email: participant.email || '',
      branch: participant.branch || '',
      section: participant.section || ''
    })

    setEditing(false)
    setError('')
  }

  if (loading) {
    return <div className="profile-message">Loading profile...</div>
  }

  if (!participant) {
    return (
      <div className="profile-message">
        Unable to load your profile.
        <button onClick={() => navigate('/login')}>
          Login again
        </button>
      </div>
    )
  }

  const fields = [
    ['Participant ID', participant.participant_id],
    ['Registration Number', participant.registration_number],
    ['Phone Number', participant.phone_masked],
  ]

  return (
    <div className="profile-page">

      <div className="profile-header">
        <Link to="/dashboard">← Dashboard</Link>
        <h1>My Profile</h1>
        <p>Your BLIND TYPE participant information.</p>
      </div>

      <div className="profile-card">

        <div className="profile-avatar">
          {participant.full_name?.charAt(0).toUpperCase()}
        </div>

        <h2>{participant.full_name}</h2>
        <span>{participant.participant_id}</span>

        {success && (
          <div className="profile-success">{success}</div>
        )}

        {error && (
          <div className="profile-error">{error}</div>
        )}

        {editing ? (

          <form className="profile-details" onSubmit={handleSave}>

            {[
              ['Full Name', 'full_name'],
              ['College Name', 'college_name'],
              ['Email', 'email'],
              ['Branch', 'branch'],
              ['Section', 'section']
            ].map(([label, name]) => (
              <div className="profile-detail" key={name}>
                <label>{label}</label>

                <input
                  type={name === 'email' ? 'email' : 'text'}
                  name={name}
                  value={form[name]}
                  onChange={handleChange}
                  required
                />
              </div>
            ))}

            <div className="profile-actions">
              <button type="submit" disabled={saving}>
                {saving ? 'Saving...' : 'Save Changes'}
              </button>

              <button
                type="button"
                onClick={cancelEditing}
                disabled={saving}
              >
                Cancel
              </button>
            </div>

          </form>

        ) : (

          <>
            <div className="profile-details">

              {[
                ['Full Name', participant.full_name],
                ...fields,
                ['College Name', participant.college_name],
                ['Email', participant.email],
                ['Branch', participant.branch],
                ['Section', participant.section]
              ].map(([label, value]) => (
                <div className="profile-detail" key={label}>
                  <span>{label}</span>
                  <strong>{value || 'Not available'}</strong>
                </div>
              ))}

            </div>

            <button
              className="profile-edit-btn"
              onClick={() => {
                setEditing(true)
                setSuccess('')
                setError('')
              }}
            >
              Edit Profile →
            </button>
          </>
        )}

      </div>
    </div>
  )
}

export default Profile
