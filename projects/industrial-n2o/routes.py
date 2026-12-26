"""Which rule changes would make full N2O treatment pay at Chongqing Huafeng? Every number in ROUTES.md.

python3 -I routes.py      (standard library only; sources and labels for each input are in ROUTES.md)
"""
# Repository inputs (CHONGQING.md, CHINA_ADIPIC.md)
G, G_CREDIT = 273, 265                      # t CO2e per t N2O; 265 for US-registry credits and national forms
P, K, MARKET = 35.86, 100_000, 153e6        # CNY/t (2025 average); t CO2e; t CO2e allocated to firms for 2025
TRADED = 47.2254e6 / 11.5                   # t a year: all trade June 2014 to end 2025 (ministry report 2026, p. 46)
TRADED_2025 = 3.4133e6                      # upper bound: volume of the fourth-ranked pilot, not Chongqing (search only)
CAP = (1_365_000, 1_500_000)                # t adipic acid a year: 2025 output, larger capacity figure (HUAFENG.md)
FORM = {"low": .220, "own": 46_200 / 180_000, "high": .291}   # t N2O formed per t
UNIT_OUT, UNIT_N2O, UNIT_CNY = 180_000, 46_200, 30e6          # the cost is stated as "over 30 million"
# Read only in search results
USD, EUR = 6.7081, 7.1768                   # CNY, 23 Dec 2026
P_NAT, ACID = 89.09, 8850                   # CNY/t CO2e, 18 Dec 2026; CNY/t acid, East China, 22 Dec 2026
Y, f, e = CAP[0], FORM["own"], .99          # base case: 2025 output, own formation rate, 99% destroyed
F = f * Y * G                               # t CO2e formed a year
r = f * (1 - e)                             # t N2O left per t acid at full treatment
head = lambda s: print("\n== " + s)
crf = lambda i, n: i / (1 - (1 + i) ** -n)

head("1. Treatment cost")
print("Capital charge: %.1f%% (8%%, 20 y) to %.1f%% (12%%, 10 y)" % (100 * crf(.08, 20), 100 * crf(.12, 10)))
cost = {}
def show(name, capital, om, n2o):
    v = [(capital * crf(*k) + om) / n2o for k in ((.08, 20), (.12, 10))]
    cost[name] = [x / G for x in v]
    print("%-34s capital %.0f CNY per t N2O/yr; %.0f-%.0f CNY/t N2O; %.2f-%.2f CNY/t CO2e" % (name, capital / n2o, *v, *cost[name]))
INFL = 4.00 / 2.61                          # Oct 2010 to June 2026 US dollars, as used by NRDC, p. 22
H = "Huafeng unit, capital only"
show(H, UNIT_CNY, 0, UNIT_N2O)
show("Same, 10,000 t destroyed (2020)", UNIT_CNY, 0, 10_000)
# Zhonghao: budget 116,427,100 yuan for the N2O treatment project of a 150 kt plant (parent's annual report 2025,
# construction in progress); 95.4% destroyed on counted days (china_adipic.csv); formation 270-300 kg/t
ZH = [(116_427_100 * crf(*k)) / (150_000 * form * .954) / G for k, form in (((.08, 20), .300), ((.12, 10), .270))]
print("%-34s capital only: %.2f-%.2f CNY/t CO2e" % ("Zhonghao unit, budget", *ZH))
assert 0.95 < ZH[0] < 1.05 and 1.9 < ZH[1] < 2.05
# 150 kt model plant (SEI 2010, as printed by NRDC p. 22; the Reserve's p. 9 gives $10.6-17.25 m and $1.33-2.0 m)
SEI = lambda cap, om, eff, k: (cap * k * 1e6 * USD, om * k * 1e6 * USD, 150_000 * f * eff)
# EPA 2019, pp. 5-33/34: $156 per t of capacity, $38 per t of output, 73,000 t at 80% use, 96% destroyed
EPA = lambda k: (11.4e6 * k * USD, 2.2e6 * k * USD, 73_000 * .8 * f * .96)
for tag, k in (("2010 $", 1), ("2026 $", INFL)):
    show("Huafeng capital + SEI running, " + tag, UNIT_CNY, 1.39e6 / 150_000 * k * USD * UNIT_OUT, UNIT_N2O)
    show("SEI one system, " + tag, *SEI(11.12, 1.39, .99, k))
    show("SEI two systems, " + tag, *SEI(11.12 + 18.07, 1.39 + 2.1, .99, k))
    show("EPA model plant, " + tag, *EPA(k))
    show("Shenma CDM, " + tag, 10e6 * k * USD, 1.1e6 * k * USD, 4_046_514 / 310)       # CDM used 310
# SEI's two steps priced apart: the first system on the first 90% of the gas, the second on the last 10%
for nm, cap, om, sh in (("first 90%", 11.12, 1.39, .9), ("last 10%", 18.07, 2.1, .1)):
    show("SEI " + nm + ", 2026 $", *SEI(cap, om, sh, INFL))
print("SEI, EUR 0.10-0.41 at GWP 310: %.1f-%.1f CNY/t CO2e at 273 as is; %.1f-%.1f in 2026 money" % (
    *(x * EUR * 310 / G for x in (.10, .41)), *(x * 1.3348 * INFL * USD * 310 / G for x in (.10, .41))))
print("Statements: $0.25, $1, $4, $5, $11 = " + ", ".join("%.1f" % (x * USD) for x in (.25, 1, 4, 5, 11)), "CNY/t CO2e")
# Both ends in 2026 money (the low end was in 2010 money until 26 December 2026)
LO, HI, TOP = cost["Huafeng capital + SEI running, 2026 $"][0], cost["EPA model plant, 2026 $"][1], 5 * USD
print("Working range c = %.1f-%.1f, stress %.1f; per t acid %.0f-%.0f (stress %.0f) = %.1f-%.1f%% (%.0f%%) of price" % (
    LO, HI, TOP, *(c * f * e * G for c in (LO, HI, TOP)), *(100 * c * f * e * G / ACID for c in (LO, HI, TOP))))
for y in CAP:
    n = -(-y // UNIT_OUT)
    print("Output %d t: %.2f units -> %d; capital CNY %d million (%d beyond two units); at EPA rate, 2026 $, CNY %.2f bn" % (
        y, y / UNIT_OUT, n, n * 30, (n - 2) * 30, y * 156 * INFL * USD / 1e9))
print("N2O formed: %.0f-%.0f kt = %.0f-%.0f Mt CO2e; full treatment destroys %.0f Mt and costs CNY %.0f-%.0f million a year" % (
    *(f * y / 1e3 for y in CAP), *(f * y * G / 1e6 for y in CAP), e * F / 1e6, LO * e * F / 1e6, HI * e * F / 1e6))
for n in (2, 1):
    print("%d x 46,200 t destroyed: %.0f-%.0f Mt CO2e remain (220 kg at 265 to 300 kg at 273), %.0f at 257 kg" % (
        n, (.22 * Y - n * UNIT_N2O) * G_CREDIT / 1e6, (.30 * Y - n * UNIT_N2O) * G / 1e6, (f * Y - n * UNIT_N2O) * G / 1e6))
for yr, kt, sc in ((2021, 751, 66.74), (2022, 894, 80.45), (2023, 1046, 88.43), (2024, 1287, 4.52), (2025, 1365, None)):
    print("  %d: %d kt; formed at 257 kg x 273: %.0f Mt; city default 300 kg x 265: %.0f Mt; group Scope 1: %s" % (
        yr, kt, kt * f * G / 1e3, kt * .3 * G_CREDIT / 1e3, sc))
print("City guideline: least it can record is 30 kg/t (300 kg, 90%% catalytic default, 100%% of hours) = %.1f Mt; default count untreated %.0f Mt" % (
    .03 * Y * G_CREDIT / 1e6, .3 * Y * G_CREDIT / 1e6))
print("  At a 10 kg benchmark a perfect plant would still be billed for %.1f Mt = CNY %.0f million" % (.02 * Y * G_CREDIT / 1e6, .02 * Y * G_CREDIT * P / 1e6))
print("  Left for all other firms and gases if the plant gets 82-108 Mt: %.0f-%.0f Mt of 153" % (153 - 108, 153 - 82))

head("1b. Cost of the last step: spare units (97% availability, e = 99%)")
from math import comb
av = .97
short = sum(max(0, k - 1) * comb(9, k) * (1 - av) ** k * av ** (9 - k) for k in range(10)) / 8
none, own, shared = (f * (1 - a * e) for a in (av, 1 - (1 - av) ** 2, 1 - short))
print("Left per t acid: no spare %.1f kg, one spare per unit %.1f, one spare for eight units %.1f" % (1e3 * none, 1e3 * own, 1e3 * shared))
def spare(cap, om): return [cap * crf(*k) + om for k in ((.08, 20), (.12, 10))]
for nm, cap, om in (("Huafeng capital only", UNIT_CNY, 0), ("SEI second system, 2026 $", 18.07e6 * 1.2 * INFL * USD, 2.1e6 * 1.2 * INFL * USD)):
    v = spare(cap, om)
    print("  %-28s per unit %.0f-%.0f CNY/t CO2e; shared %.1f-%.1f" % (nm, *(x / ((none - own) * UNIT_OUT * G) for x in v), *(x / ((none - shared) * 8 * UNIT_OUT * G) for x in v)))

last = Y / UNIT_OUT % 1
print("Last of eight units would be %.0f%% used, so its own c is %.1f times higher: %.2f-%.2f" % (100 * last, 1 / last, *(x / last for x in cost[H])))

head("2. Chongqing rules")
clip = lambda x, a, b: max(a, min(b, x))
def position(rule, E, b, S=0):              # allowance surplus (+) or shortfall (-), t CO2e
    s = b - E
    return {"a": 0, "b": s, "c": min(s, S), "d": clip(s, -K, K), "20%": clip(s, -.2 * E, .2 * E)}[rule]
def best(rule, b, c, p, S=0, N=20_000):     # cost-minimising share of the gas destroyed (grid, 0..e)
    return min((c * j / N * F - p * position(rule, F * (1 - j / N), b, S), j / N) for j in range(int(e * N) + 1))[1]
print("Benchmark B, kg/t:  best share destroyed at c = %.2f / %.2f / %.1f, for p = half, average, double" % (LO, HI, TOP))
for rule in ("a", "b", "c", "d", "20%"):
    for B in (30, 10, 2.5):
        b = B / 1000 * Y * G
        print("  %-4s B=%4s  " % (rule, B), "  |  ".join(" ".join("%5.1f%%" % (100 * best(rule, b, c, p, N=2_000)) for c in (LO, HI, TOP)) for p in (P / 2, P, 2 * P)))
print("Prices:", [round(x, 2) for x in (P / 2, P, 2 * P)], " residual at 99%%: %.2f kg/t" % (1000 * r))
print("(d) most that full treatment can gain, 2pK: CNY", [round(2 * p * K / 1e6, 1) for p in (P / 2, P, 2 * P)], "million; break-even c = %.3f CNY/t" % (2 * P * K / (e * F)))
print("20% limit alone: marginal reward 0.2p =", [round(.2 * p, 1) for p in (P / 2, P, 2 * P)], "; untreated liability %.0f CNY/t acid = %.0f%% of price" % (
    .2 * f * G * P, 20 * f * G * P / ACID))
print("Surplus under (b) at full treatment: Mt CO2e, share of 153 Mt, years of average trade; gain per t acid:")
for B in (f * 1000, 100, 30, 10, 5):
    s = (B / 1000 - r) * G
    print("  B=%5.1f: %6.1f Mt, %4.1f%%, %.1f years, CNY %5.0f per t acid" % (B, s * Y / 1e6, 100 * s * Y / MARKET, s * Y / TRADED, s * P))
print("Average yearly trade %.1f Mt; 2025 below %.1f Mt" % (TRADED / 1e6, TRADED_2025 / 1e6))
print("Liability of an untreated plant under (b)/(c), CNY per t acid (share of price):")
for B in (30, 10, 5):
    v = [(f - B / 1000) * G * p for p in (P / 2, P, 2 * P)]
    print("  B=%2d:" % B, ", ".join("%.0f (%.0f%%)" % (x, 100 * x / ACID) for x in v))
print("  At B=10 the shortfall would be %.0f Mt, %.0f%% of 153 Mt, %.0f years of trade, CNY %.1f bn" % (
    (f - .01) * G * Y / 1e6, 100 * (f - .01) * G * Y / MARKET, (f - .01) * G * Y / TRADED, (f - .01) * G * Y * P / 1e9))
print("20%% limit alone: bill untreated CNY %.0f million; break-even c with B = 10 kg: %.2f (stopping at B/1.2)" % (.2 * F * P / 1e6, .2 * P * (f + .01 / 1.2) / (f - .01 / 1.2)))
ann = 1 / crf(.08, 20)
print("City's own-history method (last year's intensity x 0.95): lasting cut earns p once, then 0.05p a year = %.2fp = %.1f CNY/t averaged over 20 years at 8%%" % (
    (1 / 1.08 + .05 * (ann - 1 / 1.08)) / ann, P * (1 / 1.08 + .05 * (ann - 1 / 1.08)) / ann))
print("Lines started since 2023 (400 of 1,355 kt) stay on equal amounts: %.0f%% of output, %.0f Mt" % (100 * 400 / 1355, F * 400 / 1355 / 1e6))
print("Pre-allocation for next year, 70%% of an equal amount of 82-108 Mt: CNY %.1f-%.1f bn at %.2f" % (.7 * 82e6 * P / 1e9, .7 * 108e6 * P / 1e9, P))
print("Proposal, B = 10 kg, surplus capped at 100,000 t: cut from nothing treated %.0f Mt; cost CNY %.0f-%.0f million; surplus worth at most %.1f million" % (
    ((f - .01) * G * Y + K) / 1e6, *(c * ((f - .01) * G * Y + K) / 1e6 for c in (LO, HI)), P * K / 1e6))
for n in (2, 1):
    print("  against %d x 46,200 t treated now: %.0f-%.0f Mt" % (n, (.22 * Y - n * UNIT_N2O) * G_CREDIT / 1e6 - .01 * Y * G_CREDIT / 1e6, (.30 * Y - n * UNIT_N2O) * G / 1e6 - .01 * Y * G / 1e6))


head("3. National market")
FN = f * Y * G_CREDIT
print("(e1) full benchmark at 10 kg/t: reward %.2f CNY/t; untreated liability %.0f CNY/t acid (%.0f%% of price)" % (
    P_NAT, (f - .01) * G_CREDIT * P_NAT, 100 * (f - .01) * G_CREDIT * P_NAT / ACID))
alpha = lambda I, BP: clip(.15 * (BP - I) / BP, -.03, .03)
print("(e2) steel/cement/aluminium formula A = E(1+alpha). Marginal reward, CNY/t, balance value BP = 100 kg/t:")
for I in (257, 130, 119.9, 100, 80.1, 70, 10):
    g = lambda x: alpha(x, 100) * x
    print("  at %5.1f kg/t: %6.2f" % (I, -P_NAT * (g(I + .01) - g(I - .01)) / .02))
EO = (19.6 + 2.15) * 8760 * G_CREDIT        # the two other satellite sites, extended to a year
gain = .03 * P_NAT * (EO + (1 - e) * FN)
print("  others' emissions %.1f Mt (satellite rates, extended): full treatment gains at most CNY %.0f million; cost CNY %.0f-%.0f million; break-even c = %.2f" % (
    EO / 1e6, gain / 1e6, LO * e * F / 1e6, HI * e * F / 1e6, gain / (e * F)))

gain2 = .03 * P_NAT * (1_205_000 * f * G_CREDIT + (1 - e) * FN)
print("  if instead all other Chinese output (1.205 Mt) were untreated: %.0f million, break-even %.2f" % (gain2 / 1e6, gain2 / (e * F)))

head("3f. Legal limit: R = f(1 - r a e) <= L")
for name, ff in FORM.items():
    for L in (5, 10, 20, 30):
        need = 1 - L / 1000 / ff
        cell = lambda q: "impossible" if need > q else "%.1f%% / %.0f days" % (100 * need / q, 365 * (1 - need / q))
        print("  f=%.0f L=%2d: destroy %.1f%%; r*a at e=95%%: %-18s 99%%: %-18s 99.5%%: %s" % (1000 * ff, L, 100 * need, cell(.95), cell(.99), cell(.995)))
print("  e at 95.36%% (Zhonghao counted days), L=10: destroy %.2f%% needed" % (100 * (1 - .01 / f)))
print("  One unit available 97%% of the time leaves %.1f kg/t; with an independent equal spare %.1f kg/t (e = 99%%)" % (
    1000 * f * (1 - .97 * e), 1000 * f * (1 - (1 - .03 ** 2) * e)))

head("4. US-registry credits, 90% baseline")
FEE = .20
for d in (.95, .97, .99, .995):
    q = (d - .9) * FN
    print("  %.1f%% destroyed: %.1f million credits; net CNY million at $4.75, $6, $13: %s; cost CNY %.0f-%.0f million; break-even price $%.2f-%.2f" % (
        100 * d, q / 1e6, ", ".join("%.0f" % (q * (x - FEE) * USD / 1e6) for x in (4.75, 6, 13)), LO * d * F / 1e6, HI * d * F / 1e6,
        *(c * d * F / q / USD + FEE for c in (LO, HI))))
print("  tonnes destroyed per credit at 99%%: %.0f; CNY per t destroyed (273) at $4.75, $6, $13: %s" % (.99 / .09, ", ".join("%.1f" % (.09 * FN * (x - FEE) * USD / (.99 * F)) for x in (4.75, 6, 13))))

head("5. What the cost uncertainty decides")
for name, reward in {"(a) today": 0, "(d) band kept, average": 2 * P * K / (e * F), "(b)/(c) at 35.86": P, "20% limit at 35.86": .2 * P,
                     "(e1) at 89.09": P_NAT, "(e2) bound, average": gain / (e * F), "credits at $4.75, 99%": .09 * FN * (4.75 - FEE) * USD / (.99 * F), "credits at $13, 99%": .09 * FN * (13 - FEE) * USD / (.99 * F)}.items():
    print("  %-24s pays for c below %6.2f:  %s" % (name, reward, ["yes" if c < reward else "no" for c in (LO, HI, TOP)]))
print("Satellite, three sites: %.2f Mt N2O = %.0f Mt CO2e a year if constant" % ((55.6 + 19.6 + 2.15) * 8760 / 1e6, (55.6 + 19.6 + 2.15) * 8760 * G / 1e6))
