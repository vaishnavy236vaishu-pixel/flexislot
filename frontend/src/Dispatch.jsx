import { useState } from 'react'
import { getGroups } from './api'

function mapsLink(depot, g) {
  if (g.orders.length > 9) return null  // Google Maps links accept 9 waypoints
  const stops = g.orders.map(o => `${o.latitude},${o.longitude}`).join('|')
  return `https://www.google.com/maps/dir/?api=1&origin=${depot}&destination=${depot}&waypoints=${encodeURIComponent(stops)}&travelmode=driving`
}

export default function Dispatch() {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  async function load(e) {
    e.preventDefault()
    const f = Object.fromEntries(new FormData(e.target))
    try { setData(await getGroups(f.date, f.radius, f.key)); setError('') }
    catch (err) { setData(null); setError(err.message) }
  }
  const trips = data?.slots.flatMap(s => s.groups) ?? []
  const sum = k => trips.reduce((a, g) => a + g[k], 0).toFixed(1)
  return <section>
    <h2>Dispatch: grouped orders</h2>
    <form onSubmit={load}>
      <label>Dispatcher key<input name="key" type="password" required /></label>
      <label>Date<input name="date" type="date" defaultValue={new Date().toLocaleDateString('en-CA')} required /></label>
      <label>Group radius (km)<input name="radius" type="number" min="0.5" max="50" step="0.5" defaultValue="3" required /></label>
      <button className="primary">Show groups</button>
    </form>
    {error && <p role="alert">{error}</p>}
    {data && <p><b>{sum('km')} km in {trips.length} trips.</b> Same trips unoptimised: {sum('arrivalKm')} km. One trip per order: {sum('separateKm')} km.</p>}
    {data?.slots.map(s => <div key={s.slotId}>
      <h3>{s.label}</h3>
      {!s.groups.length && !s.unlocated.length && <p>No orders.</p>}
      {s.groups.map((g, i) => <p key={i}><b>Trip {i + 1}</b>: {g.orders.length} stops, {g.km} km (unoptimised {g.arrivalKm} km)<br />
        Depot → {g.orders.map(o => `#${o.id} ${o.pincode}`).join(' → ')} → Depot
        {mapsLink(data.depot, g) && <> · <a href={mapsLink(data.depot, g)} target="_blank" rel="noreferrer">Open in Google Maps</a></>}</p>)}
      {s.unlocated.length > 0 && <p><b>No location:</b> {s.unlocated.map(o => `#${o.id}`).join(', ')}</p>}
    </div>)}
  </section>
}
