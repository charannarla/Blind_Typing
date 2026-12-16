const STORAGE_KEY = 'blindTypePracticeRooms'

export function getPracticeRooms() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY)) || []
  } catch {
    return []
  }
}

export function getPracticeRoom(roomId) {
  return getPracticeRooms().find(
    room => room.roomId === roomId
  )
}

export function savePracticeRoom(room) {
  const rooms = getPracticeRooms()

  const updatedRooms = [
    ...rooms.filter(item => item.roomId !== room.roomId),
    room
  ]

  localStorage.setItem(
    STORAGE_KEY,
    JSON.stringify(updatedRooms)
  )
}

export function updatePracticeRoom(roomId, updates) {
  const rooms = getPracticeRooms()

  const updatedRooms = rooms.map(room =>
    room.roomId === roomId
      ? { ...room, ...updates }
      : room
  )

  localStorage.setItem(
    STORAGE_KEY,
    JSON.stringify(updatedRooms)
  )
}

export function removePracticeRoom(roomId) {
  const updatedRooms = getPracticeRooms().filter(
    room => room.roomId !== roomId
  )

  localStorage.setItem(
    STORAGE_KEY,
    JSON.stringify(updatedRooms)
  )
}