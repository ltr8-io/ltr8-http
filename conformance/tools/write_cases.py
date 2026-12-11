"""Writes the suite's families into ``../cases/`` and its disputed cases into ``../disputed/``.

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
only to a ``choice-`` family.

A length is counted in code points (the contract's rule). A text whose answer would differ if its
length were counted in UTF-16 units, as a Java or a JavaScript port counts it, is written to
``../disputed/`` rather than to the suite, with both answers.

``--check`` writes nothing, and exits 1 if a file differs from what this script would write.
"""

from __future__ import annotations

import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import ltr8cases as lc  # noqa: E402

MAX_NAME = 127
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


def grammar(obs_text: bool):
    obs = "\u0080-\U0010ffff" if obs_text else ""
    qdtext = rf"[\t \x21\x23-\x5b\x5d-\x7e{obs}]"
    pair = rf"\\[\t\x20-\x7e{obs}]"
    quoted = rf'"(?:{qdtext}|{pair})*"'
    parameter = rf"({TOKEN})=({TOKEN}|{quoted})"
    step = re.compile(rf"{OWS};{OWS}(?:{parameter})?", re.DOTALL)
    whole = re.compile(
        rf"({RESTRICTED_NAME})/({RESTRICTED_NAME})((?:{OWS};{OWS}(?:{parameter})?)*)", re.DOTALL
    )
    return whole, step


STRICT = grammar(obs_text=False)
RFC = grammar(obs_text=True)


def derive(text: str, rfc: bool = False):
    """The value the grammar reads ``text`` to, or None where it is no media type."""
    whole, step = RFC if rfc else STRICT
    m = whole.fullmatch(text)
    if not m:
        return None
    parameters: dict[str, str] = {}
    rest, at = m.group(3), 0
    while at < len(rest):
        s = step.match(rest, at)
        at = s.end()
        if s.group(1) is None:
            continue
        name, raw = s.group(1).lower(), s.group(2)
        if name in parameters:
            return None
        value = re.sub(r"\\(.)", r"\1", raw[1:-1], flags=re.DOTALL) if raw.startswith('"') else raw
        parameters[name] = value.lower() if name == "charset" else value
    value = {"type": m.group(1).lower(), "subtype": m.group(2).lower(), "parameters": parameters}
    if "+" in value["subtype"]:
        value["suffix"] = value["subtype"].rsplit("+", 1)[1]
    return value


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


def scan(units: list[str]):
    """``("accepted",)`` or ``("refused", reason, index)``, the index None where the reason names
    none. ``units`` are the text's code points, or its UTF-16 units to find a Java port's answer."""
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
    if not 1 <= slash <= MAX_NAME:
        return ("refused", "TYPE_LENGTH", 0)
    refused = name_refused(units, 0, slash)
    if refused >= 0:
        return ("refused", "TYPE_CHARACTER", refused)
    if not 1 <= sub_end - slash - 1 <= MAX_NAME:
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
        name_start = i
        while i < to and is_tchar(units[i]):
            i += 1
        if i == name_start or i == to or units[i] != "=":
            return ("refused", "PARAMETER_NAME", i)
        name = "".join(units[name_start:i]).lower()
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
                    if j + 1 >= to or not ("\t" == units[j + 1] or " " <= units[j + 1] <= "~"):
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


def utf16_units(text: str) -> list[str]:
    units = []
    for c in text:
        if ord(c) > 0xFFFF:
            v = ord(c) - 0x10000
            units += [chr(0xD800 + (v >> 10)), chr(0xDC00 + (v & 0x3FF))]
        else:
            units.append(c)
    return units


def code_point_index(text: str, unit_index: int) -> int:
    count = units = 0
    for c in text:
        if units >= unit_index:
            break
        units += 2 if ord(c) > 0xFFFF else 1
        count += 1
    return count


# The options, as the README states them.


def builds(options: dict) -> bool:
    for name in options.get("types", []):
        if scan_name(list(name))[0] != "accepted":
            return False
    for name in options.get("suffixes", []):
        if "+" in name or scan_name(list(name))[0] != "accepted":
            return False
    return True


def constraint(options: dict, value: dict) -> str | None:
    if options.get("allow_parameters") is False and value["parameters"]:
        return "allow_parameters"
    types = [t.lower() for t in options.get("types", [])]
    if types and value["type"] not in types:
        return "types"
    suffixes = [s.lower() for s in options.get("suffixes", [])]
    if suffixes and not any(value["subtype"] == s or value["subtype"].endswith("+" + s) for s in suffixes):
        return "suffixes"
    return None


# Cases


class Writer:
    """Collects the cases of the suite and the disputed ones, each answer computed as the module's
    docstring says."""

    def __init__(self):
        self.families: list[lc.Family] = []
        self.disputed: dict[str, list[dict]] = {}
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
        answer = scan(list(text))
        value = derive(text)
        if (answer[0] == "accepted") != (value is not None):
            raise SystemExit(f"{text!r}: the scan answers {answer}, the grammar {value!r}")
        differs = (derive(text, rfc=True) is None) != (value is None)
        if differs and not family.startswith("choice-"):
            raise SystemExit(f"{text!r}: RFC 9110 and the library differ, outside a choice- family")
        if not differs and family == "choice-obs-text":
            raise SystemExit(f"{text!r}: RFC 9110 and the library agree, in a choice- family")
        case = {"id": self.next_id(family, group), "format": "media-type"}
        if options:
            case["options"] = options
        case["input"] = text
        broken = constraint(options or {}, value) if value is not None else None
        if value is None:
            case["refused"] = refusal(answer)
        elif broken:
            case["refused"] = {"constraint": broken}
        else:
            case["accepted"] = value
            case["written"] = canonical(value)
            again = derive(case["written"])
            if again != value:
                raise SystemExit(f"{text!r}: the canonical text {case['written']!r} reads to {again!r}")
        other = scan(utf16_units(text))
        if other[0] == "refused" and other[2] is not None:
            other = (other[0], other[1], code_point_index(text, other[2]))
        self.place(cases, family, case, answer, other, text)
        return case

    def name(self, cases: list[dict], family: str, group: str, text: str) -> dict:
        answer = scan_name(list(text))
        if (answer[0] == "accepted") != bool(re.fullmatch(RESTRICTED_NAME, text, re.DOTALL)):
            raise SystemExit(f"{text!r}: the scan answers {answer}, the grammar the other")
        case = {"id": self.next_id(family, group), "format": "restricted-name", "input": text}
        if answer[0] == "accepted":
            case["accepted"] = True
        else:
            case["refused"] = refusal(answer)
        other = scan_name(utf16_units(text))
        if other[0] == "refused" and other[2] is not None:
            other = (other[0], other[1], code_point_index(text, other[2]))
        self.place(cases, family, case, answer, other, text)
        return case

    def place(self, cases, family, case, answer, other, text) -> None:
        if other == answer:
            cases.append(case)
            return
        said = other[1] + (f" at code point {other[2]}" if other[2] is not None else "")
        case["dispute"] = (
            f"The contract counts a name's length in code points, and the answer is the case's."
            f" Counted in UTF-16 units ({len(utf16_units(text))} in the text), as the Java module"
            f" counts it, the answer is {said}. RFC 6838 section 4.2 settles neither: a name is"
            " ASCII, and both answers refuse."
        )
        self.disputed.setdefault(family, []).append(case)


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
    disputed = [lc.Family(name, f"The cases of {name} whose answer turns on the unit a length is"
                          " counted in.", cases) for name, cases in w.disputed.items()]  # fmt: skip
    return w.families, disputed


def rfc_examples(w: Writer) -> None:
    cases = w.family("rfc-examples", "The media types RFC 9110, RFC 6838, RFC 6839 and RFC 2046 write"
                     " as examples, and types registered by RFCs, read and written canonically.")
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
    ]:
        w.read(cases, "rfc-examples", "example", text)


def names(w: Writer) -> None:
    cases = w.family("names", "Every ASCII character first and later in the type and the subtype,"
                     " and every length about RFC 6838 section 4.2's 127.")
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
    cases = w.family("media-ranges", "Accept's media ranges, which are no media type, and the star"
                     " beside other characters.")
    for text in ["*/*", "text/*", "*/html", "*/*;q=0.8", "text/*; q=0.3", "audio/*; q=0.2", "*/* ",
                 "text/* ", "*", "**/*", "*/**", "text/*html", "text/h*", "*text/html", "t*/html",
                 "*/", "/*", "text/*;", "text/*\t;a=b", "*/*;a", "text/x*", "*/*\t"]:
        w.read(cases, "media-ranges", "range", text)


def parameters(w: Writer) -> None:
    cases = w.family("parameters", "RFC 9110 section 8.3.1's parameters: whitespace about each ';',"
                     " empty parameters, every ASCII character in a name and a token value, names"
                     " and values missing, and names repeated.")
    for before in ["", " ", "\t", "  ", " \t "]:
        for after in ["", " ", "\t", " \t"]:
            w.read(cases, "parameters", "whitespace", f"text/plain{before};{after}a=b")
            w.read(cases, "parameters", "whitespace-end", f"text/plain;a=b{before}")
            w.read(cases, "parameters", "whitespace-empty", f"text/plain{before};{after}")
    for text in ["text/plain;", "text/plain;;", "text/plain;;a=b", "text/plain;a=b;", "text/plain;a=b;;c=d",
                 "text/plain; ;a=b", "text/plain ; ; ", "text/plain;\t;\t", "text/plain;;;;;;",
                 "text/plain ;", "text/plain\t;a=b", "text/plain a=b", "text/plain,a=b", "text/plain;a=b,c=d",
                 "text/plain;a=b c=d", "text/plain;a=b;c=d ;e=f", "text/plain;a= b", "text/plain;a =b",
                 "text/plain; a=b", "text/plain;a=b\t", "text/plain\r\n;a=b", "text/plain;a=b\r\n"]:
        w.read(cases, "parameters", "separators", text)
    for c in ASCII:
        w.read(cases, "parameters", "name-first", f"text/plain;{c}a=b")
        w.read(cases, "parameters", "name-later", f"text/plain;a{c}=b")
        w.read(cases, "parameters", "value-first", f"text/plain;a={c}b")
        w.read(cases, "parameters", "value-later", f"text/plain;a=b{c}")
    for text in ["text/plain;a", "text/plain;a=", "text/plain;a=;b=c", "text/plain;=b", "text/plain;=",
                 "text/plain;a b=c", "text/plain;a=\t", "text/plain;a= ", "text/plain;charset",
                 "text/plain;a;b=c", "text/plain;a==b", "text/plain;a=b=c", "text/plain;a=\"\"",
                 "text/plain;a=''"]:
        w.read(cases, "parameters", "missing", text)
    for text in ["text/plain;a=1;a=2", "text/plain;a=1;A=2", "text/plain;Charset=a;charset=b",
                 "text/plain;a=1;b=2;a=1", "text/plain;a=\"1\";a=1", "text/plain;a=1;b=2;c=3;B=4",
                 "text/plain;a=1;a=", "text/plain;a=1;a=\"x", "text/plain;ab=1;a=2;b=3",
                 "text/plain;a=1 ;  a=2"]:
        w.read(cases, "parameters", "repeated", text)
    for n in (1, 2, 20):
        w.read(cases, "parameters", "many", "text/plain" + "".join(f";p{i}=v{i}" for i in range(n)))
    w.read(cases, "parameters", "long", "text/plain;" + "n" * 300 + "=" + "v" * 300)


def quoted(w: Writer) -> None:
    cases = w.family("quoted", "RFC 9110 section 5.6.4's quoted strings: every ASCII character quoted"
                     " and escaped, empty and unclosed strings, and what may follow one.")
    for c in ASCII:
        w.read(cases, "quoted", "character", f'text/plain;a="x{c}y"')
        w.read(cases, "quoted", "pair", f'text/plain;a="x\\{c}y"')
    for text in ['text/plain;a=""', 'text/plain;a="', 'text/plain;a="x', 'text/plain;a="x\\"',
                 'text/plain;a="x\\', 'text/plain;a="\\\\"', 'text/plain;a="\\""', 'text/plain;a="a"b',
                 'text/plain;a="a" ;b=c', 'text/plain;a="a";b="b"', 'text/plain;a="a"  ', 'text/plain;a="a""b"',
                 'text/plain;a=x"y"', 'text/plain;a="x"y"', 'text/plain;a="; b=c"', 'text/plain;a="a=b"',
                 'text/plain;a=" "', 'text/plain;a="\t"', 'text/plain;a="\\\t"', 'text/plain;a="\\ "',
                 'text/plain;"a"=b', 'text/plain;a="token"', 'text/plain;a="tok en"', 'text/plain;a="\\t"']:
        w.read(cases, "quoted", "forms", text)


def beyond_ascii(w: Writer) -> None:
    cases = w.family("beyond-ascii", "Characters beyond ASCII in the type, the subtype, a parameter's"
                     " name and its token value, refused where each stands.")
    for c in BEYOND_ASCII:
        for text in [c + "ext/plain", "te" + c + "t/plain", "text/" + c + "lain", "text/pl" + c + "in",
                     f"text/plain;{c}=b", f"text/plain;a{c}=b", f"text/plain;a={c}", f"text/plain;a=b{c}",
                     f"text/plain{c}", f"text/plain;a=b{c};c=d", f"text{c}/plain"]:
            w.read(cases, "beyond-ascii", "where", text)
    for n in (126, 127):
        for c in BEYOND_ASCII:
            w.read(cases, "beyond-ascii", "long-type", "t" * n + c + "/plain")
            w.read(cases, "beyond-ascii", "long-subtype", "text/" + "p" * n + c)


def first_fault(w: Writer) -> None:
    cases = w.family("first-fault", "Texts breaking two rules, refused for the one the README judges"
                     " first: the slash, a media range, the type, the subtype, then each parameter.")
    for text in ["*/*;a", "-/*", "*/-", "text/* ", "/*", "*/" + "x" * 128, "x" * 128 + "/*",
                 "-" + "x" * 127 + "/plain", "-ext/-lain", "/-lain", "-ext/", "text/;a", "text/-;a",
                 "text/plain;a ;a=", "text/plain;a=b;a=b x", "text/plain;a=\"x;a=b", "text/plain;a=1;a=\"x",
                 "text/plain;a=1;a=\"x\\\u00e9\"", "text/plain;a=1;a=\"\u00e9\"", "text/plain;a=b;c=d;a", "text/plain;=b;a=b", "texthtml;*",
                 "te xt/ht ml", "text/ht ml;a", "text /plain", "text/ plain", " text/plain", "text\t/plain"]:
        w.read(cases, "first-fault", "order", text)


def obs_text(w: Writer) -> None:
    cases = w.family("choice-obs-text", "Characters beyond ASCII in a quoted value, alone and escaped,"
                     " refused: RFC 9110 section 5.6.4 admits obs-text there, and this library does not.")
    for c in BEYOND_ASCII:
        w.read(cases, "choice-obs-text", "quoted", f'text/plain;a="{c}"')
        w.read(cases, "choice-obs-text", "quoted", f'text/plain;a="x{c}y"')
        w.read(cases, "choice-obs-text", "pair", f'text/plain;a="\\{c}"')
        w.read(cases, "choice-obs-text", "later", f'text/plain;b=c;a="x{c}"')


def canonical_text(w: Writer) -> None:
    cases = w.family("choice-canonical-text", "Spellings of one media type written as the one"
                     " canonical text: names in lower case, parameters sorted, the charset folded,"
                     " a value as a token where it is one.")
    for text in ["TEXT/PLAIN", "Text/Plain;A=B", "text/plain;B=2;a=1", "text/plain;b=2;A=1;c=3",
                 'text/plain;a="b"', 'text/plain;a="B"', 'text/plain;charset="UTF-8"', "text/plain;CHARSET=Utf-8",
                 "text/plain;charset=ISO-8859-1;Format=Flowed", 'text/plain;a="b c"', 'text/plain;a="b\\"c"',
                 'text/plain;a="b\\\\c"', 'text/plain;a="\\b"', 'text/plain;a=""', 'text/plain;a="(x)"',
                 'text/plain;a="x@y"', 'text/plain;a="x,y"', 'text/plain;a="x:y"', 'text/plain;a="x/y"',
                 'text/plain;a="x?y"', 'text/plain;a="x=y"', 'text/plain;a="x{y}"', 'text/plain;a="x[y]"',
                 'text/plain;a="x<y>"', 'text/plain;a="!#$%&\'*+-.^_`|~"', "text/plain ; a=b ; c=d",
                 "text/plain;~=1;!=2;a=3;A1=4;_=5;`=6;0=7", "Application/LD+JSON", "application/A+B+JSON",
                 "text/plain;boundary=AbC", "text/plain;Boundary=\"AbC\"", "text/plain;\tA=\"\tb\t\""]:
        w.read(cases, "choice-canonical-text", "spelling", text)


def options(w: Writer) -> None:
    cases = w.family("options", "The options allow_parameters, types and suffixes, alone and"
                     " together, judged in that order after the text, and options that build no parser.")
    texts = ["text/html", "text/html;charset=utf-8", "text/html;", "text/html; ;", "image/svg+xml",
             "application/json", "application/ld+json", "Application/LD+JSON", "application/jsonx",
             "application/xjson", "application/a+json+xml", "application/json+xml;q=1", "text/json",
             "application/+json", "application/a+", "TEXT/PLAIN"]
    sets = [{"allow_parameters": False}, {"allow_parameters": True}, {"types": ["Text", "image"]},
            {"types": ["application"]}, {"suffixes": ["JSON"]}, {"suffixes": ["json", "xml"]},
            {"allow_parameters": False, "types": ["application"], "suffixes": ["json", "xml"]},
            {"types": ["text"], "suffixes": ["json"]}, {"allow_parameters": False, "types": ["image"]}]
    for opts in sets:
        for text in texts:
            w.read(cases, "options", "admits", text, opts)
    for text in ["text/*;a=b", "text/html;a", "texthtml", "text/plain ", "Application/LD+YAML"]:
        w.read(cases, "options", "syntax-first", text,
               {"allow_parameters": False, "types": ["application"], "suffixes": ["json"]})
    for opts in [{"types": ["x" * 127]}, {"types": ["vnd.a-b_c"]}, {"types": ["a+b"]},
                 {"suffixes": ["x" * 127]}, {"types": ["X!#$&-^_.+"]}]:
        assert builds(opts)
        w.read(cases, "options", "names", "a+b/c", opts)
        w.read(cases, "options", "names", "x" * 127 + "/" + "x" * 127, opts)
    for name in ["", "-json", "a b", "a/b", "*", "t\u00e9xt", "a;b", "x" * 128, "+a", ".a", "a=b"]:
        for key in ("types", "suffixes"):
            opts = {key: ["text", name]} if key == "types" else {key: [name]}
            assert not builds(opts)
            cases.append({"id": w.next_id("options", f"refused-{key}"), "format": "media-type",
                          "options": opts, "refused": {"options": True}})
    for suffix in ["ld+json", "+json", "a+b;", "json+"]:
        opts = {"suffixes": [suffix]}
        assert not builds(opts)
        cases.append({"id": w.next_id("options", "refused-plus"), "format": "media-type", "options": opts,
                      "refused": {"options": True}})


def restricted_names(w: Writer) -> None:
    cases = w.family("restricted-names", "RFC 6838 section 4.2's restricted-name judged alone: every"
                     " ASCII character first and later, every length about 127, and names beyond ASCII.")
    for c in ASCII:
        w.name(cases, "restricted-names", "first", c + "x")
        w.name(cases, "restricted-names", "later", "x" + c)
    for n in (0, 1, 126, 127, 128, 200):
        w.name(cases, "restricted-names", "length", "a" * n)
    for text in ["a", "text", "vnd.a-b_c", "a+b", "X!#$&-^_.+", "-a", "+a", ".a", "*", "a/b", "a;b", "a b",
                 "a=b", "t\u00e9xt", "ld+json", "json", "a.b.c", "0", "9z", "Z"]:
        w.name(cases, "restricted-names", "module", text)
    for c in BEYOND_ASCII:
        w.name(cases, "restricted-names", "beyond-ascii", "x" + c)
        w.name(cases, "restricted-names", "beyond-ascii", c)
        w.name(cases, "restricted-names", "beyond-ascii-long", "x" * 126 + c)
        w.name(cases, "restricted-names", "beyond-ascii-long", "x" * 127 + c)


def module_tables(w: Writer) -> None:
    cases = w.family("module-tables", "The texts the Java module's SyntaxReasonTest, MediaTypeTest"
                     " and ConfigurableParserTest state, each answered here by the grammar and the README.")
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
                 "multipart/form-data;boundary=abc", "text/plain;b=2;a=1", 'text/plain;title=""']:
        w.read(cases, "module-tables", "media-type", text)


def sampled(w: Writer) -> None:
    cases = w.family("sampled", "Texts drawn at random from names, separators, whitespace,"
                     " parameters and quoted strings, seeded so that every run draws the same.")
    rng = random.Random(9110)
    pieces = ["text", "plain", "a", "x-y", "vnd.a+json", "*", "/", ";", " ", "\t", "=", '"', "\\", "b",
              "charset", "UTF-8", "q=0.5", '"a b"', ",", "-", "+", ".", "(", "\u00e9", "Z9", "%", "''"]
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


if __name__ == "__main__":
    lc.main_write(HERE, families)
