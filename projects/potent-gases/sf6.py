"""Numbers used in SF6.md. Run: python3 -I sf6.py (standard library only).
S = read at the source, Q = read only in search results, M = from memory, A = our assumption."""
GWP = 23500                      # S: credit method, Table 2 (AR5)
mt = lambda tonnes: tonnes * GWP / 1e6

print("1. TOTALS (Mt CO2e at 23,500)")
for name, t in [("China 2011, atmosphere", 2600), ("China 2021 low", 4800), ("China 2021 central", 5100),
                ("China 2021 high", 5400), ("China 2021, official national total (S)", 4400),
                ("China 2021, official electrical: 101 Mt (S: BTR1 p.51)", round(101e6/GWP))]:
    print(f"   {name:48s}{t:6d} t {mt(t):7.1f}")
print(f"   official / atmosphere 2021: {4400/5100:.0%}")
print(f"   central total as share of about 54 Gt world emissions (M): {mt(5100)/54000:.2%}")

print("2. CREDIT METHOD CCER-11-001-V01")
rec, pur = 0.97, 0.98            # S: design-stage defaults, Tables 3 and 10; Q: also State Grid's claims
eff = rec * pur
print(f"   design recovery x purification = {eff:.4f}")
for base in (0.70, 0.90):
    c = eff - base
    print(f"   baseline {base:.0%}: credited share of gas handled {c:.2%} = {c*GWP:,.0f} t CO2e per t of gas")
print(f"   final / draft credits per tonne handled: {(eff-.9)/(eff-.7):.2f}")
price = 90.9                     # Q: average voluntary credit price, November, yuan
print(f"   revenue per t of gas at 95%: {(eff-.9)*GWP*price:,.0f} yuan; full value of 1 t SF6: {GWP*price:,.0f} yuan")
for yr, est in (("on release", 3.2e6), ("2030", 6.0e6)):   # S: draft's explanation, 70% baseline
    h = est / GWP / (eff - .7)
    print(f"   draft estimate {yr}: {est/1e6:.1f} Mt -> gas handled {h:,.0f} t -> under final baseline {mt(h*(eff-.9)):.2f} Mt")
sg = 3200 - 2600                 # Q: State Grid cumulative recovery end 2025 minus end 2024
for name, r in (("State Grid 2025", sg), ("two grid firms 2024", 635)):
    print(f"   {name}: {r} t recovered -> handled {r/rec:,.0f} t -> credits at claimed rates {mt(r/rec*(eff-.9)):.2f} Mt")
print(f"   all of 2,518 t (Q) at 95%: {mt(2518*(eff-.9)):.1f} Mt")
print(f"   Moving 1 t from 30% to 90% recovery cuts {0.6*GWP:,.0f} t CO2e and earns 0")

print("   Vented-equipment example, formula (2): two devices, 500 kg each; one at 95.06%, one vented")
M = 500
credit = M * (eff - .9)
print(f"   as written: +{credit:.0f} kg = {credit*GWP/1000:,.0f} t CO2e credited; true recovery {eff/2:.1%}")
true = M * eff - .9 * 2 * M
print(f"   with the vented device counted: {true:.0f} kg = {true*GWP/1000:,.0f} t CO2e, so nothing to credit")

print("2b. LARGEST VOLUME IF BOTH GRID FIRMS REGISTERED ALL HANDLING (Q volumes; first-decade timing ignored)")
for name, handled in (("2024 recovery, 635 t", 635/rec), ("all 2020 waste gas, 2,518 t", 2518), ("A: 3,000 t a year", 3000)):
    print(f"   {name:30s} at 95.06%: {mt(handled*(eff-.9)):.2f} Mt; at a perfect 100%: {mt(handled*.10):.2f} Mt")
print("2c. 'Conservative' mass reading m with on-site purification: credit = R - 0.9*M, M = m*rho0/(rho0-rho1)")
true_M, m_true = 500, 500*rec
R = m_true*pur                    # weighed output, kg
for label, m in (("m read correctly", m_true), ("m read 1.5% low (flowmeter limit)", m_true*.985)):
    M_calc = m/rec
    print(f"   {label:36s} M = {M_calc:6.1f} kg; credit {R-.9*M_calc:5.1f} kg = {(R-.9*M_calc)*GWP/1000:5,.0f} t CO2e; R <= m: {R <= m}")

print("3. INSTALLED STOCK AND RUNNING LEAKS")
gw = 2377                         # Q: installed capacity end 2021, GW (China Electricity Council)
for ff in (40, 52, 66):           # S: Simmonds et al. 2020, t per GW (a filling factor, not a survey)
    b = ff*gw
    print(f"   {ff} t/GW: stock {b/1000:5.1f} kt; running at 2.6% (S: BTR review) {mt(b*.026):4.0f} Mt; at 1.5% (S: provincial guide) "
          f"{mt(b*.015):4.0f} Mt; at 0.5% (Q: equipment tightness limit) {mt(b*.005):4.0f} Mt; 101 Mt = {101e6/GWP/b:.1%} of stock")
new_fill = 176*52                 # Q: about 2,377 - 2,201 GW added; S: 52 t/GW
making = new_fill*.085            # S: national EF, manufacture and installation
print(f"   manufacture+installation at 8.5% of {new_fill} t new fill = {making:.0f} t = {mt(making):.0f} Mt")
waste = 2518 - 727                # Q: 2020 waste gas not covered by recovery capacity
left = 101e6/GWP - making - waste
print("4. WASTE GAS AND CONSISTENCY")
print(f"   capacity share {727/2518:.0%}; not covered {waste} t = {mt(waste):.0f} Mt; journalists' 1,400 t = {mt(1400):.0f} Mt")
print(f"   if both that and 8.5% hold, running leaks <= {left:.0f} t = {mt(left):.0f} Mt, i.e. stock <= {left/.026/1000:.0f} kt at 2.6% "
      f"or {left/.015/1000:.0f} kt at 1.5% (retirements beyond the waste gas ignored)")
print("5. REGIONS (S: An et al., average share 2011-2021)")
o = {"north": 18, "northwest": 14, "central": 11, "south": 9, "southwest": 8}
print(f"   {o}; remainder (east and northeast): {100-sum(o.values())}")
