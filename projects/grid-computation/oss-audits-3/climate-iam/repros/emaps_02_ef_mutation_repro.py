"""Reproducer for EMAPS-02: emission_factors_lookup mutates input dicts/lists in place.

At electricitymap/contrib/config/emission_factors_lookup.py:89,146,172,182,216:
- `res.sort(key=itemgetter("datetime"))` sorts caller's list in place.
- `ret = co2eq; ret["variant"] = variant.value` injects/overwrites `"variant"`
  directly on the shared `co2eq_parameters` dictionary, contaminating later
  `metadata=False` lookups and clobbering `"variant"` on earlier returned dicts.
"""

from datetime import UTC, datetime

from electricitymap.contrib.config.emission_factors_lookup import (
    get_zone_specific_co2eq_parameter,
)


def main() -> None:
    params = {
        "emissionFactors": {
            "defaults": {
                "coal": [
                    {"datetime": "2022-01-01T00:00:00Z", "value": 700, "source": "s2"},
                    {"datetime": "2020-01-01T00:00:00Z", "value": 800, "source": "s1"},
                ]
            },
            "zoneOverrides": {},
        }
    }
    orig_order = [e["datetime"] for e in params["emissionFactors"]["defaults"]["coal"]]
    r_2024 = get_zone_specific_co2eq_parameter(
        params, "DE", "emissionFactors", "coal", datetime(2024, 1, 1, tzinfo=UTC), metadata=True
    )
    variant_2024_before = r_2024["variant"]
    # Second call for 2022 clobbers r_2024["variant"] AND mutates params!
    r_2022 = get_zone_specific_co2eq_parameter(
        params, "DE", "emissionFactors", "coal", datetime(2022, 1, 1, tzinfo=UTC), metadata=True
    )
    r_no_meta = get_zone_specific_co2eq_parameter(
        params, "DE", "emissionFactors", "coal", datetime(2022, 1, 1, tzinfo=UTC), metadata=False
    )
    after_order = [e["datetime"] for e in params["emissionFactors"]["defaults"]["coal"]]

    print(f"Input order before={orig_order}, after={after_order}")
    print(f"r_2024['variant']: before={variant_2024_before!r}, after 2022 call={r_2024['variant']!r}")
    print(f"r_2022['variant']={r_2022['variant']!r}")
    print(f"metadata=False dict contains 'variant'? {'variant' in r_no_meta} ({r_no_meta})")

    assert after_order == orig_order, f"EMAPS-02a: caller list mutated in place: {after_order}"
    assert r_2024["variant"] == "global_fallback_latest", (
        f"EMAPS-02b: r_2024['variant'] clobbered to {r_2024['variant']!r}"
    )
    assert "variant" not in r_no_meta, (
        f"EMAPS-02c: metadata=False polluted with 'variant': {r_no_meta}"
    )
    print("PASS: emission_factors_lookup does not mutate caller parameters.")


if __name__ == "__main__":
    main()
