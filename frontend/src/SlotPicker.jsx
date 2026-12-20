import { useEffect, useState } from 'react'
import { getSlots } from './api'

const days = [0, 1, 2].map(n => {
  const d = new Date(); d.setDate(d.getDate() + n)
  return { value: d.toLocaleDateString('en-CA'),
    label: d.toLocaleDateString('en-IN', { weekday: 'short', day: 'numeric', month: 'short' }) }
})

export default function SlotPicker({ value, onChange, refresh }) {
  const [date, setDate] = useState(value?.date ?? days[0].value)
  const [slots, setSlots] = useState([])
  const [failed, setFailed] = useState('')
  useEffect(() => {
    let current = true
    setSlots([]); setFailed('')
    getSlots(date).then(s => current && setSlots(s)).catch(e => current && setFailed(e.message))
    return () => { current = false }
  }, [date, refresh])
  return <fieldset>
    <legend>Delivery time</legend>
    <div className="days">{days.map(d =>
      <button type="button" key={d.value} aria-pressed={d.value === date}
        onClick={() => { setDate(d.value); onChange(null) }}>{d.label}</button>)}</div>
    {failed && <p role="alert">{failed}</p>}
    <div className="timeline">{slots.map(s => {
      const left = s.capacity - s.booked
      const off = s.closed || left <= 0
      return <button type="button" key={s.id} disabled={off}
        aria-pressed={value?.date === date && value?.slotId === s.id}
        onClick={() => onChange({ date, slotId: s.id, label: s.label })}>
        <strong>{s.label}</strong>
        <meter min="0" max={s.capacity} value={s.booked} aria-hidden="true" />
        <span>{s.closed ? 'Closed for today' : left <= 0 ? 'Full' : `${left} places left`}</span>
      </button>
    })}</div>
  </fieldset>
}
