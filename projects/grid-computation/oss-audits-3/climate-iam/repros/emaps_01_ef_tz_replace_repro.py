"""Reproducer for EMAPS-01: .replace(tzinfo=UTC) & string-sort ignore non-UTC offsets.

At electricitymap/contrib/config/emission_factors_lookup.py:89,90,92,146,147,149,198
and electricitymap/contrib/config/model.py:428-444:
- Aware datetimes are passed to `.replace(tzinfo=UTC)` instead of `.astimezone(UTC)`.
- `res.sort(key=itemgetter("datetime"))` sorts ISO strings lexicographically instead
  of by UTC instant, breaking mixed-offset lists.
- `YearZoneModeEmissionFactor.validate_datetime_field` only calls UTC conversion on
  `str` inputs, leaving aware non-UTC `datetime` objects unconverted.
"""

from datetime import UTC, datetime, timedelta, timezone

from electricitymap.contrib.config.emission_factors_lookup import (
    get_zone_specific_co2eq_parameter,
)
from electricitymap.contrib.config.model import (
    EmissionFactorMode,
    EmissionFactorVariant,
    YearZoneModeEmissionFactor,
)


def main() -> None:
    params = {
        "emissionFactors": {
            "defaults": {
                "coal": [
                    {"datetime": "2020-01-01T00:00:00Z", "value": 800, "source": "s1"},
                    {"datetime": "2022-01-01T00:00:00Z", "value": 700, "source": "s2"},
                ]
            },
            "zoneOverrides": {},
        }
    }
    # 2022-01-01T00:00+05:00 == 2021-12-31T19:00Z (still in 2021 UTC!)
    dt_plus5 = datetime(2022, 1, 1, 0, 0, tzinfo=timezone(timedelta(hours=5)))
    res_no_meta = get_zone_specific_co2eq_parameter(
        params, "DE", "emissionFactors", "coal", dt_plus5, metadata=False
    )
    res_meta = get_zone_specific_co2eq_parameter(
        params, "DE", "emissionFactors", "coal", dt_plus5, metadata=True
    )
    print(f"Query {dt_plus5.isoformat()} (= {dt_plus5.astimezone(UTC).isoformat()}):")
    print(f"  metadata=False -> value={res_no_meta['value']} (expected 800)")
    print(f"  metadata=True  -> value={res_meta['value']}, variant={res_meta['variant']} (expected 800, global_fallback_older)")

    # Mixed-offset entries: 2022-01-01+05:00 (= 2021-12-31T19:00Z) is EARLIER than 2021-12-31T22:00Z!
    params_mixed = {
        "emissionFactors": {
            "defaults": {
                "coal": [
                    {"datetime": "2022-01-01T00:00:00+05:00", "value": 700, "source": "earlier_19Z"},
                    {"datetime": "2021-12-31T22:00:00Z", "value": 900, "source": "later_22Z"},
                ]
            },
            "zoneOverrides": {},
        }
    }
    res_late = get_zone_specific_co2eq_parameter(
        params_mixed, "DE", "emissionFactors", "coal", datetime(2021, 12, 31, 23, 0, tzinfo=UTC), metadata=False
    )
    res_early = get_zone_specific_co2eq_parameter(
        params_mixed, "DE", "emissionFactors", "coal", datetime(2021, 12, 31, 18, 0, tzinfo=UTC), metadata=False
    )
    print(f"Mixed-offset query 2021-12-31T23:00Z -> value={res_late['value']} (expected 900)")
    print(f"Mixed-offset oldest query 2021-12-31T18:00Z -> value={res_early['value']} (expected 700)")

    # YearZoneModeEmissionFactor validator: both str and aware datetime objects
    errs = {}
    for label, val in (
        ("str", "2022-01-01T00:00:00+05:00"),
        ("datetime", dt_plus5),
    ):
        try:
            YearZoneModeEmissionFactor(
                datetime=val,
                zone_key="DE",
                mode=EmissionFactorMode.COAL,
                lifecycle_value=820,
                lifecycle_source="s",
                lifecycle_variant=EmissionFactorVariant.GLOBAL_EXACT_TIMELY,
                lifecycle_datetime="2022-01-01T00:00:00Z",
                direct_value=760,
                direct_source="s",
                direct_variant=EmissionFactorVariant.GLOBAL_EXACT_TIMELY,
                direct_datetime="2022-01-01T00:00:00Z",
            )
            errs[label] = None
        except ValueError as exc:
            errs[label] = str(exc)
        print(f"YearZoneModeEmissionFactor({label}) raised: {errs[label] is not None}")

    assert res_no_meta["value"] == 800, f"EMAPS-01a: got {res_no_meta['value']} instead of 800"
    assert res_meta["value"] == 800 and res_meta["variant"] == "global_fallback_older", f"EMAPS-01b: {res_meta}"
    assert res_late["value"] == 900, f"EMAPS-01c (mixed sort late): got {res_late['value']} instead of 900"
    assert res_early["value"] == 700, f"EMAPS-01d (mixed sort oldest): got {res_early['value']} instead of 700"
    assert errs["str"] is not None, "EMAPS-01e: str offset accepted as year-truncated"
    assert errs["datetime"] is not None, "EMAPS-01f: aware datetime offset accepted as year-truncated"
    print("PASS: aware non-UTC datetimes (str, object, and mixed-offset sort) convert via astimezone(UTC).")


if __name__ == "__main__":
    main()
