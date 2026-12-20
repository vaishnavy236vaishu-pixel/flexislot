"""Simulation for the report: python evaluate.py
The home-at-delivery probabilities are ASSUMPTIONS, not measurements. Change them and re-run."""
import random

from grouping import group_orders
from routing import plan_route

DEPOT, ZONE, RADIUS, CAPACITY, RUNS = (13.05, 80.24), 0.06, 3.0, 10, 200
P_HOME_ASSIGNED, P_HOME_CHOSEN = 0.65, 0.90


def km(points, optimised):
    r = plan_route(DEPOT, points)
    return r["km"] if optimised else r["arrivalKm"]


def simulate(n, rng):
    pts = [(DEPOT[0] + rng.uniform(-ZONE, ZONE), DEPOT[1] + rng.uniform(-ZONE, ZONE)) for _ in range(n)]
    slots, count = [], dict.fromkeys(range(1, 5), 0)
    for _ in range(n):  # each slot holds at most CAPACITY orders, as in the real system
        s = rng.choice([s for s in count if count[s] < CAPACITY]); count[s] += 1; slots.append(s)
    a = sum(km(pts[i:i + CAPACITY], False) for i in range(0, n, CAPACITY))  # today: arrival order, no slots
    by_slot = [[i for i in range(n) if slots[i] == s] for s in count]
    b = sum(km([pts[i] for i in ids], True) for ids in by_slot if ids)       # slot + one optimised route
    trips = [g for ids in by_slot for g in group_orders(
        [{"id": i, "latitude": pts[i][0], "longitude": pts[i][1]} for i in ids], RADIUS)[0]]
    c = sum(km([(o["latitude"], o["longitude"]) for o in g["orders"]], True) for g in trips)  # slot + groups
    missed_a = sum(rng.random() > P_HOME_ASSIGNED for _ in range(n))
    missed_c = sum(rng.random() > P_HOME_CHOSEN for _ in range(n))
    return a, b, c, len(trips), missed_a, missed_c


print(f"Assumed at-home probability: assigned time {P_HOME_ASSIGNED}, chosen slot {P_HOME_CHOSEN}; {RUNS} runs each")
print("orders | A arrival-order km | B slot+route km | C slot+groups+route km | C trips | missed A -> C")
for n in (20, 40):
    rng = random.Random(n)
    rows = [simulate(n, rng) for _ in range(RUNS)]
    mean = lambda k: sum(r[k] for r in rows) / RUNS
    print(f"{n:6} | {mean(0):18.1f} | {mean(1):15.1f} | {mean(2):22.1f} | {mean(3):7.1f} | "
          f"{100 * mean(4) / n:.0f}% -> {100 * mean(5) / n:.0f}%")
