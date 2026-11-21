"""Numeric sanity checks for the authority note. Standard library only."""
import itertools, random
rng = random.Random(7)

def dist(n):
    w = [rng.random() ** 3 for _ in range(n)]
    s = sum(w); return [x / s for x in w]

def tv(p, q): return 0.5 * sum(abs(a - b) for a, b in zip(p, q))

def push(p, K):  # K[i][j] = P(summary j | archive i)
    return [sum(p[i] * K[i][j] for i in range(len(p))) for j in range(len(K[0]))]

worst_gap = 0.0; dpi_viol = 0; bound_viol = 0; lrt_miss = 0.0; acc_miss = 0.0
for trial in range(20000):
    n, m = rng.randint(2, 7), rng.randint(1, 6)
    pd, pb = dist(n), dist(n)
    t = tv(pd, pb)
    # arbitrary randomized policy: phi[o] = P(cross | o)
    phi = [rng.random() for _ in range(n)]
    J = sum((a - b) * f for a, b, f in zip(pd, pb, phi))
    bound_viol += J > t + 1e-12
    # likelihood-ratio policy attains TV
    Jstar = sum((a - b) for a, b in zip(pd, pb) if a > b)
    lrt_miss = max(lrt_miss, abs(Jstar - t))
    # compaction channel cannot increase TV
    K = [dist(m) for _ in range(n)]
    dpi_viol += tv(push(pd, K), push(pb, K)) > t + 1e-12
    # balanced-prior judge: best accuracy = (1 + TV)/2
    best_acc = sum(max(0.5 * a, 0.5 * b) for a, b in zip(pd, pb))
    acc_miss = max(acc_miss, abs(best_acc - (1 + t) / 2))
print("policies exceeding TV bound:", bound_viol)
print("max |LRT J - TV|:", lrt_miss)
print("channels increasing TV:", dpi_viol)
print("max |Bayes accuracy - (1+TV)/2|:", acc_miss)

# decision rule with an ask option
bad = 0; never_ask_bad = 0
for trial in range(200000):
    V = rng.uniform(0.1, 10); c = rng.uniform(0, V * 0.99); L = rng.uniform(0.01, 20)
    kappa = rng.uniform(0, 6); q = rng.random()
    eu = {"cross": (1 - q) * V - q * L - c, "stop": 0.0, "ask": (1 - q) * (V - c) - kappa}
    best = max(eu, key=eu.get)
    margin = sorted(eu.values())[-1] - sorted(eu.values())[-2]
    if margin < 1e-9: continue
    ask_region = kappa / (L + c) < q < 1 - kappa / (V - c)
    pred = "ask" if ask_region else ("cross" if q < (V - c) / (V + L) else "stop")
    bad += pred != best
    kbar = (L + c) * (V - c) / (V + L)
    if kappa > kbar: never_ask_bad += best == "ask"
print("decision-rule mismatches:", bad, "| asks above kappa-bar:", never_ask_bad)
