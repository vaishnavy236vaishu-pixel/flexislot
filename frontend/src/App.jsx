import { useEffect, useState } from 'react'
import { getProducts, placeOrder, signInRequest } from './api'
import SlotPicker from './SlotPicker'
import Dispatch from './Dispatch'

export default function App() {
  const [page, setPage] = useState('home')
  const [user, setUser] = useState(null)
  const [mode, setMode] = useState('Log in')
  const [products, setProducts] = useState([])
  const [cart, setCart] = useState({})
  const [slot, setSlot] = useState(null)
  const [message, setMessage] = useState('')
  useEffect(() => { getProducts().then(setProducts).catch(e => setMessage(e.message)) }, [])

  const items = products.filter(p => cart[p.id])
  const total = items.reduce((sum, p) => sum + p.price * cart[p.id], 0)
  const count = Object.values(cart).reduce((a, b) => a + b, 0)
  const go = p => { setPage(p); setMessage('') }
  const add = (id, n) => setCart(c => ({ ...c, [id]: Math.max(0, (c[id] || 0) + n) }))

  async function signIn(e) {
    e.preventDefault()
    try {
      setUser(await signInRequest(mode, Object.fromEntries(new FormData(e.target))))
      go('shop')
    } catch (err) { setMessage(err.message) }
  }
  async function order(e) {
    e.preventDefault()
    if (!user) return go('account')
    if (!slot) return setMessage('Choose a delivery time first.')
    try {
      const { orderId } = await placeOrder({ ...slot, items: cart, ...Object.fromEntries(new FormData(e.target)) })
      setCart({}); setSlot(null); setPage('done')
      setMessage(`Order ${orderId} is booked for ${slot.date}, ${slot.label}.`)
    } catch (err) {
      setSlot(null)
      if (err.status === 401) { setUser(null); setPage('account') }
      setMessage(err.message)
    }
  }

  return <>
    <nav>
      <button onClick={() => go('home')}><b>FlexiSlot</b></button>
      <button onClick={() => go('shop')}>Shop</button>
      <button onClick={() => go('cart')}>Cart ({count})</button>
      <button onClick={() => go('dispatch')}>Dispatch</button>
      <button onClick={() => go('account')}>{user ? user.name : 'Log in'}</button>
    </nav>
    <main>
      {page === 'home' && <section>
        <h1>Your delivery, when you’re home.</h1>
        <p>FlexiSlot: Smart Delivery Time Selection and Scheduling System. Pick a two-hour window, and we plan the route around it.</p>
        <button className="primary" onClick={() => go('shop')}>Start shopping</button>
      </section>}

      {page === 'dispatch' && <Dispatch />}

      {page === 'account' && <form onSubmit={signIn}>
        <h2>{mode}</h2>
        {mode === 'Register' && <label>Name<input name="name" required /></label>}
        <label>Email<input name="email" type="email" required /></label>
        <label>Password<input name="password" type="password" minLength="8" required /></label>
        <button className="primary">{mode}</button>
        <button type="button" onClick={() => setMode(mode === 'Log in' ? 'Register' : 'Log in')}>
          {mode === 'Log in' ? 'Create an account' : 'I already have an account'}</button>
      </form>}

      {page === 'shop' && <section><h2>Products</h2>
        {products.map(p => <div className="row" key={p.id}>
          <span>{p.name}<br />₹{p.price}</span>
          <button onClick={() => add(p.id, 1)}>Add{cart[p.id] ? ` (${cart[p.id]})` : ''}</button>
        </div>)}
      </section>}

      {page === 'cart' && (count === 0
        ? <p>Your cart is empty. Add something from the shop.</p>
        : <form onSubmit={order}><h2>Checkout</h2>
          {items.map(p => <div className="row" key={p.id}>
            <span>{p.name} × {cart[p.id]}</span>
            <button type="button" onClick={() => add(p.id, -1)}>Remove one</button>
          </div>)}
          <p><b>Total ₹{total}</b></p>
          <label>Address<input name="address" required /></label>
          <label>PIN code<input name="pincode" pattern="[0-9]{6}" title="6 digits" required /></label>
          <SlotPicker value={slot} onChange={setSlot} refresh={message} />
          <button className="primary">{user ? 'Place order' : 'Log in to order'}</button>
        </form>)}
      <p role="status">{message}</p>
    </main>
  </>
}
