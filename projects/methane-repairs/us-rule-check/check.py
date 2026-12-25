#!/usr/bin/env python3
"""Arithmetic behind README.md. Standard library only: python3 -I check.py
Inputs are typed from 91 FR 68302-68329, EPA's RIA and Omara et al. 2022."""

SHORT = 0.90718  # metric tonnes per short ton

# Claim 1
doe_gas, doe_oil = 640_000, 360_000  # short tons/yr assumed ("tpy")
omara_t = 4e6                        # metric t/yr, low-production SITES (3-6 Tg)
print("DOE split sums to", doe_gas + doe_oil)
print("Omara / DOE total: %.1f (CI %.1f-%.1f)" % tuple(
    x / ((doe_gas + doe_oil) * SHORT) for x in (omara_t, 3e6, 6e6)))
per_site = 0.8 * 8760 / 1000 / SHORT  # 0.8 kg/h/site -> short tons/yr
print("Omara per site %.1f, per well %.1f, DOE per well %.2f"
      % (per_site, per_site / 1.03, 1e6 / 783_000))
print("DOE implied all-production total (search-only chart, 640k=31%%): %.1f M"
      % (640_000 / 0.31 / 1e6))

# Claim 3: annual cost per SITE / annual profit per WELL
oil, gas = 43_064, 11_793
print("Table 9 reproduced: fugitive large %.1f/%.1f, controllers gas %.1f"
      % (5658 / oil * 100, 5658 / gas * 100, 9019 / gas * 100))
print("Cumulative gas (p.68315): %.1f" % ((5658 + 9019) / gas * 100))
print("Table 9 sales-line row: %.0f%% on $43,064; %.0f%% on $171,732"
      % (89393 / oil * 100, 89393 / 171732 * 100))
low = 2697 / 0.616  # implied gas profit, <=6 boe/d bracket, Table 26
print("Implied <=6 gas profit: %.0f, %.0f, %.0f, %.0f"
      % (low, 4127 / 0.943, 5539 / 1.265, 2697 / 0.616))
gas_rows = {"Alt2": 2697, "Alt3": 4127, "Alt4": 5539}
for k in (1.0, 1.03, 1.2, 1.3, 2.0):  # wells per site
    print("k=%.2f" % k,
          " ".join("%s %.1f" % (n, c / (low * k) * 100) for n, c in gas_rows.items()),
          "cum %.1f ctrl %.1f" % ((5658 + 9019) / (gas * k) * 100, 9019 / (gas * k) * 100))
print("RIA <=6 gas profit $4,500:",
      " ".join("%s %.1f" % (n, c / 4500 * 100) for n, c in gas_rows.items()))
a3, a4 = 4127 / low * 100, 5539 / low * 100
print("Break-even k: Alt3<90 %.3f, Alt4<125 %.3f, Alt4<90 %.2f"
      % (a3 / 90, a4 / 125, a4 / 90))
print("RIA base-year wells per site (all wells): %.2f" % (793_557 / (527_031 + 82_340)))

# Claim 2: RIA Table 2-2 and 2-3 well counts
oil_hi = 13_360 + 9_879 + 7_720 + 8_853
oil_all, gas_all = 261_104, 342_360
share_hi = oil_hi / oil_all
print("Marginal oil wells >6 boe/d: %.1f%%" % (share_hi * 100))
print("As share of marginal wells, with 50%% unsold: %.1f%%"
      % (oil_hi / (oil_all + gas_all) * 0.5 * 100))
print("Mean for <=6 implied by 10.9 avg and 55.7 above 6: %.1f t"
      % ((10.9 - share_hi * 55.73) / (1 - share_hi)))
