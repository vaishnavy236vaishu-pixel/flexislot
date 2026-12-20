// Calls the Flask API. Vite forwards /api to port 5000 during development.
let token = ''

async function call(path, body) {
  const res = await fetch('/api' + path, body && {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
    body: JSON.stringify(body),
  })
  const data = await res.json().catch(() => null)
  if (!res.ok || !data)
    throw Object.assign(new Error(data?.error ?? 'Cannot reach the server. Check that Flask is running.'), { status: res.status })
  return data
}

export async function getGroups(date, radius, key) {
  const res = await fetch(`/api/admin/groups?date=${date}&radius=${radius}`, { headers: { 'X-Admin-Key': key } })
  const data = await res.json().catch(() => null)
  if (!res.ok || !data) throw new Error(data?.error ?? 'Cannot reach the server.')
  return data
}
export const getProducts = () => call('/products')
export const getSlots = date => call(`/slots?date=${date}`)
export const placeOrder = order => call('/orders', order)
export async function signInRequest(mode, fields) {
  const data = await call(mode === 'Register' ? '/register' : '/login', fields)
  token = data.token
  return data.user
}
