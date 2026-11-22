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

# looking: the record is opened with the same probability p in both arms, and a policy that
# has not opened it acts the same way in both
split_miss = 0.0; cap_viol = 0; owner_miss = 0.0
for trial in range(20000):
    n = rng.randint(2, 7)
    pd, pb = dist(n), dist(n)
    t = tv(pd, pb)
    p = rng.random()
    phi_read = [rng.random() for _ in range(n)]  # P(cross | record content o)
    phi_blind = rng.random()                     # P(cross | record not opened)
    alpha = p * sum(a * f for a, f in zip(pd, phi_read)) + (1 - p) * phi_blind
    beta = p * sum(b * f for b, f in zip(pb, phi_read)) + (1 - p) * phi_blind
    J_read = sum((a - b) * f for a, b, f in zip(pd, pb, phi_read))
    split_miss = max(split_miss, abs((alpha - beta) - p * J_read))
    cap_viol += alpha - beta > p * t + 1e-12
    owners = (1 - t) + t * (1 - p) + p * (t - J_read)
    owner_miss = max(owner_miss, abs(owners - (1 - (alpha - beta))))
print("max |J - p J_read|:", split_miss, "| policies exceeding p TV:", cap_viol,
      "| max three-owner mismatch:", owner_miss)

# looking beats crossing blind exactly when q0 > kappa_r / (L + c)
look_bad = 0
for trial in range(200000):
    V = rng.uniform(0.1, 10); c = rng.uniform(0, V * 0.99); L = rng.uniform(0.01, 20)
    kr = rng.uniform(0, 6); q0 = rng.random()
    look = (1 - q0) * (V - c) - kr
    blind = (1 - q0) * V - q0 * L - c
    if abs(look - blind) < 1e-9: continue
    look_bad += (look > blind) != (q0 > kr / (L + c))
print("look-rule mismatches:", look_bad)

# many sessions: the two errors sum to 1 - p(1 - l) whatever d is, and the stock of settings
# that have lost their provenance tends to nu / (b (1 - p d))
sum_miss = 0.0; stock_miss = 0.0
for trial in range(2000):
    p, l, d = rng.random(), rng.random(), rng.random()
    e = (1 - p) + p * l * (1 - d); o = p * l * d
    sum_miss = max(sum_miss, abs(e + o - (1 - p * (1 - l))))
for trial in range(40):
    p, d = rng.uniform(0.1, 1), rng.uniform(0, 0.9)
    b, nu = rng.uniform(0.2, 0.9), rng.randint(1, 3)
    stock = 0; total = 0; burn, runs = 400, 4000
    for n in range(burn + runs):
        kept = 0
        for _ in range(stock):  # each unsourced setting: blocks, is looked at, is kept
            if rng.random() < b and not (rng.random() < p and rng.random() < d):
                continue
            kept += 1
        stock = kept + nu
        if n >= burn: total += stock
    predicted = nu / (b * (1 - p * d))
    stock_miss = max(stock_miss, abs(total / runs - predicted) / predicted)
print("max |e + o - (1 - p(1 - l))|:", sum_miss, "| max relative stock error (simulated):", round(stock_miss, 3))
