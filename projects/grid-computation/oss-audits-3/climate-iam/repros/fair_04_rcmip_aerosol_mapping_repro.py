"""Reproducer for FAIR-04: fill_from_rcmip() maps aerosol forcing species to wrong/miscased RCMIP names.

At src/fair/io/fill_from.py:253-256:
    species_to_rcmip["Aerosol-radiation interactions"] = (
        "Aerosols-radiation interactions"
    )
    species_to_rcmip["Aerosol-cloud interactions"] = "Aerosols-radiation interactions"
RCMIP v5.1.0 uses capitalized "Interactions" and distinct cloud vs radiation names:
- "Effective Radiative Forcing|Anthropogenic|Aerosols|Aerosols-radiation Interactions"
- "Effective Radiative Forcing|Anthropogenic|Aerosols|Aerosols-cloud Interactions"
So fill_from_rcmip() raises MissingDataError for both species in forcing mode.
"""

from fair import FAIR


def main() -> None:
    f = FAIR()
    f.define_time(1750, 2020, 1)
    f.define_scenarios(["ssp245"])
    f.define_configs(["high"])
    species = ["Aerosol-radiation interactions", "Aerosol-cloud interactions"]
    props = {
        "Aerosol-radiation interactions": {
            "type": "ari",
            "input_mode": "forcing",
            "greenhouse_gas": False,
            "aerosol_chemistry_from_emissions": False,
            "aerosol_chemistry_from_concentration": False,
        },
        "Aerosol-cloud interactions": {
            "type": "aci",
            "input_mode": "forcing",
            "greenhouse_gas": False,
            "aerosol_chemistry_from_emissions": False,
            "aerosol_chemistry_from_concentration": False,
        },
    }
    f.define_species(species, props)
    f.allocate()
    f.fill_from_rcmip()
    ari_2020 = float(f.forcing.sel(timebounds=2020, scenario="ssp245", config="high", specie="Aerosol-radiation interactions"))
    aci_2020 = float(f.forcing.sel(timebounds=2020, scenario="ssp245", config="high", specie="Aerosol-cloud interactions"))
    print(f"ARI 2020 forcing: {ari_2020:.6f} W/m2")
    print(f"ACI 2020 forcing: {aci_2020:.6f} W/m2")
    assert ari_2020 != aci_2020, "ARI and ACI forcings must come from distinct RCMIP rows"
    print("PASS: fill_from_rcmip loaded distinct ARI and ACI forcing series.")


if __name__ == "__main__":
    main()
