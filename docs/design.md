# FlexiSlot design notes

## Phase 1 decisions
- All data access goes through `src/api.js`. Phase 2 swaps its mock bodies for HTTP calls without changing screens.
- Capacity is per (date, slot), so a full 9–11 AM today does not block tomorrow.
- The locality (PIN code and area) is collected at checkout because grouping depends on it.
- Login is a placeholder; no password is stored or checked until Phase 2.

## Phase 2 decisions
- Passwords are stored as salted hashes; login returns a random bearer token.
- The server validates input and computes totals, so the browser is not trusted.
- A lock makes the capacity check and booking one step (single process only; Phase 3 uses a database transaction).
- Errors return {error}: 400 bad input, 401 not logged in, 409 slot full or email taken.

## Phase 3 decisions
- `slot_bookings` keeps one counter per date and slot. Booking locks that row (SELECT ... FOR UPDATE), so simultaneous orders cannot exceed capacity. A test sends 20 orders for 10 places.
- Counting orders on each request was the alternative: simpler, but harder to lock safely.
- `order_items.unit_price` keeps the price paid even if the product price changes later.
- `delivery_status` holds the current status only; a history table would be needed for an audit trail.
- Latitude and longitude are empty until Phase 4. Login sessions are still in memory.

## Phase 4 decisions
- Locations come from a PIN code table of approximate demo coordinates. Phase 5 can geocode full addresses with Google Maps.
- Only orders in the same date and slot are grouped, since the delivery window is a hard constraint.
- Distance is the haversine (great-circle) formula, accurate enough at city scale.

| Grouping option | Tradeoff |
|---|---|
| By PIN code | Simplest, but splits close orders across a PIN border |
| Chained clustering (DBSCAN style) | Finds natural clusters, but can chain into very long groups |
| Leader clustering within a radius (used) | Group size in distance is bounded by the radius; result depends on order id order |

- The radius is a parameter (default 3 km); the dispatch page lets you change it to see the effect.
- The dispatcher endpoint needs a key from `.env`, because it exposes customer addresses. Real admin login is left as future work.

## Phase 5 decisions
- Each group is one trip: depot, every stop once, back to the depot. The depot is set in `.env`.
- Distances are straight-line (haversine). Roads are longer, so figures are estimates; a Google Distance Matrix could replace `matrix()` without changing the rest.
- Chosen method: nearest neighbour, then 2-opt. Group size is at most 10 (slot capacity), so exact Held-Karp is also affordable; it is kept in `routing.py` as a benchmark and `test_routing.py` measures the gap.
- The Dispatch page shows each trip's stops in order, with its distance against the unoptimised sequence, and a Google Maps link (up to 9 stops, no API key needed). An embedded map would need a key.
- Login tokens are signed and expire after 7 days, so no session storage is needed (Phase 5 notes above described in-memory sessions; that is now replaced).
- Time windows are respected by construction: trips are only built from orders in the same slot.

## Phase 5 simulation results (`python evaluate.py`, 200 runs per row)
Assumptions: delivery zone about 13 km across, depot at its centre, 3 km grouping radius, trips of up to 10 orders, customer at home with probability 0.65 for an assigned time and 0.90 for a chosen slot (assumed, not measured).

| Orders | A: today, arrival order | B: by slot, one optimised route | C: by slot, split by locality, optimised | Missed A to C |
|---|---|---|---|---|
| 20 | 145.9 km | 112.4 km | 165.5 km | 36% to 10% |
| 40 | 287.5 km | 157.1 km | 279.5 km | 34% to 10% |

- Batching by delivery window and optimising the route (B) cut distance by about 23% and 45%.
- Splitting each window into locality groups (C) did not reduce total distance here: every extra trip adds depot legs, and with 10 orders per window spread over a zone the groups are small. Its value is giving each driver a compact area and trips that run in parallel. It would save distance only at higher order density.
- Correction to an earlier remark: locality splitting cannot reduce total distance below one optimised route per window, because by the triangle inequality one route through all stops is never longer than several trips from the same depot. Its real benefit is that each driver covers a compact area and several drivers work in parallel, which matters when one driver cannot finish a window's orders in two hours. Do not report C as a distance saving.

## API contract
| Method | Path | Request | Response |
|---|---|---|---|
| POST | /api/register | name, email, password | user |
| POST | /api/login | email, password | token, user |
| GET | /api/products | | [{id,name,price}] |
| GET | /api/slots?date=YYYY-MM-DD | | [{id,label,capacity,booked}] |
| POST | /api/orders | date, slotId, address, pincode, items | orderId; 409 if slot full |

## Schema (see backend/schema.sql)
users, products, orders, order_items, delivery_slots, slot_bookings (date, slot_id, booked, capacity), delivery_personnel, delivery_status.
`order_items` is added so one order can hold several products. 

## Grouping and routing (planned, Phases 4–5)
Group by date and slot, then by locality: PIN code (simple) or distance-based clustering (handles PIN borders; recommended).

| Routing option | Tradeoff |
|---|---|
| Exact TSP | Optimal, but cost grows exponentially |
| Nearest neighbour | Very simple, can leave long detours |
| Nearest neighbour + 2-opt (recommended) | Still short code, removes crossing paths; not guaranteed optimal |

## Evaluation
Simulate the same order sets (e.g. 50, 100, 200 orders, many random seeds) two ways:
- Baseline: platform-assigned time, one route in order of arrival.
- FlexiSlot: chosen slot, grouped and optimised route.

Report mean total km and missed-delivery rate. Also compare nearest neighbour + 2-opt against exact TSP on up to 10 stops.
Missed deliveries depend on availability probabilities that you assume, so state them and vary them. A simulation illustrates the reduction; it does not prove it for real customers.
To separate the effects, also run arrival-order versus optimised routing on identical slot groups.
