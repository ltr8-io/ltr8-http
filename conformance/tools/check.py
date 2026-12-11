"""Checks the suite without any port: every file and case against the contract in
``../cases/README.md`` and the formats below, the README's table of families against the files, and
that the suite and the disputed cases are as ``write_cases.py`` writes them. Exits 1 on any fault,
naming each.

usage: check.py [--cases DIR]

Given ``--cases``, it checks that directory and not the hub's, and skips the comparison with the
writer: it is how a copy with planted faults is checked.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import ltr8cases as lc  # noqa: E402
import write_cases  # noqa: E402


def parameters(value):
    if not isinstance(value, dict):
        return "no object"
    for name, v in value.items():
        if not isinstance(v, str) or name != name.lower():
            return f"the parameter {name!r} is no lower-case name with a string value"
    return None


MEDIA_TYPE = lc.an_object(
    {
        "type": lc.a_string(),
        "subtype": lc.a_string(),
        "parameters": parameters,
        "suffix": lc.a_string(),
    },
    optional=frozenset({"suffix"}),
)
OPTIONS = {"allow_parameters": lc.a_bool, "types": lc.strings(), "suffixes": lc.strings()}
SPEC = lc.Spec(
    {
        "media-type": lc.Format(
            "media-type",
            written=True,
            options=OPTIONS,
            reasons={
                "NO_SLASH": False,
                "MEDIA_RANGE": True,
                "TYPE_LENGTH": True,
                "TYPE_CHARACTER": True,
                "SUBTYPE_LENGTH": True,
                "SUBTYPE_CHARACTER": True,
                "TRAILING_WHITESPACE": True,
                "SEPARATOR": True,
                "PARAMETER_NAME": True,
                "UNCLOSED_QUOTE": True,
                "QUOTED_PAIR": True,
                "QUOTED_CHARACTER": True,
                "NO_VALUE": True,
                "DUPLICATE_PARAMETER": True,
            },
            constraints=frozenset(OPTIONS),
            value=MEDIA_TYPE,
            options_refused=True,
        ),
        "restricted-name": lc.Format(
            "restricted-name",
            reasons={"LENGTH": False, "CHARACTER": True},
            value=lambda v: None if v is True else "not true",
        ),
    }
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    cases = args.cases or HERE.parent / "cases"
    lc.main_check(SPEC, cases, None if args.cases else write_cases.families)


if __name__ == "__main__":
    main()
