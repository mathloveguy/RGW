"""Standalone reproducer for SF-01 (pvlib/solarfactors).

VFCalculator.build_ts_vf_aoi_matrix() (pvfactors/viewfactors/calculator.py:156)
uses self.vf_matrix directly without .copy() when vf_aoi_methods is configured,
mutating self.vf_matrix (and pvarray.ts_vf_matrix in PVEngine) in-place and
breaking geometric view-factor row-sum conservation.
"""
import numpy as np
from pvfactors.geometry import OrderedPVArray
from pvfactors.viewfactors import VFCalculator


def main():
    pvarray = OrderedPVArray.init_from_dict({
        "n_pvrows": 2, "pvrow_height": 1.5, "pvrow_width": 2.0,
        "axis_azimuth": 0., "gcr": 0.4, "cut": {},
    })
    pvarray.fit(
        solar_zenith=np.array([30.]),
        solar_azimuth=np.array([90.]),
        surface_tilt=np.array([20.]),
        surface_azimuth=np.array([90.]),
    )
    faoi = lambda aoi: np.where(aoi < 90, 0.9, 0.8)
    vfc = VFCalculator(faoi_fn_front=faoi, faoi_fn_back=faoi)
    vfc.fit(1)
    vf_mat = vfc.build_ts_vf_matrix(pvarray)
    before = vf_mat.copy()
    vf_aoi = vfc.build_ts_vf_aoi_matrix(pvarray, None)
    max_diff = float(np.max(np.abs(vf_mat - before)))
    print(f"vf_mat is vf_aoi? {vf_mat is vf_aoi} | max|diff|={max_diff:.6f}")
    assert vf_mat is not vf_aoi, "build_ts_vf_aoi_matrix() aliased self.vf_matrix without copying"
    assert np.allclose(vf_mat, before), f"self.vf_matrix mutated in-place (max diff {max_diff:.6f})"


if __name__ == "__main__":
    main()
