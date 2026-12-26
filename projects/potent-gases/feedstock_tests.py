#!/usr/bin/env python3
"""Arithmetic behind FEEDSTOCK_TESTS.md. Standard library only. Sources are named in the note.
Values marked DIG were read by us from printed figures and are approximate."""
M22, M23 = 86.47, 70.01                       # g/mol, HCFC-22 and HFC-23
HIGH, SITE, LOW = 0.036, 0.031, 0.0025        # panels' whole chain; make plus use on site; Dordrecht

print("1. World, kt a year")
out = 978                                     # made for feedstock, 2023 (all output: 1,180)
em, sd = 297, 54                              # observed emissions 2024
print(f"   3.6% = {HIGH*out:.0f}; 0.25% = {LOW*out:.1f}; difference {(HIGH-LOW)*out:.0f}; "
      f"uncertainty of the total +/-{sd}; 3.6% is {HIGH*out/em:.0%} of the total")
u20 = 0.30 * 346
print(f"   30% of the 2020 total not explained by equipment and foam: {u20:.0f}")

print("2. Three Chinese plants (Liu and others 2024; conference abstract)")
hcfc = 56.62 * (1 - 0.46)
print(f"   HCFC share: {hcfc:.1f} Mt CO2e a year")
lo, hi = hcfc / 1.960, hcfc / 1.760           # kt if all HCFC-22, two warming factors
print(f"   if all HCFC-22: {lo:.1f} to {hi:.1f} kt a year")
top = 207.0435 + 101.4699 + 91.298            # largest listed plant in each province, 2018, kt
print(f"   largest 2018 plant in each of the three provinces: {top:.0f} kt; loss {lo/top:.1%} to {hi/top:.1%}")
print(f"   if only half is HCFC-22: {lo/2/top:.1%} to {hi/2/top:.1%}")
print(f"   a 0.25% loss on that output is {LOW*top:.1f} kt, or {LOW*top*1.760/56.62:.1%} to {LOW*top*1.960/56.62:.1%} of the 56.62 Mt")
print(f"   all eight gases together, if the three plants made ALL national output: 2019 factor {0.20*0.04:.1%} to {0.76*0.04:.1%}; "
      f"2006 factor {2*0.005:.1%} to {6*0.005:.1%}")

print("3. India, 2016 (Say and others 2019)")
print(f"   output 55 kt: 3.6% = {HIGH*55:.2f} kt, 0.25% = {LOW*55:.2f} kt; region emits 5.6 (4.3 to 7.1); "
      f"ceiling if all came from plants {5.6/55:.0%} (top of the range {7.1/55:.0%})")
spikes = [10.3, 8.0, 6.0, 3.7]                # DIG: HFC-23 above background, ppt, flight 10
gen = 0.022                                   # HFC-23 emitted per HCFC-22 made, India average
exp_ = lambda loss: (loss / M22) / (gen / M23)
print(f"   expected HCFC-22:HFC-23 by molecules: {exp_(SITE):.2f} at 3.1%, {exp_(LOW):.2f} at 0.25%")
print(f"   expected HCFC-22 at 3.1%: {exp_(SITE)*spikes[0]:.0f} ppt in the top spike, {exp_(SITE)*sum(spikes):.0f} summed")
seen = 8.0                                    # DIG: most the four samples could hide, ppt, summed
r = seen / sum(spikes)
for g in (gen, 0.04):
    print(f"   flight 10 alone, at most {seen:.0f} ppt summed: loss under {r*M22/M23*g:.1%} if HFC-23 release is {g:.1%}")
print(f"   but flight 8 has one sample with HCFC-22 up 67 and HFC-23 up 15 (DIG, second check): "
      f"{67/15*M22/M23*gen:.0%} by the same rule, so single samples bound nothing")

print("4. China, observed minus one bottom-up projection made in 2016, kt")
for y, a, s, b in ((2018, 172, 40, 126), (2019, 154, 39, 121), (2020, 160, 22, 116)):
    print(f"   {y}: {a}+/-{s} - {b} = {a-b}; against a second inventory near 162: {a-162}")

print("5. Eastern China, observed minus a 35% population share, kt")
for name, v, nat, prod in (("2013-15", (61.07, 59.43, 58.80), 155, 450), ("2016-19", (88.13, 87.23, 64.89, 86.89), 165, 540)):
    m = sum(v) / len(v)                       # nat and prod: DIG
    print(f"   {name}: {m:.1f} - {0.35*nat:.1f} = {m-0.35*nat:.0f}, or {(m-0.35*nat)/prod:.0%} of about {prod} kt made there")

print("6. Bank model (Lickley and others 2022)")
pts = {2010: 968.775/1.073**12, 2012: 968.775/1.073**10, 2017: 968.775/1.532, 2019: 713.0}
ys = sorted(pts); tot = 0
for y in range(2010, 2020):
    a = max(k for k in ys if k <= y); b = min(k for k in ys if k >= y)
    tot += pts[a] if a == b else pts[a] + (pts[b]-pts[a])*(y-a)/(b-a)
print(f"   mean feedstock use 2010-19 about {tot/10:.0f} kt; 9.3 kt lost = {9.3/(tot/10):.1%}; the model started from 2%")

print("7. Louisville, US, self-reported 2019")
t = 652688 * 0.45359237 / 1000
print(f"   652,688 lb = {t:.0f} t; output that 3.6% would imply {t/HIGH/1000:.0f} kt; "
      f"output implied by 250.5 t HFC-23 at 3%: at least {250.5/0.03/1000:.0f} kt")
