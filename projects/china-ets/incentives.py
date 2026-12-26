"""Marginal incentives in China's 2026 national carbon-market allocation plan.

Run: python3 -I incentives.py   (standard library only; prints the main numbers in INCENTIVES.md)

Notation: E verified emissions, Q output, I intensity used in the rule, BP balance value,
r = I/BP, N = allowances - E (net position). "Reward" = -dN/dE at fixed output, in
allowances per tonne cut; multiply by the allowance price for yuan.
"""

P25 = 62.36   # yuan/t, 2025 average traded price (ministry's 2026 market report, p. 6)
PNOW = 88.88  # yuan/t, close on 22 December 2026 (search result)
BP = {"steel": 0.95, "cement": 0.80, "aluminium": 1.56}          # 2025 balance values
E24 = {"power": 5306.35, "steel": 1862.466, "cement": 956.1787, "aluminium": 68.9975}  # Mt


def alpha(r):
    """Table 3 of the plan."""
    x = 1 - r
    if x >= 0.2 - 1e-12:
        return 0.03
    if x <= -0.2 + 1e-12:
        return -0.03
    return 0.15 * x


def net(r):            # N / (Q*BP) when I = E/Q (cement line, aluminium potroom)
    return r * alpha(r)


def slope(f, r, h=1e-6):   # reward for a cut: move down in r
    return (f(r - h) - f(r)) / h


def head(t):
    print("\n" + t + "\n" + "-" * len(t))


head("1. Cement and aluminium: net position and reward by relative intensity")
print("    r   net, % of E  reward (now)  yuan@62.36 yuan@88.88 | average reward for going from r=1 to r")
for r in (1.40, 1.21, 1.19, 1.10, 1.05, 1.00, 0.95, 0.90, 0.81, 0.79, 0.67, 0.50, 0.30, 0.10):
    m = slope(net, r)
    avg = "" if r >= 1 else f"{(net(r) - net(1.0)) / (1 - r):8.4f}"
    print(f"{r:6.2f} {100*alpha(r):9.2f} {m:12.3f} {m*P25:11.1f} {m*PNOW:10.1f}  | {avg}")
exact = max(abs(slope(net, r / 100) - 0.15 * (2 * r / 100 - 1)) for r in range(82, 120))
print(f"check: numerical slope equals 0.15(2r-1) inside the band, max error {exact:.1e}")
grid = [i / 1000 for i in range(1, 1500)]
best = max(grid, key=net)
print(f"net position is largest at r = {best:.3f}: {net(best):.4f} of Q*BP; at r = 0.1 it is {net(0.1):.4f} "
      f"({net(0.1)/net(best):.3f} of the maximum)")
for s in ("cement", "aluminium"):
    top = net(0.8) * BP[s]
    print(f"most the rule can ever pay a {s} line: {top:.4f} allowances = {top*PNOW:.2f} yuan per t of product")
print("average reward for a dirty line at r=1.3 going to r=1.0:", round((net(1.0) - net(1.3)) / 0.3, 3))
print("ditto r=1.3 going to 1.2 only:", round((net(1.2) - net(1.3)) / 0.1, 3))
print("effect of one more tonne of output at constant intensity, allowances per t of product / BP:")
for r in (1.1, 1.0, 0.9, 0.81):
    print(f"   r={r}: now {r*alpha(r):+.4f}; plain benchmark at BP {1-r:+.4f}")

head("2. Steel: X uses ironmaking + sintering only, E is the whole firm")
print("reward = 0.15[m r/k - (1-r)]; k = key-process share of E, m = share of the cut seen in key processes")
iron25 = 836.041
iron24 = iron25 / 0.97
kk = BP["steel"] * iron24 / E24["steel"]
print(f"k from 0.95 t/t, {iron24:.0f} Mt iron (2025 output / 0.97) and {E24['steel']:.0f} Mt: {kk:.2f}; used 0.44")


def steel_net(cut, m, r, k):   # E normalised to 1 before the cut
    e = 1 - cut
    rr = r * (k - m * cut) / k
    return e * alpha(rr)


def steel_reward(m, r, k, h=1e-6):
    return (steel_net(h, m, r, k) - steel_net(0, m, r, k)) / h


for label, m in (("cut in sintering or stoves, m=1", 1.0), ("half visible, m=0.5", 0.5),
                 ("cut in coking, steelmaking, rolling, lime, power, m=0", 0.0)):
    print(f"  {label:55s}", "  ".join(f"r={r}: {steel_reward(m, r, 0.44):+.3f}" for r in (1.19, 1.1, 1.0, 0.9, 0.81)))
print("  k = 0.40 / 0.50 at m=1, r=1:", round(steel_reward(1, 1.0, 0.40), 3), "/", round(steel_reward(1, 1.0, 0.50), 3))
print("  below r=0.8, any cut:", round(steel_reward(1, 0.7, 0.44), 3), "; above 1.2:", round(steel_reward(1, 1.3, 0.44), 3))
print("  moving 1 t from key to other processes, firm emissions unchanged (r=1):", round(0.15 / 0.44, 3), "allowances")
print("  proportional cut (m = k) gives the cement formula 0.15(2r-1):", ", ".join(f"{steel_reward(0.44, r, 0.44):.3f}" for r in (1.1, 1.0, 0.9)))
print("  separate estimate of ironmaking + sintering, t CO2 per t iron (coke, coal and sinter fuel less furnace gas exported):")
for coke_t, pci_t, gas_m3, own_use, breeze in ((0.36, 0.15, 1500, 0.45, 0.050), (0.40, 0.14, 1600, 0.42, 0.060), (0.34, 0.16, 1450, 0.45, 0.045)):
    c_coke, c_pci = 28.435 * 0.02942 * 44 / 12, 26.0 * 0.0262 * 44 / 12
    c_gas = 33.0 * 0.0708 / 10 * 44 / 12          # t CO2 per 1000 Nm3, guideline defaults
    print(f"     {coke_t*c_coke + pci_t*c_pci - gas_m3/1000*(1-own_use)*c_gas + 1.3*breeze*c_coke:.2f}")
print(f"  k if covered firms make 95% of national iron: {0.95*0.95*iron24/E24['steel']:.2f}")
top = 0.03 * E24["steel"] / iron24
print(f"  most the rule can pay: 3% of E = {top:.3f} allowances = {top*PNOW:.1f} yuan per t of iron at average E")
e24_other = E24["steel"] * (1 - 0.44)
print(f"  steel emissions outside the two processes: about {e24_other:.0f} Mt")
print("  rough blast-furnace check of m for coke saved (default factors):")
for o2 in (0.21, 0.24):
    mol = 1000 / 12.0
    o = mol / 2
    n2 = o * (1 - o2) / o2
    gas = (mol + n2) * 22.414e-3
    blast = (o + n2) * 22.414e-3
    stove = blast * 0.64
    cc = 33.0 * 0.0708 / 10   # kgC per Nm3 of blast-furnace gas, guideline defaults
    print(f"     blast {o2:.0%} O2: per kg C saved, gas output credit falls {gas*cc:.2f} kg C, stove gas falls {stove*cc:.2f}; m = {1 - gas*cc + stove*cc:.2f}")

head("3. One firm's effect on the balance value")


def balance(es, is_, lo=0.1, hi=10.0):
    f = lambda b: sum(e * alpha(i / b) for e, i in zip(es, is_))
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(mid) > 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def own_effect(w, r):
    """Numerical: firm with share w of emissions at relative intensity r; rest spread to keep BP near 1."""
    others = [0.90, 0.95, 1.0, 1.05, 1.10]
    qs = [(1 - w) / 5 / i for i in others]
    q1 = w / r
    def n1(i1):
        es = [q * i for q, i in zip(qs, others)] + [q1 * i1]
        b = balance(es, others + [i1])
        return es[-1] * alpha(i1 / b), es[-1], b, w
    h = 1e-5
    a, ea, b, _ = n1(r)
    c, ec, _, _ = n1(r - h)
    rr = r / b
    total = (c - a) / (ea - ec)
    direct = 0.15 * (2 * rr - 1)
    s = sum(q * i * i for q, i in zip(qs, others)) + q1 * r * r
    return total / direct, 1 - ea * r / s


print("reward is multiplied by 1 - (E I)/(sum of E I) = 1 - w r (all lines in band)")
for w in (0.01, 0.05, 0.10):
    print(f"   w = {w:.0%}:", "  ".join(f"r={r}: numerical {own_effect(w, r)[0]:.4f}, formula {own_effect(w, r)[1]:.4f}" for r in (0.9, 1.0, 1.1)))
# with plants outside the band the factor is 1 - r*E/(E_in + 0.2*(E_clean - E_dirty))
es2, h2 = [0.7, 0.75, 0.9, 1.0, 1.05, 1.1, 1.3], 1e-6
bb = balance(es2, es2)
ein = sum(i for i in es2 if 0.8 < i / bb < 1.2)
dd = sum(i for i in es2 if i / bb <= 0.8) - sum(i for i in es2 if i / bb >= 1.2)
cut = es2[:]; cut[2] -= h2
bc = balance(cut, cut)
rj = es2[2] / bb
num = (cut[2] * alpha(cut[2] / bc) - es2[2] * alpha(rj)) / h2 / (0.15 * (2 * rj - 1))
print(f"some plants outside the band: numerical factor {num:.4f}, formula {1 - rj * es2[2] / (ein + 0.2 * dd):.4f}, in-band-only formula {1 - rj * es2[2] / sum(es2):.4f}")
es, is_ = [0.9, 1.0, 1.1, 1.0], [0.9, 1.0, 1.1, 1.0]
b0 = balance(es, is_)
b1 = balance([0.9 * e for e in es], [0.9 * i for i in is_])
print(f"whole sector cuts 10%: BP {b0:.4f} -> {b1:.4f}; sum of net positions stays {sum(e*0.9*alpha(i*0.9/b1) for e,i in zip(es,is_)):.1e}")
print("BP is the emission-weighted mean intensity: above the output-weighted mean by CV^2, e.g. CV 5%/10%/15%:",
      ", ".join(f"{100*c*c:.2f}%" for c in (0.05, 0.10, 0.15)))

print("general bound: any A = E(1+a) with |a| <= c gives |N| <= cE, so the average reward for cutting a fraction f is at most c(2-f)/f")
c = 0.03
bound = lambda f: c * (2 - f) / f
print("   c = 0.03:", ", ".join(f"f={f}: {bound(f):.3f}" for f in (0.2, 0.5, 0.9, 1.0)))
for a in range(20, 200):           # every start and depth under Table 3, balance value fixed
    for g in range(1, 100):
        r1, f = a / 100, g / 100
        assert (net(r1 * (1 - f)) - net(r1)) / (r1 * f) <= bound(f) + 1e-9
print("   checked against Table 3 for r = 0.20-1.99 and cuts of 1-99%")
for lam in (0.15, 0.30, 0.50):
    print(f"   uniform reward {lam:.2f} respects a 3% cap only for r from {lam/(lam+c):.2f} to {lam/(lam-c):.2f}")

head("4. Where lines can sit")
kgce = 29.3076e-3 * 0.02618 * 0.99 * 44 / 12 * 1000 / 1000   # t CO2 per kgce, bituminous, kiln oxidation 99%
print(f"cement: process factor 0.535; fuel CO2 {1000*kgce:.2f} kg per kgce")
for f in (94, 99, 100, 117, 127):
    i = 0.535 + f * kgce
    print(f"   {f} kgce/t clinker -> {i:.3f} t/t, r = {i/0.80:.3f}, reward {0.15*(2*i/0.80-1):.3f}")
fb = 0.80 - 0.535
print(f"   fuel at the balance: {fb:.3f} t/t = {fb/kgce:.0f} kgce; r=0.8 needs {0.64-0.535:.3f} t/t, a {100*(1-(0.64-0.535)/fb):.0f}% cut in fossil fuel CO2;"
      f" r=1.2 needs {(0.96-0.535)/kgce:.0f} kgce")
print(f"   no fossil fuel at all: r = {0.535/0.80:.2f}, reward to that point {(net(0.535/0.8)-net(1))/(1-0.535/0.8):.3f} per t")
pfc = (0.02 * 6630 + 0.0011 * 11100) / 1000
an = lambda i: (i - pfc) / (44 / 12) / (1 - 0.02 - 0.004) * 1000
print(f"aluminium: fixed PFC charge {pfc:.3f}; net anode use at r=0.8/1.0/1.2: {an(1.248):.0f}/{an(1.56):.0f}/{an(1.872):.0f} kg/t")
print(f"   carbon-free anode would still be charged {pfc:.3f}: r = {pfc/1.56:.2f}, average reward {net(pfc/1.56)/(1-pfc/1.56):.4f} per t")

head("5. Power: the 20% co-firing line and the 20% shortfall cap")
B = 0.7894
gwh = 600 * 4500
e0 = gwh * B / 1e6
print(f"benchmark equals {789.4/(1000*kgce):.0f} gce/kWh generated at default coal carbon and 99% oxidation")
print(f"600 MW coal unit, 4,500 h, at the 2026 benchmark without co-firing: E = {e0:.2f} Mt")
for s in (0.10, 0.20, 0.2001, 0.30, 0.50):
    n = e0 * s if s <= 0.20 else 0.0
    print(f"   share {s:7.2%}: E {e0*(1-s):.2f} Mt, surplus {n:.3f} Mt ({100*n/(e0*(1-s)):.0f}% of E), {n*PNOW:.0f} million yuan")
print(f"   surplus a full benchmark would give at 50%: {e0*0.5:.2f} Mt, {e0*0.5*PNOW:.0f} million yuan")
print("   loss when crossing, by position without co-firing (A/E0):",
      ", ".join(f"{a:.2f}: {max(a-0.8,0):.2f} E0" for a in (0.80, 0.90, 1.00, 1.05)))
print("shortfall cap: firm with A0 = 0.7E owes", "0.2E; a tonne cut saves 0.2 allowance until E = A0/0.8")
i30 = 0.80 - 0.30 * 0.535
print(f"cement carbide-slag line at 30%: I about {i30:.2f}, r {i30/0.8:.2f}, alpha {alpha(i30/0.8):+.4f}; crossing loses {i30*alpha(i30/0.8):.4f} t/t clinker,"
      f" {1.55e6*i30*alpha(i30/0.8)*PNOW/1e6:.1f} million yuan a year for a 1.55 Mt line")

head("6. Proposed replacements")
fixa = lambda r, lam=0.15: lam * (1 - r)    # N/(Q BP) with A = E + lam (Q BP - E)
print("(a) A = E + lam(Q*BP - E), i.e. X = (BP-I)/I with no cap. Reward by r (lam=0.15):",
      ", ".join(f"{slope(fixa, r):.3f}" for r in (1.3, 1.0, 0.8, 0.1)))
print("    net position, % of E, now -> new (same BP):", "; ".join(f"r={r}: {100*alpha(r):+.2f} -> {100*fixa(r)/r:+.2f}" for r in (1.4, 1.2, 1.1, 1.0, 0.9, 0.8, 0.5)))
mix = [0.85, 0.90, 0.95, 1.0, 1.05, 1.10, 1.15]
bm = balance(mix, mix)
print("    emission-weighted average reward today when all plants are in band:", round(sum(i * 0.15 * (2 * i / bm - 1) for i in mix) / sum(mix), 4), "(so lam = 0.15 levels the reward without raising it)")
print("    the new form is never lower inside the band: difference = 0.15 Q BP (1-r)^2, max", round(0.15 * 0.04, 4), "of Q BP")
print("    largest possible shortfall as r grows: lam =", 0.15, "of E")
for lam in (0.15, 0.30, 0.50, 1.0):
    print(f"    lam {lam:.2f}: {lam*PNOW:5.1f} yuan per t cut; line at r=1.10 is short {100*fixa(1.1,lam)/1.1:+.1f}% of E; cost {-fixa(1.1,lam)*0.80*PNOW:.2f} yuan/t clinker")


def special_net(a_over_e0, s, mode):
    e = 1 - s
    std = a_over_e0 - e
    if s <= 0.20:
        return std
    if mode == "now":
        return 0.0
    if mode == "higher of":
        return max(0.0, std)
    return max(0.0, a_over_e0 - 0.8)       # surplus frozen at its 20% value


print("(b) special case, net position / E0 at co-firing share 20%, 21%, 50%, by A/E0:")
for a in (0.75, 0.90, 1.00, 1.05):
    print(f"    A/E0={a}: " + "; ".join(f"{m}: " + ", ".join(f"{special_net(a, s, m):+.2f}" for s in (0.20, 0.21, 0.50)) for m in ("now", "higher of", "frozen")))
    for m in ("higher of", "frozen"):
        assert special_net(a, 0.21, m) >= special_net(a, 0.20, m) - 1e-9
print("(c) shortfall cap. Firm with B = 0.7 I0. Net position / E0 when intensity falls 0%, 5%, 10%:")
now = lambda i: -min(0.2 * i, max(i - 0.7, 0)) if i > 0.7 else 0.7 - i
new = lambda i, base=1.0: 0.7 + max(0.8 * base - 0.7, 0) - i
print("    now:", ", ".join(f"{now(i):+.3f}" for i in (1, .95, .9)), "| fixed top-up per unit of output:", ", ".join(f"{new(i):+.3f}" for i in (1, .95, .9)))

head("7. Emissions under each signal (2024 verified emissions, Mt)")
three = E24["steel"] + E24["cement"] + E24["aluminium"]
print(f"all four sectors {sum(E24.values()):.0f}; three intensity-coefficient sectors {three:.0f}; power {E24['power']:.0f}")
print(f"cement + aluminium at 9-21% of the price if inside the band (12-18% within 10% of the balance value): {E24['cement']+E24['aluminium']:.0f}")
print(f"15% / 21% of price: {0.15*P25:.1f}/{0.21*P25:.1f} yuan (2025 average), {0.15*PNOW:.1f}/{0.21*PNOW:.1f} yuan (now)")
print(f"58 Mt is {100*58/three:.1f}% of the three sectors' emissions")
