"""The families of RFC 9110's Accept field (section 12.5.1), which ``write_cases.py`` writes beside
the media type's and the field grammar's: the list rule of section 5.6.1, where each element of a
list begins and ends; a media range read alone, as one element of an Accept is read, with its
weight; an Accept field's ranges and their weights; the canonical text an Accept is written as; and
the weight an Accept gives a media type.

Every answer is computed twice, by two means that share no code. The verdict and the value are
``Grammar``'s: regular expressions written from the ABNF of RFC 9110 sections 5.6.1, 5.6.6, 12.4.2
and 12.5.1, with a range's type and subtype RFC 6838 section 4.2's ``restricted-name``, a parameter
named ``q`` the weight wherever it stands, and a check that no parameter is named twice. The list's
elements are ``derive_list``'s, by a regular expression of a run between commas. The reason and the
index, and every answer again, are the scan's, written from the rules ``../cases/README.md``
states. A case is written only where the two agree; a disagreement stops the writer, since one of
them is wrong.

The answers rest on choices of the Java pull request for the issue that await the owner's ruling.
``rests`` answers each case again with each choice made another way, by ``Grammar`` and by the
scan, and names the choices on which an answer moves; ``choices`` gives the ids to the README's
table of choices, which ``check.py`` holds. A case of a ``choice-`` family rests on no other row.

``coverage`` then holds the families to what the README says of them. A gap stops the writer.
"""

from __future__ import annotations

import itertools
import random
import re

import fields
import ltr8cases as lc

ALNUM = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
ALNUM_SET = frozenset(ALNUM)
NAME_SET = frozenset(ALNUM + "!#$&-^_.+")
TCHAR_SET = frozenset(ALNUM + "!#$%&'*+-.^_`|~")
ASCII = [chr(c) for c in range(0x80)]
SUPPLEMENTARY = "\U0001f600"
MAX_NAME = 127
MAX_LENGTH = 1024  # where a case sets none
UPPER = 8192  # the greatest max_length
LENGTHS = ("min_length", "max_length")

LIST = "list-elements"
RANGE = "media-range"
ACCEPT = "accept"
TEXT = "accept-text"
WEIGHT = "accept-weight"
FORMATS = (LIST, RANGE, ACCEPT, TEXT, WEIGHT)
READS = (RANGE, ACCEPT)
LENGTH_FAMILY = "choice-accept-length"
TEXT_FAMILY = "choice-accept-text"

REASONS = (
    "NO_SLASH",
    "TYPE_LENGTH",
    "TYPE_CHARACTER",
    "SUBTYPE_LENGTH",
    "SUBTYPE_CHARACTER",
    "TRAILING_WHITESPACE",
    "SEPARATOR",
    "PARAMETER_NAME",
    "UNCLOSED_QUOTE",
    "QUOTED_PAIR",
    "QUOTED_CHARACTER",
    "NO_VALUE",
    "DUPLICATE_PARAMETER",
    "WEIGHT",
)

# Characters beyond ASCII: controls of Latin-1, its space, a letter and its last character, the
# first past it, a line separator, a byte order mark, a fullwidth letter and digit, the
# replacement character, characters beyond the Basic Multilingual Plane, and lone surrogates.
BEYOND = [
    "\u0080",
    "\u0085",
    "\u00a0",
    "\u00e9",
    "\u00ff",
    "\u0100",
    "\u2028",
    "\ufeff",
    "\uff21",
    "\uff10",
    "\ufffd",
    "\U00010000",
    SUPPLEMENTARY,
    "\U0010ffff",
    "\ud800",
    "\udc00",
]


# The ABNF, as regular expressions: the derivation that shares nothing with the scan.

NAME = r"[A-Za-z0-9][A-Za-z0-9!#$&^_.+\-]{0,126}"
TOKEN = r"[A-Za-z0-9!#$%&'*+.^_`|~\-]+"
OWS = r"[ \t]*"
QUOTED = r'"(?:[\t \x21\x23-\x5b\x5d-\x7e]|\\[\t\x20-\x7e])*"'
QVALUE = re.compile(r"0(?:\.[0-9]{0,3})?|1(?:\.0{0,3})?")
# Between two commas of a field the grammar reads: quoted strings, whose commas separate nothing,
# and characters that are no comma.
CHUNK = re.compile(r'(?:"(?:[^"\\]|\\.)*"|[^,"])+', re.DOTALL)
# A run between commas as the list rule reads it: a quoted string closed, or never closed and run
# to the end, a backslash taking the character after it; and characters that are no comma.
RUN = re.compile(r'(?:"(?:[^"\\]|\\.)*(?:"|\\?\Z)|[^,"])+', re.DOTALL)

# How a parameter named q is the weight: as the library reads it, and as each other way the Java
# pull request's choice 6 names reads it.
WEIGHT_MODES = ("anywhere", "last", "first-q", "last-q", "unquoted")


def thousandths(qvalue: str) -> int:
    units, _, decimals = qvalue.partition(".")
    return int(units) * 1000 + int((decimals + "000")[:3])


def unquote(raw: str) -> str:
    if not raw.startswith('"'):
        return raw
    return re.sub(r"\\(.)", r"\1", raw[1:-1], flags=re.DOTALL)


class Grammar:
    """RFC 9110's Accept, ``names`` the grammar of a range's type and subtype and
    ``parameter_names`` that of a parameter's name."""

    def __init__(self, names: str = NAME, parameter_names: str = TOKEN):
        parameter = rf"({parameter_names})=({TOKEN}|{QUOTED})"
        self.step = re.compile(rf"{OWS};{OWS}(?:{parameter})?", re.DOTALL)
        head = rf"\*/\*|(?:{names})/\*|(?:{names})/(?:{names})"
        steps = rf"(?:{OWS};{OWS}(?:(?:{parameter_names})=(?:{TOKEN}|{QUOTED}))?)*"
        self.range = re.compile(rf"({head})({steps})", re.DOTALL)
        self.media_type = re.compile(rf"((?:{names})/(?:{names}))({steps})", re.DOTALL)
        element = rf"(?:{head}){steps}"
        self.field = re.compile(rf"(?:{element})?(?:{OWS},{OWS}(?:{element})?)*", re.DOTALL)

    def range_value(
        self,
        text: str,
        weight: str = "anywhere",
        repeated: bool = False,
        folded: bool = True,
        media_type: bool = False,
    ):
        """The range ``text`` is, its weight read as ``weight`` says, or None. ``repeated`` admits a
        parameter named twice, ``folded`` false keeps the names and charset's value as written, and
        ``media_type`` reads a media type, whose q is a parameter, with no weight."""
        m = (self.media_type if media_type else self.range).fullmatch(text)
        if not m:
            return None
        fold = fields.lower if folded else str
        type_, subtype = m[1].split("/", 1)
        steps, rest, at = [], m[2], 0
        while at < len(rest):
            s = self.step.match(rest, at)
            at = s.end()
            if s[1] is not None:
                steps.append((s[1], s[2]))
        qs = [] if media_type else [i for i, (n, _) in enumerate(steps) if fields.lower(n) == "q"]
        if weight == "last":
            qs = [i for i in qs if i == len(steps) - 1]
        if len(qs) > 1 and weight in ("anywhere", "unquoted"):
            return None
        raw = steps[qs[-1] if weight == "last-q" else qs[0]][1] if qs else None
        parameters: dict[str, str] = {}
        for i, (name, value) in enumerate(steps):
            if i in qs:
                continue
            if fields.lower(name) in {fields.lower(n) for n in parameters} and not repeated:
                return None
            read = unquote(value)
            parameters[fold(name)] = fold(read) if fields.lower(name) == "charset" else read
        out = {"type": fold(type_), "subtype": fold(subtype), "parameters": parameters}
        if media_type:
            return out
        if raw is not None and raw.startswith('"'):
            if weight != "unquoted":
                return None
            raw = unquote(raw)
        if raw is not None and not QVALUE.fullmatch(raw):
            return None
        out["weight"] = 1000 if raw is None else thousandths(raw)
        return out

    def accept_value(self, text: str, once: bool = False, **modes):
        """The ranges of the field ``text``, in order, or None. ``once`` keeps only the first of
        ranges alike, of one type, subtype and parameters, as the other way of keeping both does."""
        if not self.field.fullmatch(text):
            return None
        out = []
        for chunk in CHUNK.finditer(text):
            element = chunk[0].strip(" \t")
            if element:
                value = self.range_value(element, **modes)
                if value is None:
                    return None
                out.append(value)
        return dedupe(out) if once else out


STRICT = Grammar()
# The choices of names, made the other way: a range's names RFC 9110's tokens, and a parameter's
# name RFC 6838's restricted-name.
TOKEN_NAMES = Grammar(names=TOKEN)
RESTRICTED_PARAMETERS = Grammar(parameter_names=NAME)


def alike(r: dict) -> tuple:
    return (r["type"], r["subtype"], tuple(sorted(r["parameters"].items())))


def dedupe(ranges: list[dict]) -> list[dict]:
    """The first of each set of ranges alike, in order."""
    seen, out = set(), []
    for r in ranges:
        if alike(r) not in seen:
            seen.add(alike(r))
            out.append(r)
    return out


def derive_list(text: str) -> list[tuple[int, int]]:
    """Each element of a list, by ``RUN``: the whitespace beside a comma is the list's, and the
    whitespace that begins or ends the text and is beside no comma the element's."""
    out = []
    for m in RUN.finditer(text):
        a, b = m.span()
        followed = b < len(text)
        run = m[0]
        if not run.strip(" \t"):
            if a == 0 and not followed:
                out.append((a, b))
            continue
        if a > 0:
            a += len(run) - len(run.lstrip(" \t"))
        if followed:
            b -= len(run) - len(run.rstrip(" \t"))
        out.append((a, b))
    return out


def kind(r: dict) -> int:
    return (r["type"] != "*") + (r["subtype"] != "*")


def derive_weight(
    accept: str,
    media_type: str,
    tie: str = "first",
    count: bool = True,
    exact: bool = False,
    caseless: bool = False,
    grammar: Grammar = STRICT,
    **modes,
) -> int | None:
    """The weight ``accept`` gives ``media_type``, in thousandths, and each way choice 10 names:
    ``tie`` the higher or the lower weight of two as specific, ``count`` false any parameter over
    none, ``exact`` the range's parameters all the media type's, ``caseless`` values compared
    without case."""
    ranges = grammar.accept_value(accept, **modes)
    media = STRICT.range_value(media_type, media_type=True)
    if ranges is None or media is None:
        # No weight: the field or the media type is none, read this way.
        return None
    held = media["parameters"]
    found = []
    for at, r in enumerate(ranges):
        if r["type"] not in ("*", media["type"]) or r["subtype"] not in ("*", media["subtype"]):
            continue
        same = (
            (lambda a, b: fields.lower(a) == fields.lower(b)) if caseless else (lambda a, b: a == b)
        )
        if any(k not in held or not same(held[k], v) for k, v in r["parameters"].items()):
            continue
        if exact and len(held) != len(r["parameters"]):
            continue
        size = len(r["parameters"]) if count else min(1, len(r["parameters"]))
        found.append(((kind(r), size), at, r["weight"]))
    if not found:
        return 0
    top = max(f[0] for f in found)
    tied = [f for f in found if f[0] == top]
    if tie == "higher":
        return max(f[2] for f in tied)
    if tie == "lower":
        return min(f[2] for f in tied)
    return min(tied, key=lambda f: f[1])[2]


# The rules the README states, as a scan: every answer again, and the reason and the index.


def is_text(c: str) -> bool:
    return c == "\t" or " " <= c <= "~"


def is_qdtext(c: str) -> bool:
    return is_text(c) and c not in '"\\'


def ows_end(s: str, i: int, hi: int) -> int:
    while i < hi and s[i] in " \t":
        i += 1
    return i


def quoted_close(s: str, i: int, hi: int) -> int | None:
    """Where the quoted string opened at ``i`` ends, after its closing quote, found and not judged;
    None where no quote closes it."""
    j = i + 1
    while j < hi:
        if s[j] == '"':
            return j + 1
        j += 2 if s[j] == "\\" else 1
    return None


def element_end(s: str, start: int, hi: int, after_equals: bool = False) -> int:
    """Where the element beginning at ``start`` ends: before the whitespace before the first comma
    outside a quoted string, or ``hi``. ``after_equals`` opens a quoted string only after ``=``,
    as the other way of choice 17 does."""
    k = start
    while k < hi:
        if s[k] == ",":
            while k > start and s[k - 1] in " \t":
                k -= 1
            return k
        if s[k] == '"' and (not after_equals or (k > start and s[k - 1] == "=")):
            close = quoted_close(s, k, hi)
            if close is None:
                return hi
            k = close
            continue
        k += 1
    return hi


def skip_separators(s: str, i: int, hi: int) -> int:
    while i < hi and s[i] in " \t,":
        i += 1
    return i


def scan_list(s: str, lo: int = 0, hi: int | None = None, after_equals: bool = False):
    hi = len(s) if hi is None else hi
    j = ows_end(s, lo, hi)
    # The whitespace that begins the text, where no comma follows it, is the first element's.
    start = lo if j > lo and (j == hi or s[j] != ",") else skip_separators(s, lo, hi)
    out = []
    while start < hi:
        end = element_end(s, start, hi, after_equals)
        out.append((start, end))
        start = skip_separators(s, end, hi)
    return out


def name_fault(s: str, a: int, b: int, which: str, names: str):
    """The refusal of the name over ``[a, b)``, or None: its length, then its characters."""
    if names == "token":
        if a == b:
            return (f"{which}_LENGTH", a)
        bad = next((i for i in range(a, b) if s[i] not in TCHAR_SET), None)
        return None if bad is None else (f"{which}_CHARACTER", bad)
    if not 1 <= b - a <= MAX_NAME:
        return (f"{which}_LENGTH", a)
    if s[a] not in ALNUM_SET:
        return (f"{which}_CHARACTER", a)
    bad = next((i for i in range(a + 1, b) if s[i] not in NAME_SET), None)
    return None if bad is None else (f"{which}_CHARACTER", bad)


def qvalue_fault(v: str) -> int | None:
    """The offset of the first character of ``v`` that a qvalue does not admit where it stands."""
    if not v or v[0] not in "01":
        return 0
    if len(v) == 1:
        return None
    if v[1] != ".":
        return 1
    for k in range(2, len(v)):
        if k > 4 or not ("0" <= v[k] <= "9") or (v[0] == "1" and v[k] != "0"):
            return k
    return None


def scan_range(
    s: str,
    lo: int,
    hi: int,
    *,
    weight: str = "anywhere",
    names: str = "restricted",
    in_place: bool = False,
    media_type: bool = False,
):
    """``("accepted", value)`` or ``("refused", reason, index)``, by the README's order: the slash,
    the type, the subtype, the parameters from the left, and the weight after them. ``in_place``
    judges the weight where it stands, as the other way of choice 12 does."""
    slash = lo
    while slash < hi and s[slash] != "/":
        slash += 1
    if slash == hi:
        return ("refused", "NO_SLASH", lo)
    sub_end = slash + 1
    while sub_end < hi and s[sub_end] not in "; \t":
        sub_end += 1
    star_sub = not media_type and s[slash + 1 : sub_end] == "*"
    star_type = star_sub and s[lo:slash] == "*"
    if not star_type:
        fault = name_fault(s, lo, slash, "TYPE", names)
        if fault:
            return ("refused", *fault)
    if not star_sub:
        fault = name_fault(s, slash + 1, sub_end, "SUBTYPE", names)
        if fault:
            return ("refused", *fault)
    parameters: dict[str, str] = {}
    qs: list[tuple[int, int, int, str]] = []  # each q's name, its value's ends, the value read
    i = sub_end
    while i < hi:
        ws = i
        i = ows_end(s, i, hi)
        if i == hi:
            return ("refused", "TRAILING_WHITESPACE", ws)
        if s[i] != ";":
            return ("refused", "SEPARATOR", i)
        i = ows_end(s, i + 1, hi)
        if i == hi or s[i] == ";":
            continue
        name_start = i
        while i < hi and s[i] in TCHAR_SET:
            i += 1
        if i in (name_start, hi) or s[i] != "=":
            return ("refused", "PARAMETER_NAME", i)
        name = fields.lower(s[name_start:i])
        i += 1
        value_start = i
        if i < hi and s[i] == '"':
            chars, j = [], i + 1
            while True:
                if j >= hi:
                    return ("refused", "UNCLOSED_QUOTE", i)
                if s[j] == '"':
                    break
                if s[j] == "\\":
                    if j + 1 >= hi or not is_text(s[j + 1]):
                        return ("refused", "QUOTED_PAIR", j)
                    chars.append(s[j + 1])
                    j += 2
                    continue
                if not is_qdtext(s[j]):
                    return ("refused", "QUOTED_CHARACTER", j)
                chars.append(s[j])
                j += 1
            i = j + 1
            value = "".join(chars)
        else:
            while i < hi and s[i] in TCHAR_SET:
                i += 1
            if i == value_start:
                return ("refused", "NO_VALUE", value_start)
            value = s[value_start:i]
        if name == "q" and not media_type:
            if in_place:
                fault = qvalue_fault(s[value_start:i])
                if fault is not None:
                    return ("refused", "WEIGHT", value_start + fault)
            if qs and weight in ("anywhere", "unquoted"):
                return ("refused", "DUPLICATE_PARAMETER", name_start)
            qs.append((name_start, value_start, i, value))
            continue
        if name in parameters:
            return ("refused", "DUPLICATE_PARAMETER", name_start)
        parameters[name] = fields.lower(value) if name == "charset" else value
    out = {"type": fields.lower(s[lo:slash]), "subtype": fields.lower(s[slash + 1 : sub_end])}
    if media_type:
        return ("accepted", {**out, "parameters": parameters})
    if weight == "last" and qs:
        # Every q but one that is the last parameter is a parameter of the range.
        last = qs[-1] if s[qs[-1][2] : hi].strip(" \t;") == "" else None
        for q in qs:
            if q is last:
                continue
            if "q" in parameters:
                return ("refused", "DUPLICATE_PARAMETER", q[0])
            parameters["q"] = q[3]
        qs = [last] if last else []
    chosen = (qs[-1] if weight == "last-q" else qs[0]) if qs else None
    w = 1000
    if chosen is not None:
        raw = s[chosen[1] : chosen[2]]
        start = chosen[1]
        if weight == "unquoted" and raw.startswith('"'):
            raw, start = chosen[3], chosen[1] + 1
        fault = qvalue_fault(raw)
        if fault is not None:
            return ("refused", "WEIGHT", start + fault)
        w = thousandths(raw)
    return ("accepted", {**out, "parameters": parameters, "weight": w})


def scan_accept(
    s: str, after_equals: bool = False, last_first: bool = False, once: bool = False, **flags
):
    """The field's answer: its elements from the left, each wholly before the next, the first
    refused deciding; ``last_first`` takes the last, as the other way of choice 12 does, and
    ``once`` drops a range alike to an earlier one, as the other way of keeping both does."""
    faults, ranges = [], []
    for lo, hi in scan_list(s, 0, len(s), after_equals):
        answer = scan_range(s, lo, hi, **flags)
        if answer[0] == "refused":
            if not last_first:
                return answer
            faults.append(answer)
        else:
            ranges.append(answer[1])
    if faults:
        return faults[-1]
    if once:
        kept: list[dict] = []
        for r in ranges:
            same = ("type", "subtype", "parameters")
            if all(any(r[k] != other[k] for k in same) for other in kept):
                kept.append(r)
        ranges = kept
    return ("accepted", ranges)


def scan_weight(accept: str, media_type: str) -> int:
    """The weight, by the README's rule: the first of the most specific ranges that match."""
    _, ranges = scan_accept(accept)
    _, media = scan_range(media_type, 0, len(media_type), media_type=True)
    best = None
    for r in ranges:
        if r["type"] != "*" and r["type"] != media["type"]:
            continue
        if r["subtype"] != "*" and r["subtype"] != media["subtype"]:
            continue
        if not all(media["parameters"].get(k) == v for k, v in r["parameters"].items()):
            continue
        if best is None or (kind(r), len(r["parameters"])) > (kind(best), len(best["parameters"])):
            best = r
    return 0 if best is None else best["weight"]


def qvalue_text(w: int) -> str:
    if w in (0, 1000):
        return str(w // 1000)
    return "0." + f"{w:03d}".rstrip("0")


def canonical(ranges: list[dict]) -> str:
    """The canonical text of an Accept, as the README states it."""
    out = []
    for r in ranges:
        text = [r["type"], "/", r["subtype"]]
        for name in sorted(r["parameters"]):
            v = r["parameters"][name]
            if v and all(c in TCHAR_SET for c in v):
                text.append(f";{name}={v}")
            else:
                text.append(f';{name}="' + v.replace("\\", "\\\\").replace('"', '\\"') + '"')
        if r["weight"] != 1000:
            text.append(";q=" + qvalue_text(r["weight"]))
        out.append("".join(text))
    return ", ".join(out)


def written_of(fmt: str, value) -> str:
    """The text the format writes for a value read, the canonical text, read back to the same value
    by the grammar and by the scan."""
    written = canonical([value] if fmt == RANGE else value)
    again = derive(fmt, written)
    scanned_again = scanned(fmt, written)
    if again != value or scanned_again != ("accepted", value):
        raise SystemExit(f"{fmt}: the canonical text {written!r} reads to another value")
    return written


def written_length(fmt: str, value) -> int:
    """The code points of the canonical text of a value, summed over its parts: each range's type,
    ``/`` and subtype, each parameter's ``;``, name, ``=`` and value as the field grammar's writer
    spells it, and its weight's ``;q=`` and digits where it is not 1; and ``, `` between two
    ranges."""
    ranges = [value] if fmt == RANGE else value
    total = 2 * max(len(ranges) - 1, 0)
    for r in ranges:
        total += len(r["type"]) + 1 + len(r["subtype"])
        for name, v in r["parameters"].items():
            total += 2 + len(name) + len(fields.STRICT.derive(fields.WRITER, v))
        if r["weight"] != 1000:
            thousandths = str(r["weight"]).zfill(3)
            total += 4 + (len(thousandths.rstrip("0")) + 1 if r["weight"] % 1000 else 0)
    return total


# The options, as the README states them.


def length_refusal(options: dict, length: int) -> str | None:
    if length < options.get("min_length", 0):
        return "min_length"
    return "max_length" if length > options.get("max_length", MAX_LENGTH) else None


def builds(options: dict) -> bool:
    least = options.get("min_length", 0)
    return least >= 0 and max(least, 1) <= options.get("max_length", MAX_LENGTH) <= UPPER


# Cases


class Writer:
    """Collects the families of Accept, each answer computed as the module's docstring says."""

    def __init__(self):
        self.families: dict[str, lc.Family] = {}
        self.counters: dict[str, int] = {}
        self.asked: set = set()

    def family(self, name: str, about: str) -> None:
        self.families[name] = lc.Family(name, about, [])

    def next_id(self, family: str, group: str) -> str:
        key = f"{family}.{group}"
        self.counters[key] = self.counters.get(key, 0) + 1
        return f"{key}.{self.counters[key]}"

    def append(self, family: str, case: dict) -> None:
        self.families[family].cases.append(case)

    def add(self, family: str, group: str, fmt: str, text: str, options: dict | None = None):
        """A case of ``fmt`` for ``text``, asked once of a format and options."""
        options = options or {}
        key = (fmt, text, tuple(sorted(options.items(), key=repr)))
        if key in self.asked:
            return
        self.asked.add(key)
        if fmt in READS and (options or len(text) > MAX_LENGTH) and family != LENGTH_FAMILY:
            raise SystemExit(f"{fmt} {text[:40]!r}: options or a length beyond the default")
        case = {"id": self.next_id(family, group), "format": fmt}
        if options:
            if not builds(options):
                raise SystemExit(f"{options}: a text read under options that make no parser")
            case["options"] = options
        case["input"] = lc.text(text)
        if fmt == LIST:
            derived, scanned = derive_list(text), scan_list(text)
            if derived != scanned:
                raise SystemExit(f"{text!r}: the list's runs are {derived}, its scan {scanned}")
            case["accepted"] = [{"from": a, "to": b} for a, b in derived]
        elif fmt == TEXT:
            value = STRICT.accept_value(text)
            if value is None or scan_accept(text) != ("accepted", value):
                raise SystemExit(f"{text!r}: no Accept, or read otherwise by the scan")
            written = canonical(value)
            if STRICT.accept_value(written) != value or scan_accept(written)[1] != value:
                raise SystemExit(f"{text!r}: the canonical text {written!r} reads to another value")
            case["accepted"] = written
        else:
            derived = STRICT.range_value(text) if fmt == RANGE else STRICT.accept_value(text)
            scanned = scan_range(text, 0, len(text)) if fmt == RANGE else scan_accept(text)
            if (scanned[0] == "accepted") != (derived is not None) or (
                derived is not None and scanned[1] != derived
            ):
                raise SystemExit(
                    f"{fmt} {text!r}: the grammar answers {derived}, the scan {scanned}"
                )
            broken = length_refusal(options, len(text))
            if broken:
                # Code points, a lone surrogate one.
                case["refused"] = {"constraint": broken, "count": len(text)}
            elif derived is None:
                case["refused"] = {"reason": scanned[1], "index": scanned[2]}
            else:
                case["accepted"] = derived
                case["written"] = written_of(fmt, derived)
        self.append(family, case)

    def weight(self, family: str, group: str, accept: str, media_type: str) -> None:
        key = (WEIGHT, accept, media_type)
        if key in self.asked:
            return
        self.asked.add(key)
        if STRICT.accept_value(accept) is None or len(accept) > MAX_LENGTH:
            raise SystemExit(f"{accept!r}: no Accept the library reads")
        if STRICT.range_value(media_type, media_type=True) is None:
            raise SystemExit(f"{media_type!r}: no media type")
        derived, scanned = derive_weight(accept, media_type), scan_weight(accept, media_type)
        if derived is None:
            raise SystemExit(f"{accept!r} {media_type!r}: the grammar reads no weight")
        if derived != scanned:
            raise SystemExit(f"{accept!r} {media_type!r}: weighed {derived}, and {scanned}")
        value = {"accept": lc.text(accept), "media_type": lc.text(media_type)}
        case = {"id": self.next_id(family, group), "format": WEIGHT, "value": value}
        self.append(family, {**case, "written": str(derived)})

    def write(self, family: str, group: str, fmt: str, text: str, options: dict | None = None):
        """A ``value`` case of ``fmt``: the value ``text`` reads to, a range or an Accept, written
        by the format made with ``options``, or refused for a length. The text written is the
        canonical text, read back to the value by the grammar and the scan, and its length is
        counted twice: as its code points, and summed over the value's parts as the field
        grammar's writer spells each parameter's value."""
        options = options or {}
        if not builds(options):
            raise SystemExit(f"{options}: a value written under options that make no parser")
        value = derive(fmt, text)
        if value is None:
            raise SystemExit(f"{fmt} {text!r}: no value to write")
        written = written_of(fmt, value)
        if len(written) != written_length(fmt, value):
            raise SystemExit(
                f"{fmt} {text!r}: written in {len(written)} code points, summed otherwise"
            )
        broken = length_refusal(options, written_length(fmt, value))
        if (options or broken) and family != LENGTH_FAMILY:
            raise SystemExit(f"{fmt} {text[:40]!r}: options or a length beyond the default")
        case = {"id": self.next_id(family, group), "format": fmt}
        if options:
            case["options"] = options
        case["value"] = value
        if broken:
            case["refused"] = {"constraint": broken, "count": len(written)}
        else:
            case["written"] = written
        self.append(family, case)

    def refused(self, family: str, group: str, fmt: str, options: dict) -> None:
        if builds(options):
            raise SystemExit(f"{options}: options that make a parser")
        case = {"id": self.next_id(family, group), "format": fmt, "options": options}
        self.append(family, {**case, "refused": {"options": True}})


# The rows a case of a choice- family may rest on beside its family's: the length family's ranges
# are read alone, and some of its fields and of the canonical texts hold ranges alike.
ALSO = {
    LENGTH_FAMILY: {"range-alone", "repeated-range"},
    TEXT_FAMILY: {"range-alone", "repeated-range"},
}


def families() -> list[lc.Family]:
    w = Writer()
    for make in (
        lists,
        range_names,
        range_parameters,
        weights,
        ranges_alone,
        accept_lists,
        first_fault,
        weighed,
        length_limit,
        canonical_text,
        sampled,
    ):
        make(w)
    out = list(w.families.values())
    for family in out:
        if family.name.startswith("choice-"):
            for case in family.cases:
                beyond = rests(case) - ALSO.get(family.name, set())
                if beyond:
                    raise SystemExit(f"{case['id']}: rests on {sorted(beyond)} as well")
    coverage(out)
    return out


# The families


def placed(c: str) -> list[tuple[str, str]]:
    """A character alone, and in a list: an element's first, middle and last character, an
    element's whole, quoted and escaped in a quoted string."""
    return [
        ("alone", c),
        ("first", f"{c}x, y"),
        ("middle", f"x, y{c}z, w"),
        ("last", f"x, y{c}"),
        ("between", f"x ,{c}, y"),
        ("quoted", f'x, "{c}", y'),
        ("escaped", f'x, "\\{c}", y'),
    ]


def lists(w: Writer) -> None:
    f = "list-elements"
    w.family(
        f,
        "Where each element of a list begins and ends, RFC 9110 section 5.6.1: its examples and"
        " section 5.5's, every ASCII character alone, in an element, between elements, quoted and"
        " escaped, whitespace beside commas and at either end, empty elements, quoted strings"
        " holding commas, never closed and refused, controls and characters beyond ASCII, and long"
        " lists, an index counting code points.",
    )
    for text in [
        "foo,bar",
        "foo ,bar,",
        "foo , ,bar,charlie",
        "",
        ",",
        ",   ,",
        '"http://example.com/a.html,foo", "http://without-a-comma.example.com/"',
        '"Sat, 04 May 1996", "Wed, 14 Sep 2005"',
        "audio/*; q=0.2, audio/basic",
        "text/plain; q=0.5, text/html, text/x-dvi; q=0.8, text/x-c",
        "text/*, text/plain, text/plain;format=flowed, */*",
        "text/*;q=0.3, text/plain;q=0.7, text/plain;format=flowed,"
        " text/plain;format=fixed;q=0.4, */*;q=0.5",
    ]:
        w.add(f, "rfc", LIST, text)
    for c in ASCII:
        for group, text in placed(c):
            w.add(f, group, LIST, text)
    runs = ["", " ", "\t", "  ", " \t", "\t "]
    for before, after in itertools.product(runs, runs):
        w.add(f, "whitespace", LIST, f"a{before},{after}b")
        w.add(f, "ends", LIST, f"{before}a{after}")
        w.add(f, "ends", LIST, f"{before},a,{after}")
        w.add(f, "ends", LIST, f"{before}a b{after}")
        w.add(f, "ends", LIST, f"{before}{after}")
    for text in [
        "a,,b",
        ",a,",
        ", ,a, ,",
        "a,,,,,,b",
        ",,",
        "a,",
        ",a",
        " , a",
        "a , ",
        "a b , c d",
        "a\tb\t,\tc",
        "," * 10000,
        "a," * 5000,
        "a" * 10000,
        ", " * 5000 + "a",
        "a" + " ," * 5000,
    ]:
        w.add(f, "empty", LIST, text)
    for text in [
        '"a,b"',
        '"a,b",c',
        'a="b,c",d',
        'a=b;c="d,e", f',
        'W/"a,b", "c"',
        '"a\\"b,c",d',
        '"a\\\\",b',
        '"\\,",a',
        '""',
        '"",""',
        '"a""b",c',
        '"a" "b",c',
        'a"b,c"d, e',
        'te"xt, a/b',
        'a/b;c="d" e, f',
        '"a,b"c,d',
        # Never closed: it runs to the end, commas and all.
        '"',
        '"a',
        '"a,b',
        'a,"b, c',
        'a, "b, c',
        'a,b"c,d',
        '"\\',
        'a,"b\\',
        'a,"b\\"',
        '"a\\",b',
        'a="b\\',
        'a="b,c\\"d, e',
        # A quoted string the grammar refuses is stepped over to its closing quote.
        '"\x01,", a',
        '"a\r\n,b", c',
        '"\\\x01,", a',
        '"\u00e9,", a',
        'a="\x7f,b", c',
        # A comment's parentheses delimit nothing; nor do brackets.
        "(a,b),c",
        "<a,b>,c",
        "[a,b],c",
        "{a,b},c",
    ]:
        w.add(f, "quoted", LIST, text)
    for text in [
        "a\r\n,b",
        "a,\r\nb",
        "a,\x00",
        "\x7f,a",
        "a\x01b,c",
        "a\nb",
        "\r\n",
        "a\x0b,b",
        "a\x0c,b",
        "\x00",
    ]:
        w.add(f, "controls", LIST, text)
    for c in BEYOND:
        for text in [c, f"{c},a", f"a,{c}", f"a, b{c}c , d", f"{c} , {c}", f'"{c},", a']:
            w.add(f, "beyond-ascii", LIST, text)
    for text in [
        SUPPLEMENTARY * 3 + ", b , c",
        "a" + SUPPLEMENTARY + "b,c",
        SUPPLEMENTARY + ",",
        "," + SUPPLEMENTARY,
        f'"{SUPPLEMENTARY},", a, {SUPPLEMENTARY}  ,b',
        f"\U0001d400\U0001d400 \U0001d400,\t{SUPPLEMENTARY}",
    ]:
        w.add(f, "beyond-bmp", LIST, text)


def range_names(w: Writer) -> None:
    f = "accept-names"
    w.family(
        f,
        "Accept fields of one media range: every ASCII character first and later in its type and"
        " its subtype, a star in each place, every length about 127, and characters beyond ASCII"
        " and beyond the Basic Multilingual Plane, names of 127 and of 128 of them among them.",
    )
    for c in ASCII:
        if c != "/":
            w.add(f, "type-first", ACCEPT, c + "ext/plain")
            w.add(f, "type-later", ACCEPT, "te" + c + "t/plain")
            w.add(f, "type-star", ACCEPT, c + "/*")
        if c not in "; \t":
            w.add(f, "subtype-first", ACCEPT, "text/" + c + "lain")
            w.add(f, "subtype-later", ACCEPT, "text/pl" + c + "in")
            w.add(f, "subtype-star", ACCEPT, "*/" + c)
    for text in [
        "*/*",
        "text/*",
        "*/html",
        "**/*",
        "*/**",
        "text/*html",
        "text/h*",
        "*text/html",
        "t*/html",
        "*/",
        "/*",
        "*",
        "*/*;a=b",
        "text/*;a=b",
        "*/* ;a=b",
        "*/*\t;a=b",
        "TEXT/*",
        "Text/Plain",
        "*/*;q=0.5",
        "text/**",
        "*/*/*",
        "text/*/*",
        "text/a/b",
        "text//b",
        "/",
        "//",
        "",
        "texthtml",
        " ",
        "\t",
        "text\\html",
        "a/b,c/d",
        "a/b, c/d",
        "a/b;c=d,e/f",
        " text/html",
        "text/html ",
        "\ttext/html",
        "text/html\t",
        "text/html; ",
        "text/html;\t",
        "*/* ",
        " */*",
    ]:
        w.add(f, "forms", ACCEPT, text)
    for n in (0, 1, 2, 126, 127, 128, 129, 300):
        w.add(f, "type-length", ACCEPT, "t" * n + "/plain")
        w.add(f, "type-length", ACCEPT, "t" * n + "/*")
        w.add(f, "subtype-length", ACCEPT, "text/" + "p" * n)
        w.add(f, "subtype-length", ACCEPT, "text/" + "p" * n + ";a=b")
    w.add(f, "both", ACCEPT, "x" * 127 + "/" + "y" * 127)
    w.add(f, "both", ACCEPT, "A!#$&-^_.+/Z!#$&-^_.+")
    for c in BEYOND:
        for text in [
            c + "ext/plain",
            "te" + c + "t/plain",
            "text/" + c + "lain",
            "text/pl" + c,
            c + "/*",
            "*/" + c,
            "text/*" + c,
            c,
            "t" * 126 + c + "/plain",
            "t" * 127 + c + "/plain",
            "text/" + "p" * 127 + c,
        ]:
            w.add(f, "beyond-ascii", ACCEPT, text)
    for c in (SUPPLEMENTARY, "\u00e9", "\U0010ffff"):
        for n in (127, 128):
            w.add(f, "wide-names", ACCEPT, c * n + "/plain")
            w.add(f, "wide-names", ACCEPT, "text/" + c * n)
            w.add(f, "wide-names", ACCEPT, "text/" + c * n + ";a=b")


def range_parameters(w: Writer) -> None:
    f = "accept-parameters"
    w.family(
        f,
        "Accept fields of one media range and its parameters: whitespace about each ';', empty"
        " parameters,"
        " every ASCII character in a name and in a token and a quoted value, names and values"
        " missing, names repeated, a q in every place among other parameters, in either case,"
        " twice and quoted, and characters beyond ASCII.",
    )
    for before in ["", " ", "\t", "  ", " \t "]:
        for after in ["", " ", "\t", " \t"]:
            w.add(f, "whitespace", ACCEPT, f"text/*{before};{after}a=b")
            w.add(f, "whitespace", ACCEPT, f"*/*{before};{after}q=0.5")
            w.add(f, "whitespace-end", ACCEPT, f"text/plain;a=b{before}")
            w.add(f, "whitespace-empty", ACCEPT, f"text/plain{before};{after}")
    for text in [
        "text/plain;",
        "text/plain;;",
        "*/*;;q=1",
        "text/*;q=1;",
        "text/plain;a=b;;c=d",
        "text/plain ; ; ",
        "text/plain a=b",
        "text/plain,a=b",
        "text/plain;a=b,c=d",
        "text/plain;a=b c=d",
        "text/plain;a= b",
        "text/plain;a =b",
        "text/plain;q =1",
        "text/plain;q= 1",
        "text/plain;q=1 ",
        "text/plain;q=1\t",
        "text/plain\r\n;q=1",
        "text/plain;q=1\r\n",
        "text/plain;q=1;a=b c",
    ]:
        w.add(f, "separators", ACCEPT, text)
    for c in ASCII:
        w.add(f, "name-first", ACCEPT, f"text/*;{c}a=b")
        w.add(f, "name-later", ACCEPT, f"text/*;a{c}=b")
        w.add(f, "value-first", ACCEPT, f"text/*;a={c}b")
        w.add(f, "value-later", ACCEPT, f"text/*;a=b{c}")
        w.add(f, "quoted", ACCEPT, f'text/*;a="x{c}y"')
        w.add(f, "pair", ACCEPT, f'text/*;a="x\\{c}y"')
    for text in [
        "text/plain;a",
        "text/plain;a=",
        "text/plain;a=;b=c",
        "text/plain;=b",
        "text/plain;=",
        "text/plain;q",
        "text/plain;q=",
        "text/plain;q=;a=b",
        "text/plain;a b=c",
        'text/plain;a=""',
        'text/plain;a="',
        'text/plain;a="x',
        'text/plain;a="x\\"',
        'text/plain;a="x\\',
        'text/plain;a="\\\\"',
        'text/plain;a="a"b',
        'text/plain;a="a" ;b=c',
        'text/plain;a="a""b"',
        'text/plain;a=x"y"',
        'text/plain;a="; b=c"',
        'text/plain;a=", b"',
        'text/plain;"a"=b',
        "text/plain;charset=UTF-8",
        'text/plain;Charset="UTF-8"',
        "text/plain;CHARSET=utf-8;Format=Flowed",
        "text/plain;a=B",
    ]:
        w.add(f, "forms", ACCEPT, text)
    for text in [
        "text/plain;a=1;a=2",
        "text/plain;a=1;A=2",
        "text/plain;a=1;b=2;a=1",
        'text/plain;a="1";a=1',
        "text/plain;a=1;a=",
        'text/plain;a=1;a="x',
        "text/plain;a=1 ;  a=2",
        "text/plain;q=0.5;q=0.5",
        "text/plain;q=1;Q=1",
        "text/plain;q=0.5;a=1;q=0.4",
        "text/plain;q=2;q=1",
        "text/plain;q=0.5;q=",
        'text/plain;q=0.5;q="x',
        "*/*;q=0;q=0",
    ]:
        w.add(f, "repeated", ACCEPT, text)
    # A q in every place among two other parameters, in either case, and quoted.
    for q in ["q=0.5", "Q=0.5", 'q="0.5"', "q=0.5x", "q=2", 'q="x', 'q="0.5"x']:
        for at in range(3):
            others = ["a=1", "b=2"]
            others.insert(at, q)
            w.add(f, "q-placed", ACCEPT, "text/plain;" + ";".join(others))
            w.add(f, "q-placed", ACCEPT, "*/*;" + ";".join(others))
    for text in [
        "text/plain;qq=1",
        "text/plain;q1=0.5",
        "text/plain;xq=0.5",
        "text/plain;q-=1",
        "text/plain;level=1;q=0.5",
        "text/html;q=0.5;level=1",
        "text/plain;q=0.5;level",
    ]:
        w.add(f, "q-named", ACCEPT, text)
    for c in BEYOND:
        for text in [
            f"text/*;{c}=b",
            f"text/*;a{c}=b",
            f"text/*;a={c}",
            f'text/*;a="{c}"',
            f'text/*;a="\\{c}"',
            f"text/*;q={c}",
            f"text/*;q=0.{c}",
            f'text/*;q="{c}"',
            f"text/*;a=b{c}",
        ]:
            w.add(f, "beyond-ascii", ACCEPT, text)
    w.add(f, "many", ACCEPT, "text/plain" + "".join(f";p{i}=v{i}" for i in range(40)) + ";q=0.1")
    w.add(f, "many", ACCEPT, "text/plain;" + "n" * 300 + "=" + "v" * 300 + ";q=0.5")


# Every text of these characters, to five, is the value of a range's q: the grammar's classes, 0,
# 1, a digit of neither and the point.
QVALUE_ALPHABET = "019."


def weights(w: Writer) -> None:
    f = "accept-qvalues"
    w.family(
        f,
        "Accept fields of one media range and its weight, RFC 9110 section 12.4.2's qvalue, read by"
        " its grammar and by no parser"
        " of floating point: every text of 0, 1, 9 and a point to five characters, each digit in"
        " each place to four decimals, every ASCII character after each part, and the forms a"
        " host's parser of a number takes.",
    )
    for n in range(6):
        for chars in itertools.product(QVALUE_ALPHABET, repeat=n):
            w.add(f, "every", ACCEPT, "a/b;q=" + "".join(chars))
    for d in "0123456789":
        for v in [
            d,
            d + ".",
            d + "0",
            "0." + d,
            "0.0" + d,
            "0.00" + d,
            "0.000" + d,
            "1." + d,
            "1.0" + d,
            "1.00" + d,
            "1.000" + d,
            "0." + d * 3,
            "0." + d * 4,
            d + ".0",
        ]:
            w.add(f, "digits", ACCEPT, "a/b;q=" + v)
    for c in ASCII:
        for v in [c, "0" + c, "0." + c, "0.5" + c, "1" + c, "1.000" + c]:
            w.add(f, "after", ACCEPT, "a/b;q=" + v)
    for v in [
        "NaN",
        "nan",
        "Infinity",
        "inf",
        "-inf",
        "+inf",
        ".5",
        "1e0",
        "1E0",
        "5e-1",
        "0.5e0",
        "0x1",
        "0x0.8p0",
        "+0.5",
        "+1",
        "-0",
        "-0.0",
        "-1",
        "0.1234",
        "1.001",
        "2",
        "10",
        "1.",
        "0.",
        "00.5",
        "01",
        "0.5.5",
        "1.0.0",
        "0_5",
        "0,5",
        "\u0660",
        "\uff10",
        "\u00bd",
        "0.5 ",
        " 0.5",
        '"0.5"',
        '""',
        '"1"',
        "1.0000",
        "0.0000",
        "0.999",
        "1.000",
        "0.001",
        "0.000",
        "1",
        "0",
        "0.10",
        "0.100",
        "1.00",
        "true",
        "0.5;q=0.5",
    ]:
        w.add(f, "forms", ACCEPT, "a/b;q=" + v)
    for v in ["0", "0.", "0.001", "0.5", "1", "1.", "1.000", "2", ".5", "0.1234", "1e0", "NaN"]:
        w.add(f, "kinds", ACCEPT, "*/*;q=" + v)
        w.add(f, "kinds", ACCEPT, "text/*;q=" + v)
        w.add(f, "kinds", ACCEPT, "a/b, c/d;q=" + v + ", e/f")


def ranges_alone(w: Writer) -> None:
    f = "ranges-alone"
    w.family(
        f,
        "A media range read alone, as one element of an Accept list is read, with its weight: each"
        " reason at its first index and at the end, each kind of range, every ASCII character"
        " alone, before and after a range and in a value and a weight, a comma and whitespace that"
        " a list would take, the empty text, weights, two faults, characters beyond ASCII and"
        " names of 127 and 128 characters beyond the Basic Multilingual Plane.",
    )
    for text in [*EDGES, *FAULTS.values(), *HEAD_PAIRS.values()]:
        w.add(f, "reasons", RANGE, text)
    for text in [
        "*/*",
        "text/*",
        "text/plain",
        "*/*;q=0.5",
        "text/*;a=b;q=0",
        "TEXT/Plain;Charset=UTF-8;q=0.001",
        "*/html",
        "**/*",
        "text/**",
        "*/",
        "/*",
        "*",
        "a/b;q=2;c",
        "a/b;q=2;c=1;C=2",
        "a/b;q=2 ",
        "a/b,c/d",
        "a/b, c/d",
        ",a/b",
        "a/b,",
        " a/b",
        "a/b ",
        "\ta/b",
        "a/b\t",
        "a/b; ",
        " ",
        "\t",
        ",",
        'a/b;c="d,e"',
        "a/b;q=0,5",
        "x" * 127 + "/" + "y" * 127,
        "x" * 128 + "/*",
    ]:
        w.add(f, "forms", RANGE, text)
    for c in ASCII:
        for group, text in [
            ("alone", c),
            ("after", "a/b" + c),
            ("before", c + "a/b"),
            ("value", "a/b;c=" + c),
            ("weight", "a/b;q=0." + c),
        ]:
            w.add(f, group, RANGE, text)
    for v in [
        "0",
        "0.",
        "0.5",
        "0.05",
        "0.005",
        "1",
        "1.",
        "1.000",
        "1.001",
        "0.1234",
        "2",
        ".5",
        "1e0",
        "NaN",
        "+0.5",
        "00.5",
        '"0.5"',
        "0.5;c=d",
        "0.5;q=0.5",
    ]:
        w.add(f, "weights", RANGE, "a/b;q=" + v)
    for text in ["a/b;c=d;q=0.5", "a/b;Q=0.5"]:
        w.add(f, "weights", RANGE, text)
    for c in BEYOND:
        for text in [c, c + "/*", "a/" + c, "a/b;c=" + c, f'a/b;c="{c}"']:
            w.add(f, "beyond-ascii", RANGE, text)
    for n in (127, 128):
        w.add(f, "wide-names", RANGE, SUPPLEMENTARY * n + "/plain")
        w.add(f, "wide-names", RANGE, "text/" + SUPPLEMENTARY * n)


# A range of each reason: where it stands in one element, and its index there.
FAULTS = {
    "NO_SLASH": "ab;c=d",
    "TYPE_LENGTH": "/b",
    "TYPE_CHARACTER": "a@/b",
    "SUBTYPE_LENGTH": "a/;c=d",
    "SUBTYPE_CHARACTER": "a/b@",
    "TRAILING_WHITESPACE": "a/b ",
    "SEPARATOR": 'a/b;c="d"e',
    "PARAMETER_NAME": "a/b;c",
    "UNCLOSED_QUOTE": 'a/b;c="d',
    "QUOTED_PAIR": 'a/b;c="\\\x01"',
    "QUOTED_CHARACTER": 'a/b;c="\x01"',
    "NO_VALUE": "a/b;c=",
    "DUPLICATE_PARAMETER": "a/b;c=1;C=2",
    "WEIGHT": "a/b;q=2",
}
# The reasons whose element can only end a field: a quoted string never closed runs to the end,
# and whitespace before a comma is the list's.
LAST_ONLY = frozenset({"UNCLOSED_QUOTE", "TRAILING_WHITESPACE"})


def accept_lists(w: Writer) -> None:
    f = "accept-lists"
    w.family(
        f,
        "Accept fields, RFC 9110 section 12.5.1: its examples and a browser's, empty fields and"
        " elements, whitespace beside commas and at either end, every ASCII character in each"
        " place of a list, each reason in a first, a middle and a last element, quoted values"
        " holding commas, quotes outside a value, characters beyond ASCII, and long lists, an"
        " index into the whole field.",
    )
    for text in [
        "audio/*; q=0.2, audio/basic",
        "text/plain; q=0.5, text/html, text/x-dvi; q=0.8, text/x-c",
        "text/*, text/plain, text/plain;format=flowed, */*",
        TABLE_5,
        "*/*;q=0",
        "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8",
        "application/json, text/plain, */*",
        "*/*",
        "text/html",
        "application/tson+json",
    ]:
        w.add(f, "rfc", ACCEPT, text)
    for text in ["", ",", ", ,", ",,,,", ",\t,", "a/b,", ",a/b", "a/b,,c/d", ",,a/b,,", ", a/b ,"]:
        w.add(f, "empty", ACCEPT, text)
    runs = ["", " ", "\t", "  ", " \t", "\t "]
    for before, after in itertools.product(runs, runs):
        w.add(f, "whitespace", ACCEPT, f"a/b{before},{after}c/d")
        w.add(f, "whitespace", ACCEPT, f"a/b;q=0.5{before},{after}*/*")
        w.add(f, "ends", ACCEPT, f"{before}a/b{after}")
        w.add(f, "ends", ACCEPT, f"{before},a/b,{after}")
        w.add(f, "ends", ACCEPT, f"{before}{after}")
        w.add(f, "ends", ACCEPT, f"{before}a/b;{after}")
    for text in [" a/b, c/d ", "a/b ;q=1", "a/b; q=1 , c/d", "a/b ; c=d, e/f", "a/b\t;\tq=1"]:
        w.add(f, "ends", ACCEPT, text)
    for c in ASCII:
        for group, text in [
            ("alone", c),
            ("before", f"{c}a/b, c/d"),
            ("after", f"a/b{c}, c/d"),
            ("element", f"a/b, {c}, c/d"),
            ("next", f"a/b,{c}c/d"),
            ("last", f"a/b, c/d{c}"),
            ("value", f"a/b;c={c}, d/e"),
            ("quoted", f'a/b;c="{c}", d/e'),
        ]:
            w.add(f, group, ACCEPT, text)
    for reason, bad in FAULTS.items():
        places = [("last", f"x/y, z/w, {bad}")]
        if reason not in LAST_ONLY:
            places += [("first", f"{bad}, z/w, v/u"), ("middle", f"x/y, {bad}, v/u")]
        for group, text in places:
            w.add(f, group, ACCEPT, text)
        w.add(f, "alone", ACCEPT, bad)
    for text in [
        'a/b;c="d,e", f/g',
        'a/b;c="d\\",e", f/g',
        'a/b;c="d\\\\", e/f',
        'a/b;c=",", d/e',
        'te"xt, a/b',
        '"a,b/c", d/e',
        '"a/b", c/d',
        'a/b;c=d"e,f", g/h',
        'a/b"c,d"/e',
        'a/"b,c"',
        'a/b, "c',
        'a/b;c="d, e/f',
        'a/b;c="d\\',
        'a/b;c="\x01,", d/e',
        'a/b;c="\\\x01", d/e',
        'a"/b, c/d',
        'a/b;"c"=d, e/f',
        'a/b;c="d"e, f/g',
        'a/b;q="0.5", c/d',
        'a/b;q="0,5", c/d',
    ]:
        w.add(f, "quotes", ACCEPT, text)
    for c in BEYOND:
        for text in [
            c,
            f"{c}, a/b",
            f"a/b, {c}",
            f"a/b, c{c}/d",
            f"a/b, c/d{c}",
            f"a/b, c/d;e={c}",
            f'a/b, c/d;e="{c}"',
            f"a/b;q=0.{c}",
        ]:
            w.add(f, "beyond-ascii", ACCEPT, text)
    for c in (SUPPLEMENTARY, "\u00e9"):
        for n in (127, 128):
            w.add(f, "wide-names", ACCEPT, f"a/b, {c * n}/plain")
            w.add(f, "wide-names", ACCEPT, f"a/b, text/{c * n}, c/d")
    for text in [
        "text/html;q=0.5;level=1",
        "text/html;level=1;q=0.5",
        "a/b;q=0.5;q=0.5",
        "a/b;q=1, a/b;q=0",
        "a/b;Q=0.5",
        "a/b;q=0,5",
        "a/b;q=0, c/d;q=0.001",
        "a/b;charset=UTF-8, a/b;CHARSET=utf-8",
    ]:
        w.add(f, "weights", ACCEPT, text)
    for n in (2, 20, 60):
        w.add(f, "long", ACCEPT, ", ".join(f"t{i}/s{i};q=0.{i % 10}" for i in range(n)))
    for fmt in (ACCEPT, RANGE):
        for text in EDGES:
            w.add(f, "edges", fmt, text)
    w.add(f, "long", ACCEPT, "a/b" + "," * 1000)
    w.add(f, "long", ACCEPT, "," * 500 + "a/b" + ", " * 200 + "c/d")


# Each reason at the first index it can have, and at a text's last character or its end.
EDGES = [
    "",
    "x",
    "/b",
    "/",
    "@/b",
    "a/",
    "a/@",
    "a/b ",
    "a/b x",
    "a/b;=",
    "a/b;c",
    'a/b;c="',
    'a/b;c="\\',
    'a/b;c="\x01',
    "a/b;c=",
    "a/b;c=d;c=e",
    "a/b;q=x",
    "a/b, x",
    "a/b,/",
    "*/* x",
    "*/*;q=x",
]


# RFC 9110 section 12.5.1's field of Table 5.
TABLE_5 = (
    "text/*;q=0.3, text/plain;q=0.7, text/plain;format=flowed, text/plain;format=fixed;q=0.4,"
    " */*;q=0.5"
)


# The parts of one element that can hold a fault: its head, the type and the subtype, and then
# parameters, each a ';' and a piece. Each piece with its fault, or none.
HEADS = {
    None: "a/b",
    "NO_SLASH": "ab",
    "TYPE_LENGTH": "/b",
    "TYPE_CHARACTER": "a@/b",
    "SUBTYPE_LENGTH": "a/",
    "SUBTYPE_CHARACTER": "a/b@",
}
# Two faults in the head: of the type and of the subtype.
HEAD_PAIRS = {
    ("TYPE_LENGTH", "SUBTYPE_LENGTH"): "/",
    ("TYPE_LENGTH", "SUBTYPE_CHARACTER"): "/@",
    ("TYPE_CHARACTER", "SUBTYPE_LENGTH"): "a@/",
    ("TYPE_CHARACTER", "SUBTYPE_CHARACTER"): "a@/b@",
}
PIECES = {
    "SEPARATOR": 'c="d"e',
    "PARAMETER_NAME": "c",
    "UNCLOSED_QUOTE": 'c="d',
    "QUOTED_PAIR": 'c="\\\x01"',
    "QUOTED_CHARACTER": 'c="\x01"',
    "NO_VALUE": "c=",
    "DUPLICATE_PARAMETER": "d=1;D=2",
    "WEIGHT": "q=2",
    "TRAILING_WHITESPACE": "e=f ",
}


def first_fault(w: Writer) -> None:
    f = "accept-first-fault"
    w.family(
        f,
        "Accept fields of two faults, refused for the one the README judges first: every ordered"
        " pair of reasons in two elements, but where the first is one only a field's last element"
        " can hold, and in one element every pair its head and its parameters can hold, a weight's"
        " beside each fault of a later parameter.",
    )
    for a, b in itertools.product(REASONS, repeat=2):
        if a in LAST_ONLY:
            continue
        w.add(f, "elements", ACCEPT, f"{FAULTS[a]}, {FAULTS[b]}")
    for head in HEAD_PAIRS.values():
        w.add(f, "head", ACCEPT, head)
    for head, piece in itertools.product(HEADS, PIECES):
        if head is not None:
            text = f"{HEADS[head]};{PIECES[piece]}"
            w.add(f, "head-parameter", ACCEPT, text)
    for a, b in itertools.product(PIECES, repeat=2):
        if a in LAST_ONLY:
            continue
        piece_b = PIECES[b].replace("d=1;D=2", "g=1;G=2") if a == b else PIECES[b]
        if a == "WEIGHT" and b == "WEIGHT":
            piece_b = "q=3"
        text = f"a/b;{PIECES[a]};{piece_b}"
        w.add(f, "parameters", ACCEPT, text)


# The nine shapes of a range that match text/plain;a=1;b=2: each kind with no, one and two of its
# parameters.
SHAPES = [
    f"{head}{params}"
    for head in ("*/*", "text/*", "text/plain")
    for params in ("", ";a=1", ";a=1;b=2")
]


def weighed(w: Writer) -> None:
    f = "accept-weights"
    w.family(
        f,
        "The weight an Accept gives a media type, RFC 9110 section 12.5.1: its examples, Table 5"
        " as its verified erratum 7138 corrects it, every ordered pair of the nine shapes of range"
        " that match one media type, parameters matched in every order and case, quoted and"
        " folded, a media type no range matches, a weight of 0, and the empty field.",
    )
    for accept, media in [
        ("audio/*; q=0.2, audio/basic", ["audio/basic", "audio/ogg", "text/plain", "AUDIO/BASIC"]),
        (
            "text/plain; q=0.5, text/html, text/x-dvi; q=0.8, text/x-c",
            [
                "text/html",
                "text/x-c",
                "text/x-dvi",
                "text/plain",
                "image/png",
                "text/plain;charset=utf-8",
            ],
        ),
        (
            "text/*, text/plain, text/plain;format=flowed, */*",
            ["text/plain;format=flowed", "text/plain", "text/html", "image/jpeg"],
        ),
    ]:
        for m in media:
            w.weight(f, "rfc", accept, m)
    for m in [
        "text/plain;format=flowed",
        "text/plain",
        "text/html",
        "image/jpeg",
        "text/plain;format=fixed",
        "text/html;level=3",
    ]:
        w.weight(f, "table-5", TABLE_5, m)
    for (i, a), (j, b) in itertools.product(enumerate(SHAPES), repeat=2):
        second = f"0.{j + 1}" if a != b else "0.05"
        w.weight(f, "precedence", f"{a};q=0.{i + 1}, {b};q={second}", "text/plain;a=1;b=2")
    for shape in SHAPES:
        for m in [
            "text/plain;a=1;b=2",
            "text/plain;b=2;a=1",
            "text/plain;a=1",
            "text/plain",
            "text/html;a=1;b=2",
            "image/png;a=1;b=2",
            "text/plain;a=1;b=2;c=3",
        ]:
            w.weight(f, "shape", f"{shape};q=0.5", m)
    # Parameters in every order and case, in the range and in the media type.
    for names in itertools.permutations(["a=1", "b=2"]):
        for spell in (fields.lower, fields.upper):
            range_ = "text/plain;" + ";".join(map(spell, names))
            media = [
                "text/plain;" + ";".join(map(s, m))
                for m in itertools.permutations(["a=1", "b=2"])
                for s in (fields.lower, fields.upper)
            ]
            for m in [*media, "text/plain;b=2;a=1;c=3", "text/plain;A=1"]:
                w.weight(f, "order", f"{range_};q=0.5, */*;q=0.1", m)
    for range_, m in [
        ('text/plain;a="1"', "text/plain;a=1"),
        ("text/plain;a=1", 'text/plain;a="1"'),
        ("text/plain;a=x", "text/plain;a=X"),
        ("text/plain;a=X", "text/plain;a=x"),
        ("text/plain;charset=UTF-8", "text/plain;charset=utf-8"),
        ("text/plain;charset=utf-8", 'text/plain;Charset="UTF-8"'),
        ('text/plain;a="b c"', 'text/plain;a="b c"'),
        ('text/plain;a="b\\"c"', 'text/plain;a="b\\"c"'),
        ("TEXT/PLAIN", "text/plain"),
        ("text/plain", "TEXT/Plain"),
        ("text/*", "TEXT/plain"),
        ("text/plain;a=1", "text/plain;a=11"),
        ("text/plain;a=", "text/plain"),
        ("text/plain;q=0.5", "text/plain;q=0.5"),
        ("text/plain", "text/plain;q=0.5"),
        ("text/plain;a=1", "text/plain;b=1"),
    ]:
        for accept in (f"{range_};q=0.5, */*;q=0.1", f"{range_};q=0.5", range_):
            if STRICT.accept_value(accept) is not None:
                w.weight(f, "matched", accept, m)
    for accept, m in [
        ("text/html", "image/png"),
        ("text/*", "image/png"),
        ("text/html;q=0", "text/html"),
        ("*/*, text/html;q=0", "text/html"),
        ("*/*;q=0, text/html", "text/plain"),
        ("text/html;q=0, text/*", "text/html"),
        ("text/*;q=0, text/html;q=0.001", "text/html"),
        ("*/*;q=1.000", "a/b"),
        ("*/*;q=0.000", "a/b"),
        ("a/b, a/b;q=0", "a/b"),
        ("a/b;q=0, a/b", "a/b"),
        ("a/b;q=0.5, a/b;q=0.8", "a/b"),
        ("a/b;q=0.8, a/b;q=0.5", "a/b"),
        ("a/*;q=0.5, a/*;q=0.8", "a/b"),
        ("*/*;q=0.8, */*;q=0.5", "a/b"),
        ("a/b;c=1;q=0.5, a/b;d=2;q=0.8", "a/b;c=1;d=2"),
        ("a/b;c=1;q=0.8, a/b;d=2;q=0.5", "a/b;c=1;d=2"),
        ("a/b;c=1;q=0.5, a/b;c=1;d=2;q=0.8", "a/b;c=1;d=2"),
        ("a/b;c=1;d=2;q=0.5, a/b;c=1;q=0.8", "a/b;c=1;d=2"),
        ("a/*;c=1;q=0.5, a/b;q=0.8", "a/b;c=1"),
        ("*/*;c=1;q=0.5, a/*;q=0.8", "a/b;c=1"),
        ("a/b;c=1;q=0.3, a/b;q=0.6", "a/b;c=1;d=2"),
        ("a/b;q=0.6, a/b;c=1;q=0.3", "a/b;c=1;d=2"),
        ("a/b, c/d", "c/d"),
        ("a/b,,c/d;q=0.2", "c/d"),
        (",", "a/b"),
        ("", "a/b"),
        (", ,", "a/b"),
        ("a/b", "a/b;c=1"),
        ("A/B", "a/b"),
        ("a/b;q=0.5, */*", "a/b"),
        ("a/b;level=1;q=0.5, a/b;level=1;q=0.7", "a/b;level=1"),
    ]:
        w.weight(f, "forms", accept, m)


def points(n: int, character: str = "") -> str:
    """A text of ``n`` code points: an Accept, or with ``character`` one ended by as many of it as
    fit, up to 300, which no Accept holds."""
    wide = character * min(300, n - 4)
    return ("a/b;c=" + "d" * n)[: n - len(wide)] + wide


def length_limit(w: Writer) -> None:
    f = LENGTH_FAMILY
    w.family(
        f,
        "Accept fields and media ranges at the length limit and past it in code points, by default,"
        " set lower, set higher and to its upper bound, and below and at a least length, in ASCII"
        " and beyond it; lengths that admit nothing; values written under the same lengths, a"
        " weight and the joins counted; and values read whose canonical text a length the read"
        " kept refuses.",
    )
    for fmt in (ACCEPT, RANGE):
        for n in (MAX_LENGTH, MAX_LENGTH + 1):
            for character in ("", "\u00e9", "\u20ac", SUPPLEMENTARY):
                w.add(f, "default", fmt, points(n, character))
            texts = [
                "a/b;" + " " * (n - 7) + "c=d",
                "a/b" + ";" * (n - 3),
                'a/b;c="' + "d" * (n - 7),
                points(n - 1) + "\ud800",
            ]
            if fmt == ACCEPT:
                texts += [
                    "a/b," * ((n - 3) // 4) + "c/d" + "e" * ((n - 3) % 4),
                    "a/b" + "," * (n - 6) + "c/d",
                ]
            if n > MAX_LENGTH:
                # Malformed as well, and refused for its length first.
                texts += ["a" * n, "*/" + "*" * (n - 2), "a/b" + " " * (n - 3), " " * n]
            for text in texts:
                w.add(f, "default", fmt, text)
        for n in (UPPER, UPPER + 1):
            for character in ("", SUPPLEMENTARY):
                w.add(f, "upper-bound", fmt, points(n, character), {"max_length": UPPER})
        for n in (12, 13, 14):
            for character in ("", "\u00e9", SUPPLEMENTARY, "\udc00"):
                w.add(f, "set", fmt, points(n, character), {"min_length": 13, "max_length": 13})
        for options, n in [
            ({"min_length": 13}, 12),
            ({"min_length": 13}, 13),
            ({"max_length": 13}, 14),
            ({"max_length": MAX_LENGTH + 1}, MAX_LENGTH + 1),
            ({"min_length": MAX_LENGTH}, MAX_LENGTH),
            ({"min_length": UPPER, "max_length": UPPER}, UPPER - 1),
        ]:
            w.add(f, "set", fmt, points(n), options)
        for options, text in [
            ({"min_length": 3, "max_length": 3}, "a/b"),
            ({"max_length": 2}, "a/b"),
            ({"min_length": 1}, ""),
        ]:
            w.add(f, "shortest", fmt, text, options)
        # The length is judged before the text: a text of any fault is refused for its length.
        for text in ["a/b;c=dd", "a/b;c=d", "a/b;c=", "ab", "a/b, c/d;q=x"]:
            w.add(f, "first", fmt, text, {"min_length": 3, "max_length": 7})
        for options in [
            {"min_length": -1},
            {"max_length": -1},
            {"max_length": 0},
            {"min_length": 0, "max_length": 0},
            {"max_length": UPPER + 1},
            {"min_length": 3, "max_length": 2},
            {"min_length": MAX_LENGTH + 1},
            {"min_length": UPPER + 1, "max_length": UPPER + 1},
        ]:
            w.refused(f, "refused", fmt, options)
    # A write is held to the lengths a read is: the text it would write, its weights and the
    # ", " between its ranges counted, refused with that count.
    for fmt in (ACCEPT, RANGE):
        for n in (MAX_LENGTH, MAX_LENGTH + 1):
            for text in written_texts(fmt, n):
                w.write(f, "write-default", fmt, text)
        for n in (UPPER, UPPER + 1):
            for text in written_texts(fmt, n):
                w.write(f, "write-upper-bound", fmt, text, {"max_length": UPPER})
        for n in (UPPER - 1, UPPER):
            w.write(
                f, "write-upper-bound", fmt, points(n), {"min_length": UPPER, "max_length": UPPER}
            )
        for n in (12, 13, 14):
            for text in written_texts(fmt, n):
                w.write(f, "write-set", fmt, text, {"min_length": 13, "max_length": 13})
        for options, n in [
            ({"min_length": 13}, 12),
            ({"min_length": 13}, 13),
            ({"max_length": 13}, 13),
            ({"max_length": 13}, 14),
            ({"max_length": MAX_LENGTH + 1}, MAX_LENGTH + 1),
            ({"max_length": MAX_LENGTH + 1}, MAX_LENGTH + 2),
            ({"min_length": MAX_LENGTH}, MAX_LENGTH - 1),
            ({"min_length": MAX_LENGTH}, MAX_LENGTH),
        ]:
            for text in written_texts(fmt, n)[:2]:
                w.write(f, "write-set", fmt, text, options)
        # A weight is counted as it is written: ;q= and its fewest digits, and nothing where it is
        # 1; between two ranges, ", ".
        texts = ["*/*", "a/b;q=0.5", "a/b;q=0", "a/b;q=0.001", "a/b;q=1", "a/b;q=0.120"]
        if fmt == ACCEPT:
            texts += ["a/b,c/d", "a/b,c/d;q=0.5", ""]
        for text in texts:
            n = len(written_of(fmt, derive(fmt, text)))
            for options in [
                {"max_length": max(n, 1)},
                {"max_length": n - 1},
                {"min_length": n + 1},
            ]:
                if builds(options):
                    w.write(f, "write-shortest", fmt, text, options)
        # A value read is written in its canonical text, which may be shorter than the text read, or
        # of an Accept longer, by the ", " between its ranges: a length the read keeps refuses the
        # write, the contract's spelling out of bounds.
        spellings = [
            ("a/b;q=0.500", "min_length", (9, 10, 11)),
            ("a/b ; q=1", "min_length", (3, 4)),
        ]
        if fmt == ACCEPT:
            spellings += [
                ("a/b,c/d", "max_length", (7, 8)),
                ("a/b;q=0.500,c/d", "min_length", (14, 15)),
            ]
        for text, option, figures in spellings:
            for n in figures:
                w.add(f, "spelling", fmt, text, {option: n})


def written_texts(fmt: str, n: int) -> list[str]:
    """Texts whose values are written in ``n`` code points: a range with a long value, and one of a
    weight; of an Accept, besides, ranges of five code points each, ", " between them, and a
    weighted range last."""
    weighted = "a/b;c=" + "d" * (n - 12) if n > 12 else "a/" + "b" * (n - 8)
    out = [points(n), weighted + ";q=0.5"]
    if fmt == ACCEPT:
        ranges = (n - 9) // 5
        out.append("a/b, " * ranges + "c/" + "d" * (n - 8 - 5 * ranges) + ";q=0.5")
    for text in out:
        written = derive(fmt, text)
        if written is None or len(written_of(fmt, written)) != n:
            raise SystemExit(f"{fmt} {text[:40]!r}: not written in {n} code points")
    return out


def canonical_text(w: Writer) -> None:
    f = TEXT_FAMILY
    w.family(
        f,
        "Spellings of one Accept written as the one canonical text: each range as a media type is"
        " written, then ';q=' and its weight in the fewest digits where it is not 1, the ranges"
        " joined by ', '; and ranges and fields written from a value.",
    )
    for text in [
        "TEXT/HTML",
        "Text/*",
        "*/*",
        "text/html;q=1",
        "text/html;q=1.000",
        "text/html;Q=0.500",
        "text/html;q=0",
        "text/html;q=0.",
        "text/html;q=0.000",
        "*/*;q=0.001",
        "text/*;q=0.010",
        "text/*;q=0.1",
        "text/*;q=0.12",
        "text/*;q=0.123",
        "a/b;y=1;x=2;q=0.3",
        "a/b ; c=d",
        'a/b;c="d"',
        'a/b;c="d e"',
        'a/b;c="d\\e"',
        'a/b;c="d\\"e"',
        'a/b;c="d\\\\e"',
        'a/b;c=""',
        "a/b,c/d",
        "a/b , c/d",
        "a/b,,c/d",
        ",a/b",
        "a/b,",
        "a/b;charset=UTF-8",
        'a/b;Charset="UTF-8"',
        "a/b;C=X",
        "a/b;",
        "a/b;;c=d;",
        "a/b;z=1;B=2;a=3;A1=4;x_=5;y0=7",
        'a/b;c="(x)";d="x,y";e="x;y"',
        "audio/*; q=0.2, audio/basic",
        "text/plain; q=0.5, text/html, text/x-dvi; q=0.8, text/x-c",
        "text/*, text/plain, text/plain;format=flowed, */*",
        TABLE_5,
        "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "a/b, a/b",
        "a/b;q=0.5, a/b;q=0.5",
    ]:
        w.add(f, "spelling", TEXT, text)
    # Values written, each with no option: a range alone and an Accept of its ranges, the weight in
    # the fewest digits, and nothing where it is 1.
    for text in ["*/*", "text/*;q=0.5", "a/b;q=0", "a/b;q=0.001", "a/b;q=0.01", "a/b;q=0.1",
                 "a/b;q=0.12", "a/b;q=0.123", "a/b;q=0.999", "a/b;q=1", "text/html;level=1;q=0.3",
                 'a/b;c="d e";q=0.7', 'a/b;c="\\"";d=e', "a/b;charset=utf-8;q=0.25"]:  # fmt: skip
        w.write(f, "value", RANGE, text)
    for text in ["", "a/b", "a/b, c/d;q=0.5, */*;q=0.1", "a/b, a/b", "text/*;q=0, */*;q=0.001",
                 TABLE_5]:  # fmt: skip
        w.write(f, "value", ACCEPT, text)


def sampled(w: Writer) -> None:
    f = "accept-sampled"
    w.family(
        f,
        "Accept fields drawn at random from ranges, stars, commas, whitespace, parameters, weights,"
        " quotes, backslashes, controls and characters beyond ASCII, seeded so that every run draws"
        " the same.",
    )
    rng = random.Random(12_5_1)
    pieces = [
        "a/b",
        "*/*",
        "text/*",
        "/",
        "*",
        ",",
        ", ",
        " ,",
        ";",
        "; ",
        "=",
        '"',
        "\\",
        "q=",
        "q=0.5",
        "q=1",
        "q=2",
        "Q=0",
        "c=d",
        '"x,y"',
        " ",
        "\t",
        "\x01",
        "\u00e9",
        SUPPLEMENTARY,
        "x",
        "-",
        ".",
        "0",
        "9",
    ]
    for _ in range(300):
        text = "".join(rng.choice(pieces) for _ in range(rng.randrange(1, 9)))
        w.add(f, "drawn", ACCEPT, text)


# Which cases rest on each choice


def subject(case: dict) -> str | None:
    if "input" in case:
        return lc.as_text(case["input"])
    return None


def accepts_of(case: dict) -> str | None:
    """The Accept a case asks of, read or weighed."""
    if case["format"] in (ACCEPT, TEXT):
        return lc.as_text(case["input"])
    if case["format"] == WEIGHT:
        return lc.as_text(case["value"]["accept"])
    return None


def derive(fmt: str, text: str, grammar: Grammar = STRICT, **modes):
    if fmt == RANGE:
        modes.pop("once", None)
        return grammar.range_value(text, **modes)
    return grammar.accept_value(text, **modes)


def scanned(fmt: str, text: str, **flags):
    if fmt == RANGE:
        flags.pop("after_equals", None)
        flags.pop("last_first", None)
        flags.pop("once", None)
        return scan_range(text, 0, len(text), **flags)
    return scan_accept(text, **flags)


def malformed_list(text: str) -> bool:
    """Whether the list rule's answer for ``text`` is choice 17's and not RFC 9110's: a text that is
    no field value, or one whose quote opens no closed quoted string, or opens one inside a token,
    neither at an element's start nor after '='."""
    if fields.STRICT.derive("field-value", text) is None:
        return True
    i = 0
    while i < len(text):
        if text[i] != '"':
            i += 1
            continue
        before = text[:i].rstrip(" \t")
        if before and before[-1] not in ",=":
            return True
        m = fields.STRICT.quoted.match(text, i)
        if not m:
            return True
        i = m.end()
    return False


def rests(case: dict) -> set[str]:
    """The choices on which a case's answer rests: made the other way, the answer moves."""
    fmt, found = case["format"], set()
    if fmt == LIST:
        return {"list-shape"} if malformed_list(lc.as_text(case["input"])) else set()
    if fmt == RANGE:
        found.add("range-alone")
    if fmt != WEIGHT and ("input" not in case or "constraint" in case.get("refused", {})):
        return found
    accept = accepts_of(case)
    if accept is not None:
        if accept[:1] in (" ", "\t") or accept[-1:] in (" ", "\t"):
            found.add("field-whitespace")
        if not scan_list(accept):
            found.add("empty-field")
    if fmt == WEIGHT:
        media = lc.as_text(case["value"]["media_type"])
        base = derive_weight(accept, media)
        if any(derive_weight(accept, media, weight=m) != base for m in WEIGHT_MODES[1:]):
            found.add("q-anywhere")
        others = [
            {"tie": "higher"},
            {"tie": "lower"},
            {"count": False},
            {"exact": True},
            {"caseless": True},
        ]
        if any(derive_weight(accept, media, **o) != base for o in others):
            found.add("precedence")
        if derive_weight(accept, media, once=True) != base:
            found.add("repeated-range")
        return found
    text = subject(case)
    if fmt == TEXT:
        fmt = ACCEPT
    base, scan = derive(fmt, text), scanned(fmt, text)
    for mode in WEIGHT_MODES[1:]:
        if derive(fmt, text, weight=mode) != base or scanned(fmt, text, weight=mode) != scan:
            found.add("q-anywhere")
    if derive(fmt, text, TOKEN_NAMES) != base or scanned(fmt, text, names="token") != scan:
        found.add("range-names")
    if scan[0] == "refused" and scan[1] == "WEIGHT":
        found.add("weight-index")
    if scan[0] == "refused" and scan[1] == "NO_SLASH":
        found.add("order")
    if scanned(fmt, text, in_place=True) != scan:
        found.add("order")
    if fmt == ACCEPT:
        if scanned(fmt, text, last_first=True) != scan:
            found.add("order")
        if scanned(fmt, text, after_equals=True) != scan:
            found.add("list-shape")
        if derive(fmt, text, once=True) != base or scanned(fmt, text, once=True) != scan:
            found.add("repeated-range")
    if (derive(fmt, text, RESTRICTED_PARAMETERS) is None) != (base is None):
        found.add("parameter-name")
    if (derive(fmt, text, repeated=True) is None) != (base is None):
        found.add("repeated-name")
    if base is not None and derive(fmt, text, folded=False) != base and case["format"] != TEXT:
        found.add("folded")
    return found


# The rows of the README's table of choices that the Java pull request's choices make, in order.
ROWS = (
    "q-anywhere",
    "weight-index",
    "field-whitespace",
    "empty-field",
    "precedence",
    "range-names",
    "order",
    "range-alone",
    "list-shape",
    "repeated-range",
)
# The rows of the media type's choices that the cases of Accept meet as well.
SHARED = ("parameter-name", "repeated-name", "folded")


def choices(suite: list[lc.Family]) -> dict[str, list[str]]:
    """The ids of the cases of Accept outside the ``choice-`` families that rest on each row."""
    found: dict[str, list[str]] = {name: [] for name in (*SHARED, *ROWS)}
    for family in suite:
        if family.name.startswith("choice-"):
            continue
        for case in family.cases:
            if case["format"] not in FORMATS:
                continue
            for name in rests(case):
                found[name].append(case["id"])
    return found


# What the families hold, held to what the README says of them.

# The first index each reason can have, and whether it can stand at a text's last character or at
# its end: a fault of a name of the type stands before a slash, and a repeated name before '='.
EARLIEST = {
    "NO_SLASH": (0, True),
    "TYPE_LENGTH": (0, True),
    "TYPE_CHARACTER": (0, False),
    "SUBTYPE_LENGTH": (2, True),
    "SUBTYPE_CHARACTER": (2, True),
    "TRAILING_WHITESPACE": (3, True),
    "SEPARATOR": (4, True),
    "PARAMETER_NAME": (4, True),
    "UNCLOSED_QUOTE": (6, True),
    "QUOTED_PAIR": (7, True),
    "QUOTED_CHARACTER": (7, True),
    "NO_VALUE": (6, True),
    "DUPLICATE_PARAMETER": (8, False),
    "WEIGHT": (6, True),
}
BOUNDARIES = (0x00, 0x09, 0x1F, 0x20, 0x21, 0x7E, 0x7F, 0x80, 0xFF, 0x100)


def coverage(found: list[lc.Family]) -> None:
    gaps = []
    texts: dict[str, set[tuple[int, ...]]] = {fmt: set() for fmt in (LIST, RANGE, ACCEPT)}
    at: dict[tuple[str, str], set[str]] = {}
    element_places: dict[str, set[str]] = {}
    weighed_pairs: set[tuple[str, str]] = set()
    weighed: set[tuple[str, str]] = set()
    answers: dict[tuple[int, ...], dict] = {}
    for family in found:
        for case in family.cases:
            fmt = case["format"]
            if fmt in texts and "input" in case:
                cps = lc.code_points(case["input"])
                texts[fmt].add(tuple(cps))
                if fmt == ACCEPT:
                    answers[tuple(cps)] = case.get("refused", {})
                refused = case.get("refused", {})
                if "index" in refused:
                    marks = at.setdefault((fmt, refused["reason"]), set())
                    index = refused["index"]
                    marks.add("earliest" if index == EARLIEST[refused["reason"]][0] else "")
                    marks.add("last" if index >= len(cps) - 1 else "")
                    if fmt == ACCEPT:
                        spans = scan_list(lc.as_text(case["input"]))
                        ordinal = [n for n, (a, b) in enumerate(spans) if a <= index <= b]
                        if len(spans) == 3 and ordinal:
                            place = ("first", "middle", "last")[ordinal[0]]
                            element_places.setdefault(refused["reason"], set()).add(place)
            if fmt == WEIGHT:
                accept = lc.as_text(case["value"]["accept"])
                weighed.add((accept, lc.as_text(case["value"]["media_type"])))
                if case["value"]["media_type"] == "text/plain;a=1;b=2":
                    shapes = [s.rsplit(";q=", 1)[0] for s in accept.split(", ")]
                    if len(shapes) == 2 and all(s in SHAPES for s in shapes):
                        weighed_pairs.add(tuple(shapes))
    for fmt in (RANGE, ACCEPT):
        for reason in REASONS:
            marks = at.get((fmt, reason), set())
            if "earliest" not in marks:
                gaps.append(f"{fmt}: {reason} at its first index")
            if EARLIEST[reason][1] and "last" not in marks:
                gaps.append(f"{fmt}: {reason} at a text's last character or its end")
    for reason in REASONS:
        wanted = {"last"} if reason in LAST_ONLY else {"first", "middle", "last"}
        missing = wanted - element_places.get(reason, set())
        if missing:
            gaps.append(f"accept: {reason} in a {sorted(missing)} element of three")
    # Every ordered pair of faults in two elements, refused for the first.
    for a, b in itertools.product(REASONS, repeat=2):
        if a not in LAST_ONLY:
            got = answers.get(tuple(map(ord, f"{FAULTS[a]}, {FAULTS[b]}")), {}).get("reason")
            if got != a:
                gaps.append(f"accept: {a} before {b}, refused for {a}")
    # A range's parameters in every order and case, against a media type's in every order and case.
    for names in itertools.permutations(["a=1", "b=2"]):
        for spell in (fields.lower, fields.upper):
            range_ = "text/plain;" + ";".join(map(spell, names)) + ";q=0.5, */*;q=0.1"
            for media in itertools.permutations(["a=1", "b=2"]):
                for spell_media in (fields.lower, fields.upper):
                    if (range_, "text/plain;" + ";".join(map(spell_media, media))) not in weighed:
                        gaps.append(f"accept-weight: {range_!r} of {media}")
    # An element of a list after a character beyond the Basic Multilingual Plane.
    if not any(
        any(c > 0xFFFF for c in t[:a])
        for t in texts[LIST]
        for a, _ in scan_list("".join(map(chr, t)))
    ):
        gaps.append(
            "list-elements: an element after a character beyond the Basic Multilingual Plane"
        )
    for a, b in itertools.product(SHAPES, repeat=2):
        if (a, b) not in weighed_pairs:
            gaps.append(f"accept-weight: {a} before {b}")
    for n in range(6):
        for chars in itertools.product(QVALUE_ALPHABET, repeat=n):
            if tuple(map(ord, "a/b;q=" + "".join(chars))) not in texts[ACCEPT]:
                gaps.append(f"accept: the weight {''.join(chars)!r}")
    for fmt, seen in texts.items():
        held = {c for cps in seen for c in cps}
        missing = [hex(c) for c in BOUNDARIES if c not in held]
        missing += [
            repr(t) for c in ASCII for t in places(fmt, c) if tuple(map(ord, t)) not in seen
        ]
        if not any(c > 0xFFFF for c in held):
            missing.append("a character beyond the Basic Multilingual Plane")
        if not any(0xD800 <= c <= 0xDFFF for c in held):
            missing.append("a lone surrogate")
        if () not in seen:
            missing.append("the empty text")
        if missing:
            gaps.append(f"{fmt}: {missing[:5]}")
    # A name of 127 characters beyond the Basic Multilingual Plane, and of 128, of each format.
    for fmt in (RANGE, ACCEPT):
        for n in (127, 128):
            if not any(
                tuple([0x1F600] * n) == t[i : i + n]
                for t in texts[fmt]
                for i in range(len(t) - n + 1)
            ):
                gaps.append(f"{fmt}: a name of {n} characters beyond the Basic Multilingual Plane")
    gaps += length_gaps(found)
    if gaps:
        raise SystemExit("the families of Accept hold no case of " + "; ".join(gaps[:40]))


def length_gaps(found: list[lc.Family]) -> list[str]:
    """What the length family must hold, of each format read: each bound asked at its figure and
    one past it, by default, at the upper bound, set lower and set as a least length; a length
    counted in code points beyond U+FFFF; and each way options make no parser."""
    asked: dict[str, set] = {fmt: set() for fmt in READS}
    wrote: dict[str, set] = {fmt: set() for fmt in READS}
    refused: dict[str, list[dict]] = {fmt: [] for fmt in READS}
    for family in found:
        if family.name != LENGTH_FAMILY:
            continue
        for case in family.cases:
            fmt, options = case["format"], case.get("options", {})
            if case.get("refused") == {"options": True}:
                refused[fmt].append(options)
                continue
            if "value" in case:
                written = case.get("written", "")
                n = case["refused"]["count"] if "refused" in case else len(written)
                weighted = any(r["weight"] != 1000 for r in ranges_of(fmt, case["value"]))
                wrote[fmt].add((tuple(sorted(options.items())), n, "refused" in case, weighted))
                continue
            cps = lc.code_points(case["input"])
            broken = case.get("refused", {}).get("constraint")
            wide = any(c > 0xFFFF for c in cps)
            asked[fmt].add((tuple(sorted(options.items())), len(cps), broken, wide))
    gaps = []
    for fmt in READS:
        held = asked[fmt]

        def at(options, n, broken, wide=None, held=held):
            return any(
                o == tuple(sorted(options.items())) and k == n and b == broken
                and (wide is None or w == wide)
                for o, k, b, w in held
            )  # fmt: skip

        for options, n in [({}, MAX_LENGTH), ({"max_length": UPPER}, UPPER)]:
            if not at(options, n, None) or not at(options, n + 1, "max_length"):
                gaps.append(f"{fmt}: max_length {n} at its figure and past it, {options}")
        lower = {(k, b) for o, k, b, _ in held if dict(o).get("max_length") == 13}
        if (13, None) not in lower or (14, "max_length") not in lower:
            gaps.append(f"{fmt}: a max_length set to 13, at its figure and past it")
        for options, n in [({}, MAX_LENGTH), ({}, MAX_LENGTH + 1)]:
            if not at(options, n, None if n == MAX_LENGTH else "max_length", wide=True):
                gaps.append(f"{fmt}: {n} code points beyond U+FFFF by default")
        if not at({"min_length": 13}, 12, "min_length") or not at({"min_length": 13}, 13, None):
            gaps.append(f"{fmt}: min_length 13 at its figure and below it")
        ways = {
            "a negative min_length": lambda o: o.get("min_length", 0) < 0,
            "a max_length of 0": lambda o: o.get("max_length") == 0,
            "a negative max_length": lambda o: o.get("max_length", 1) < 0,
            "a max_length past the upper bound": lambda o: o.get("max_length", 0) > UPPER,
            "a min_length past max_length": lambda o: (
                o.get("min_length", 0) > o.get("max_length", MAX_LENGTH)
            ),
        }
        for way, test in ways.items():
            if not any(test(o) for o in refused[fmt]):
                gaps.append(f"{fmt}: options refused for {way}")
        # A write: each bound at its figure and one past it, of a weighted range among them.
        for options, n, past in [
            ({}, MAX_LENGTH, MAX_LENGTH + 1),
            ({"max_length": UPPER}, UPPER, UPPER + 1),
            ({"min_length": 13, "max_length": 13}, 13, 14),
            ({"min_length": 13, "max_length": 13}, 13, 12),
            ({"min_length": 13}, 13, 12),
            ({"max_length": 13}, 13, 14),
        ]:
            key = tuple(sorted(options.items()))
            for weighted in (False, True):
                if (key, n, False, weighted) not in wrote[fmt] or (
                    key,
                    past,
                    True,
                    weighted,
                ) not in wrote[fmt]:
                    gaps.append(f"{fmt}: a write at {n} and at {past}, {options}, {weighted}")
    return gaps


def ranges_of(fmt: str, value) -> list[dict]:
    return [value] if fmt == RANGE else value


def places(fmt: str, c: str) -> list[str]:
    """The texts each ASCII character is asked in, by the README."""
    if fmt == LIST:
        return [text for _, text in placed(c)]
    if fmt == RANGE:
        return [c, "a/b" + c, c + "a/b", "a/b;c=" + c, "a/b;q=0." + c]
    out = [
        c,
        f"{c}a/b, c/d",
        f"a/b{c}, c/d",
        f"a/b, {c}, c/d",
        f"a/b,{c}c/d",
        f"a/b, c/d{c}",
        f"a/b;c={c}, d/e",
        f'a/b;c="{c}", d/e',
        f"text/*;{c}a=b",
        f"text/*;a{c}=b",
        f"text/*;a={c}b",
        f"text/*;a=b{c}",
        f'text/*;a="x{c}y"',
        f'text/*;a="x\\{c}y"',
        "a/b;q=0." + c,
    ]
    if c != "/":
        out += [c + "ext/plain", "te" + c + "t/plain"]
    if c not in "; \t":
        out += ["text/" + c + "lain", "text/pl" + c + "in"]
    return out
