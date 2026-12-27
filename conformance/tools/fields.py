"""The families of RFC 9110 section 5's field grammar, which ``write_cases.py`` writes beside the
media type's: whether a code point is a ``tchar`` or a field's whitespace, whether a text is a
``token`` or a field name, where a run of either begins and ends, a ``quoted-string`` and the text
it quotes, a value written as a token or quoted, and a field value.

Every answer is computed twice, by two means that share no code. The verdict and the value are
``derive``'s: regular expressions written from the ABNF of RFC 9110 sections 5.1, 5.5, 5.6.2,
5.6.3 and 5.6.4, without ``obs-text``, as the owner has ruled. The reason and the index, and every
answer again, are ``scan``'s, written from the order ``../cases/README.md`` states. A case is
written only where the two agree; a disagreement stops the writer, since one of them is wrong.

``derive`` answers once more with ``obs-text`` admitted, as RFC 9110 admits it: every character
beyond ASCII, whose UTF-8 octets are each ``obs-text``, and of octets each octet from 0x80. A lone
surrogate has no octets and is never ``obs-text``. A case whose verdict that changes rests on the
ruling, and is written only to ``choice-field-obs-text``.

``coverage`` then holds the families to what the README says of them: every ASCII character in
each place, each reason at the first index it can have and at the last character of a text, the
boundaries of each class of character, and text beyond the Basic Multilingual Plane. A gap stops
the writer.
"""

from __future__ import annotations

import itertools
import random
import re

import ltr8cases as lc

ALNUM = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
SYMBOLS = "!#$%&'*+-.^_`|~"
TCHARS = ALNUM + SYMBOLS
ASCII = [chr(c) for c in range(0x80)]
CHOICE = "choice-field-obs-text"

# A name is compared without ASCII case alone: str.lower folds beyond ASCII, so that the KELVIN SIGN
# would be taken for a k. Every fold of the hub's tools is these.
LOWER = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz")
UPPER = str.maketrans("abcdefghijklmnopqrstuvwxyz", "ABCDEFGHIJKLMNOPQRSTUVWXYZ")


def lower(text: str) -> str:
    """``text`` with its ASCII letters in lower case, and every other character as it is."""
    return text.translate(LOWER)


def upper(text: str) -> str:
    """``text`` with its ASCII letters in upper case, and every other character as it is."""
    return text.translate(UPPER)


WHETHER = ("tchar", "ows-char", "token", "field-name")
INDEXES = ("token-end", "token-start", "ows-end", "ows-start")
READS = ("quoted-string", "field-value")
WRITER = "token-or-quoted-string"
FORMATS = (*WHETHER, *INDEXES, *READS, WRITER)

QUOTED_REASONS = (
    "NO_OPENING_QUOTE", "UNCLOSED_QUOTE", "QUOTED_PAIR", "QUOTED_CHARACTER", "AFTER_CLOSING_QUOTE"
)  # fmt: skip
FIELD_VALUE_REASONS = (
    "LEADING_WHITESPACE", "TRAILING_WHITESPACE", "CR_LF_OR_NUL", "CONTROL", "BEYOND_ASCII"
)  # fmt: skip
REASONS = {"quoted-string": QUOTED_REASONS, "field-value": FIELD_VALUE_REASONS}

# Characters beyond ASCII: controls of Latin-1, its space, letter and last character, the first
# past it, a line separator, a byte order mark, a fullwidth letter, the replacement character, the
# first and the last code point beyond the Basic Multilingual Plane and two between, and the first
# and last high and low surrogates, each alone.
BEYOND = ["\u0080", "\u0085", "\u009f", "\u00a0", "\u00e9", "\u00ff", "\u0100", "\u2028", "\ufeff",
          "\uff21", "\ufffd", "\U00010000", "\U0001d400", "\U0001f600", "\U0010ffff", "\ud800",
          "\udbff", "\udc00", "\udfff"]  # fmt: skip
# Beyond ASCII for the runs: some whose low octet or low 16 bits are a space, a tab or a tchar.
RUN_BEYOND = ["\u0080", "\u0085", "\u00a0", "\u00e9", "\u00ff", "\u0100", "\u0109", "\u0120",
              "\u0141", "\u2028", "\u3000", "\ufeff", "\U00010000", "\U00010020", "\U00010041",
              "\U0001f600", "\U0010ffff", "\ud800", "\udc00"]  # fmt: skip
# Octets that are no UTF-8: one that continues nothing, one that UTF-8 never has, a character cut
# short at one and at two of its octets, a whole character and one that continues nothing, and
# the three octets that UTF-8 would give a surrogate.
OCTETS = [b"\x80", b"\xbf", b"\xff", b"\xc3", b"\xf0\x9f\x98", "\u00e9".encode() + b"\x80",
          b"\xed\xa0\x80"]  # fmt: skip
SUPPLEMENTARY = "\U0001f600"


# The ABNF, as regular expressions: the derivation that shares nothing with the scan.

TCHAR = r"A-Za-z0-9!#$%&'*+.^_`|~\-"
# obs-text read as text: every character beyond ASCII but a surrogate. Octets are read one a
# character, as Latin-1, so each octet from 0x80 is in it.
OBS_TEXT = "\u0080-\ud7ff\ue000-\U0010ffff"


class Grammar:
    """RFC 9110's rules, ``obs`` the characters ``obs-text`` stands for: none, or ``OBS_TEXT``."""

    def __init__(self, obs: str = ""):
        self.tchar = re.compile(rf"[{TCHAR}]")
        self.token = re.compile(rf"[{TCHAR}]+")
        self.ows = re.compile(r"[ \t]")
        self.token_run = re.compile(rf"[{TCHAR}]*")
        self.token_tail = re.compile(rf"[{TCHAR}]*\Z")
        self.ows_run = re.compile(r"[ \t]*")
        self.ows_tail = re.compile(r"[ \t]*\Z")
        qdtext = rf"[\t \x21\x23-\x5b\x5d-\x7e{obs}]"
        pair = rf"\\[\t \x21-\x7e{obs}]"
        self.quoted = re.compile(rf'"((?:{qdtext}|{pair})*)"', re.DOTALL)
        self.pair = re.compile(r"\\(.)", re.DOTALL)
        vchar = rf"[\x21-\x7e{obs}]"
        # field-value = *field-content, and field-content = field-vchar [ 1*( SP / HTAB /
        # field-vchar ) field-vchar ]. Contents run together, so the values are the empty text and
        # every text of field-vchar, spaces and tabs that begins and ends with a field-vchar.
        # ``literal`` is the ABNF as it is written, which backtracks without end on a long text
        # it refuses; ``check_field_value`` holds the two equal.
        self.literal = re.compile(rf"(?:{vchar}(?:[\t \x21-\x7e{obs}]+{vchar})?)*", re.DOTALL)
        self.field_value = re.compile(rf"(?:{vchar}(?:[\t \x21-\x7e{obs}]*{vchar})?)?", re.DOTALL)
        self.writable = re.compile(rf"[\t \x21-\x7e{obs}]*", re.DOTALL)

    def derive(self, fmt: str, text: str):
        """The answer of ``fmt`` for ``text``: a boolean, an index, a text, or None where the text
        is refused. Of the writer, ``text`` is the value and the answer the text written."""
        if fmt == "tchar":
            return bool(self.tchar.fullmatch(text))
        if fmt == "ows-char":
            return bool(self.ows.fullmatch(text))
        if fmt in ("token", "field-name"):
            return bool(self.token.fullmatch(text))
        if fmt == "token-end":
            return self.token_run.match(text).end()
        if fmt == "token-start":
            return self.token_tail.search(text).start()
        if fmt == "ows-end":
            return self.ows_run.match(text).end()
        if fmt == "ows-start":
            return self.ows_tail.search(text).start()
        if fmt == "quoted-string":
            m = self.quoted.fullmatch(text)
            return self.pair.sub(r"\1", m.group(1)) if m else None
        if fmt == "field-value":
            return text if self.field_value.fullmatch(text) else None
        if self.token.fullmatch(text):
            return text
        if self.writable.fullmatch(text):
            return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'
        return None


STRICT = Grammar()
RFC = Grammar(OBS_TEXT)


def check_field_value() -> None:
    """The field value's grammar as the ABNF writes it, against the form ``derive`` asks, over
    every text of up to seven of a field-vchar, a space, a tab and a control, with and without
    ``obs-text``."""
    for grammar, alphabet in ((STRICT, "a \t\x01"), (RFC, "a \t\x01\u00e9")):
        for n in range(8):
            for chars in itertools.product(alphabet, repeat=n):
                text = "".join(chars)
                literal = bool(grammar.literal.fullmatch(text))
                if literal != bool(grammar.field_value.fullmatch(text)):
                    raise SystemExit(f"{text!r}: the field value's two grammars differ")


# The order the README states, as a scan: every answer again, and the reason and the index.

TCHAR_SET = frozenset(TCHARS)


def is_tchar(c: str) -> bool:
    return c in TCHAR_SET


def is_ows(c: str) -> bool:
    return c in (" ", "\t")


def is_text(c: str) -> bool:
    """A tab, a space or a visible ASCII character: what a quoted string may hold, quoted or after
    a backslash."""
    return c == "\t" or " " <= c <= "~"


def run_end(text: str, inside) -> int:
    i = 0
    while i < len(text) and inside(text[i]):
        i += 1
    return i


def run_start(text: str, inside) -> int:
    i = len(text)
    while i > 0 and inside(text[i - 1]):
        i -= 1
    return i


def scan_quoted(s: str):
    """``("accepted", value)`` or ``("refused", reason, index)``."""
    if not s or s[0] != '"':
        return ("refused", "NO_OPENING_QUOTE", 0)
    value, j = [], 1
    while True:
        if j >= len(s):
            return ("refused", "UNCLOSED_QUOTE", 0)
        c = s[j]
        if c == '"':
            break
        if c == "\\":
            if j + 1 >= len(s) or not is_text(s[j + 1]):
                return ("refused", "QUOTED_PAIR", j)
            value.append(s[j + 1])
            j += 2
            continue
        if not is_text(c):
            return ("refused", "QUOTED_CHARACTER", j)
        value.append(c)
        j += 1
    if j + 1 < len(s):
        return ("refused", "AFTER_CLOSING_QUOTE", j + 1)
    return ("accepted", "".join(value))


def field_fault(c: str) -> str | None:
    if c in ("\r", "\n", "\x00"):
        return "CR_LF_OR_NUL"
    if (c < " " and c != "\t") or c == "\x7f":
        return "CONTROL"
    if c > "\x7f":
        return "BEYOND_ASCII"
    return None


def scan_field_value(s: str):
    if s and is_ows(s[0]):
        return ("refused", "LEADING_WHITESPACE", 0)
    for i, c in enumerate(s):
        fault = field_fault(c)
        if fault:
            return ("refused", fault, i)
    if s and is_ows(s[-1]):
        return ("refused", "TRAILING_WHITESPACE", run_start(s, is_ows))
    return ("accepted", s)


def scan_written(value: str):
    """The writer: a token as itself, and otherwise the value quoted, a backslash before each
    ``"`` and ``\\``; refused at the first character no quoted string can hold."""
    for i, c in enumerate(value):
        if not is_text(c):
            return ("refused", "QUOTED_CHARACTER", i)
    if value and all(map(is_tchar, value)):
        return ("accepted", value)
    out = ['"']
    for c in value:
        out.append("\\" + c if c in ('"', "\\") else c)
    return ("accepted", "".join(out) + '"')


def scan(fmt: str, text: str):
    """The scan's answer, in the shape ``Grammar.derive`` answers, and the refusal."""
    if fmt == "tchar":
        return is_tchar(text), None
    if fmt == "ows-char":
        return is_ows(text), None
    if fmt in ("token", "field-name"):
        return bool(text) and all(map(is_tchar, text)), None
    if fmt == "token-end":
        return run_end(text, is_tchar), None
    if fmt == "token-start":
        return run_start(text, is_tchar), None
    if fmt == "ows-end":
        return run_end(text, is_ows), None
    if fmt == "ows-start":
        return run_start(text, is_ows), None
    answer = {"quoted-string": scan_quoted, "field-value": scan_field_value}.get(fmt, scan_written)(
        text
    )
    if answer[0] == "accepted":
        return answer[1], None
    return None, {"reason": answer[1], "index": answer[2]}


# Cases


class Writer:
    """Collects the field grammar's families, each answer computed as the module's docstring
    says."""

    def __init__(self):
        self.families: dict[str, lc.Family] = {}
        self.counters: dict[str, int] = {}
        self.asked: set[tuple[str, str, bool]] = set()

    def family(self, name: str, about: str) -> None:
        self.families[name] = lc.Family(name, about, [])

    def next_id(self, family: str, group: str) -> str:
        key = f"{family}.{group}"
        self.counters[key] = self.counters.get(key, 0) + 1
        return f"{key}.{self.counters[key]}"

    def add(self, family: str, group: str, fmt: str, text: str, choice: str | None = None) -> None:
        """A case of ``fmt`` for ``text``, an input or, of the writer, a value. Where RFC 9110's
        ``obs-text`` changes the verdict, the case is written to ``choice-field-obs-text``, under
        the group ``choice``, and a writer of the case that names none is stopped."""
        self.write(family, group, fmt, text, None, choice)

    def add_octets(
        self, family: str, group: str, fmt: str, octets: bytes, choice: str | None = None
    ) -> None:
        try:
            octets.decode("utf-8")
        except UnicodeDecodeError:
            pass
        else:
            raise SystemExit(f"{octets!r}: the UTF-8 of a text, which is written as input")
        self.write(family, group, fmt, octets.decode("latin-1"), octets, choice)

    def write(self, family, group, fmt, text, octets, choice) -> None:
        """A text asked of a format once, in the first group that asks it."""
        if (fmt, text, octets is None) in self.asked:
            return
        self.asked.add((fmt, text, octets is None))
        derived = STRICT.derive(fmt, text)
        scanned, refusal = scan(fmt, text)
        if derived != scanned:
            raise SystemExit(
                f"{fmt} {text!r}: the grammar answers {derived!r}, the scan {scanned!r}"
            )
        # A value written quoted reads back to itself.
        quoted = fmt == WRITER and derived is not None and derived != text
        if quoted and STRICT.derive("quoted-string", derived) != text:
            raise SystemExit(f"{text!r}: written {derived!r}, which reads to another value")
        if octets is not None and derived not in (None, False):
            raise SystemExit(f"{octets!r}: octets that are no UTF-8, and {fmt} reads them")
        if fmt in READS or fmt == WRITER:
            differs = (RFC.derive(fmt, text) is None) != (derived is None)
        else:
            differs = RFC.derive(fmt, text) != derived
            if differs:
                raise SystemExit(f"{fmt} {text!r}: obs-text moves a question it is no part of")
        if differs:
            if choice is None:
                raise SystemExit(
                    f"{fmt} {text!r}: RFC 9110 and the library differ, outside a choice"
                )
            family, group = CHOICE, choice
        case = {"id": self.next_id(family, group), "format": fmt}
        if octets is not None:
            case["octets"] = octets.hex()
        elif fmt == WRITER:
            case["value"] = lc.text(text)
        else:
            case["input"] = lc.text(text)
        if refusal is not None:
            case["refused"] = {"reason": refusal["reason"]}
            if fmt != WRITER:
                case["refused"]["index"] = refusal["index"]
        elif fmt == WRITER:
            case["written"] = derived
        else:
            case["accepted"] = lc.text(derived) if isinstance(derived, str) else derived
        self.families[family].cases.append(case)


def families() -> list[lc.Family]:
    check_field_value()
    w = Writer()
    for make in (choice_obs_text, tchars, ows_chars, tokens, token_runs, ows_runs, quoted_strings,
                 written, field_values, octets, sampled):  # fmt: skip
        make(w)
    out = list(w.families.values())
    coverage(out)
    return out


def code_points() -> list[int]:
    """Every code point to U+00FF; those that a narrowing to 8 or 16 bits, a fold to ASCII or a
    tag's offset makes a tchar, a space or a tab; other spaces, letters and digits a host's classes
    take; the surrogates' ends and the last code point."""
    bases = [ord(c) for c in SYMBOLS + "AZaz09 \t"]
    found = list(range(0x100))
    for offset in (0x100, 0x10000, 0xE0000):
        found += [c + offset for c in bases]
    found += [c + 0xFEE0 for c in bases if c > 0x20]
    found += [0x0100, 0x0131, 0x017F, 0x0660, 0x0966, 0x1680, 0x180E, *range(0x2000, 0x200C),
              0x2028, 0x2029, 0x202F, 0x205F, 0x212A, 0x3000, 0xD800, 0xDBFF, 0xDC00, 0xDFFF,
              0xFEFF, 0xFFFD, 0xFFFE, 0xFFFF, 0x1D400, 0x1F600, 0x10FFFF]  # fmt: skip
    return list(dict.fromkeys(found))


def characters(w: Writer, family: str, fmt: str) -> None:
    for c in code_points():
        group = "ascii" if c < 0x80 else "latin-1" if c < 0x100 else "beyond"
        w.add(family, group, fmt, chr(c))


def tchars(w: Writer) -> None:
    w.family(
        "tchars",
        "Whether a code point is RFC 9110 section 5.6.2's tchar: every one to U+00FF; U+0100,"
        " U+10000 and U+E0000 above each symbol of a tchar, A, Z, a, z, 0, 9, a space and a tab,"
        " and the fullwidth form of each but the last two; a host's other letters, digits and"
        " spaces; the first and last high and low surrogates; and the last code point.",
    )
    characters(w, "tchars", "tchar")


def ows_chars(w: Writer) -> None:
    w.family(
        "ows-chars",
        "Whether a code point is a field's whitespace, a space or a tab, RFC 9110 section 5.6.3:"
        " the code points of tchars, a host's other spaces among them.",
    )
    characters(w, "ows-chars", "ows-char")


def placed(c: str) -> list[tuple[str, str]]:
    """A character alone, first, later and last, each with the name of its group."""
    return [("alone", c), ("first", c + "x"), ("later", "x" + c + "x"), ("last", "x" + c)]


def tokens(w: Writer) -> None:
    f = "tokens"
    w.family(
        f,
        "Whether a text is RFC 9110 section 5.6.2's token, and a field name, section 5.1, which is"
        " one: every ASCII character alone, first, later and last, the empty text, long texts,"
        " names of fields, texts on which RFC 9651's Token and this token part, and characters"
        " beyond ASCII.",
    )
    prefix = {"token": "token", "field-name": "name"}
    for fmt in ("token", "field-name"):
        p = prefix[fmt]
        for c in ASCII:
            for group, text in placed(c):
                w.add(f, f"{p}-{group}", fmt, text)
        for text in ["", "a", "Z", "0", "~", "ab", TCHARS, "a" * 127, "a" * 128, "a" * 10000,
                     "a b", " a", "a ", "\ta", "a\t", "a\n", "\na", "a\r\n", "a:", ":a", "a/b",
                     "a=b", "a;b", "a,b", '"a"', "(a)", "[a]", "{a}", "<a>", "a@b", "a?b", "a\\b",
                     # RFC 9651's Token begins with a letter or *, and may hold : and /.
                     "*", "*a", "1a", "!a", "a:b", "a/b/c",
                     # Names of fields, and what is not one.
                     "Content-Type", "content-type", "X-Forwarded-For", "TE", "ETag",
                     "If-None-Match", "WWW-Authenticate", "Sec-WebSocket-Key", "Accept-CH", "a_b",
                     ":authority", "Content-Type:", "Content Type", "Host ", " Host"]:  # fmt: skip
            w.add(f, f"{p}-forms", fmt, text)
        for c in BEYOND:
            for _, text in placed(c):
                w.add(f, f"{p}-beyond-ascii", fmt, text)
        w.add(f, f"{p}-beyond-ascii", fmt, "a" + SUPPLEMENTARY * 3 + "b")


def token_runs(w: Writer) -> None:
    f = "token-runs"
    w.family(
        f,
        "Where the run of tchar that begins a text ends, and where the run that ends it begins:"
        " every ASCII character within a run, the empty text, runs that are the whole text, and"
        " characters beyond ASCII before and after a run, an index counting code points.",
    )
    runs(w, f, ("token-end", "token-start"), "ab", "cd", "a", " ")


def ows_runs(w: Writer) -> None:
    f = "ows-runs"
    w.family(
        f,
        "Where the run of spaces and tabs that begins a text ends, and where the run that ends it"
        " begins: every ASCII character within a run, the empty text, runs that are the whole"
        " text, line ends and a host's other spaces, and characters beyond ASCII before and after"
        " a run, an index counting code points.",
    )
    runs(w, f, ("ows-end", "ows-start"), " \t", "\t ", " ", "a")


def runs(w: Writer, f: str, formats: tuple[str, str], before: str, after: str, one: str, other):
    """Of each format, every ASCII character between two runs of two; the forms of a run's ends,
    ``one`` a character of the run and ``other`` one that is not; and characters beyond ASCII."""
    forms = ["", one, other, one * 2, other + one, one + other, other + one + other,
             one + other + one, one * 127, one * 10000, one * 10000 + other, other + one * 10000,
             " \t \t", "\r\n ", " \r\n", "\x0b", "\x0c", "\x00 ", " \x00", "\x7f", "a b", "a\tb",
             TCHARS, TCHARS + " " + TCHARS, "a=b", "a;b", "a,b", '"a"',
             "Content-Type: x"]  # fmt: skip
    for fmt in formats:
        name = fmt.split("-")[1]
        for c in ASCII:
            w.add(f, f"{name}-later", fmt, before + c + after)
        for text in dict.fromkeys(forms):
            w.add(f, f"{name}-forms", fmt, text)
        for c in RUN_BEYOND:
            for text in [before + c + after, c + one * 2, one * 2 + c, c * 2 + one * 2,
                         one + c * 3 + one, SUPPLEMENTARY + c]:  # fmt: skip
                w.add(f, f"{name}-beyond-ascii", fmt, text)


def quoted_strings(w: Writer) -> None:
    f = "quoted-strings"
    w.family(
        f,
        "Whether a text is RFC 9110 section 5.6.4's quoted-string and the text it quotes: every"
        " ASCII character quoted alone and between others, escaped alone and between others,"
        " after the closing quote and in a string never closed; strings empty, unclosed and long;"
        " and texts breaking two rules, refused for the first from the left.",
    )
    for c in ASCII:
        for group, text in [("alone", f'"{c}"'), ("inside", f'"x{c}y"'), ("pair", f'"x\\{c}y"'),
                            ("pair-alone", f'"\\{c}"'), ("after", f'"x"{c}'),
                            ("unclosed", f'"x{c}')]:  # fmt: skip
            w.add(f, group, "quoted-string", text)
    for c in [" ", "\t", '"', "\\", "a", "\x00", "\x7f", "="]:
        w.add(f, "before", "quoted-string", c + '"x"')
    long = "a" * 10000
    for text in ['""', '"', "", '"a"', '"\\""', '"\\\\"', '"\\\\\\""', '"a\\"', '"a\\\\"', '"""',
                 '""""', '"a""b"', '" "', '"\t"', '"\\ "', '"\\\t"', '"a b"', '"\\a\\b"', '"tok"',
                 '"a,b"', '"a;b=c"', "a", 'a"b"', ' "a"', '"a" ', '"a"\t', "'a'", '\\"a\\"', '"\\',
                 '"\\"', '"\\\\', '"a\\', '"a\\\\"b', '"' + long + '"', '"' + "\\a" * 5000 + '"',
                 '"' + long, '"' + long + "\\", '"' + long + "\x01", '"' + long + '"x',
                 '"' + long + '\\"', '"\\' + long + '"', "x" + long]:  # fmt: skip
        w.add(f, "forms", "quoted-string", text)
    # Two faults in one text: each kind of character, alone and escaped, before and after another.
    faults = ["\x00", "\x7f", "\u00e9", SUPPLEMENTARY, "\ud800", "\\\x01", "\\\u00e9", "\\\ud800"]
    for a, b in itertools.permutations(faults, 2):
        w.add(f, "order", "quoted-string", f'"x{a}y{b}z"', "quoted-string-order")
        w.add(f, "order", "quoted-string", f'"x{a}y{b}', "quoted-string-order")
    for a in [*faults, "\\"]:
        for text in [f'"x{a}', f'"x{a}"z', f'"x"{a}', f'{a}"x"', f'"x"{a}"']:
            w.add(f, "order", "quoted-string", text, "quoted-string-order")
    for c in BEYOND:
        for text in [f'"{c}"', f'"x{c}y"', f'"\\{c}"', f'"x\\{c}y"', f'"{c}', f'"x"{c}', f'{c}"x"',
                     f'"{c}\\']:  # fmt: skip
            w.add(f, "beyond-ascii", "quoted-string", text, "quoted-string")
    w.add(f, "beyond-ascii", "quoted-string", '"a' + SUPPLEMENTARY * 3 + "\x01", "quoted-string")


def written(w: Writer) -> None:
    f = "token-or-quoted-strings"
    w.family(
        f,
        "A value written as RFC 9110 section 5.6.2's token where it is one and otherwise as a"
        " quoted-string, a backslash before each quote and backslash alone: every ASCII character"
        " alone and between others, the empty value, long values, and values no quoted string can"
        " hold, refused.",
    )
    for c in ASCII:
        w.add(f, "alone", WRITER, c)
        w.add(f, "inside", WRITER, f"x{c}y")
    long = "x" * 10000
    for value in ["", "a", "abc", TCHARS, " ", "a b", '"', "\\", '\\"', 'a"b', "a\\b", '""', "\t",
                  "a\tb", "=", "a=b", "a;b", "a,b", "(a)", "a/b", "a:b", "@", "?", "{}", "[]",
                  "<>", "a\x00", "a\r\nb", "\x7f", long, long + " ", long + '"', long + "\x01",
                  "\x01" + long, " " * 10000, '"' * 100, "\\" * 100, "utf-8", "UTF-8",
                  "simple boundary", "---- main boundary ----", "ABC@host.com"]:  # fmt: skip
        w.add(f, "forms", WRITER, value)
    for c in BEYOND:
        for value in [c, f"x{c}y", f'{c}"', f"\x01{c}", f"{c}\x01"]:
            w.add(f, "beyond-ascii", WRITER, value, "written")
    w.add(f, "beyond-ascii", WRITER, "a" + SUPPLEMENTARY * 3 + "\x01", "written")


def field_values(w: Writer) -> None:
    f = "field-values"
    w.family(
        f,
        "Whether a text is RFC 9110 section 5.5's field value: every ASCII character alone, first,"
        " later and last; whitespace at each end and between; the empty text, long texts and"
        " values of fields; and texts breaking two rules, refused for the first the README"
        " judges.",
    )
    for c in ASCII:
        for group, text in placed(c):
            w.add(f, group, "field-value", text)
    runs = ["", " ", "\t", "  ", " \t", "\t ", " \t \t"]
    for lead, trail in itertools.product(runs, runs):
        w.add(f, "whitespace", "field-value", lead + "a b" + trail)
    for inner in runs[1:]:
        w.add(f, "whitespace", "field-value", "a" + inner + "b")
        w.add(f, "whitespace", "field-value", inner)
    long = "x" * 10000
    for text in ["", "a", "ab", "a b c", long, long + " ", " " + long, long + "\x01", long + "\r",
                 "x " * 5000 + "x", "a\r\n b", "a\r\n\tb", "a\n b", "a\rb", "a\x00", "\x00",
                 "text/html; charset=utf-8", 'attachment; filename="a b.txt"',
                 "max-age=3600, must-revalidate", "Mon, 21 Oct 2015 07:28:00 GMT",
                 "gzip, deflate, br", '<https://example.com/>; rel="preload"', 'W/"0815"',
                 '"http://example.com/a.html,foo", "http://without-a-comma.example.com/"',
                 '"Sat, 04 May 1996", "Wed, 14 Sep 2005"', "*", ",", ", ,", '"', "\\",
                 "a\t\tb", "\x7f", "a\x7fb", "\x1b[31m"]:  # fmt: skip
        w.add(f, "forms", "field-value", text)
    # Two faults in one text, of each kind, in both orders; and each beside whitespace at an end.
    faults = ["\r", "\n", "\x00", "\x01", "\x1f", "\x7f", "\u00e9", SUPPLEMENTARY, "\ud800"]
    for a, b in itertools.permutations(faults, 2):
        w.add(f, "order", "field-value", f"x{a}y{b}z", "field-value-order")
    for a in faults:
        for text in [" " + a, "\tx" + a, a + " ", "x" + a + "\t", " x" + a + " ", a + "x ",
                     "x " + a]:  # fmt: skip
            w.add(f, "order", "field-value", text, "field-value-order")
    for text in [" x ", "\t \t", " \x00 ", "x \t"]:
        w.add(f, "order", "field-value", text)
    for c in BEYOND:
        for _, text in [*placed(c), ("", " " + c), ("", c + " "), ("", "x" + c * 2),
                        ("", c + "\x01")]:  # fmt: skip
            w.add(f, "beyond-ascii", "field-value", text, "field-value")
    w.add(f, "beyond-ascii", "field-value", "a" + SUPPLEMENTARY * 3 + "\x01", "field-value")


def choice_obs_text(w: Writer) -> None:
    """The family that the writers above fill where RFC 9110's obs-text changes a verdict."""
    w.family(
        CHOICE,
        "Characters beyond ASCII, and octets that are no UTF-8, in a field value, in a quoted"
        " string, alone and after a backslash, and in a value to be written, refused: RFC 9110"
        " sections 5.5 and 5.6.4 admit obs-text there, and this library does not, by the owner's"
        " ruling.",
    )


def octets(w: Writer) -> None:
    f = "field-octets"
    w.family(
        f,
        "Octets that are no UTF-8 of a text, judged one octet at a time: alone, first, later and"
        " last in a token, a field name and a field value, and beside whitespace and a control in"
        " a field value; in a quoted string quoted, escaped, unclosed, after its closing quote,"
        " before its opening one and after a control.",
    )
    for bad in OCTETS:
        for fmt in ("token", "field-name"):
            for text in [bad, bad + b"a", b"a" + bad + b"b", b"a" + bad]:
                w.add_octets(f, fmt, fmt, text)
        for text in [bad, bad + b"a", b"a" + bad + b"b", b"a" + bad, b" " + bad, bad + b" ",
                     b"a" + bad + b"\x01", b"\x01" + bad]:  # fmt: skip
            w.add_octets(f, "field-value", "field-value", text, "field-value-octets")
        for text in [b'"' + bad + b'"', b'"a' + bad + b'b"', b'"\\' + bad + b'"', b'"' + bad,
                     b'"a"' + bad, bad + b'"a"', b'"\x01' + bad + b'"']:  # fmt: skip
            w.add_octets(f, "quoted-string", "quoted-string", text, "quoted-string-octets")


def sampled(w: Writer) -> None:
    f = "field-sampled"
    w.family(
        f,
        "Quoted strings and field values drawn at random from quotes, backslashes, whitespace,"
        " separators, controls and characters beyond ASCII, seeded so that every run draws the"
        " same.",
    )
    rng = random.Random(9110)
    pieces = ['"', "\\", "a", "b c", " ", "\t", ",", ";", "=", '\\"', "\\\\", "\x01", "\x7f",
              "\r\n", "\x00", "\u00e9", SUPPLEMENTARY, "\ud800", "tok", "(", "/"]  # fmt: skip
    for _ in range(200):
        inner = "".join(rng.choice(pieces) for _ in range(rng.randrange(0, 6)))
        text = rng.choice(["", "", "", " ", "x"]) + '"' + inner
        text += rng.choice(['"', '"', '"', "", '"x', '" '])
        if (RFC.derive("quoted-string", text) is None) == (
            STRICT.derive("quoted-string", text) is None
        ):
            w.add(f, "quoted-string", "quoted-string", text)
    for _ in range(200):
        text = "".join(rng.choice(pieces) for _ in range(rng.randrange(1, 7)))
        if (RFC.derive("field-value", text) is None) == (
            STRICT.derive("field-value", text) is None
        ):
            w.add(f, "field-value", "field-value", text)


def written_as_token(suite: list[lc.Family]) -> list[str]:
    """The ids of the writer's cases outside the ``choice-`` families that rest on the library's
    choice to write a token as itself: written the other way, always quoted, the text differs."""
    found = []
    for family in suite:
        if family.name.startswith("choice-"):
            continue
        for case in family.cases:
            if case["format"] != WRITER or "written" not in case:
                continue
            value = lc.as_text(case["value"])
            quoted = '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'
            if case["written"] != quoted:
                found.append(case["id"])
    return found


# What the families hold, held to what the README says of them.

# The first index each reason can have, and whether it can stand at a text's last character.
EARLIEST = {
    "NO_OPENING_QUOTE": (0, False), "UNCLOSED_QUOTE": (0, False), "QUOTED_PAIR": (1, True),
    "QUOTED_CHARACTER": (1, True), "AFTER_CLOSING_QUOTE": (2, True),
    "LEADING_WHITESPACE": (0, False), "TRAILING_WHITESPACE": (1, True), "CR_LF_OR_NUL": (0, True),
    "CONTROL": (0, True), "BEYOND_ASCII": (0, True),
}  # fmt: skip
BOUNDARIES = (0x00, 0x09, 0x1F, 0x20, 0x21, 0x7E, 0x7F, 0x80, 0xFF, 0x100)


def coverage(found: list[lc.Family]) -> None:
    gaps = []
    texts: dict[str, list[list[int]]] = {fmt: [] for fmt in FORMATS}
    indexes: dict[tuple[str, str], set[str]] = {}
    for family in found:
        for case in family.cases:
            fmt = case["format"]
            subject = case.get("input", case.get("value"))
            if subject is None:
                continue
            cps = lc.code_points(subject)
            texts[fmt].append(cps)
            refused = case.get("refused", {})
            if "index" in refused:
                at = indexes.setdefault((fmt, refused["reason"]), set())
                at.add("earliest" if refused["index"] == EARLIEST[refused["reason"]][0] else "")
                at.add("last" if refused["index"] == len(cps) - 1 else "")
                at.add("empty" if not cps else "")
    for fmt, seen in texts.items():
        held = {c for cps in seen for c in cps}
        missing = [hex(c) for c in BOUNDARIES if c not in held]
        whole = {tuple(cps) for cps in seen}
        missing += [
            f"{text!r}"
            for c in ASCII
            for text in places(fmt, c)
            if tuple(map(ord, text)) not in whole
        ]
        if not any(c > 0xFFFF for c in held):
            missing.append("a character beyond the Basic Multilingual Plane")
        if not any(0xD800 <= c <= 0xDFFF for c in held):
            missing.append("a lone surrogate")
        if [] not in seen and fmt not in ("tchar", "ows-char"):
            missing.append("the empty text")
        if missing:
            gaps.append(f"{fmt}: {missing[:5]}")
    for fmt, reasons in REASONS.items():
        for reason in reasons:
            at = indexes.get((fmt, reason), set())
            if "earliest" not in at:
                gaps.append(f"{fmt}: {reason} at its first index")
            if EARLIEST[reason][1] and "last" not in at:
                gaps.append(f"{fmt}: {reason} at a text's last character")
    if ("quoted-string", "NO_OPENING_QUOTE") in indexes and "empty" not in indexes[
        ("quoted-string", "NO_OPENING_QUOTE")
    ]:
        gaps.append("quoted-string: NO_OPENING_QUOTE of the empty text")
    if gaps:
        raise SystemExit("the families hold no case of " + "; ".join(gaps))


def places(fmt: str, c: str) -> list[str]:
    """The texts each ASCII character is asked in, by the README: in a run of each kind; in a
    quoted string alone and between others, escaped alone and between others, after its closing
    quote and in one never closed; as a value alone and between others; and alone, first, later
    and last."""
    if fmt in ("tchar", "ows-char"):
        return [c]
    if fmt.startswith("token-") and fmt != WRITER:
        return ["ab" + c + "cd"]
    if fmt.startswith("ows-"):
        return [" \t" + c + "\t "]
    if fmt == "quoted-string":
        return [f'"{c}"', f'"x{c}y"', f'"x\\{c}y"', f'"\\{c}"', f'"x"{c}', f'"x{c}']
    if fmt == WRITER:
        return [c, f"x{c}y"]
    return [text for _, text in placed(c)]
