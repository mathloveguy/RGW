"""Standalone reproducer for BRAD-01: generate_spectra Seasonal hemisphere swap, lat==0 crash, and variable overwrite.

Expected on unpatched NatLabRockies/bifacial_radiance main @ aac0f884484c64d7454471b63d33c9b2d2ce5bbb: exit 1.
Expected after applying patches/BRAD-01.patch: exit 0.
"""

import os
import sys
import tempfile
from unittest.mock import patch
import numpy as np
import bifacial_radiance as br
from bifacial_radiance import spectral_utils


def _fake_spec(*args, **kwargs):
    idx = np.linspace(280, 4000, 100)
    sp = spectral_utils.spectral_property(np.ones(100), idx, index_units="nm")
    return sp, sp, sp


def _make_fake_alb(log):
    def _fake(zen, azm, gmat, min_wavelength=280):
        log.append(gmat)
        idx = np.linspace(280, 4000, 100)
        return spectral_utils.spectral_property(np.full(100, 0.25), idx, index_units="nm")

    return _fake


def main() -> int:
    os.environ.setdefault("RAYPATH", "/tmp")
    met_file = "/tmp/rgw_oss_3/pv-wind-oa/bifacial_radiance/tests/724666TYA.CSV"
    if not os.path.exists(met_file):
        print(f"Missing weather fixture: {met_file}")
        return 2

    failed = False
    with tempfile.TemporaryDirectory() as tmpdir:
        os.makedirs(os.path.join(tmpdir, "Spectra"), exist_ok=True)
        rad = br.RadianceObj("repro_brad01", path=tmpdir)
        cases = [
            (40.0, "2001-06-16", "Grass"),     # Northern summer
            (40.0, "2001-01-15", "DryGrass"),  # Northern winter (alb=0.25 < 0.6)
            (-35.0, "2001-06-16", "DryGrass"), # Southern winter (alb=0.25 < 0.6)
            (-35.0, "2001-01-15", "Grass"),    # Southern summer
            (0.0, "2001-06-16", "Grass"),      # Equator (must not raise UnboundLocalError)
        ]
        for lat, date_str, expected in cases:
            met = rad.readWeatherFile(met_file, starttime=date_str, endtime=date_str, coerce_year=2001)
            met.latitude = lat
            met.datetime = met.datetime[:1]
            met.dni = met.dni[:1]
            met.dhi = met.dhi[:1]
            met.ghi = met.ghi[:1]
            met.albedo = np.array([0.25])
            met.solpos = met.solpos.iloc[:1]
            log = []
            with patch.object(spectral_utils, "spectral_irradiance_smarts", side_effect=_fake_spec), \
                 patch.object(spectral_utils, "spectral_albedo_smarts", side_effect=_make_fake_alb(log)):
                try:
                    spectral_utils.generate_spectra(
                        met, tmpdir, ground_material="Seasonal", spectra_folder="Spectra",
                        scale_spectra=False, scale_albedo=False, scale_albedo_nonspectral_sim=True,
                    )
                    got = log[0] if log else None
                    print(f"lat={lat:5.1f} date={date_str}: got={got!r}, expected={expected!r}")
                    if got != expected:
                        failed = True
                except Exception as exc:
                    print(f"lat={lat:5.1f} date={date_str}: RAISED {type(exc).__name__}: {exc}")
                    failed = True

        # Multi-timestamp overwrite check: Northern Jan (DryGrass) then Jul (Grass) in one call
        met1 = rad.readWeatherFile(met_file, starttime="2001-01-15", endtime="2001-01-15", coerce_year=2001)
        met2 = rad.readWeatherFile(met_file, starttime="2001-07-15", endtime="2001-07-15", coerce_year=2001)
        met1.latitude = 40.0
        met1.datetime = [met1.datetime[0], met2.datetime[0]]
        met1.dni = np.array([met1.dni[0], met2.dni[0]])
        met1.dhi = np.array([met1.dhi[0], met2.dhi[0]])
        met1.ghi = np.array([met1.ghi[0], met2.ghi[0]])
        met1.albedo = np.array([0.25, 0.25])
        import pandas as pd
        met1.solpos = pd.concat([met1.solpos.iloc[:1], met2.solpos.iloc[:1]])
        log_multi = []
        with patch.object(spectral_utils, "spectral_irradiance_smarts", side_effect=_fake_spec), \
             patch.object(spectral_utils, "spectral_albedo_smarts", side_effect=_make_fake_alb(log_multi)):
            spectral_utils.generate_spectra(
                met1, tmpdir, ground_material="Seasonal", spectra_folder="Spectra",
                scale_spectra=False, scale_albedo=False, scale_albedo_nonspectral_sim=True,
            )
        print(f"multi-month [Jan, Jul] lat=40: got={log_multi}, expected=['DryGrass', 'Grass']")
        if log_multi != ["DryGrass", "Grass"]:
            failed = True

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
