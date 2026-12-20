import random
from routing import exact, length, matrix, nearest_neighbour, two_opt

rng, gaps = random.Random(7), []
for _ in range(40):
    m = matrix([(13 + rng.random() * .1, 80.2 + rng.random() * .1) for _ in range(9)])
    nn = nearest_neighbour(m); t = two_opt(m, nn); e = exact(m)
    assert sorted(t) == sorted(e) == list(range(1, 9))
    assert length(m, e) <= length(m, t) + 1e-9 and length(m, t) <= length(m, nn) + 1e-9
    gaps.append(length(m, t) / length(m, e) - 1)
print(f"Routing tests passed; NN+2-opt averages {100 * sum(gaps) / len(gaps):.1f}% above the exact optimum")
