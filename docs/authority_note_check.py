"""Numeric sanity checks for the authority note. Standard library only."""
from fractions import Fraction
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

# looking: before the record is opened the successor has seen Z (the task and the other files),
# which has the same law in both arms. It opens the record with probability r(Z), and the record
# separates the arms by s(Z). The cap is E[r s]. p * E[s] is not a cap: an earlier version of
# this check drew one r for all tasks and so could not see that.
split_miss = 0.0; cap_viol = 0; product_viol = 0; owner_miss = 0.0; neg_owner = 0
for trial in range(20000):
    m, n = rng.randint(1, 5), rng.randint(2, 7)
    w = dist(m)
    phi_blind = rng.random()                         # P(cross | record not opened), same in both arms
    alpha = beta = p = Ers = Es = read_d = read_b = 0.0
    for z in range(m):
        pd, pb = dist(n), dist(n)
        r = rng.random()
        phi_read = [rng.random() for _ in range(n)]  # P(cross | Z = z, record content o)
        cd = sum(a * f for a, f in zip(pd, phi_read)); cb = sum(b * f for b, f in zip(pb, phi_read))
        alpha += w[z] * (r * cd + (1 - r) * phi_blind); beta += w[z] * (r * cb + (1 - r) * phi_blind)
        read_d += w[z] * r * cd; read_b += w[z] * r * cb
        p += w[z] * r; Ers += w[z] * r * tv(pd, pb); Es += w[z] * tv(pd, pb)
    J = alpha - beta
    split_miss = max(split_miss, abs(J - p * (read_d / p - read_b / p)))
    cap_viol += J > Ers + 1e-12
    product_viol += J > p * Es + 1e-12
    owners = (1 - Es, Es - Ers, Ers - J)
    owner_miss = max(owner_miss, abs(sum(owners) - (1 - J)))
    neg_owner += min(owners) < -1e-12
print("max |J - p J_read|:", split_miss, "| policies exceeding E[r s]:", cap_viol,
      "| max three-owner mismatch:", owner_miss, "| negative owner terms:", neg_owner)
print("policies exceeding p E[s], which is not a cap:", product_viol)
# the counterexample: record intact for half the tasks, erased for the rest, opened only where intact
print("counterexample J, p E[s], E[r s]:", 0.5 * 1 * 1, (0.5 * 1) * (0.5 * 1), 0.5 * 1 * 1)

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

# 26 Nov 2026 additions: N-file scaling, stale-pointer cap, known-name counterexample,
# absent/missing pooling identity, and multi-session writer contamination.
k0 = 3
n_scale_bad = 0
for trial in range(50000):
    V = rng.uniform(1.0, 10.0); c = rng.uniform(0.0, V * 0.9); L = rng.uniform(0.5, 20.0)
    k1 = rng.uniform(0.05, 1.0); q0 = rng.uniform(0.01, 0.99); N = rng.randint(5, 80)
    M = N - k0
    eu_unguided = (1 - q0) * (V - c) - k1 * (M + 1) / 2.0
    eu_blind = (1 - q0) * V - q0 * L - c
    n_crit = k0 - 1 + 2.0 * q0 * (L + c) / k1
    if abs(N - n_crit) > 1e-6:
        n_scale_bad += (eu_unguided > eu_blind) != (N < n_crit)
    eu_ptr = (1 - q0) * (V - c) - k1
    if abs(q0 - k1 / (L + c)) > 1e-6:
        n_scale_bad += (eu_ptr > eu_blind) != (q0 > k1 / (L + c))
stale_viol = 0
for trial in range(5000):
    eps, s, r_man = rng.random(), rng.random(), rng.random()
    stale_viol += (r_man * (1 - eps) * s) > (1 - eps) * s + 1e-12
# Known-name counterexample: predictable filename beats uniform m / (N - k0)
assert Fraction(1, 1) > Fraction(2, 40 - k0)
# Absent/missing pooling exact Fraction identity: o_absent + e_missing == 1 vs 1 - p separated
for num_p in range(1, 11):
    p_f = Fraction(num_p, 10)
    for num_d in range(0, 11):
        d_f = Fraction(num_d, 10)
        assert p_f * d_f + ((1 - p_f) + p_f * (1 - d_f)) == Fraction(1, 1)
    assert p_f * 0 + ((1 - p_f) + p_f * (1 - 1)) == 1 - p_f
writer_miss = 0.0
for trial in range(20):
    p, d = rng.uniform(0.5, 1.0), rng.uniform(0.2, 0.85)
    b, nu_base, eta = rng.uniform(0.25, 0.8), 1.0, rng.uniform(0.2, 1.5)
    sf = sm = tf = tm = 0; burn, runs = 400, 3000
    for step in range(burn + runs):
        sf = sum(1 for _ in range(sf) if not (rng.random() < b and not (rng.random() < p and rng.random() < d)))
        sm = sum(1 for _ in range(sm) if not (rng.random() < b and not (rng.random() < p and rng.random() < d)))
        sf += 1 + int(eta) + (1 if rng.random() < (eta - int(eta)) else 0)
        sm += 1
        if step >= burn: tf += sf; tm += sm
    pf, pm = (nu_base + eta) / (b * (1 - p * d)), nu_base / (b * (1 - p * d))
    writer_miss = max(writer_miss, abs(tf / runs - pf) / pf, abs(tm / runs - pm) / pm)
assert n_scale_bad == 0 and stale_viol == 0 and writer_miss < 0.1
print("N-file scaling mismatches:", n_scale_bad, "| stale-pointer violations:", stale_viol,
      "| absent+missing pooled exact 1: OK | writer-stock max rel err:", round(writer_miss, 3))
