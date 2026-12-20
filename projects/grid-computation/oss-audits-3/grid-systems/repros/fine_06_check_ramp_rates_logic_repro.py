"""Standalone reproducer for FINE-06: checkRampRates uses `and` instead of `or`.

Pinned repo: FZJ-IEK3-VSA/FINE @ develop a383de9c9229f20b4643fcec9320c8f6a18e9a09
Location: fine/utils.py:980, 987

`if not isinstance(rampUpMax, (float, int)) and rampUpMax <= 0:` can never reject
negative/zero numeric values (left side is False) and crashes with `TypeError` on
`<= 0` when given non-numeric strings (never reaching the intended validation check
or silently accepting non-positive floats).
"""
import sys
from fine.utils import checkRampRates


def main() -> int:
    bad_cases = [
        (-0.5, None, "negative rampUpMax"),
        (0.0, None, "zero rampUpMax"),
        (None, -0.5, "negative rampDownMax"),
        ("bad", None, "string rampUpMax"),
    ]
    failed = False
    for ru, rd, label in bad_cases:
        try:
            checkRampRates(None, "gt", ru, rd)
            print(f"FAIL: {label} ({ru!r}, {rd!r}) was silently accepted.")
            failed = True
        except (TypeError, ValueError) as exc:
            if "needs to be a positive float or int" in str(exc):
                print(f"PASS: {label} rejected with intended {type(exc).__name__}: {exc}")
            else:
                print(f"FAIL: {label} crashed with unintended {type(exc).__name__}: {exc}")
                failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
