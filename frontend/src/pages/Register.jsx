
import { useState } from 'react'
import { Link } from 'react-router-dom'
import './Register.css'
import { registerParticipant } from '../services/api'

function Register() {
  const [success, setSuccess] = useState(false)
  const [loading, setLoading] = useState(false)
const [error, setError] = useState('')

  const [form, setForm] = useState({
    fullName: '',
    registrationNumber: '',
    collegeName: '',
    phone: '',
    email: '',
    branch: '',
    section: '',
    participantId: '',
    password: '',
    confirmPassword: ''
  })

  function handleChange(e) {
    setForm({
      ...form,
      [e.target.name]: e.target.value
    })
  }

  
async function handleSubmit(e) {
  e.preventDefault()
  setError('')

  if (form.password !== form.confirmPassword) {
    setError('Passwords do not match!')
    return
  }

  if (form.password.length < 8) {
    setError('Password must contain at least 8 characters.')
    return
  }

  if (!/^[a-zA-Z0-9_-]+$/.test(form.participantId)) {
    setError('Participant ID can contain letters, numbers, _ and - only.')
    return
  }

  setLoading(true)

  try {
    const payload = {
      full_name: form.fullName.trim(),
      registration_number: form.registrationNumber.trim(),
      college_name: form.collegeName.trim(),
      phone: form.phone.trim(),
      email: form.email.trim(),
      branch: form.branch.trim(),
      section: form.section.trim(),
      participant_id: form.participantId.trim(),
      password: form.password
    }

    await registerParticipant(payload)

    setSuccess(true)

  } catch (err) {
    setError(err.message || 'Registration failed.')
  } finally {
    setLoading(false)
  }
}


  if (success) {
    return (
     <div className="register-container">
  <div className="register-card">
          <h1>REGISTRATION SUCCESSFUL!</h1>
          <p>Your registration details have been submitted.</p>

          <p>Participant ID: <strong>{form.participantId}</strong></p>

          <p>You can now proceed to login once account creation
            is connected to the database.</p>

          <Link to="/login" className="join-btn">
            Go to Login →
          </Link>
        </div>
      </div>
    )
  }

  return (
   <div className="register-container">
  <div className="register-card">
        <h1>CREATE ACCOUNT</h1>
        <p>Enter your complete details to register for BLIND TYPE.</p>

        <form onSubmit={handleSubmit}>

          <input name="fullName" placeholder="Full Name"
            value={form.fullName} onChange={handleChange} required />

          <input name="registrationNumber"
            placeholder="College Registration Number"
            value={form.registrationNumber}
            onChange={handleChange} required />

          <input name="collegeName" placeholder="College Name"
            value={form.collegeName} onChange={handleChange} required />

          <input name="phone" type="tel" placeholder="Phone Number"
            value={form.phone} onChange={handleChange} required />

          <input name="email" type="email" placeholder="Email Address"
            value={form.email} onChange={handleChange} required />

          <input name="branch" placeholder="Branch"
            value={form.branch} onChange={handleChange} required />

          <input name="section" placeholder="Section"
            value={form.section} onChange={handleChange} required />

          <hr />

          <h3>Account Login Details</h3>

          <input name="participantId"
            placeholder="Create Participant ID"
            value={form.participantId}
            onChange={handleChange} required />

          <input name="password" type="password"
            placeholder="Create Personal Password"
            value={form.password} onChange={handleChange} required />

          <input name="confirmPassword" type="password"
            placeholder="Confirm Personal Password"
            value={form.confirmPassword}
            onChange={handleChange} required />

         {error && (
  <p className="register-error" role="alert">
    {error}
  </p>
)}

<button type="submit" disabled={loading}>
  {loading ? 'Creating Account...' : 'Create My Account →'}
</button>
        </form>

        <p>
          Already registered? <Link to="/login">Login</Link>
        </p>

        <Link to="/">← Back to Home</Link>
      </div>
    </div>
  )
}

export default Register
