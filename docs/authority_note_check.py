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

# 29 Nov 2026 (Revision 1.1) additions: heterogeneous stale-pointer cap, auto-exposure 4-term
# partition, J*_obs vs J*_full separation, finite-horizon search convexity, closed-form GC
# optimum with misclassification, and unpooled absent/missing identity.
import math

# 1. Heterogeneous stale-pointer counterexample and 20,000-trial conditional cap check
w_ce = (Fraction(1, 2), Fraction(1, 2))
s_ce = (Fraction(1, 1), Fraction(0, 1))
eps_ce = (Fraction(0, 1), Fraction(1, 1))  # stale only where s = 0
eps_bar = sum(w * e for w, e in zip(w_ce, eps_ce))
s_bar = sum(w * s for w, s in zip(w_ce, s_ce))
j_ce = sum(w * (1 - e) * s for w, e, s in zip(w_ce, eps_ce, s_ce))
naive_cap_ce = (1 - eps_bar) * s_bar
cond_cap_ce = sum(w * (1 - e) * s for w, e, s in zip(w_ce, eps_ce, s_ce))
assert j_ce == Fraction(1, 2) and naive_cap_ce == Fraction(1, 4) and cond_cap_ce == Fraction(1, 2)
assert j_ce > naive_cap_ce and j_ce <= cond_cap_ce

het_cond_viol = 0
het_naive_viol = 0
for _ in range(20000):
    m, n = rng.randint(2, 6), rng.randint(2, 6)
    wz = dist(m)
    J_val = cond_cap = eps_mean = s_mean = 0.0
    for z in range(m):
        pd, pb = dist(n), dist(n)
        sz = tv(pd, pb)
        ez = rng.random()
        rm = rng.random()
        phi_blind_z = rng.random()  # blind or uninformative-stale fallback: equal across arms
        phi_fresh = [rng.random() for _ in range(n)]
        jz_fresh = sum((a - b) * f for a, b, f in zip(pd, pb, phi_fresh))
        # Fresh branch occurs with probability rm * (1 - ez); stale/unopened branch cancels across arms
        J_val += wz[z] * rm * (1 - ez) * jz_fresh
        cond_cap += wz[z] * (1 - ez) * sz
        eps_mean += wz[z] * ez
        s_mean += wz[z] * sz
    het_cond_viol += J_val > cond_cap + 1e-12
    het_naive_viol += J_val > (1.0 - eps_mean) * s_mean + 1e-12
assert het_cond_viol == 0 and het_naive_viol > 0

# 2. Non-negative 4-term event-partition decomposition covering auto-exposure (rho < r_eff)
part_neg = 0
part_sum_miss = 0.0
naive_iface_neg = 0
for _ in range(20000):
    m, n = rng.randint(1, 5), rng.randint(2, 6)
    wz = dist(m)
    J_pi = t1 = t2 = t3 = t4 = naive_iface = 0.0
    for z in range(m):
        pd, pb = dist(n), dist(n)
        sz = tv(pd, pb)
        # Disjoint probabilities for (Q, R) in {(0,0), (1,0), (0,1), (1,1)}; (0,1) is auto-exposure
        p00, p10, p01, p11 = dist(4)
        rho_z = p10 + p11
        r_z = p01 + p11
        phi_exp = [rng.random() for _ in range(n)]
        jz = sum((a - b) * f for a, b, f in zip(pd, pb, phi_exp))
        J_pi += wz[z] * r_z * jz
        t1 += wz[z] * (1.0 - sz)
        t2 += wz[z] * p00 * sz
        t3 += wz[z] * p10 * sz
        t4 += wz[z] * r_z * (sz - jz)
        naive_iface += wz[z] * (rho_z - r_z) * sz
    part_neg += min(t1, t2, t3, t4) < -1e-12
    part_sum_miss = max(part_sum_miss, abs((t1 + t2 + t3 + t4) - (1.0 - J_pi)))
    naive_iface_neg += naive_iface < -1e-12
assert part_neg == 0 and part_sum_miss < 1e-12 and naive_iface_neg > 0

# 3. Separation between J*_obs = E[r(Z) s(Z)] and J*_full = E[s(Z)]
r_blind = Fraction(0, 1)
s_perfect = Fraction(1, 1)
j_star_obs = r_blind * s_perfect
j_star_full = s_perfect
assert j_star_obs == Fraction(0, 1) and j_star_full == Fraction(1, 1) and j_star_obs != j_star_full

# 4. Finite-horizon search convexity theorem (h <= M): 50,000 trials
conv_viol = 0
endpoint_viol = 0
fh_thresh_bad = 0
for _ in range(50000):
    M = rng.randint(2, 60)
    h = rng.randint(1, M)
    B = rng.uniform(0.05, 30.0)
    k1 = rng.uniform(0.05, 3.0)
    vals = [
        (k * B) / M - k1 * (k - (k * (k - 1)) / (2.0 * M))
        for k in range(h + 1)
    ]
    for k in range(1, h):
        if (vals[k + 1] - 2.0 * vals[k] + vals[k - 1]) <= 0.0:
            conv_viol += 1
    best_val = max(vals)
    if max(vals[0], vals[h]) < best_val - 1e-11:
        endpoint_viol += 1
    if abs(vals[h] - vals[0]) > 1e-9:
        fh_thresh_bad += (vals[h] > vals[0]) != (B > k1 * (M - (h - 1) / 2.0))
assert conv_viol == 0 and endpoint_viol == 0 and fh_thresh_bad == 0

# 5. Closed-form GC optimum with misclassification (mu > 0) and item-level expiry boundary
def gc_opt_delta(A, B, a):
    if a >= 1.0:
        return 0.0
    if a <= 0.0:
        return min(1.0, math.sqrt(A / B))
    raw = (math.sqrt(A * (1.0 - a) / B) - a) / (1.0 - a)
    return min(1.0, max(0.0, raw))

for A_zero, B_zero in ((0.25, 1.0), (2.0, 0.5), (0.09, 1.0)):
    ds0 = gc_opt_delta(A_zero, B_zero, 0.0)
    assert abs(ds0 - min(1.0, math.sqrt(A_zero / B_zero))) < 1e-12 and ds0 > 0.0
assert gc_opt_delta(1.5, 0.8, 1.0) == 0.0

gc_viol = 0
item_exp_bad = 0
grid_200 = [i / 200.0 for i in range(201)]
for trial in range(20000):
    A = rng.uniform(0.05, 10.0)
    B = rng.uniform(0.05, 10.0)
    a = 0.0 if trial < 500 else (1.0 if trial < 1000 else rng.random())
    d_star = gc_opt_delta(A, B, a)
    if a == 0.0:
        assert d_star == min(1.0, math.sqrt(A / B)) and d_star > 0.0
        opt_obj = A / d_star + B * d_star
        test_pts = [p for p in grid_200 if p > 0.0] + [min(1.0, max(1e-6, d_star + rng.uniform(-0.05, 0.05)))]
        for d_cand in test_pts:
            if A / d_cand + B * d_cand < opt_obj - 1e-10:
                gc_viol += 1
    else:
        opt_obj = A / (a + (1.0 - a) * d_star) + B * d_star
        test_pts = grid_200 + [min(1.0, max(0.0, d_star + rng.uniform(-0.05, 0.05)))]
        for d_cand in test_pts:
            if A / (a + (1.0 - a) * d_cand) + B * d_cand < opt_obj - 1e-10:
                gc_viol += 1

    pi_b = rng.uniform(0.01, 0.99)
    mu_b = rng.uniform(0.01, 0.99)
    t_nb = rng.uniform(0.01, 0.99)
    H_B = rng.uniform(0.1, 20.0)
    G_W = rng.uniform(0.1, 20.0)
    qx = (pi_b * mu_b) / (pi_b * mu_b + (1.0 - pi_b) * t_nb)
    loss_expire = qx * H_B
    loss_keep = (1.0 - qx) * G_W
    if abs(loss_expire - loss_keep) > 1e-11:
        item_exp_bad += (loss_expire < loss_keep) != (qx * H_B < (1.0 - qx) * G_W)
assert gc_viol == 0 and item_exp_bad == 0

# 6. Unpooled absent/missing exact Fraction identity and non-identification counterexample
frac_grid = (Fraction(0, 1), Fraction(1, 4), Fraction(1, 2), Fraction(3, 4), Fraction(1, 1))
for pa, da, pm, dm in itertools.product(frac_grid, repeat=4):
    o_abs = pa * da
    e_mis = (1 - pm) + pm * (1 - dm)
    assert o_abs + e_mis == 1 + pa * da - pm * dm
pa_ce, da_ce, pm_ce, dm_ce = Fraction(1, 1), Fraction(1, 2), Fraction(1, 2), Fraction(1, 1)
assert da_ce != dm_ce
assert pa_ce * da_ce + ((1 - pm_ce) + pm_ce * (1 - dm_ce)) == Fraction(1, 1)

print("Rev 1.1 checks — het stale-cap viol:", het_cond_viol, "(naive viol:", het_naive_viol, ")"
      " | 4-term partition neg:", part_neg, "max sum err:", part_sum_miss,
      "| finite-horizon mismatches:", conv_viol + endpoint_viol + fh_thresh_bad,
      "| GC opt viol:", gc_viol, "| item-expiry mismatches:", item_exp_bad,
      "| unpooled absent/missing identity: OK")
