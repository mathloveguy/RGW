"""Standalone reproducer for NOM-03.

CodeList.filter_codes passes getattr(code, attr, None) into
check_attribute_match, which calls re.match(pattern, code_value) without
checking for None. Filtering codes with a string pattern crashes with
TypeError whenever any code omits or sets that attribute to None.

Exits 1 on unpatched HEAD, 0 when fixed.
"""

from __future__ import annotations

import sys

from nomenclature.code import VariableCode
from nomenclature.codelist import CodeList


def main() -> int:
    codes = [
        VariableCode(name="A", unit="EJ/yr", description="hello"),
        VariableCode(name="B", unit="EJ/yr"),
    ]
    try:
        matched = CodeList.filter_codes(codes, include={"description": "hello"})
        print("OK: matched codes:", [c.name for c in matched])
        assert [c.name for c in matched] == ["A"]
        return 0
    except TypeError as exc:
        print(f"CRASH: TypeError: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
