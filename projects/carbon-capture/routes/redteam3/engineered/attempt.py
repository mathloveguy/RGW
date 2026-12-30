"""Three ways to let an existing operation do part of an air-capture machine's work.
Standard library only. Run: python3 -B attempt.py  -> results.csv, ledger.csv
Tags: S read in an opened source, U seen only in a search excerpt or quoted second hand,
N sibling note, A assumed, D derived here. All money 2025 USD unless noted."""
import csv

CRF = 0.075                       # study rule
F, SEC_Y = 96485.0, 3.156e7       # C/mol, s/y
KMOL_CO2 = 1000 / 44.01           # kmol CO2 per tonne
rows = []


def put(route, case, item, value, unit, tag):
    rows.append([route, case, item, f"{value:.4g}" if abs(value) < 1000 else f"{value:.0f}", unit, tag])


# ---------- 1. Electro-base: bipolar electrodialysis on desalination brine, base to the sea ----------
def base(case, eta, sec, aux, price, ci, triplet, life, amp, ce, mult, om, brine_m3, brine_usd,
         fixed_musd, scale, acid, rock_t, mrv, use=0.9):
    r = "electro-base"
    eq = KMOL_CO2 / eta                                  # kmol base (= acid) per t CO2 taken up
    naoh = eq * 0.040
    mwh = naoh * sec + aux
    per_m2 = amp / F * ce * SEC_Y * use / 1000 / eq      # t CO2 per m2 of triplet per year
    capex = triplet * mult / per_m2                      # $ per t/y
    L = {"electricity": mwh * price, "capital charge": capex * CRF,
         "upkeep, tax, insurance": capex * om, "membrane replacement": triplet / life / per_m2,
         "brine softening and concentration": brine_m3 * brine_usd,
         "staff and fixed overhead": fixed_musd * 1e6 / scale, "acid disposal": acid(eq),
         "monitoring, registry, permit": mrv}
    gross = sum(L.values())
    net = 1 - mwh * ci - rock_t * 0.03 - 0.02            # 0.03 t/t rock and 0.02 materials: A
    for k, v in L.items():
        put(r, case, k, v, "$/t taken up", "D")
    for k, v, u in (("base needed", naoh, "t NaOH/t"), ("electricity use", mwh, "MWh/t"),
                    ("plant cost", capex, "$ per t/y"), ("gross", gross, "$/t"), ("net factor", net, "t/t"),
                    ("NET COST", gross / net, "$/net t"),
                    ("net factor on 0.37 t/MWh grid power", 1 - mwh * .37 - rock_t * .03 - .02, "t/t")):
        put(r, case, k, v, u, "D")
    return gross, net, gross / net, scale / 1e6, capex, mwh


def rock(extent, usd):            # forsterite 35.2 kg/kmol of acid, 85 % pure rock (A)
    return lambda eq: eq * 0.0352 / 0.85 / extent * usd


def rock_mass(eta, extent):
    return KMOL_CO2 / eta * 0.0352 / 0.85 / extent


def well(molar, usd):             # deep well: $/m3
    return lambda eq: eq / molar * usd


# Deep well: Illinois survey, 1 MMgal/d, $485,000/y total (S, via the Class I report); x3 for prices (A)
WELL = 485000 * 3 / (3785.4 * 365)
put("electro-base", "all", "deep well", WELL, "$/m3", "D on S,A")
B = {}
# doc: energy 290.61 kJ/mol at 1,000 A/m2 (S); membranes 1300+145+145, factor 2.25, 401 A/m2, 72 % (S)
B["documented"] = base("documented", .60, 290.61 / 3.6 / 40, .3, 100, .10, 1590, 3, 401, .72, 2.25 * 1.3, .06,
                       60, 1.0, 2.0, 2e4, rock(.5, 45), rock_mass(.6, .5), 31.0)
# central: 1.72 kWh/kg at 401 A/m2 (S); triplet $600 (U)
B["central"] = base("central", .75, 1.72, .2, 50, .10, 600, 3, 401, .80, 2.25 * 1.3, .06,
                    50, .5, 2.0, 5e4, rock(.7, 35), rock_mass(.75, .7), 20.0)
# best: energy between the two lab points at 400 A/m2 (D on S); deep well with 2 M acid
SEC400 = (161 + (290.61 - 161) * 300 / 900) / 3.6 / 40
B["best"] = base("best", .80, SEC400, .1, 30, .03, 600, 5, 401, .90, 2.25 * 1.15, .05,
                 30, .2, 1.5, 2e5, well(2, WELL), 0, 8.33)
# corner: lowest lab energy (100 A/m2) granted at 401 A/m2, half-price membranes (U)
B["corner"] = base("corner", .80, 161 / 3.6 / 40, .1, 30, .03, 300, 5, 401, .90, 2.25 * 1.15, .05,
                   30, .2, 1.5, 2e5, well(2, WELL), 0, 8.33)
# everything but electricity free, best energy and reversible energy
eqb = KMOL_CO2 / .8
put("electro-base", "floor", "power alone, best lab energy at $30/MWh", eqb * .040 * 161 / 3.6 / 40 * 30, "$/t", "D")
put("electro-base", "floor", "power alone, reversible 581 kWh/t (N) at $30/MWh", .581 * 30, "$/t", "D on N")
put("electro-base", "limit", "dilution to +500 umol/kg at 1 Mt/y", 1e6 * eqb * 1000 / .5 / SEC_Y, "m3/s", "D")
put("electro-base", "limit", "one outfall of 300,000 m3/d kept within +500 umol/kg", 3e5 * 365 * .5 / 1000 / eqb / 1000, "kt CO2/y", "D")
put("electro-base", "limit", "all desalination brine (142 Mm3/d, U) within +500 umol/kg", 142e6 * 365 * .5 / 1000 / eqb / 1e6, "Mt CO2/y", "D on U")
put("electro-base", "limit", "seawater electrolysis, 2.2 MWh/t (S) at $50/MWh, power alone", 2.2 * 50, "$/t", "D")

# checker: energy from first principles, and route 1 at the documented membrane price and life
for v, ce_, lab in ((0.829, 1.0, "reversible, 0.829 V"), (1.9, .90, "1.9 V per triplet, 90 %"), (2.5, .72, "2.5 V per triplet, 72 %")):
    put("electro-base", "check", "energy " + lab, v * F / (ce_ * 40 * 3600), "kWh/kg NaOH", "D on A")
for lab, a in (("central", (.75, 1.72, .2, 50, .10, 1590, 3, 401, .80, 2.25 * 1.3, .06, 50, .5, 2.0, 5e4, rock(.7, 35), rock_mass(.75, .7), 20.0)),
               ("best", (.80, SEC400, .1, 30, .03, 1590, 3, 401, .90, 2.25 * 1.15, .05, 30, .2, 1.5, 2e5, well(2, WELL), 0, 8.33))):
    keep = len(rows)
    res = base("x", *a)
    del rows[keep:]
    put("electro-base", "check", lab + " with documented membranes, 1590 $/m2 and 3 years", res[2], "$/net t", "D on S,A")

# ---------- 2. Stripping CO2 from water a desalination plant already pumps ----------
S = {}
inj = {"documented": 9.73 + 54.28 + 6.61 + 6.0, "central": 3.89 + 45.15 + 2.59 + 5.4, "best": .97 + 25.48 + .5 + 4.52}  # N, 100 kt/y
ocean = {"documented": 31.0, "central": 14.36, "best": 8.33}  # N
# capture cost: Eisaman co-located 604 likely / 373 best (S, abstract). No citable documented figure was found.
cap = {"central": 604 * 1.28, "best": 373 * 1.28}   # price indices A
seat = {"central": .85, "best": .95}                        # refill from air, A
size = {"central": .028, "best": .097}                                         # from the water limits below
for c in cap:
    g = cap[c] + inj[c] + ocean[c]
    n = seat[c]                                      # Eisaman is already per avoided tonne
    S[c] = (g, n, g / n, size[c])
    for k, v, u, t in (("capture", cap[c], "$/t", "D on S"), ("pipeline, storage, owner, registry", inj[c], "$/t", "N"),
                       ("ocean monitoring", ocean[c], "$/t", "N"), ("gross", g, "$/t", "D"),
                       ("net factor", n, "t/t", "A"), ("NET COST", g / n, "$/net t", "D")):
        put("seawater stripping", c, k, v, u, t)
M3 = 9089 / .70   # 9,089 m3/t if all 0.0025 mol/L of carbon is removed (S, Frontiers); 70 % removed (A)
put("seawater stripping", "limit", "seawater at 0.0025 mol/L dissolved carbon, 70 % removed", M3, "m3/t", "D on S,A")
put("seawater stripping", "limit", "plant taking in 1,000,000 m3/d", 1e6 * 365 / M3 / 1e3, "kt CO2/y", "D")
put("seawater stripping", "limit", "power station passing 40 m3/s", 40 * SEC_Y / M3 / 1e3, "kt CO2/y", "D")
put("seawater stripping", "limit", "all desalination intake, 237 Mm3/d (U)", 237e6 * 365 / M3 / 1e6, "Mt CO2/y", "D on U")

# ---------- 3. Retired power-station cooling tower as the air contactor ----------
T = {}
fx = 1.13 / 1.02 ** 5            # 2030 euro -> 2025 dollar, A
tw = {"documented": (301, .90, .015, 39), "central": (174.39, .90, .115, 24), "best": (151, .94, .328, 21)}
for c, (eur, n, mt, owner) in tw.items():
    g = eur * fx + inj[c] + owner
    T[c] = (g, n, g / n, mt)
    for k, v, u, t in (("capture and compression", eur * fx, "$/t", "D on S"), ("pipeline, storage, registry", inj[c], "$/t", "N"),
                       ("owner's costs", owner, "$/t", "N"), ("gross", g, "$/t", "D"), ("net factor", n, "t/t", "N"),
                       ("NET COST", g / n, "$/net t", "D")):
        put("cooling tower", c, k, v, u, t)
# the study's own 1 Mt/y hydroxide plant with its contactor capital and 30 % of capital-linked extras removed
put("cooling tower", "test", "study's central 1 Mt/y machine, contactor free", 249 - 28.6 * 1.3, "$/net t", "D on N,A")
put("cooling tower", "test", "study's best machine with fans, contactor free", 202 - 26.5 * 1.3, "$/net t", "D on N,A")

# ---------- quick screens for dropped ideas ----------
air = 1e6 / (420 * 44.01 / 28.97)                     # t air per t CO2 passed
put("screen", "polar cold", "heat exchanged per t CO2, 80 K swing", air * 1000 * 1.005 * 80 / 1e6, "GJ/t", "D on A")
ua = air * 1000 * 1005 * 80 / SEC_Y / 2 / 25           # 2 K difference, 25 W/m2K
put("screen", "polar cold", "exchanger surface", ua, "m2 per t/y", "D on A")
put("screen", "polar cold", "capital charge at $50/m2", ua * 50 * CRF, "$/t", "D on A")
for nme, q in (("large mine shaft, 500 m3/s", 500), ("very large building, 100 m3/s", 100)):
    put("screen", "air movers", nme + ": CO2 passing", q * 7.55e-7 * SEC_Y / 1e3, "kt/y", "D on A")
put("screen", "chlor-alkali", "caustic power alone, 2.1 MWh/t NaOH (U), $50/MWh", 2.1 * KMOL_CO2 / .75 * .04 * 50, "$/t", "D on U")

with open("results.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["route", "case", "item", "value", "unit", "tag"])
    w.writerows(rows)

HEAD = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,"
        "lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,"
        "binding_constraint,source_keys,tag").split(",")
info = [("Electro-base from desalination brine to the sea", B, "A if the alkalinity stays dissolved",
         "power; plant; membranes; brine treatment; staff; acid fate; monitoring; permit allowance",
         "dilution outfall; decommissioning; metals in neutralized acid; loss of power at part load",
         "power, membranes, acid, and dilution at the outfall", "nature24;wur;uic;frontiers;macoma;hetyka"),
        ("CO2 stripped from seawater a desalination plant already pumps", S, "A underground",
         "published capture cost; pipeline; storage; owner; monitoring",
         "whether the published best case includes compression; decommissioning of capture plant",
         "acid and base plant at 13-100 kt/y", "eisaman18;frontiers;n_anc"),
        ("Retired cooling tower as contactor for hydroxide and kiln", T, "A underground",
         "published plant cost; pipeline; storage; owner; registry",
         "making the tower resist caustic mist; permits for drift; power firming",
         "the kiln loop is untouched and the site is small", "sager26;n_machine;n_anc")]
with open("ledger.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(HEAD)
    for name, d, dur, inc, miss, bind, key in info:
        for c, v in d.items():
            paper = "PAPER CASE: lab energy at 100 A/m2 granted at 401 A/m2 and half-price membranes; " if c == "corner" else ""
            assert v[2] > 5
            w.writerow(["redteam3/engineered", f"{name}: {c}", "AI calculation", "2025, partly mixed", f"{v[0]:.0f}",
                        f"{v[1]:.2f}", f"{v[2]:.0f}", f"{d['best'][2]:.0f}", dur, f"{v[3]:.3g}", inc, paper + miss, bind, key,
                        "D on S,U,N,A"])
if __name__ == "__main__":
    for r in rows:
        if "NET COST" in r[2] or r[1] in ("floor", "limit", "test", "check") or r[0] == "screen" or r[2] in ("gross", "net factor") or (r[0]=="electro-base"):
            print(*r, sep=" | ")
