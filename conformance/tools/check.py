"""Checks the suite without any port: every file and case against the contract in
``../cases/README.md`` and the formats below, the README's table of families against the files,
what the README says of the field grammar's and Accept's formats that the contract leaves to the
hub, that the suite and the disputed cases are as ``write_cases.py`` writes them, and that the
README's table of choices names, row by row, exactly the cases ``write_cases.choices`` finds resting
on each.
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

import accept  # noqa: E402
import fields  # noqa: E402
import ltr8cases as lc  # noqa: E402
import write_cases  # noqa: E402

# The shape of a value, which an accepted case and a ``value`` case both hold: what a read gives,
# and nothing else, so that every value a case states has a text the format spells. Written from
# the README's tables of the value, apart from the writer.
NAME = re.compile(r"[a-z0-9][a-z0-9!#$&^_.+\-]{0,126}")
TOKEN_NAME = re.compile(r"[a-z0-9!#$%&'*+.^_`|~\-]+")
QUOTABLE = re.compile(r"[\t\x20-\x7e]*")


def parameters(value, weighted: bool = False):
    if not isinstance(value, dict):
        return "no object"
    for name, v in value.items():
        if not TOKEN_NAME.fullmatch(name):
            return f"the parameter {name!r} is no lower-case token"
        if not isinstance(v, str) or not QUOTABLE.fullmatch(v):
            return f"the parameter {name!r} has a value no quoted string holds"
        if name == "charset" and v != fields.lower(v):
            return "the value of charset is not folded"
        if weighted and name == "q":
            return "a parameter named q, which is a range's weight"
    return None


MEDIA_TYPE_FIELDS = lc.an_object(
    {
        "type": lc.a_string(NAME.pattern),
        "subtype": lc.a_string(NAME.pattern),
        "parameters": parameters,
        "suffix": lc.a_string(),
    },
    optional=frozenset({"suffix"}),
)


def media_type_value(value):
    fault = MEDIA_TYPE_FIELDS(value)
    if fault:
        return fault
    plus = value["subtype"].rpartition("+")
    if ("suffix" in value) != bool(plus[1]) or value.get("suffix", "") != (
        plus[2] if plus[1] else ""
    ):
        return "a suffix that is not the subtype's after its last +"
    return None


RANGE_FIELDS = lc.an_object(
    {
        "type": lc.a_string(rf"\*|{NAME.pattern}"),
        "subtype": lc.a_string(rf"\*|{NAME.pattern}"),
        "parameters": lambda v: parameters(v, weighted=True),
        "weight": lc.an_int(0, 1000),
    }
)


def range_value(value):
    fault = RANGE_FIELDS(value)
    if fault:
        return fault
    if value["type"] == "*" and value["subtype"] != "*":
        return "a range of the type * whose subtype is not *"
    return None


def ranges(value):
    if not isinstance(value, list):
        return "no array of ranges"
    return next((fault for fault in map(range_value, value) if fault), None)


def elements(value):
    if not isinstance(value, list):
        return "no array of elements"
    one = lc.an_object({"from": lc.an_int(), "to": lc.an_int()})
    return next((fault for fault in map(one, value) if fault), None)


# The hub's own means of a write, each writing format's ``write``, which the shared checker holds
# every ``value`` case to, both ways. It is written from the README apart from the writer: a value
# is spelled here by regular expressions, a weight by its decimal digits, the defaults and the
# bounds stated again, and the order of a write the README's: the length of the text first, then
# the options on the value in the order listed. It returns for every value and every options,
# ``("constraint", "options", None)`` where they make no parser or are no object, or where the value
# is not of the README's shape, and raises nothing.
DEFAULT_MAX, UPPER_MAX = 1024, 8192
NO_PARSER = ("constraint", "options", None)
TOKEN_VALUE = re.compile(r"[A-Za-z0-9!#$%&'*+.^_`|~\-]+")


def spelled(v: str) -> str:
    if TOKEN_VALUE.fullmatch(v):
        return v
    return '"' + re.sub(r'(["\\])', r"\\\1", v) + '"'


def parameters_text(params: dict) -> str:
    return "".join(f";{n}={spelled(params[n])}" for n in sorted(params))


def weight_text(weight: int) -> str:
    if weight == 1000:
        return ""
    digits = f"{weight:04d}"
    fraction = digits[1:].rstrip("0")
    return ";q=" + digits[0] + ("." + fraction if fraction else "")


def range_text(r: dict) -> str:
    return (
        r["type"] + "/" + r["subtype"] + parameters_text(r["parameters"]) + weight_text(r["weight"])
    )


def lengths_of(options) -> tuple[int, int] | None:
    """The least and the greatest length a format made with ``options`` holds a text to, or None
    where they make no parser."""
    if not isinstance(options, dict):
        return None
    least, greatest = options.get("min_length", 0), options.get("max_length", DEFAULT_MAX)
    if type(least) is not int or type(greatest) is not int:
        return None
    if not (0 <= least <= greatest and 1 <= greatest <= UPPER_MAX):
        return None
    return least, greatest


def names_of(options: dict, key: str) -> list[str] | None:
    """A list of names an option holds, folded; None where it makes no parser."""
    names = options.get(key, ["*"])
    if names == ["*"] and key not in options:
        return []
    if not isinstance(names, list) or not names:
        return None
    folded = [
        fields.lower(n) for n in names if isinstance(n, str) and NAME.fullmatch(fields.lower(n))
    ]
    if len(folded) != len(names) or (key == "suffixes" and any("+" in n for n in folded)):
        return None
    return folded


def length_answer(text: str, bounds: tuple[int, int]) -> tuple | None:
    n = len(text)
    if n < bounds[0]:
        return ("constraint", "min_length", n)
    if n > bounds[1]:
        return ("constraint", "max_length", n)
    return None


def media_type_text(value: dict) -> str:
    return value["type"] + "/" + value["subtype"] + parameters_text(value["parameters"])


def write_media_type(value, options) -> tuple:
    bounds = lengths_of(options)
    if bounds is None or media_type_value(value) is not None:
        return NO_PARSER
    refuse = options.get("refuse_parameters", False)
    types, suffixes = names_of(options, "types"), names_of(options, "suffixes")
    if type(refuse) is not bool or types is None or suffixes is None:
        return NO_PARSER
    text = media_type_text(value)
    answer = length_answer(text, bounds)
    if answer:
        return answer
    # refuse_parameters changes what the grammar reads: the read of the text refuses a parameter
    # for a reason, so the write does, after the length and before the options on the value.
    if refuse and value["parameters"]:
        return ("reason", "PARAMETER")
    if types and value["type"] not in types:
        return ("constraint", "types", None)
    subtype = value["subtype"]
    if suffixes and not any(subtype == s or subtype.endswith("+" + s) for s in suffixes):
        return ("constraint", "suffixes", None)
    return ("written", text)


def write_ranges(fmt: str):
    def write(value, options) -> tuple:
        bounds = lengths_of(options)
        if bounds is None or set(options) - {"min_length", "max_length"}:
            return NO_PARSER
        if (range_value if fmt == accept.RANGE else ranges)(value) is not None:
            return NO_PARSER
        text = range_text(value) if fmt == accept.RANGE else ", ".join(map(range_text, value))
        return length_answer(text, bounds) or ("written", text)

    return write


def write_token_or_quoted(value, options) -> tuple:
    if options != {} or not (isinstance(value, str) or lc.is_code_points(value)):
        return NO_PARSER
    text = lc.as_text(value)
    if not QUOTABLE.fullmatch(text):
        return ("reason", "QUOTED_CHARACTER")
    return ("written", spelled(text))


LENGTH_OPTIONS = dict.fromkeys(accept.LENGTHS, lc.an_int(-lc.LARGEST))
OPTIONS = dict.fromkeys(write_cases.LENGTHS, lc.an_int(-lc.LARGEST)) | {
    "refuse_parameters": lc.a_bool,
    "types": lc.strings(),
    "suffixes": lc.strings(),
}
SPEC = lc.Spec(
    {
        "media-type": lc.Format(
            "media-type",
            writes=True,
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
                "PARAMETER": True,
                "PARAMETER_NAME": True,
                "UNCLOSED_QUOTE": True,
                "QUOTED_PAIR": True,
                "QUOTED_CHARACTER": True,
                "NO_VALUE": True,
                "DUPLICATE_PARAMETER": True,
            },
            octets=True,
            constraints=frozenset(OPTIONS) - {"refuse_parameters"},
            defaults=frozenset({"max_length"}),
            value=media_type_value,
            options_refused=True,
            # A write takes every option, and the README lists no writer's option: version 2 had
            # none.
            plain_write_options=frozenset(),
            write=write_media_type,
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
        **{
            name: lc.Format(
                name,
                writes=True,
                written=True,
                options=LENGTH_OPTIONS,
                reasons=dict.fromkeys(accept.REASONS, True),
                constraints=frozenset(LENGTH_OPTIONS),
                defaults=frozenset({"max_length"}),
                value=value,
                options_refused=True,
                plain_write_options=frozenset(),
                write=write_ranges(name),
            )
            for name, value in ((accept.RANGE, range_value), (accept.ACCEPT, ranges))
        },
        accept.LIST: lc.Format(accept.LIST, value=elements),
        accept.TEXT: lc.Format(accept.TEXT, value=lc.text_fault),
        accept.WEIGHT: lc.Format(
            accept.WEIGHT,
            reads=False,
            writes=True,
            value=lc.an_object({"accept": lc.text_fault, "media_type": lc.text_fault}),
        ),
        fields.WRITER: lc.Format(
            fields.WRITER,
            reads=False,
            writes=True,
            value=lc.text_fault,
            write_reasons=frozenset({"QUOTED_CHARACTER"}),
            write=write_token_or_quoted,
        ),
    }
)


SPELLING = "the contract's spelling out of bounds:"
WRITTEN_LENGTHS = ("media-type", accept.RANGE, accept.ACCEPT)


def spelling_faults(cases_dir: Path) -> list[str]:
    """The README's list of the accepted cases whose ``written`` breaks a length of their own, set
    or by default, against the cases, both ways: an id listed that is no such case, and such a case
    not listed."""
    readme = cases_dir / "README.md"
    if not readme.is_file():
        return []
    prose = " ".join(readme.read_text(encoding="utf-8").split())
    if SPELLING not in prose:
        return [f"README.md: no list after {SPELLING!r}"]
    listed = re.findall(r"`([^`]+)`", prose.split(SPELLING, 1)[1].split(". A reader", 1)[0])
    found = []
    for path in lc.family_files(cases_dir):
        data = lc.read_file(path, [])
        for case in data["cases"] if data else []:
            written, options = case.get("written"), case.get("options", {})
            if case.get("format") not in WRITTEN_LENGTHS or "accepted" not in case:
                continue
            if not isinstance(written, str) or not isinstance(options, dict):
                continue
            bounds = (options.get("min_length", 0), options.get("max_length", DEFAULT_MAX))
            if not all(type(b) is int for b in bounds):
                continue
            if not bounds[0] <= len(written) <= bounds[1]:
                found.append(case.get("id"))
    faults = [f"README.md: {i} is listed as a spelling out of bounds, and is none" for i in listed
              if i not in found]  # fmt: skip
    faults += [f"README.md: {i}, a spelling out of bounds, is not listed" for i in found
               if i not in listed]  # fmt: skip
    return faults


SPELL = {
    "media-type": media_type_text,
    accept.RANGE: range_text,
    accept.ACCEPT: lambda value: ", ".join(map(range_text, value)),
}
SHAPE = {"media-type": media_type_value, accept.RANGE: range_value, accept.ACCEPT: ranges}


def written_faults(cases_dir: Path) -> list[str]:
    """Each accepted case's ``written``, of a media type, a range and a field, against the text the
    checker's own means spells for the value read; a value not of its shape is the shared check's
    to report."""
    faults = []
    for path in lc.family_files(cases_dir):
        data = lc.read_file(path, [])
        for case in data["cases"] if data else []:
            fmt = case.get("format")
            if fmt not in SPELL or "accepted" not in case or "written" not in case:
                continue
            if SHAPE[fmt](case["accepted"]) is not None:
                continue
            if case["written"] != SPELL[fmt](case["accepted"]):
                faults.append(f"{path.name}: {case['id']}: written is not the value's text")
    return faults


PLAIN = {
    "media-type": ({"type": "a", "subtype": "b", "parameters": {}}, write_media_type),
    accept.RANGE: ({"type": "a", "subtype": "b", "parameters": {}, "weight": 1000}, None),
    accept.ACCEPT: ([], None),
}


def options_faults(cases_dir: Path) -> list[str]:
    """The hub's own write against every case's options, of a media type, a range and a field:
    asked of a value of no parameter, it refuses the options exactly where the case does, so
    that the write's own judgement of options, which a ``value`` case asks of few, is held to
    them all."""
    faults = []
    for path in lc.family_files(cases_dir):
        data = lc.read_file(path, [])
        for case in data["cases"] if data else []:
            fmt = case.get("format")
            if fmt not in PLAIN or not isinstance(case.get("options", {}), dict):
                continue
            value, write = PLAIN[fmt]
            got = (write or write_ranges(fmt))(value, case.get("options", {}))
            refused = case.get("refused") == {"options": True}
            if (got == NO_PARSER) != refused:
                said = "makes no parser" if got == NO_PARSER else "makes one"
                faults.append(f"{path.name}: {case['id']}: the hub's write {said} of its options")
    return faults


def field_faults(cases_dir: Path) -> list[str]:
    """What the README says of the formats that the contract leaves to the hub: the input of a
    character's question is one code point, an index answered is one into the input, a field value
    read is its input, a list's elements stand in order within it, each non-empty, and a weight is
    of a media type, written as its thousandths."""
    faults = []
    for path in lc.family_files(cases_dir):
        data = lc.read_file(path, [])
        for case in data["cases"] if data else []:
            fmt, subject = case.get("format"), case.get("input")
            if fmt == accept.WEIGHT and "written" in case:
                media = lc.as_text(case["value"]["media_type"])
                if write_cases.derive(media) is None:
                    faults.append(f"{path.name}: {case['id']}: the media type is none")
                if not re.fullmatch(r"0|[1-9][0-9]{0,2}|1000", case["written"]):
                    faults.append(f"{path.name}: {case['id']}: no weight in thousandths")
            if subject is None or "accepted" not in case:
                continue
            length = len(lc.code_points(subject))
            if fmt in ("tchar", "ows-char") and length != 1:
                faults.append(f"{path.name}: {case['id']}: the input is no one code point")
            if fmt in fields.INDEXES and not 0 <= case["accepted"] <= length:
                faults.append(f"{path.name}: {case['id']}: the index is not into the input")
            if fmt == "field-value" and case["accepted"] != subject:
                faults.append(f"{path.name}: {case['id']}: the value is not the input")
            if fmt == accept.LIST:
                bounds = [b for e in case["accepted"] for b in (e["from"], e["to"])]
                if bounds != sorted(bounds) or any(
                    e["from"] >= e["to"] or e["to"] > length for e in case["accepted"]
                ):
                    faults.append(f"{path.name}: {case['id']}: elements not in order within it")
    return faults


# Under refuse_parameters, where a parameter begins: after the subtype, a ";" and the spaces and
# tabs about it, as often as they come, and then a character other than ";".
FIRST_PARAMETER = re.compile(r"[^/]*/[^; \t]*(?:[ \t]*;)+[ \t]*(?=[^; \t])")


def parameter_faults(cases_dir: Path) -> list[str]:
    """Each read of a media type under ``refuse_parameters`` against the checker's own working-out
    of where its first parameter begins: there, it is refused for ``PARAMETER``; a text with one is
    refused nowhere after it, nor for an option on the value, nor read; and ``PARAMETER`` is given
    nowhere else. An octet that is no UTF-8 is one code point, as a maximal subpart."""
    faults = []
    for path in lc.family_files(cases_dir):
        data = lc.read_file(path, [])
        for case in data["cases"] if data else []:
            options = case.get("options")
            if case.get("format") != "media-type" or not isinstance(options, dict):
                continue
            if options.get("refuse_parameters") is not True:
                continue
            if isinstance(case.get("input"), str):
                text = case["input"]
            elif isinstance(case.get("octets"), str):
                text = bytes.fromhex(case["octets"]).decode("utf-8", "replace")
            else:
                continue
            found = FIRST_PARAMETER.match(text)
            at = found.end() if found else None
            refused = case.get("refused", {})
            if refused.get("constraint") in write_cases.LENGTHS:
                continue
            index = refused.get("index")
            if refused.get("reason") == "PARAMETER":
                fault = None if index == at else f"PARAMETER at {index}, not at {at}"
            elif at is None:
                fault = None
            elif "accepted" in case:
                fault = f"read, with a parameter at {at}"
            elif index is None or index >= at:
                kind = refused.get("reason") or refused.get("constraint")
                fault = f"refused for {kind}, past the parameter at {at}"
            else:
                fault = None
            if fault:
                faults.append(f"{path.name}: {case['id']}: {fault}")
    return faults


def choice_faults(readme: Path) -> list[str]:
    """The README's table of choices against the ids each choice decides, row by row in the order
    ``write_cases.choices`` gives them: those of ``write_cases.ALTERNATIVES``, the field grammar's
    ``token-written``, then Accept's ``accept.ROWS``."""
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
    faults = (
        field_faults(cases)
        + spelling_faults(cases)
        + written_faults(cases)
        + options_faults(cases)
        + parameter_faults(cases)
    )
    if not args.cases:
        faults += choice_faults(cases / "README.md")
    for fault in faults:
        print(fault)
    # The shared check runs whatever the hub's found, so that each fault of either is named.
    # Given the hub's faults, its last line counts them with its own.
    try:
        lc.main_check(SPEC, cases, None if args.cases else write_cases.families, faults)
    except SystemExit as e:
        status = e.code
    else:
        status = 0
    sys.exit(1 if faults or status else 0)


if __name__ == "__main__":
    main()
