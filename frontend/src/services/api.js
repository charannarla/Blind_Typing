
const API_BASE_URL = 'http://127.0.0.1:8000/api/accounts'

// Register participant
export async function registerParticipant(data) {
  const response = await fetch(`${API_BASE_URL}/register/`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(data),
  })

  const result = await response.json()

  if (!response.ok) {
    throw new Error(JSON.stringify(result))
  }

  return result
}

// Login participant
export async function loginParticipant(data) {
  const response = await fetch(`${API_BASE_URL}/login/`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(data),
  })

  const result = await response.json()

  if (!response.ok) {
    throw new Error(JSON.stringify(result))
  }

  return result
}

// Get participant profile
export async function getParticipantProfile(token) {
  const response = await fetch(`${API_BASE_URL}/profile/`, {
    method: 'GET',
    headers: {
      'Authorization': `Token ${token}`,
      'Content-Type': 'application/json',
    },
  })

  const result = await response.json()

  if (!response.ok) {
    throw new Error(JSON.stringify(result))
  }

  return result
}

// Update participant profile
export async function updateParticipantProfile(token, data) {
  const response = await fetch(`${API_BASE_URL}/profile/`, {
    method: 'PATCH',
    headers: {
      'Authorization': `Token ${token}`,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(data),
  })

  const result = await response.json()

  if (!response.ok) {
    throw new Error(JSON.stringify(result))
  }

  return result
}




// Reusable API request for competitions and other authenticated endpoints
export async function apiRequest(endpoint, options = {}) {
  const token = localStorage.getItem('blindTypeToken')

  const response = await fetch(
    `http://127.0.0.1:8000/api${endpoint}`,
    {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...(token ? { Authorization: `Token ${token}` } : {}),
        ...options.headers,
      },
    }
  )

  const data = await response.json().catch(() => ({}))

  if (!response.ok) {
    throw new Error(
  data.error ||
  data.detail ||
  data.message ||
  Object.entries(data)
    .map(([field, errors]) =>
      `${field}: ${
        Array.isArray(errors) ? errors.join(', ') : errors
      }`
    )
    .join('\n') ||
  'API request failed.'
)
  }

  return data
}
