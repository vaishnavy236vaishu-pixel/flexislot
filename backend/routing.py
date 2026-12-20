"""Route sequencing for one group: nearest neighbour, improved by 2-opt. Node 0 is the depot."""
from grouping import haversine_km


def matrix(points):
    return [[haversine_km(a, b) for b in points] for a in points]


def length(m, tour):
    """Length of the closed trip depot -> tour -> depot."""
    path = [0] + tour + [0]
    return sum(m[a][b] for a, b in zip(path, path[1:]))


def nearest_neighbour(m):
    left, tour, cur = set(range(1, len(m))), [], 0
    while left:
        cur = min(left, key=lambda j: m[cur][j])
        tour.append(cur)
        left.remove(cur)
    return tour


def two_opt(m, tour):
    """Reverse any section of the trip that shortens it, until no reversal helps."""
    best, improved = tour[:], True
    while improved:
        improved = False
        for i in range(len(best) - 1):
            for j in range(i + 1, len(best)):
                cand = best[:i] + best[i:j + 1][::-1] + best[j + 1:]
                if length(m, cand) < length(m, best) - 1e-9:
                    best, improved = cand, True
    return best


def exact(m):
    """Optimal trip by Held-Karp dynamic programming. Fine up to about 12 stops; used to benchmark."""
    n = len(m) - 1
    if n == 0:
        return []
    dp = {(1 << i, i): (m[0][i + 1], -1) for i in range(n)}
    for mask in range(1, 1 << n):
        for last in range(n):
            if (mask, last) not in dp:
                continue
            for nxt in range(n):
                if mask >> nxt & 1:
                    continue
                key, new = (mask | 1 << nxt, nxt), dp[(mask, last)][0] + m[last + 1][nxt + 1]
                if key not in dp or new < dp[key][0]:
                    dp[key] = (new, last)
    full = (1 << n) - 1
    last = min(range(n), key=lambda i: dp[(full, i)][0] + m[i + 1][0])
    tour, mask = [], full
    while last != -1:
        tour.append(last + 1)
        mask, last = mask ^ (1 << last), dp[(mask, last)][1]
    return tour[::-1]


def plan_route(depot, stops):
    """stops: list of (lat, lng). Returns visiting order (indexes into stops) and distances in km."""
    m = matrix([depot] + stops)
    tour = two_opt(m, nearest_neighbour(m))
    return {"order": [i - 1 for i in tour], "km": length(m, tour),
            "arrivalKm": length(m, list(range(1, len(m)))),
            "separateKm": sum(2 * m[0][i] for i in range(1, len(m)))}
