"""Checks the suite without any port: every file and case against the contract in
``../cases/README.md`` and the formats below, the README's table of families against the files,
what the README says of the field grammar's formats that the contract leaves to the hub,
that the suite and the disputed cases are as ``write_cases.py`` writes them, and that the README's
table of choices names, row by row, exactly the cases ``write_cases.choices`` finds resting on each.
Exits 1 on any fault, naming each.

usage: check.py [--cases DIR]

Given ``--cases``, it checks that directory and not the hub's, and skips the comparison with the
writer: it is how a copy with planted faults is checked.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import fields  # noqa: E402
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
OPTIONS = dict.fromkeys(write_cases.LENGTHS, lc.an_int(-lc.LARGEST)) | {
    "allow_parameters": lc.a_bool,
    "types": lc.strings(),
    "suffixes": lc.strings(),
}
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
            octets=True,
            constraints=frozenset(OPTIONS),
            defaults=frozenset({"max_length"}),
            value=MEDIA_TYPE,
            options_refused=True,
        ),
        "restricted-name": lc.Format("restricted-name", octets=True, whether=True),
        **{name: lc.Format(name, whether=True) for name in ("tchar", "ows-char")},
        **{name: lc.Format(name, octets=True, whether=True) for name in ("token", "field-name")},
        **{name: lc.Format(name, value=lc.an_int()) for name in fields.INDEXES},
        **{
            name: lc.Format(
                name, octets=True, value=lc.text_fault, reasons=dict.fromkeys(reasons, True)
            )
            for name, reasons in fields.REASONS.items()
        },
        fields.WRITER: lc.Format(
            fields.WRITER,
            reads=False,
            writes=True,
            value=lc.text_fault,
            reasons={"QUOTED_CHARACTER": False},
        ),
    }
)


def field_faults(cases_dir: Path) -> list[str]:
    """What the README says of the field grammar's formats that the contract leaves to the hub: the
    input of a character's question is one code point, an index answered is one into the input,
    and a field value read is its input."""
    faults = []
    for path in lc.family_files(cases_dir):
        data = lc.read_file(path, [])
        for case in data["cases"] if data else []:
            fmt, subject = case.get("format"), case.get("input")
            if subject is None or "accepted" not in case:
                continue
            length = len(lc.code_points(subject))
            if fmt in ("tchar", "ows-char") and length != 1:
                faults.append(f"{path.name}: {case['id']}: the input is no one code point")
            if fmt in fields.INDEXES and not 0 <= case["accepted"] <= length:
                faults.append(f"{path.name}: {case['id']}: the index is not into the input")
            if fmt == "field-value" and case["accepted"] != subject:
                faults.append(f"{path.name}: {case['id']}: the value is not the input")
    return faults


def choice_faults(readme: Path) -> list[str]:
    """The README's table of choices against the ids each choice decides, row by row in the order
    ``write_cases.choices`` gives them: those of ``write_cases.ALTERNATIVES``, then the field
    grammar's ``token-written``."""
    rows: list[list[str]] = []
    within = False
    for line in readme.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            within = line == lc.CHOICES
        if within and line.startswith("| ") and not set(line) <= set("|- "):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cells[-1] != "Cases":
                rows.append(re.findall(r"`([^`]+)`", cells[-1]))
    found = write_cases.choices(write_cases.families()[0])
    if len(rows) != len(found):
        return [f"README.md: {len(rows)} choices listed, not {len(found)}"]
    return [
        f"README.md: the choice {name} names {sorted(set(listed) ^ set(ids))} wrongly"
        for listed, (name, ids) in zip(rows, found.items(), strict=True)
        if sorted(listed) != sorted(ids)
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    cases = args.cases or HERE.parent / "cases"
    faults = field_faults(cases)
    if not args.cases:
        faults += choice_faults(cases / "README.md")
    for fault in faults:
        print(fault)
    if faults:
        sys.exit(1)
    lc.main_check(SPEC, cases, None if args.cases else write_cases.families)


if __name__ == "__main__":
    main()
