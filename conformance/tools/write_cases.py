"""Writes the suite's families into ``../cases/``.

usage: write_cases.py [--check]

Every answer is computed here twice, by two means that share no code. The verdict, the value and
the text written are this file's ``derive``: regular expressions written from the ABNF of RFC 9110
section 8.3.1 and section 5.6, with the type and subtype RFC 6838 section 4.2's
``restricted-name``, a check that no parameter is named twice (RFC 6838 section 4.3), and a writer
of the canonical text from the value. The reason and the index are this file's ``scan``, written
from the order ``../cases/README.md`` states. A case is written only where the two agree on the
verdict and the value; a disagreement stops the writer, since one of them is wrong.

``derive`` answers twice more: once with ``obs-text`` (any character beyond ASCII, whose UTF-8
octets are each ``obs-text``) admitted in a quoted string, as RFC 9110 admits it, and once without,
as the library reads. A case on which the two differ rests on the library's choice, and is written
only to a ``choice-`` family. ``derive`` answers again for each choice the library makes between
RFC 9110 and RFC 6838, each the other way (``ALTERNATIVES``): a case it changes rests on that
choice, and ``choices`` gives its id to the README's table of choices, which ``check.py`` holds.

A length is counted in code points (the contract's rule).

``--check`` writes nothing, and exits 1 if a file differs from what this script would write.
"""

from __future__ import annotations

import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import accept  # noqa: E402
import fields  # noqa: E402
import ltr8cases as lc  # noqa: E402

MAX_NAME = 127
LENGTHS = ("min_length", "max_length")
MAX_LENGTH = 1024  # where a case sets none
UPPER = 8192  # the greatest max_length
ALNUM = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
NAME_CHARS = ALNUM + "!#$&-^_.+"
TCHAR = ALNUM + "!#$%&'*+-.^_`|~"
ASCII = [chr(c) for c in range(0x80)]

# Characters beyond ASCII the suite reads: a Latin-1 letter, controls and a separator beyond
# ASCII, a byte order mark, a fullwidth letter, the replacement character, and two beyond the
# Basic Multilingual Plane.
BEYOND_ASCII = ["\u0080", "\u00a0", "\u00e9", "\u00ff", "\u0100", "\u2028", "\ufeff", "\uff21",
                "\ufffd", "\U0001d400", "\U0001f600"]  # fmt: skip


# The ABNF, as regular expressions: the derivation that shares nothing with the scan.

RESTRICTED_NAME = r"[A-Za-z0-9][A-Za-z0-9!#$&^_.+\-]{0,126}"
TOKEN = r"[A-Za-z0-9!#$%&'*+.^_`|~\-]+"
OWS = r"[ \t]*"


def grammar(obs: str = "", names: str = RESTRICTED_NAME, parameter_names: str = TOKEN):
    """The media type's grammar, ``obs`` the characters beyond ASCII a quoted string admits, and
    ``names`` and ``parameter_names`` the grammars of the type and subtype and of a parameter's
    name."""
    qdtext = rf"[\t \x21\x23-\x5b\x5d-\x7e{obs}]"
    pair = rf"\\[\t\x20-\x7e{obs}]"
    quoted = rf'"(?:{qdtext}|{pair})*"'
    parameter = rf"({parameter_names})=({TOKEN}|{quoted})"
    step = re.compile(rf"{OWS};{OWS}(?:{parameter})?", re.DOTALL)
    whole = re.compile(rf"({names})/({names})((?:{OWS};{OWS}(?:{parameter})?)*)", re.DOTALL)
    return whole, step


STRICT = grammar()
RFC = grammar(obs="\u0080-\U0010ffff")
# The option the owner has recorded and not built: obs-text read as one character an octet, so
# U+0080 to U+00FF admitted in a quoted string and after a backslash, and nothing above.
LATIN_1 = grammar(obs="\u0080-\u00ff")
# Each choice the library makes between RFC 9110 and RFC 6838, made the other way.
TOKEN_NAMES = grammar(names=TOKEN)
RESTRICTED_PARAMETER_NAMES = grammar(parameter_names=RESTRICTED_NAME)


def derive(
    text: str,
    rfc: bool = False,
    rules=None,
    repeated: bool = False,
    folded: bool = True,
    refuse: bool = False,
):
    """The value the grammar reads ``text`` to, or None where it is no media type. ``rules`` is
    another grammar, ``repeated`` admits a parameter named twice, the last kept, ``folded`` false
    keeps the names and ``charset``'s value as written, and ``refuse`` is ``refuse_parameters``:
    the grammar with no ``parameter``, so that each ``;`` is followed by none."""
    whole, step = rules or (RFC if rfc else STRICT)
    m = whole.fullmatch(text)
    if not m:
        return None
    fold = fields.lower if folded else str
    parameters: dict[str, str] = {}
    rest, at = m.group(3), 0
    while at < len(rest):
        s = step.match(rest, at)
        at = s.end()
        if s.group(1) is None:
            continue
        if refuse:
            return None
        name, raw = fold(s.group(1)), s.group(2)
        if fields.lower(s.group(1)) in {fields.lower(n) for n in parameters} and not repeated:
            return None
        value = re.sub(r"\\(.)", r"\1", raw[1:-1], flags=re.DOTALL) if raw.startswith('"') else raw
        parameters[name] = fold(value) if fields.lower(name) == "charset" else value
    value = {"type": fold(m.group(1)), "subtype": fold(m.group(2)), "parameters": parameters}
    if "+" in value["subtype"]:
        value["suffix"] = value["subtype"].rsplit("+", 1)[1]
    return value


# The choices the README lists, each the question whether a case's answer rests on it.
ALTERNATIVES = {
    "type-subtype": lambda text: verdict_moves(text, derive(text, rules=TOKEN_NAMES)),
    "parameter-name": lambda text: verdict_moves(
        text, derive(text, rules=RESTRICTED_PARAMETER_NAMES)
    ),
    "repeated-name": lambda text: verdict_moves(text, derive(text, repeated=True)),
    "empty-suffix": lambda text: (derive(text) or {}).get("suffix") == "",
    "folded": lambda text: derive(text) is not None and derive(text) != derive(text, folded=False),
}


def verdict_moves(text: str, other) -> bool:
    return (derive(text) is None) != (other is None)


def canonical(value: dict) -> str:
    """The canonical text of a value, as the README states it."""
    out = [value["type"], "/", value["subtype"]]
    for name in sorted(value["parameters"]):
        v = value["parameters"][name]
        if v and all(c in TCHAR for c in v):
            out.append(f";{name}={v}")
        else:
            out.append(f';{name}="' + v.replace("\\", "\\\\").replace('"', '\\"') + '"')
    return "".join(out)


def written_length(value: dict) -> int:
    """The code points of the canonical text of a value, summed over its parts: the type, the
    ``/``, the subtype, and for each parameter its ``;``, its name, its ``=`` and its value as the
    field grammar's writer writes it."""
    total = len(value["type"]) + 1 + len(value["subtype"])
    for name, v in value["parameters"].items():
        total += 2 + len(name) + len(fields.STRICT.derive(fields.WRITER, v))
    return total


def media_type(text: str) -> dict:
    """The value of a text the grammar reads, which a case to write states."""
    value = derive(text)
    if value is None:
        raise SystemExit(f"{text!r}: no media type, so no value to write")
    return value


# The order the README states, as a scan: the reason and the index.


def is_alnum(c: str) -> bool:
    return c in ALNUM


def name_refused(s: list[str], start: int, end: int) -> int:
    if not is_alnum(s[start]):
        return start
    for i in range(start + 1, end):
        if s[i] not in NAME_CHARS:
            return i
    return -1


def is_tchar(c: str) -> bool:
    return c in TCHAR


def characters(part: list[str], octets: bool) -> int:
    """The characters that a name's length is judged by. Of octets, those UTF-8 decodes them to,
    each maximal subpart of an ill-formed sequence one: the one U+FFFD that ``"replace"`` writes
    for it. A part ends at an ASCII octet, which ends every subpart, so it is counted alone."""
    if not octets:
        return len(part)
    return len("".join(part).encode("latin-1").decode("utf-8", "replace"))


def scan(units: list[str], octets: bool = False, refuse: bool = False):
    """``("accepted",)`` or ``("refused", reason, index)``, the index None where the reason names
    none. ``units`` are the text's code points, or its ``octets``, each as the character of its
    number. ``refuse`` is ``refuse_parameters``: a parameter is refused at its first character,
    before any fault of its own."""
    to = len(units)
    slash = units.index("/") if "/" in units else to
    if slash == to:
        return ("refused", "NO_SLASH", None)
    sub_end = slash + 1
    while sub_end < to and units[sub_end] not in (";", " ", "\t"):
        sub_end += 1
    type_star = slash == 1 and units[0] == "*"
    sub_star = sub_end - slash - 1 == 1 and units[slash + 1] == "*"
    if type_star or sub_star:
        return ("refused", "MEDIA_RANGE", 0 if type_star else slash + 1)
    if not 1 <= characters(units[:slash], octets) <= MAX_NAME:
        return ("refused", "TYPE_LENGTH", 0)
    refused = name_refused(units, 0, slash)
    if refused >= 0:
        return ("refused", "TYPE_CHARACTER", refused)
    if not 1 <= characters(units[slash + 1 : sub_end], octets) <= MAX_NAME:
        return ("refused", "SUBTYPE_LENGTH", slash + 1)
    refused = name_refused(units, slash + 1, sub_end)
    if refused >= 0:
        return ("refused", "SUBTYPE_CHARACTER", refused)
    names: set[str] = set()
    i = sub_end
    while i < to:
        ws = i
        while i < to and units[i] in " \t":
            i += 1
        if i == to:
            return ("refused", "TRAILING_WHITESPACE", ws)
        if units[i] != ";":
            return ("refused", "SEPARATOR", i)
        i += 1
        while i < to and units[i] in " \t":
            i += 1
        if i == to or units[i] == ";":
            continue
        if refuse:
            return ("refused", "PARAMETER", i)
        name_start = i
        while i < to and is_tchar(units[i]):
            i += 1
        if i in (name_start, to) or units[i] != "=":
            return ("refused", "PARAMETER_NAME", i)
        name = fields.lower("".join(units[name_start:i]))
        i += 1
        if i < to and units[i] == '"':
            opening = i
            j = i + 1
            while True:
                if j >= to:
                    return ("refused", "UNCLOSED_QUOTE", opening)
                c = units[j]
                if c == '"':
                    break
                if c == "\\":
                    if j + 1 >= to or not (units[j + 1] == "\t" or " " <= units[j + 1] <= "~"):
                        return ("refused", "QUOTED_PAIR", j)
                    j += 2
                    continue
                if not (c in "\t !" or "#" <= c <= "[" or "]" <= c <= "~"):
                    return ("refused", "QUOTED_CHARACTER", j)
                j += 1
            i = j + 1
        else:
            start = i
            while i < to and is_tchar(units[i]):
                i += 1
            if i == start:
                return ("refused", "NO_VALUE", start)
        if name in names:
            return ("refused", "DUPLICATE_PARAMETER", name_start)
        names.add(name)
    return ("accepted",)


def scan_name(units: list[str]):
    if not 1 <= len(units) <= MAX_NAME:
        return ("refused", "LENGTH", None)
    refused = name_refused(units, 0, len(units))
    return ("refused", "CHARACTER", refused) if refused >= 0 else ("accepted",)


# The options, as the README states them.


def length_refusal(options: dict, length: int) -> str | None:
    """The option that a text of ``length`` code points breaks."""
    if length < options.get("min_length", 0):
        return "min_length"
    return "max_length" if length > options.get("max_length", MAX_LENGTH) else None


def builds(options: dict) -> bool:
    # No empty text is a media type, so a greatest length of 0 admits nothing.
    least = options.get("min_length", 0)
    if least < 0 or not max(least, 1) <= options.get("max_length", MAX_LENGTH) <= UPPER:
        return False
    # A list is the set it holds: an empty one admits nothing, and no parser is made with it.
    if any(key in options and not options[key] for key in ("types", "suffixes")):
        return False
    for name in options.get("types", []):
        if scan_name(list(name))[0] != "accepted":
            return False
    for name in options.get("suffixes", []):
        if "+" in name or scan_name(list(name))[0] != "accepted":
            return False
    return True


def refuses(options: dict | None) -> bool:
    """Whether the options set ``refuse_parameters``, which changes what the grammar reads."""
    return (options or {}).get("refuse_parameters") is True


def constraint(options: dict, value: dict) -> str | None:
    types = [fields.lower(t) for t in options.get("types", [])]
    if types and value["type"] not in types:
        return "types"
    suffixes = [fields.lower(s) for s in options.get("suffixes", [])]
    if suffixes and not any(
        value["subtype"] == s or value["subtype"].endswith("+" + s) for s in suffixes
    ):
        return "suffixes"
    return None


# Cases


class Writer:
    """Collects the cases of the suite, each answer computed as the module's docstring says."""

    def __init__(self):
        self.families: list[lc.Family] = []
        self.counters: dict[str, int] = {}

    def family(self, name: str, about: str) -> list[dict]:
        cases: list[dict] = []
        self.families.append(lc.Family(name, about, cases))
        return cases

    def next_id(self, family: str, group: str) -> str:
        key = f"{family}.{group}"
        self.counters[key] = self.counters.get(key, 0) + 1
        return f"{key}.{self.counters[key]}"

    def read(self, cases: list[dict], family: str, group: str, text: str, options=None) -> dict:
        if not builds(options or {}):
            raise SystemExit(f"{options}: a text read under options that make no parser")
        refuse = refuses(options)
        answer = scan(list(text), refuse=refuse)
        value = derive(text, refuse=refuse)
        if (answer[0] == "accepted") != (value is not None):
            raise SystemExit(f"{text!r}: the scan answers {answer}, the grammar {value!r}")
        differs = (derive(text, rfc=True, refuse=refuse) is None) != (value is None)
        if differs and not family.startswith("choice-"):
            raise SystemExit(f"{text!r}: RFC 9110 and the library differ, outside a choice- family")
        if not differs and family == "choice-obs-text":
            raise SystemExit(f"{text!r}: RFC 9110 and the library agree, in a choice- family")
        case = {"id": self.next_id(family, group), "format": "media-type"}
        if options:
            case["options"] = options
        case["input"] = lc.text(text)
        # Code points, a lone surrogate one.
        length = length_refusal(options or {}, len(text))
        if length and family != "choice-length-limit":
            raise SystemExit(f"{text!r}: of a length refused, in a family not of it")
        broken = constraint(options or {}, value) if value is not None else None
        if length:
            case["refused"] = {"constraint": length, "count": len(text)}
        elif value is None:
            case["refused"] = refusal(answer)
        elif broken:
            case["refused"] = {"constraint": broken}
        else:
            case["accepted"] = value
            case["written"] = canonical(value)
            again = derive(case["written"])
            if again != value:
                raise SystemExit(
                    f"{text!r}: the canonical text {case['written']!r} reads to {again!r}"
                )
        cases.append(case)
        return case

    def read_octets(
        self, cases: list[dict], family: str, group: str, octets: bytes, options=None
    ) -> None:
        """Octets that are no UTF-8, which neither grammar of a media type reads. One of octets that
        RFC 9110 alone reads, as ``obs-text``, rests on the library's choice."""
        if not builds(options or {}):
            raise SystemExit(f"{options}: octets read under options that make no parser")
        text = octets.decode("latin-1")
        answer = scan(list(text), octets=True, refuse=refuses(options))
        if answer[0] == "accepted" or derive(text) is not None:
            raise SystemExit(f"{octets!r}: the scan answers {answer}, and a grammar reads it")
        if (derive(text, rfc=True) is not None) != (family == "choice-obs-text"):
            raise SystemExit(f"{octets!r}: RFC 9110's answer is of another family")
        case = {"id": self.next_id(family, group), "format": "media-type"}
        if options:
            case["options"] = options
        case["octets"] = octets.hex()
        # Code points, each maximal subpart of an ill-formed sequence one.
        count = len(octets.decode("utf-8", "replace"))
        length = length_refusal(options or {}, count)
        case["refused"] = {"constraint": length, "count": count} if length else refusal(answer)
        cases.append(case)

    def name_octets(self, cases: list[dict], family: str, group: str, octets: bytes) -> None:
        """Octets that are no UTF-8, and so no ``restricted-name``."""
        if re.fullmatch(RESTRICTED_NAME, octets.decode("latin-1"), re.DOTALL):
            raise SystemExit(f"{octets!r}: the grammar reads it")
        case = {"id": self.next_id(family, group), "format": "restricted-name"}
        cases.append({**case, "octets": octets.hex(), "accepted": False})

    def refused(self, cases: list[dict], family: str, group: str, options: dict) -> None:
        """A case of options no parser is made with."""
        if builds(options):
            raise SystemExit(f"{options}: options that make a parser")
        case = {"id": self.next_id(family, group), "format": "media-type", "options": options}
        cases.append({**case, "refused": {"options": True}})

    def write(self, cases: list[dict], family: str, group: str, value: dict, options=None) -> None:
        """A ``value`` case: the value written by the format made with ``options``, or refused. The
        text is the canonical text, read back to the value by the grammar and the scan; its length
        is counted twice, as the code points of that text and as a sum over the value's parts of
        what the field grammar's writer spells each as. The length is judged first, then the
        options on the value in their order (the README's The options)."""
        options = options or {}
        if not builds(options):
            raise SystemExit(f"{options}: a value written under options that make no parser")
        text = canonical(value)
        if derive(text) != value or scan(list(text)) != ("accepted",):
            raise SystemExit(f"{value!r}: the canonical text {text!r} reads to another value")
        if len(text) != written_length(value):
            raise SystemExit(f"{value!r}: written in {len(text)} code points, summed otherwise")
        length = length_refusal(options, written_length(value))
        if length and family != "choice-length-limit":
            raise SystemExit(f"{value!r}: of a length refused, in a family not of it")
        case = {"id": self.next_id(family, group), "format": "media-type"}
        if options:
            case["options"] = options
        case["value"] = value
        broken = constraint(options, value)
        # A write is refused where its read would refuse the text: under refuse_parameters, a text
        # with a parameter is refused for PARAMETER, a reason of the read, with no index stated.
        reason = scan(list(text), refuse=refuses(options))
        if length:
            case["refused"] = {"constraint": length, "count": len(text)}
        elif reason[0] == "refused":
            if (derive(text, refuse=True) is None) != bool(value["parameters"]):
                raise SystemExit(f"{value!r}: the scan and the grammar part on its parameters")
            case["refused"] = {"reason": reason[1]}
        elif broken:
            case["refused"] = {"constraint": broken}
        else:
            case["written"] = text
        cases.append(case)

    def name(self, cases: list[dict], family: str, group: str, text: str) -> dict:
        answer = scan_name(list(text))
        if (answer[0] == "accepted") != bool(re.fullmatch(RESTRICTED_NAME, text, re.DOTALL)):
            raise SystemExit(f"{text!r}: the scan answers {answer}, the grammar the other")
        case = {"id": self.next_id(family, group), "format": "restricted-name", "input": text}
        case["accepted"] = answer[0] == "accepted"
        cases.append(case)
        return case


def refusal(answer) -> dict:
    refused = {"reason": answer[1]}
    if answer[2] is not None:
        refused["index"] = answer[2]
    return refused


def families() -> tuple[list[lc.Family], list[lc.Family]]:
    w = Writer()
    rfc_examples(w)
    names(w)
    media_ranges(w)
    parameters(w)
    quoted(w)
    beyond_ascii(w)
    first_fault(w)
    obs_text(w)
    canonical_text(w)
    options(w)
    restricted_names(w)
    module_tables(w)
    sampled(w)
    length_limit(w)
    host_patterns(w)
    no_utf8(w)
    hold_default_lengths(w.families)
    gaps = write_length_gaps(w.families)
    if gaps:
        raise SystemExit("choice-length-limit holds no write of a media type: " + "; ".join(gaps))
    return w.families + fields.families() + accept.families(), []


def hold_default_lengths(found: list[lc.Family]) -> None:
    """Stops where a case refused for a constraint on the value read has a value whose text,
    written again under all the case's options, breaks the default ``max_length``, which the case
    does not set: the contract's A value written again past a default length, which the checker
    cannot see, since a refused read states no value. And where a ``value`` case that sets no
    ``max_length`` is not refused for the default exactly where its text, summed again, breaks it."""
    for family in found:
        for case in family.cases:
            options = case.get("options", {})
            refused = case.get("refused", {})
            if "max_length" in options:
                continue
            if "input" in case and refused.get("constraint") in ("types", "suffixes"):
                value = derive(lc.as_text(case["input"]), refuse=refuses(options))
                if value is None or written_length(value) > MAX_LENGTH:
                    raise SystemExit(f"{case['id']}: its value written again breaks the default")
            if "value" in case and case["format"] == "media-type":
                past = written_length(case["value"]) > MAX_LENGTH
                if past != (refused.get("constraint") == "max_length"):
                    raise SystemExit(f"{case['id']}: refused by the default otherwise than its sum")


def write_length_gaps(found: list[lc.Family]) -> list[str]:
    """What choice-length-limit must hold of a media type's write: each bound written at its figure
    and refused one past it, by default, at the upper bound, set lower, set higher and set as a
    least length, of a text of no escape and, where the bound is the default, the upper bound or
    13, of one with escapes too; and a value that breaks a length and an option, refused for the
    length."""
    wrote = set()
    first = False
    for family in found:
        if family.name != "choice-length-limit":
            continue
        for case in family.cases:
            if "value" not in case or case["format"] != "media-type":
                continue
            options = case.get("options", {})
            refused = case.get("refused", {})
            n = refused["count"] if "count" in refused else len(case.get("written", ""))
            escapes = any("\\" in v or '"' in v for v in case["value"]["parameters"].values())
            wrote.add((json.dumps(options, sort_keys=True), n, "refused" in case, escapes))
            if "count" in refused and constraint(options, case["value"]):
                first = True
    gaps = []
    for options, n, past, both in [
        ({}, MAX_LENGTH, MAX_LENGTH + 1, True),
        ({"max_length": UPPER}, UPPER, UPPER + 1, True),
        ({"min_length": 13, "max_length": 13}, 13, 14, True),
        ({"min_length": 13, "max_length": 13}, 13, 12, True),
        ({"max_length": 13}, 13, 14, False),
        ({"min_length": 13}, 13, 12, False),
        ({"max_length": MAX_LENGTH + 1}, MAX_LENGTH + 1, MAX_LENGTH + 2, False),
        ({"min_length": MAX_LENGTH}, MAX_LENGTH, MAX_LENGTH - 1, False),
    ]:
        key = json.dumps(options, sort_keys=True)
        for escapes in (False, True) if both else (False,):
            if (key, n, False, escapes) not in wrote or (key, past, True, escapes) not in wrote:
                gaps.append(f"a write at {n} and at {past}, {options}, escapes {escapes}")
    if not first:
        gaps.append("a value that breaks a length and an option")
    return gaps


def rfc_examples(w: Writer) -> None:
    cases = w.family(
        "rfc-examples",
        "The media types RFC 9110, RFC 6838, RFC 6839 and RFC 2046 write"
        " as examples, and types registered by RFCs, read and written canonically.",
    )
    for text in [
        # RFC 9110 section 8.3.1: four spellings of one media type.
        "text/html;charset=utf-8", 'Text/HTML;Charset="utf-8"', 'text/html; charset="utf-8"',
        "text/html;charset=UTF-8",
        # RFC 9110 section 8.3.
        "text/html; charset=ISO-8859-4",
        # RFC 9110 section 12.5.1's Accept, its media types (its ranges are the media-ranges family).
        "audio/basic", "text/plain; q=0.5", "text/html", "text/x-dvi; q=0.8", "text/x-c",
        "text/plain;format=flowed", "text/html;level=1", "text/html;level=2", "text/plain; q=0.2",
        # RFC 9110 section 14.6's Content-Range example and section 15.3.7's multipart.
        "multipart/byteranges; boundary=THIS_STRING_SEPARATES", "image/gif", "application/pdf",
        "application/octet-stream",
        # RFC 2046 and RFC 2045: the default, and parameters that are quoted.
        "text/plain; charset=us-ascii", 'text/plain; charset="us-ascii"', "message/rfc822",
        'multipart/mixed; boundary="simple boundary"', 'multipart/mixed; boundary="---- main boundary ----"',
        "multipart/alternative; boundary=boundary42", "message/partial; id=\"ABC@host.com\"; number=1; total=2",
        "application/postscript", "video/mpeg",
        # RFC 6838 section 3's trees and section 4.2's facets.
        "application/vnd.ms-excel", "application/prs.example", "application/x.example", "text/vnd.a",
        # RFC 6839's structured syntax suffixes, and types registered with them.
        "application/foo+xml", "application/foo+json", "application/foo+ber", "application/foo+der",
        "application/foo+fastinfoset", "application/foo+wbxml", "application/foo+zip",
        "application/foo+cbor", "application/foo+json-seq", "application/foo+cbor-seq",
        "image/svg+xml", "application/atom+xml", "application/ld+json", "application/problem+json",
        "application/json-patch+json", "application/merge-patch+json", "application/json",
        "application/json-seq", "application/vnd.api+json", "model/gltf+json", "application/cbor",
        "application/geo+json", "application/a+b+json",
        # Other types RFCs register.
        "font/woff2", "audio/ogg", "video/mp4", "application/sdp", "text/csv; header=present",
        "text/markdown; charset=UTF-8; variant=CommonMark", "multipart/form-data; boundary=AaB03x",
        "application/x-www-form-urlencoded", "text/event-stream", "application/http; msgtype=request",
    ]:  # fmt: skip
        w.read(cases, "rfc-examples", "example", text)


def names(w: Writer) -> None:
    cases = w.family(
        "names",
        "Every ASCII character first and later in the type and the subtype, and every length"
        " about 127, each name read as RFC 6838 section 4.2's restricted-name and not as RFC 9110's"
        " token.",
    )
    for c in ASCII:
        if c != "/":
            w.read(cases, "names", "type-first", c + "ext/plain")
            w.read(cases, "names", "type-later", "te" + c + "t/plain")
        if c not in "; \t":
            w.read(cases, "names", "subtype-first", "text/" + c + "lain")
            w.read(cases, "names", "subtype-later", "text/pl" + c + "in")
    for n in (0, 1, 2, 126, 127, 128, 129, 300):
        w.read(cases, "names", "type-length", "t" * n + "/plain")
        w.read(cases, "names", "subtype-length", "text/" + "p" * n)
        w.read(cases, "names", "subtype-length-params", "text/" + "p" * n + ";a=b")
    w.read(cases, "names", "both", "a/b")
    w.read(cases, "names", "both", "x" * 127 + "/" + "y" * 127)
    w.read(cases, "names", "both", "A!#$&-^_.+/Z!#$&-^_.+")
    w.read(cases, "names", "both", "0/9")
    w.read(cases, "names", "slashes", "text/a/b")
    w.read(cases, "names", "slashes", "text//b")
    w.read(cases, "names", "slashes", "/")
    w.read(cases, "names", "slashes", "//")
    w.read(cases, "names", "no-slash", "")
    w.read(cases, "names", "no-slash", "texthtml")
    w.read(cases, "names", "no-slash", "text;a=b")
    w.read(cases, "names", "no-slash", " ")
    w.read(cases, "names", "no-slash", "text\\html")
    w.read(cases, "names", "slash-later", "text;a=/b")
    w.read(cases, "names", "slash-later", 'text;a="/"')


def media_ranges(w: Writer) -> None:
    cases = w.family(
        "media-ranges",
        "Accept's media ranges, which are no media type, and the star beside other characters.",
    )
    for text in ["*/*", "text/*", "*/html", "*/*;q=0.8", "text/*; q=0.3", "audio/*; q=0.2", "*/* ",
                 "text/* ", "*", "**/*", "*/**", "text/*html", "text/h*", "*text/html", "t*/html",
                 "*/", "/*", "text/*;", "text/*\t;a=b", "*/*;a", "text/x*", "*/*\t",
                 # A type beyond ASCII, in the Basic Multilingual Plane and beyond it, before the
                 # subtype's star: a range is judged first, so the index follows that character.
                 "\u00e9/*", "\U0001f600/*"]:  # fmt: skip
        w.read(cases, "media-ranges", "range", text)


def parameters(w: Writer) -> None:
    cases = w.family(
        "parameters",
        "RFC 9110 section 8.3.1's parameters: whitespace about each ';', empty parameters, every"
        " ASCII character in a name, read as RFC 9110's token and not RFC 6838's restricted-name,"
        " and in a token value, names and values missing, and names repeated, refused by RFC 6838"
        " section 4.3.",
    )
    for before in ["", " ", "\t", "  ", " \t "]:
        for after in ["", " ", "\t", " \t"]:
            w.read(cases, "parameters", "whitespace", f"text/plain{before};{after}a=b")
            w.read(cases, "parameters", "whitespace-end", f"text/plain;a=b{before}")
            w.read(cases, "parameters", "whitespace-empty", f"text/plain{before};{after}")
    for text in ["text/plain;", "text/plain;;", "text/plain;;a=b", "text/plain;a=b;", "text/plain;a=b;;c=d",
                 "text/plain; ;a=b", "text/plain ; ; ", "text/plain;\t;\t", "text/plain;;;;;;",
                 "text/plain ;", "text/plain\t;a=b", "text/plain a=b", "text/plain,a=b", "text/plain;a=b,c=d",
                 "text/plain;a=b c=d", "text/plain;a=b;c=d ;e=f", "text/plain;a= b", "text/plain;a =b",
                 "text/plain; a=b", "text/plain;a=b\t", "text/plain\r\n;a=b", "text/plain;a=b\r\n"]:  # fmt: skip
        w.read(cases, "parameters", "separators", text)
    for c in ASCII:
        w.read(cases, "parameters", "name-first", f"text/plain;{c}a=b")
        w.read(cases, "parameters", "name-later", f"text/plain;a{c}=b")
        w.read(cases, "parameters", "value-first", f"text/plain;a={c}b")
        w.read(cases, "parameters", "value-later", f"text/plain;a=b{c}")
    for text in ["text/plain;a", "text/plain;a=", "text/plain;a=;b=c", "text/plain;=b", "text/plain;=",
                 "text/plain;a b=c", "text/plain;a=\t", "text/plain;a= ", "text/plain;charset",
                 "text/plain;a;b=c", "text/plain;a==b", "text/plain;a=b=c", "text/plain;a=\"\"",
                 "text/plain;a=''"]:  # fmt: skip
        w.read(cases, "parameters", "missing", text)
    for text in ["text/plain;a=1;a=2", "text/plain;a=1;A=2", "text/plain;Charset=a;charset=b",
                 "text/plain;a=1;b=2;a=1", "text/plain;a=\"1\";a=1", "text/plain;a=1;b=2;c=3;B=4",
                 "text/plain;a=1;a=", "text/plain;a=1;a=\"x", "text/plain;ab=1;a=2;b=3",
                 "text/plain;a=1 ;  a=2"]:  # fmt: skip
        w.read(cases, "parameters", "repeated", text)
    for n in (1, 2, 20):
        w.read(cases, "parameters", "many", "text/plain" + "".join(f";p{i}=v{i}" for i in range(n)))
    w.read(cases, "parameters", "long", "text/plain;" + "n" * 300 + "=" + "v" * 300)
    # A name among many, which a port may search for by halving: each place it may stand, first, in
    # the middle and last, of names that ascend and of names that descend.
    ascending = [f"p{i}" for i in range(10, 50)]
    for named in (ascending, ascending[::-1]):
        text = "text/plain" + "".join(f";{name}=v" for name in named)
        w.read(cases, "parameters", "many", text)
        for name in (named[0], named[len(named) // 2], named[-1]):
            for again in (name, fields.upper(name)):
                w.read(cases, "parameters", "repeated-among-many", f"{text};{again}=w")


def quoted(w: Writer) -> None:
    cases = w.family(
        "quoted",
        "RFC 9110 section 5.6.4's quoted strings: every ASCII character quoted"
        " and escaped, empty and unclosed strings, and what may follow one.",
    )
    for c in ASCII:
        w.read(cases, "quoted", "character", f'text/plain;a="x{c}y"')
        w.read(cases, "quoted", "pair", f'text/plain;a="x\\{c}y"')
    for text in ['text/plain;a=""', 'text/plain;a="', 'text/plain;a="x', 'text/plain;a="x\\"',
                 'text/plain;a="x\\', 'text/plain;a="\\\\"', 'text/plain;a="\\""', 'text/plain;a="a"b',
                 'text/plain;a="a" ;b=c', 'text/plain;a="a";b="b"', 'text/plain;a="a"  ', 'text/plain;a="a""b"',
                 'text/plain;a=x"y"', 'text/plain;a="x"y"', 'text/plain;a="; b=c"', 'text/plain;a="a=b"',
                 'text/plain;a=" "', 'text/plain;a="\t"', 'text/plain;a="\\\t"', 'text/plain;a="\\ "',
                 'text/plain;"a"=b', 'text/plain;a="token"', 'text/plain;a="tok en"', 'text/plain;a="\\t"']:  # fmt: skip
        w.read(cases, "quoted", "forms", text)


def lead_pairs() -> list[str]:
    """The first and the last character that each octet from C2 to F4 begins in UTF-8, by the Unicode
    Standard's Table 3-7: 102 characters, of 256 octets."""
    pairs = []
    for lead in range(0xC2, 0xF5):
        least = {0xE0: 0xA0, 0xF0: 0x90}.get(lead, 0x80)
        greatest = {0xED: 0x9F, 0xF4: 0x8F}.get(lead, 0xBF)
        after = (lead >= 0xE0) + (lead >= 0xF0)
        first = bytes([lead, least]) + b"\x80" * after
        last = bytes([lead, greatest]) + b"\xbf" * after
        pairs.append((first + last).decode())
    return pairs


def beyond_ascii(w: Writer) -> None:
    cases = w.family(
        "beyond-ascii",
        "Characters beyond ASCII in the type, the subtype, a parameter's"
        " name and its token value, refused where each stands.",
    )
    for c in BEYOND_ASCII:
        for text in [c + "ext/plain", "te" + c + "t/plain", "text/" + c + "lain", "text/pl" + c + "in",
                     f"text/plain;{c}=b", f"text/plain;a{c}=b", f"text/plain;a={c}", f"text/plain;a=b{c}",
                     f"text/plain{c}", f"text/plain;a=b{c};c=d", f"text{c}/plain"]:  # fmt: skip
            w.read(cases, "beyond-ascii", "where", text)
    for n in (126, 127):
        for c in BEYOND_ASCII:
            w.read(cases, "beyond-ascii", "long-type", "t" * n + c + "/plain")
            w.read(cases, "beyond-ascii", "long-subtype", "text/" + "p" * n + c)
    # A name of 127 characters and of 128 that holds two of each octet that begins a character, so
    # that a count wrong of one of them gives the other answer.
    every = "".join(lead_pairs())
    for n in (127, 128):
        name = "a" * (n - len(every)) + every
        w.read(cases, "beyond-ascii", "lead", name + "/plain")
        w.read(cases, "beyond-ascii", "lead", "text/" + name)


def first_fault(w: Writer) -> None:
    cases = w.family(
        "first-fault",
        "Texts breaking two rules, refused for the one the README judges"
        " first: the slash, a media range, the type, the subtype, then each parameter.",
    )
    for text in ["*/*;a", "-/*", "*/-", "text/* ", "/*", "*/" + "x" * 128, "x" * 128 + "/*",
                 "-" + "x" * 127 + "/plain", "-ext/-lain", "/-lain", "-ext/", "text/;a", "text/-;a",
                 "text/plain;a ;a=", "text/plain;a=b;a=b x", "text/plain;a=\"x;a=b", "text/plain;a=1;a=\"x",
                 "text/plain;a=1;a=\"x\\\u00e9\"", "text/plain;a=1;a=\"\u00e9\"", "text/plain;a=b;c=d;a", "text/plain;=b;a=b", "texthtml;*",
                 "te xt/ht ml", "text/ht ml;a", "text /plain", "text/ plain", " text/plain", "text\t/plain",
                 # A quoted value never closed, holding a character it may not: met first, from the left.
                 'a/b;c="\u00e9',
                 # A name that repeats: found before whatever follows its value.
                 "text/plain;a=1;a=2 ", "text/plain;a=1;a=2\t", 'text/plain;a=1;a="2" ', "text/plain;a=1;a=2,b=3",
                 'text/plain;a=1;a="2"b', "text/plain;a=1;a=2;b", "text/plain;a=1;a=2;b=", 'text/plain;a=1;a=2;b="3',
                 'text/plain;a=1;a=2;b="\u00e9"', "text/plain;a=1;a=2;b=3 "]:  # fmt: skip
        w.read(cases, "first-fault", "order", text)


def obs_text(w: Writer) -> None:
    cases = w.family(
        "choice-obs-text",
        "Characters beyond ASCII in a quoted value, alone and escaped,"
        " refused: RFC 9110 section 5.6.4 admits obs-text there, and this library does not.",
    )
    for c in BEYOND_ASCII:
        w.read(cases, "choice-obs-text", "quoted", f'text/plain;a="{c}"')
        w.read(cases, "choice-obs-text", "quoted", f'text/plain;a="x{c}y"')
        w.read(cases, "choice-obs-text", "pair", f'text/plain;a="\\{c}"')
        w.read(cases, "choice-obs-text", "later", f'text/plain;b=c;a="x{c}"')
    # The same as octets that are no UTF-8, which RFC 9110 reads one at a time.
    for bad in OBS_OCTETS:
        for before, after in [
            (b'a="', b'"'),
            (b'a="x', b'y"'),
            (b'a="\\', b'"'),
            (b'b=c;a="x', b'";d=e'),
        ]:
            w.read_octets(cases, "choice-obs-text", "octets", b"text/plain;" + before + bad + after)


def canonical_text(w: Writer) -> None:
    cases = w.family(
        "choice-canonical-text",
        "Spellings of one media type written as the one"
        " canonical text: names in lower case, parameters sorted, the charset folded,"
        " a value as a token where it is one; and media types written from a value.",
    )
    for text in ["TEXT/PLAIN", "Text/Plain;A=B", "text/plain;B=2;a=1", "text/plain;b=2;A=1;c=3",
                 'text/plain;a="b"', 'text/plain;a="B"', 'text/plain;charset="UTF-8"', "text/plain;CHARSET=Utf-8",
                 "text/plain;charset=ISO-8859-1;Format=Flowed", 'text/plain;a="b c"', 'text/plain;a="b\\"c"',
                 'text/plain;a="b\\\\c"', 'text/plain;a="\\b"', 'text/plain;a=""', 'text/plain;a="(x)"',
                 'text/plain;a="x@y"', 'text/plain;a="x,y"', 'text/plain;a="x:y"', 'text/plain;a="x/y"',
                 'text/plain;a="x?y"', 'text/plain;a="x=y"', 'text/plain;a="x{y}"', 'text/plain;a="x[y]"',
                 'text/plain;a="x<y>"', 'text/plain;a="!#$%&\'*+-.^_`|~"', "text/plain ; a=b ; c=d",
                 "text/plain;~=1;!=2;a=3;A1=4;_=5;`=6;0=7", "Application/LD+JSON", "application/A+B+JSON",
                 "text/plain;boundary=AbC", "text/plain;Boundary=\"AbC\"", "text/plain;\tA=\"\tb\t\""]:  # fmt: skip
        w.read(cases, "choice-canonical-text", "spelling", text)
    # Values written: the canonical text of each, with no option.
    for text in ["text/plain", "text/html;charset=utf-8", "a/b;b=2;a=1", 'a/b;a=""', 'a/b;a="x y"',
                 'a/b;a="x\\"y"', 'a/b;a="x\\\\y"', 'a/b;a="\t"', 'a/b;a="(x)";b="x,y";c="x;y";d="x=y"',
                 'a/b;a="x/y";b="x@y";c="x?y";d="{x}"', "a/b;a=!#$%&'*+-.^_`|~", "a/b;~=1;!=2;a=3;a1=4;_=5;0=7",
                 "a/b;a!#$%&'*+-.^_`|~=c", "application/ld+json", "application/a+b+json", "x/a+",
                 "a/b;boundary=AbC", "x" * 127 + "/" + "y" * 127]:  # fmt: skip
        w.write(cases, "choice-canonical-text", "value", media_type(text))


def options(w: Writer) -> None:
    cases = w.family(
        "options",
        "The options refuse_parameters, types and suffixes, alone and"
        " together, refuse_parameters with the text and the two lists in that order after it,"
        " and options that build no parser;"
        " and values written under them, at each member of a list and between two, and in"
        " their order, after the length.",
    )
    texts = ["text/html", "text/html;charset=utf-8", "text/html;", "text/html; ;", "image/svg+xml",
             "application/json", "application/ld+json", "Application/LD+JSON", "application/jsonx",
             "application/xjson", "application/a+json+xml", "application/json+xml;q=1", "text/json",
             "application/+json", "application/a+", "TEXT/PLAIN"]  # fmt: skip
    sets = [{"refuse_parameters": True}, {"refuse_parameters": False}, {"types": ["Text", "image"]},
            {"types": ["application"]}, {"suffixes": ["JSON"]}, {"suffixes": ["json", "xml"]},
            {"refuse_parameters": True, "types": ["application"], "suffixes": ["json", "xml"]},
            {"types": ["text"], "suffixes": ["json"]}, {"refuse_parameters": True, "types": ["image"]}]  # fmt: skip
    for opts in sets:
        for text in texts:
            w.read(cases, "options", "admits", text, opts)
    for text in ["text/*;a=b", "text/html;a", "texthtml", "text/plain ", "Application/LD+YAML"]:
        w.read(
            cases,
            "options",
            "syntax-first",
            text,
            {"refuse_parameters": True, "types": ["application"], "suffixes": ["json"]},
        )
    # Where refuse_parameters finds a parameter: after a ";" and the spaces and tabs that follow it,
    # past an empty parameter and spaces before the ";", at any character other than ";", and before
    # what follows the parameter. The same texts with the option false and unset.
    for opts in [{"refuse_parameters": True}, {"refuse_parameters": False}, None]:
        for text in ["a/b; c=d", "a/b;\tc=d", "a/b;;c=d", "a/b; ;c=d", "a/b ;c=d", "a/b;=", 'a/b;"x"',
                     "a/b;c=d ", "a/b; c", "a/b;", "a/b; "]:  # fmt: skip
            w.read(cases, "options", "parameter", text, opts)
    for opts in [{"types": ["x" * 127]}, {"types": ["vnd.a-b_c"]}, {"types": ["a+b"]},
                 {"suffixes": ["x" * 127]}, {"types": ["X!#$&-^_.+"]}]:  # fmt: skip
        assert builds(opts)
        w.read(cases, "options", "names", "a+b/c", opts)
        w.read(cases, "options", "names", "x" * 127 + "/" + "x" * 127, opts)
    for name in ["", "-json", "a b", "a/b", "*", "t\u00e9xt", "a;b", "x" * 128, "+a", ".a", "a=b"]:
        for key in ("types", "suffixes"):
            opts = {key: ["text", name]} if key == "types" else {key: [name]}
            assert not builds(opts)
            cases.append(
                {
                    "id": w.next_id("options", f"refused-{key}"),
                    "format": "media-type",
                    "options": opts,
                    "refused": {"options": True},
                }
            )
    # A name is compared without ASCII case alone: the KELVIN SIGN folds to k beyond ASCII, and is
    # no restricted-name.
    for name in ["\u212a"]:
        for key in ("types", "suffixes"):
            opts = {key: [name]}
            assert not builds(opts)
            cases.append(
                {
                    "id": w.next_id("options", f"refused-{key}"),
                    "format": "media-type",
                    "options": opts,
                    "refused": {"options": True},
                }
            )
    for suffix in ["ld+json", "+json", "a+b;", "json+"]:
        opts = {"suffixes": [suffix]}
        assert not builds(opts)
        cases.append(
            {
                "id": w.next_id("options", "refused-plus"),
                "format": "media-type",
                "options": opts,
                "refused": {"options": True},
            }
        )
    for opts in [{"types": []}, {"suffixes": []}]:
        assert not builds(opts)
        cases.append(
            {
                "id": w.next_id("options", "refused-empty"),
                "format": "media-type",
                "options": opts,
                "refused": {"options": True},
            }
        )
    # A write is judged by the options as a read of its text is: each member of a set, a name
    # between two members and beside one, a name a member begins or ends, and each in either case.
    values = ["text/html", "text/html;charset=utf-8", "image/png", "audio/basic", "video/mp4",
              "application/json", "application/ld+json", "application/a+xml", "application/a+xml+json",
              "application/jsonx", "application/xjson", "application/a+jsonx", "application/a+",
              "text/json", "imagex/png", "imag/png", "a/b;c=d;e=f", "application/json+;a=b"]  # fmt: skip
    write_sets = [{"refuse_parameters": True}, {"refuse_parameters": False},
                  {"types": ["text", "image", "audio"]}, {"types": ["audio", "video"]},
                  {"types": ["TEXT"]}, {"suffixes": ["json", "xml"]}, {"suffixes": ["json", "yaml"]},
                  {"suffixes": ["JSON"]}, {"types": ["application"], "suffixes": ["json"]},
                  {"refuse_parameters": True, "types": ["image", "text"]}]  # fmt: skip
    for opts in write_sets:
        for text in values:
            w.write(cases, "options", "write-admits", media_type(text), opts)
    # A list is a set: a member named twice, in one case or in two, and the members in any order.
    lists = [
        {"types": ["text", "TEXT"]},
        {"suffixes": ["json", "json"]},
        {"suffixes": ["yaml", "json"]},
    ]
    for opts in lists:
        for text in values:
            w.write(cases, "options", "write-admits", media_type(text), opts)
    # In the read's order: refuse_parameters with the text, then types, then suffixes.
    every = {"refuse_parameters": True, "types": ["image"], "suffixes": ["xml"]}
    for text in ["text/html;a=b", "text/html", "image/png", "image/svg+xml;a=b", "image/svg+xml",
                 "text/svg+xml"]:  # fmt: skip
        w.write(cases, "options", "write-order", media_type(text), every)
    # The same sets read.
    for opts in lists:
        for text in texts:
            w.read(cases, "options", "sets", text, opts)


def restricted_names(w: Writer) -> None:
    cases = w.family(
        "restricted-names",
        "Whether a text is RFC 6838 section 4.2's restricted-name, judged alone: every ASCII"
        " character first and later, every length about 127, and names beyond ASCII.",
    )
    for c in ASCII:
        w.name(cases, "restricted-names", "first", c + "x")
        w.name(cases, "restricted-names", "later", "x" + c)
    for n in (0, 1, 126, 127, 128, 200):
        w.name(cases, "restricted-names", "length", "a" * n)
    for text in ["a", "text", "vnd.a-b_c", "a+b", "X!#$&-^_.+", "-a", "+a", ".a", "*", "a/b", "a;b", "a b",
                 "a=b", "t\u00e9xt", "ld+json", "json", "a.b.c", "0", "9z", "Z"]:  # fmt: skip
        w.name(cases, "restricted-names", "module", text)
    for c in BEYOND_ASCII:
        w.name(cases, "restricted-names", "beyond-ascii", "x" + c)
        w.name(cases, "restricted-names", "beyond-ascii", c)
        w.name(cases, "restricted-names", "beyond-ascii-long", "x" * 126 + c)
        w.name(cases, "restricted-names", "beyond-ascii-long", "x" * 127 + c)


def module_tables(w: Writer) -> None:
    cases = w.family(
        "module-tables",
        "Texts first stated in one port's own test tables, of which no port is the reference:"
        " each is answered here by the grammar and the README.",
    )
    long = "x" * 128
    for text in ["texthtml", "", "*/*", "*/html", "text/*", "/html", long + "/html", "-text/html", "te xt/html",
                 "t\u00e9xt/html", "text/", "text/;a=b", "text/" + long, "text/.html", "text/h\u00e9tml",
                 "text/a/b", "text/html ", "text/html;a=b \t", "text/ht ml", "text/html;a=b x",
                 'text/html;a="b"c', "text/html;charset", "text/html;=x", "text/html;a b=c",
                 'text/html;title="open', 'text/html;a="x\\', 'text/html;a="\u0001"', "text/html;charset=",
                 "text/html;a=;b=c", "text/plain;a=1;A=2", "text/html", 'Text/HTML; Charset="UTF-8"',
                 "application/ld+json", "application/json", "image/svg+xml", "multipart/form-data;boundary=AbC",
                 "text/plain;a=1;b=2", 'text/plain;title="a b\\"c"', "text/html; ", "text/html;;a=b",
                 "x/" + "y" * 127, "text/html;charset=utf-8", "text/html;charset=UTF-8",
                 'Text/HTML;Charset="utf-8"', 'text/html; charset="utf-8"', "text/html ; charset=utf-8",
                 "multipart/form-data;boundary=abc", "text/plain;b=2;a=1", 'text/plain;title=""']:  # fmt: skip
        w.read(cases, "module-tables", "media-type", text)


def sampled(w: Writer) -> None:
    cases = w.family(
        "sampled",
        "Texts drawn at random from names, separators, whitespace,"
        " parameters and quoted strings, seeded so that every run draws the same.",
    )
    rng = random.Random(9110)
    pieces = ["text", "plain", "a", "x-y", "vnd.a+json", "*", "/", ";", " ", "\t", "=", '"', "\\", "b",
              "charset", "UTF-8", "q=0.5", '"a b"', ",", "-", "+", ".", "(", "\u00e9", "Z9", "%", "''"]  # fmt: skip
    for _ in range(300):
        parts = [rng.choice(["text", "application", "image", "x", "A1"])]
        parts.append(rng.choice(["/", "/", "/", ""]))
        parts.append(rng.choice(["plain", "json", "ld+json", "svg+xml", "vnd.x", ""]))
        for _ in range(rng.randrange(0, 4)):
            parts.append(rng.choice([";", "; ", " ;", ";", ""]))
            parts.append(rng.choice(["a", "charset", "B", "q", ""]) + rng.choice(["=", "=", ""]))
            parts.append(rng.choice(["1", "utf-8", '"x y"', '"\\""', "v", ""]))
        text = "".join(parts)
        if rng.random() < 0.4:
            chars = list(text)
            for _ in range(rng.randrange(1, 3)):
                at = rng.randrange(len(chars) + 1)
                chars.insert(at, rng.choice(pieces))
            text = "".join(chars)
        family = "sampled"
        if (derive(text) is None) != (derive(text, rfc=True) is None):
            continue
        w.read(cases, family, "drawn", text)


# Characters of two, three and four octets of UTF-8.
WIDE = ("\u00e9", "\u20ac", "\U0001f600")
HIGH, LOW = "\ud800", "\udc00"


def points(n: int, character: str = "") -> str:
    """A text of ``n`` code points: a media type, or with ``character`` one ended by as many of it
    as fit, up to 300, which no media type holds."""
    wide = character * min(300, n - 4)
    return ("a/b;c=" + "d" * n)[: n - len(wide)] + wide


def escaped(n: int) -> str:
    """A media type of ``n`` code points written, from 8, whose value is quoted and escaped: each
    ``"`` of it two code points of its text."""
    return 'a/b;c="' + '\\"' * ((n - 8) // 2) + "e" * (n % 2) + '"'


def length_limit(w: Writer) -> None:
    family = "choice-length-limit"
    cases = w.family(
        family,
        "Texts at the length limit and past it, by default, set lower, set higher and to its upper"
        " bound, and below and at a least length, media types and not, in ASCII and beyond it, a"
        " length being the code points; lengths that admit nothing; values written under the same"
        " lengths, an escape counted, and the length before the options; and values read whose"
        " canonical text a least length the read kept refuses.",
    )

    def add(group: str, text: str, options: dict | None = None) -> None:
        w.read(cases, family, group, text, options)

    for n in (MAX_LENGTH, MAX_LENGTH + 1):
        for character in ("", *WIDE):
            add("default", points(n, character))
        # What is counted is the text as it is written, its spaces and its escapes with it.
        for text in ["a/b;" + " " * (n - 7) + "c=d", "a/b" + ";" * (n - 3),
                     'a/b;c="' + "\\d" * ((n - 8) // 2) + "e" * (n % 2) + '"']:  # fmt: skip
            add("as-written", text)
        # Malformed as well, and refused for its length first.
        for text in ["a" * n, "*/" + "*" * (n - 2), "/" * n, 'a/b;c="' + "d" * (n - 7),
                     "a/b" + " " * (n - 3)]:  # fmt: skip
            add("malformed", text)
        for lone in (HIGH, LOW):
            add("lone-surrogate", points(n - 1) + lone)
    for n in (UPPER, UPPER + 1):
        for character in ("", *WIDE):
            add("upper-bound", points(n, character), {"max_length": UPPER})
    for text in [points(UPPER - 1), points(UPPER)]:
        add("upper-bound", text, {"min_length": UPPER, "max_length": UPPER})
    for n in (12, 13, 14):
        for character in ("", *WIDE, LOW):
            add("set", points(n, character), {"min_length": 13, "max_length": 13})
    for options, n in [({"min_length": 13}, 12), ({"min_length": 13}, 13), ({"max_length": 13}, 13),
                       ({"min_length": 13}, MAX_LENGTH + 1), ({"max_length": 13}, 14),
                       ({"max_length": MAX_LENGTH + 1}, MAX_LENGTH + 1),
                       ({"min_length": MAX_LENGTH}, MAX_LENGTH)]:  # fmt: skip
        add("set", points(n), options)
    # The shortest media type, and the empty text.
    for options, text in [({"min_length": 3, "max_length": 3}, "a/b"), ({"max_length": 2}, "a/b"),
                          ({"min_length": 1}, ""), ({"min_length": 0}, ""), ({"max_length": 1}, "")]:  # fmt: skip
        add("shortest", text, options)
    # The length is judged first, and the options of the media type after the text.
    others = {"refuse_parameters": True, "types": ["text"], "suffixes": ["json"]}
    for text in ["a/b;c=d", "text/b+json", "a/b;c=dd", "a/b;c=", "text/b"]:
        add("first", text, {"min_length": 7, "max_length": 11, **others})
    add("first", "text/bb+json", {"max_length": 11, **others})
    add("first", "a/b;c=dddddd", {"min_length": 7, "max_length": 11, **others})
    for options in [{"min_length": -1}, {"max_length": -1}, {"max_length": 0},
                    {"min_length": 0, "max_length": 0}, {"max_length": UPPER + 1},
                    {"min_length": 3, "max_length": 2}, {"min_length": MAX_LENGTH + 1},
                    {"min_length": UPPER + 1, "max_length": UPPER + 1}]:  # fmt: skip
        w.refused(cases, family, "refused", options)
    # Octets that are no UTF-8, each maximal subpart one code point of the length.
    for n in (MAX_LENGTH, MAX_LENGTH + 1):
        for text in [points(n - 1).encode() + b"\xbf", b"a/b;" + b"\xbf" * (n - 4), b"\xbf" * n, b"\xff" * n,
                     points(n - 1, "\u00e9").encode() + b"\xbf"]:  # fmt: skip
            w.read_octets(cases, family, "octets", text)
    for n in (12, 13, 14):
        for text in [points(n - 1).encode() + b"\xbf", points(n - 1, "\u00e9").encode() + b"\xbf"]:
            w.read_octets(cases, family, "octets", text, {"min_length": 13, "max_length": 13})
    # Each character of each octet that begins one is one code point, whatever its octets.
    every = "a/b;" + "".join(lead_pairs())
    for n in (len(every), len(every) - 1):
        add("lead", every, {"max_length": n})

    # A write is held to the lengths a read is: the text it would write, counted in code points,
    # an escape's backslash among them, refused with that count.
    def write(group: str, text: str, options: dict | None = None) -> None:
        w.write(cases, family, group, media_type(text), options)

    for n in (MAX_LENGTH, MAX_LENGTH + 1):
        write("write-default", points(n))
        write("write-default", escaped(n))
    for n in (UPPER, UPPER + 1):
        write("write-upper-bound", points(n), {"max_length": UPPER})
        write("write-upper-bound", escaped(n), {"max_length": UPPER})
    for n in (UPPER - 1, UPPER):
        write("write-upper-bound", points(n), {"min_length": UPPER, "max_length": UPPER})
    for n in (12, 13, 14):
        write("write-set", points(n), {"min_length": 13, "max_length": 13})
        write("write-set", escaped(n), {"min_length": 13, "max_length": 13})
    for options, n in [({"min_length": 13}, 12), ({"min_length": 13}, 13), ({"min_length": 13}, 14),
                       ({"max_length": 13}, 12), ({"max_length": 13}, 13), ({"max_length": 13}, 14),
                       ({"max_length": MAX_LENGTH + 1}, MAX_LENGTH + 1),
                       ({"max_length": MAX_LENGTH + 1}, MAX_LENGTH + 2),
                       ({"min_length": MAX_LENGTH}, MAX_LENGTH - 1),
                       ({"min_length": MAX_LENGTH}, MAX_LENGTH)]:  # fmt: skip
        write("write-set", points(n), options)
    for options in [{"min_length": 3, "max_length": 3}, {"min_length": 4}, {"max_length": 2}]:
        write("write-shortest", "a/b", options)
    # The length first, then the options on the value.
    others = {"refuse_parameters": True, "types": ["text"], "suffixes": ["json"]}
    for text in ["a/b;c=d", "a/b;c=dd", "a/b;c=ddddd", "a/b;c=dddddd", "text/b+json;c=d", "text/b+json",
                 "text/b", "text/bb", "a/b+json", 'a/b;c="d e"']:  # fmt: skip
        write("write-first", text, {"min_length": 8, "max_length": 11, **others})
    # A value read is written in its canonical text, which may be shorter than the text read: a
    # min_length the read keeps refuses the write, the contract's spelling out of bounds.
    for text in ["a/b ; c=d", 'A/B;C="d"']:
        for n in (7, 8, 9):
            add("spelling", text, {"min_length": n})


def host_patterns(w: Writer) -> None:
    cases = w.family(
        "host-patterns",
        "Texts that a host's pattern or its classes of characters take, and the grammar does not:"
        " digits of other scripts, letters that fold to ASCII's, and a line's end where a pattern's"
        " $ may match; and lists of an option that name one thing twice.",
    )
    # An Arabic, a fullwidth and a superscript digit; a long s, a Kelvin sign and a dotless i, each
    # an s, a k or an i to a pattern or a fold that takes no notice of case.
    for c in "\u0660\uff11\u00b2\u017f\u212a\u0131":
        for text in [f"{c}ext/plain", f"te{c}t/plain", f"text/{c}lain", f"text/pl{c}in",
                     f"text/plain;a{c}=b", f"text/plain;a={c}", f"text/plain;a=b{c}"]:  # fmt: skip
            w.read(cases, "host-patterns", "character", text)
        w.name(cases, "host-patterns", "name", c + "x")
        w.name(cases, "host-patterns", "name", "x" + c)
    for text in ["text/plain\n", "text/plain\r\n", "text/plain;\n", 'text/plain;a="b"\n', "\ntext/plain",
                 "text\n/plain", "text/plain;a=b\n;c=d", "text/plain;a=b\r\n\t;c=d"]:  # fmt: skip
        w.read(cases, "host-patterns", "line-end", text)
    for name in ["json\n", "\njson", "js\non", "json\r\n"]:
        w.name(cases, "host-patterns", "name", name)
    for opts, text in [({"types": ["text", "TEXT", "text"]}, "text/html"),
                       ({"types": ["text", "TEXT", "text"]}, "image/png"),
                       ({"suffixes": ["json", "JSON"]}, "application/ld+json"),
                       ({"suffixes": ["json", "JSON"]}, "application/xml")]:  # fmt: skip
        w.read(cases, "host-patterns", "twice", text, opts)
    for opts in [{"types": ["te\u017ft"]}, {"suffixes": ["\u017fvg"]}, {"types": ["text\n"]},
                 {"suffixes": ["json\n"]}, {"types": ["\u0660"]}]:  # fmt: skip
        w.refused(cases, "host-patterns", "refused", opts)


# An octet that continues nothing, one that UTF-8 never has, a character cut, one whole and one that
# continues nothing after it, and the three octets that UTF-8 would give a surrogate.
OBS_OCTETS = (b"\xbf", b"\xff", b"\xc3", "\u00e9".encode() + b"\x80", b"\xed\xa0\x80")


def no_utf8(w: Writer) -> None:
    family = "no-utf8"
    cases = w.family(
        family,
        "Octets that are no UTF-8 of a text, refused: in each place of a media type and at its end,"
        " beside a whole character beyond ASCII and beside other faults, and in names of 127"
        " characters and about it, which are counted in characters.",
    )

    def add(group: str, *texts: bytes, options: dict | None = None) -> None:
        for text in texts:
            w.read_octets(cases, family, group, text, options)

    e_acute, grinning = "\u00e9".encode(), "\U0001f600".encode()
    add("alone", b"\xbf", b"\x80" * 8, b"\xff", b"\xc3", b"\xe2\x82", b"\xf0\x9f\x98")
    # An octet that continues nothing in front of each, and one that begins a character at each
    # place and in the stead of what is there.
    text = b'a/b+c; d=e ;f="g\\h"'
    quoted = range(text.index(b'"') + 1, len(text))
    for at in range(len(text) + 1):
        if at not in quoted:
            add("added", text[:at] + b"\xbf" + text[at:])
    for at in range(len(text)):
        if at not in quoted:
            add("placed", text[:at] + b"\xc3" + text[at + 1 :])
    # Each kind at the end of a text, after each part that may end one.
    for bad in (b"\x80", b"\xff", b"\xc3", b"\xe2\x82", b"\xf0\x9f\x98", b"\xc0\xaf", b"\xe0\x80\xaf",
                b"\xed\xa0\x80", b"\xf4\x90\x80\x80"):  # fmt: skip
        add("end", *(before + bad for before in (b"text/", b"text/plain", b"text/plain;", b"text/plain;a",
                                                 b"text/plain;a=", b"text/plain;a=b", b'text/plain;a="b"')))  # fmt: skip
    # A name's length is its characters: each whole character and each maximal subpart of an
    # ill-formed sequence one. The length is judged before any character of the name.
    a = b"a"
    names = [a * 126 + b"\xbf", a * 127 + b"\xbf", a * 128 + b"\xbf", b"\xbf" + a * 127, b"\xbf" + a * 128,
             a * 64 + b"\xbf" + a * 63, a * 64 + b"\xbf" + a * 64, a * 126 + b"\xff", a * 127 + b"\xff",
             a * 126 + b"\xc3", a * 127 + b"\xc3", a * 126 + b"\xf0\x9f\x98", a * 127 + b"\xf0\x9f\x98",
             a * 126 + e_acute + b"\xbf", a * 127 + e_acute + b"\xbf", a * 125 + e_acute + b"\xff",
             a * 126 + e_acute + b"\xff", a * 126 + grinning + b"\xbf", a * 127 + grinning + b"\xbf",
             a * 127 + b"\xbf" * 100, b"\xbf" * 127, b"\xbf" * 128, b"\xbf" * 300, b"\xff" * 127, b"\xff" * 128,
             b"\xc3" * 127, b"\xc3" * 128, b"\xed\xa0\x80" * 127, b"\xed\xa0\x80" * 128,
             b"\xc0\x80" * 127, b"\xc0\x80" * 128, a * 126 + b"\xbf\xff", a * 127 + b"\xbf\xff"]  # fmt: skip
    for name in names:
        add("type-length", name + b"/plain")
        add("subtype-length", b"text/" + name)
        add("subtype-length-parameters", b"text/" + name + b" ;a=b")
    # A whole character beyond ASCII beside a fault.
    for whole in (e_acute, grinning):
        add("whole", whole + b"\xbf/plain", b"\xbf" + whole + b"/plain", b"t" + whole + b"\xff/plain",
            b"text/" + whole + b"\xbf", b"text/p" + whole + b"\xbf", b"text/plain" + whole + b"\xff",
            b"text/plain;" + whole + b"\xbf=c", b"text/plain;a" + whole + b"\xbf=c",
            b"text/plain;a=" + whole + b"\xbf", b"text/plain;a=b" + whole + b"\xbf",
            b"text/plain " + whole + b"\xbf", whole + b"\xbf")  # fmt: skip
    # The order: the slash, a range, the type and the subtype, each by its length and then by its
    # characters, and the parameters from the left.
    add("order", b"text\xbf", b"*\xbf/plain", b"\xbf*/plain", b"text/*\xbf", b"*/\xbf", b"\xbf/*", b"/\xbf",
        b"\xbf/", b"\xbf/\xbf", b"\xbf/" + a * 128, a * 128 + b"/\xbf", b" text/plain\xbf", b"te xt/pl\xbfain",
        b"\xffext/pl ain", b"text/plain \xbf", b"text/plain\xbf ", b"text/plain \xbf;a=b", b"text/plain;a=b \xbf",
        b"text/plain;a=b;A\xbf=c", b"text/plain;a=b;A=\xbf", b"text/plain;a=b;A=c\xbf", b"text/plain;a=b;A=c;\xbf=d",
        b'text/plain;a="b\xbf', b'text/plain;a="b"\xbf"', b'text/plain;a="\\\xbf', b'text/plain;a="\x01\xbf"',
        b'text/plain;a="\xbf\x01"', b'text/plain;a="b" \xbf', b"text/plain;=\xbf", b"text/plain;a\xbf",
        b"text/pl/ain\xbf", b"text/plain\xbf/", b"text/plain;a=b=\xbf", b"text\xbf/plain/")  # fmt: skip
    # The form is judged before an option on the value, and the length before the form. Each octet
    # is judged where it stands, from the left, so a parameter under refuse_parameters is refused
    # at its first character, before an octet after it.
    for options in ({"types": ["image"]}, {"refuse_parameters": True}, {"suffixes": ["json"]}):
        add("options", b"text/plain\xbf", b"text/plain;a=b\xbf", options=options)
    for name in [a * 126 + b"\xff", a * 127 + b"\xbf", a * 127 + b"\xff", b"\xbf", b"a\xbf", b"\xffa", b"a\xc3",
                 b"a" + e_acute + b"\xbf", b"\xbf" * 127, b"\xbf" * 128, b"svg+\xbf"]:  # fmt: skip
        w.name_octets(cases, family, "name", name)


def choices(suite: list[lc.Family]) -> dict[str, list[str]]:
    """The ids of the cases outside the ``choice-`` families whose answer each choice the README
    lists decides: read the other way, the verdict, or the value accepted, differs; and of the
    field grammar's writer, the text written."""
    found: dict[str, list[str]] = {name: [] for name in ALTERNATIVES}
    for family in suite:
        if family.name.startswith("choice-"):
            continue
        for case in family.cases:
            if case["format"] != "media-type" or "input" not in case:
                continue
            for name, rests in ALTERNATIVES.items():
                valued = name in ("empty-suffix", "folded")
                if (not valued or "accepted" in case) and rests(case["input"]):
                    found[name].append(case["id"])
    # The field grammar's writer: a token written as itself, where it could be quoted.
    found["token-written"] = fields.written_as_token(suite)
    # Accept's cases: those that meet the media type's choices of a parameter, and the choices of
    # the Java pull request that await the owner's ruling.
    for name, ids in accept.choices(suite).items():
        found.setdefault(name, []).extend(ids)
    return found


def latin_1_moves(suite: list[lc.Family]) -> list[str]:
    """The ids of the cases the recorded option would move: obs-text read as one character an
    octet."""
    return [
        case["id"]
        for family in suite
        for case in family.cases
        if case["format"] == "media-type"
        and "input" in case
        and verdict_moves(
            lc.as_text(case["input"]), derive(lc.as_text(case["input"]), rules=LATIN_1)
        )
    ]


if __name__ == "__main__":
    lc.main_write(HERE, families)
