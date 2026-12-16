
const STORAGE_KEY = 'blindTypeOfficialRooms'

export function getRooms() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY)) || []
  } catch {
    return []
  }
}

export function getRoom(roomId) {
  return getRooms().find(
    room => room.roomId === roomId
  )
}

export function saveRoom(room) {
  const rooms = getRooms()

  const updatedRooms = [
    ...rooms.filter(r => r.roomId !== room.roomId),
    room
  ]

  localStorage.setItem(
    STORAGE_KEY,
    JSON.stringify(updatedRooms)
  )
}

export function updateRoom(roomId, updates) {
  const rooms = getRooms()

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

export function removeRoom(roomId) {
  const rooms = getRooms().filter(
    room => room.roomId !== roomId
  )

  localStorage.setItem(
    STORAGE_KEY,
    JSON.stringify(rooms)
  )
}
