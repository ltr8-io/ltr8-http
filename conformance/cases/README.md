# The conformance suite

This directory is the conformance suite of ltr8-http: cases of texts and answers, in JSON, that
every port must answer as stated. Each port has one test, its reader, that reads every file here
and checks every case against the library. This README is everything a reader's author needs. Its
first sections are the contract every ltr8 hub's suite shares, held byte for byte with
ltr8-io-standards' `docs/case-format.md`; the later ones are this hub's formats, options, values,
reasons and families.

A port reads the suite at a hub commit it pins. Until the library moves to its ports, the TSON
implementations, which build it first, read this directory from a sibling checkout.

<!-- common: begin -->
## Discovery

The suite is every regular file in this directory whose name ends in `.json`, matched
case-sensitively, and nothing in its subdirectories. There is no manifest and no order: a reader
lists the directory, reads each such file, and runs every case in it. A file of another name, this
README among them, is no part of the suite. Each of these is a fault: an entry whose name ends in
`.json` that is not a regular file, a directory or a symbolic link among them; a suite of no file;
a suite whose files hold no case.

## A file

A file is ASCII alone: every byte is a printable ASCII character (0x20 to 0x7E) or a line feed
(0x0A), and there is no byte order mark. It is strict JSON (RFC 8259): no object holds a key
twice, no number is `NaN` or `Infinity`, and nothing follows the object but its final line feed.
`null` appears nowhere. A reader's JSON parser may keep the last of a repeated key, so a reader is
not asked to catch one: the hub's own checker does, and a port reads a pinned commit that passed
it.

A file is one JSON object with exactly these keys:

- `family`: a string equal to the file's name without `.json`.
- `about`: a string, one sentence ending in `.`, saying what the family aims at.
- `cases`: an array of cases, possibly empty.

The layout of a file is fixed, so that a port's test may read a file, write it back as text of its
own, and compare the two. A file is these lines, each ended by a line feed:

- `{"family": F, "about": A, "cases": [`, where `F` and `A` are the two strings;
- each case, one a line, each line but the last ended by `,` before its line feed;
- `]}`.

Within a line, `, ` separates the members of an object or an array, `: ` follows a key, and there
is no other space outside a string. The keys of a case, and of a refusal, are in the order this
README lists them; the keys of every other object, `options` and each object within a value, are
in ascending order of their names, compared as ASCII. A number is an integer, written in decimal
digits with `-` before a negative one, no leading zero, no fraction and no exponent, and its
magnitude is at most 9007199254740991 (2^53 - 1): a quantity that can be larger is a string, in the
form the hub's README states. In a string, `"` and `\` are written `\"` and `\\`; backspace, form
feed, line feed, carriage return and tab `\b`, `\f`, `\n`, `\r` and `\t`; every other character
below U+0020 or above U+007E `\uXXXX`, in four lower-case hexadecimal digits, a supplementary
character as the two escapes of its UTF-16 surrogate pair; every other character, `/` among them,
as itself. This is what Python's `json.dumps` writes with `ensure_ascii=True` and its default
separators. A reader's JSON parser decodes every escape alike, and judging a case needs none of
this layout.

## A case

A case is a JSON object with these keys, in this order:

- `id`: a string `FAMILY.NAME`, where `FAMILY` is its file's family and `NAME` matches
  `[a-z0-9-]+(\.[a-z0-9-]+)*`. An id is unique in the whole suite and never reused for another
  case. A reader reports a failure by it.
- `format`: a string, the question asked: one of the formats this README's table lists. A format
  reads a text to a value, writes a value as text, or both.
- `options`: absent, or an object of the options the question is asked under, each named and
  valued as this README's table of options says for the format. An option the object does not
  name is unset. Which reads the question is asked of follows from it (Judging a case).
- At most one of:
  - `input`: a text value (below), read by the format.
  - `octets`: a string of lower-case base16 digits, the octets read by a format this README says
    reads octets. It is used only where the octets are no UTF-8 of a text; a text's octets are
    stated as its `input`.
  - `value`: a value, in the shape this README gives the format, written by it.
- Then:
  - with `input` or `octets`, exactly one of `refused` and `accepted`, and `written` beside
    `accepted` exactly when this README says the format writes;
  - with `value`, exactly one of `refused` and `written`;
  - with none of the three, `refused`, holding `options`: the options build no parser.
- `refused`: an object with exactly one of these, in this order:
  - `reason`, a string, one of the format's reasons in this README, and `index`, an integer of
    zero or more. With `input` or `octets`, the port refuses the text with its syntax refusal, of
    that reason, at that index, and `index` is absent exactly where this README says the reason
    names no position. With `value`, the port's writer refuses the value with its refusal of that
    reason, and `index` is absent: a value has no position.
  - `constraint`, a string, the name of the option the value read breaks, as `options` names it,
    or of a rule this README lists for the format: one its parser holds every value to, which no
    option sets. The text is of the format, and the port refuses its value with its constraint
    refusal, naming that option or rule.
  - `options`, the value `true`: building a parser with the case's options is refused.
- `accepted`: the value read, in the shape this README gives the format. A format that asks only
  whether a text is of it reads no value, and its `accepted` is `true`.
- `written`: a text value, the text the format writes for the value: the value read, for a case
  with `input` or `octets`, or `value`.

## Text values

A text value is a sequence of Unicode code points, written in one of two ways:

- a JSON string, whose escapes the reader's JSON parser decodes. A string never holds a lone
  surrogate, escaped or not; a surrogate pair's escapes denote the one supplementary code point
  they encode.
- exactly when the text holds a lone surrogate (a code point from U+D800 to U+DFFF), a JSON array
  of its code points, each an integer from 0 to 1114111 (0x10FFFF). An array never holds a high
  surrogate directly followed by a low one.

"Exactly when" holds both ways: an array that holds no lone surrogate, the empty array among them,
is a fault, and so is a string that holds a lone surrogate. A port whose string type cannot hold a
lone surrogate declares that it lacks the capability `lone_surrogates` (below).

## Indexes and lengths

An index counts the code points of the text read from its start, the first being 0, a
supplementary character counting as one; the end of the text is its length. Where the input is
`octets`, or a port reads a case's `input` as its UTF-8 octets, the index counts octets instead:
the octet index of the code-point index `i` is the length of the UTF-8 encoding of the text's
first `i` code points. A port whose own index counts another unit, UTF-16 units in Java and
JavaScript or octets in Go and Rust, converts it before comparing. The conversion is exact: an
index stands before a character or at the end, never inside one.

A length a format judges a text by, a whole number of quanta or a maximum, counts code points too,
unless this README says otherwise for the format. Most texts are ASCII, where every unit agrees. A
length an option states is another: it counts the value's own unit, which this README names for
the option, and not the text's.

## Judging a case

A case with no `options` is asked of every read the port has for the format: its plain reads and a
parser made with no option. A case with `options` is asked of the parser made with them alone. Of
each, the reader asks the question through every entry point it gives the format: the read that
refuses by raising, each read that answers without raising (an optional, a boolean), and a read of
a range of a larger text where the port has one, the index then counted from the start of the
larger text. It holds each to the case:

- **Refused, with a reason.** The raising read raises the port's syntax refusal for the format,
  whose reason is the case's and whose index is the case's, or has none where the case states
  none. Every other entry point refuses. A port that gives the format no raising read, only a
  boolean or an optional, is held to the verdict alone: the reason, which this README then names
  itself, and the index are checked only where this README says how the port answers them.
- **Refused, with a constraint.** The raising read raises the port's constraint refusal, naming
  the case's option or rule. Every other entry point refuses.
- **Refused, the options.** Building the parser with the case's options is refused. This is a
  verdict alone: a case never states why options admit nothing, and the names a port gives to why
  are its own, in its language's idiom.
- **Accepted.** Every entry point accepts, and the value read equals `accepted` as this README says
  for the format. Where the case holds `written`, the port's writer for the format, given the value
  read, writes exactly that text.
- **A value.** The reader makes the port's value from `value`, as this README says, and writes it:
  the text is exactly `written`, or the writer refuses with the reason `refused` names.

Raising anything else, a refusal of another type or reason, or any abnormal end, fails the case.
A case passes when all of this holds. Where this README allows a port another answer, a rule that
names the port's entry in the hub's `docs/differences.md` and allows that and nothing wider, a
reader holds the port to the rule.

## Capabilities

A capability is a question some cases ask that a port may be unable to ask. A case's content marks
each capability it asks, and there are three kinds:

- `octets`: a case holding `octets`. Reading octets is optional for a port.
- `lone_surrogates`: a case whose `input` or `written` is an array of code points.
- a writer's reason, named as the reason is: a `value` case refused for that reason. A port whose
  value cannot hold what the writer refuses for that reason lacks it.

The hub's README lists each capability a case of its suite marks, under the heading
`## The capabilities`, in a table of one row a capability: its name in backquotes, then the number
of cases it marks. A port declares each capability it lacks, and the hub's `docs/differences.md`
states each port's declarations. A reader is given its port's declarations. It skips exactly the
cases a declaration marks, and judges every other. A declaration that marks no case of the suite
fails the reader, and so does a skip that no declaration marks. No other case is skipped.

## Families

A family's name says the format it asks and what it aims at. A family whose answers rest on a
choice the library makes where its standard leaves one open, or on a place where the library
departs from its standard, is named `choice-…`, and its row in this README's table names the
document that makes the choice. Every other family's answers are the standard's.

A case on which a port and the standard, or the suite's own derivation, disagree is not in the
suite. It is in `../disputed/`, laid out as a family's file, each case holding after its other keys
a `dispute`: a string saying what each side answers and the clause of the standard. No reader reads
that directory; it waits for the owner's ruling, and then moves into the suite or out of the hub.

## When the suite and a reader disagree

A reader fails, as a fault of the suite and not as a case, on anything this README does not
describe:

- in the directory: an entry whose name ends in `.json` that is not a regular file; no file; no
  case in any file;
- in a file: a byte that is neither printable ASCII nor a line feed, or a byte order mark; a breach
  of strict JSON, where the reader's parser can tell; `null`; a `family` that is not the file's
  name;
- a key this README does not name, in a file, a case or a refusal; a key it requires that is
  missing; a case holding two of `input`, `octets` and `value`, or two of `refused`, `accepted` and
  `written` where one is allowed;
- a value of the wrong kind: a number that is no integer, a string holding a lone surrogate, an
  array of code points holding none, an `octets` that is no lower-case base16;
- a format, an option, a reason or a constraint this README does not list for the format;
- an id not of the form `FAMILY.NAME` of its file's family, or an id that appears twice.

A fault in a file fails the reader. Whether it goes on to judge that file's well-formed cases is
its own choice; it judges every other file.

## What a reader reports

A reader reports how many files it read, how many cases it ran, how many passed, how many it
skipped for each capability its port declares, each fault with its file, and, for each case that
failed, its id and what differed: the expected and the actual verdict, reason, index, constraint,
value or text, and the entry point that answered so. It passes only when no case failed and the
suite held no fault.
<!-- common: end -->

## The formats

| Format | Reads | Value | Writes |
|---|---|---|---|
| `media-type` | a media type with its parameters, RFC 9110 section 8.3.1, its names RFC 6838 section 4.2's | an object, below | the canonical text, in every accepted case |
| `restricted-name` | RFC 6838 section 4.2's `restricted-name` alone: a type, a subtype or a structured syntax suffix | `true` | nothing |

### `media-type`

The text is `type "/" subtype parameters`:

- **The type and the subtype** are each RFC 6838 section 4.2's `restricted-name`: 1 to 127
  characters, the first a letter or a digit, each other a letter, a digit or one of
  `! # $ & - ^ _ . +`. RFC 9110 section 8.3.1 alone reads each as a `token`; this library reads
  the narrower name RFC 6838 requires of every media type name. The subtype runs from the `/` to
  the first `;`, space, tab or the end.
- **Parameters** are RFC 9110's `*( OWS ";" OWS [ parameter ] )`: a `;` with spaces and tabs
  about it, and a parameter, `token "=" ( token / quoted-string )`, or nothing, so `text/plain;`
  and `text/plain;;a=b` are media types. Whitespace that ends the text, after no `;`, is refused.
- **A quoted string** is RFC 9110 section 5.6.4's, without `obs-text`: a character beyond ASCII,
  quoted or escaped, is refused. Every other character beyond ASCII is refused by the grammar
  itself.
- **A parameter named twice**, its names compared without ASCII case, is refused (RFC 6838
  section 4.3: "It is an error for a specific parameter to be specified more than once").
- **A media range**, a type or a subtype that is `*`, is refused: it is `Accept`'s pattern over
  media types, and `*` is no `restricted-name` character.

The value is an object:

| Key | Holds |
|---|---|
| `type` | the type, in lower case |
| `subtype` | the subtype, in lower case |
| `parameters` | an object of each parameter's name, in lower case, to its value: a token as written, a quoted string without its quotes and with each `quoted-pair` read to the character it escapes, and the value of `charset` in lower case (RFC 9110 section 8.3.2: its values are case-insensitive) |
| `suffix` | where the subtype holds a `+`, RFC 6839's structured syntax suffix, the text after its last `+`, possibly empty; absent otherwise |

`written` is the canonical text: the type, `/`, the subtype, then for each parameter in ascending
order of its name `;`, the name, `=` and the value, written as a token where it is a non-empty
run of `tchar` and otherwise as a quoted string, `"` and `\` escaped by `\`, with no whitespace.
Which spelling is canonical is the library's choice: RFC 9110 makes names case-insensitive,
parameter order meaningless and a token equal to its quoted form, and chooses no spelling. Every
accepted case's `written` rests on it, and the `choice-canonical-text` family aims at it.

### `restricted-name`

A name is judged alone, as the library judges a type, a subtype or a suffix given to its options.
Its reasons are those the name would get as a media type's type: `LENGTH`, with no index, for a
name not 1 to 127 characters long, then `CHARACTER` at the first character that may not stand
where it does. A port whose judgement answers only a boolean, as the Java port's
`MediaType.isRestrictedName` does, holds that to the verdict, and may check the reason and the
index by reading `NAME/x` as a media type, where the name holds no `/` and is not `*`.

## The reasons

The order a media type is judged in decides the reason where a text breaks two rules: the `/`;
then a media range; then the type, by its length then its characters; then the subtype, the same
way; then the parameters from the left, each wholly before the next, its value before its name is
found to repeat an earlier one. An index is where the reason says.

| Reason | What is wrong | `index` |
|---|---|---|
| `NO_SLASH` | the text holds no `/` | absent |
| `MEDIA_RANGE` | the type or the subtype is `*` | the first `*` |
| `TYPE_LENGTH` | the type is empty or longer than 127 characters | 0 |
| `TYPE_CHARACTER` | a character of the type a `restricted-name` may not hold where it stands | that character |
| `SUBTYPE_LENGTH` | the subtype is empty or longer than 127 characters | the subtype's first, after the `/` |
| `SUBTYPE_CHARACTER` | a character of the subtype a `restricted-name` may not hold where it stands | that character |
| `TRAILING_WHITESPACE` | the text ends in spaces or tabs after no `;` | the first of them |
| `SEPARATOR` | a character other than `;` where a `;` or the end belongs | that character |
| `PARAMETER_NAME` | a parameter that is not a token name followed by `=` | the first character after the name's token characters, the text's length where it ends there |
| `UNCLOSED_QUOTE` | a quoted value with no closing `"` | the opening `"` |
| `QUOTED_PAIR` | a `\` in a quoted value not followed by a tab, a space or a visible ASCII character | the `\` |
| `QUOTED_CHARACTER` | a character a quoted value may not hold: a control, DEL or a character beyond ASCII | that character |
| `NO_VALUE` | a `=` followed by neither a quoted value nor a token character | the character after the `=`, the text's length where it ends there |
| `DUPLICATE_PARAMETER` | a parameter named, without case, as an earlier one is | the later name's first character |

`restricted-name` gives `LENGTH` (no index) and `CHARACTER` (that character).

## The options

A parser of `media-type` takes these options, each unset until given. They judge the media type
read, once the text is one: a text that is not one is refused for that first. They are judged in
the order listed, and the constraint named is the first broken.

| Option | Value | Admits | Constraint |
|---|---|---|---|
| `allow_parameters` | a boolean; unset is `true` | where `false`, only a media type with no parameter (`text/plain;` has none) | `allow_parameters` |
| `types` | an array of names | a type that is one of them, compared without ASCII case | `types` |
| `suffixes` | an array of names | a subtype that is one of them or ends `+` and one of them, compared without ASCII case | `suffixes` |

A parser is not built, and the case is `{"options": true}`, where `types` holds a name that is no
`restricted-name`, or `suffixes` one that is none or holds a `+`. Options are the library's own
surface, which no RFC speaks of; their answers are this README's.

## The families

| Family | Cases | What it aims at | Answers from |
|---|---:|---|---|
| [`beyond-ascii`](beyond-ascii.json) | 165 | Characters beyond ASCII in each part, and after 126 and 127 characters of a name | RFC 6838 section 4.2, RFC 9110 section 5.6.2 |
| [`choice-canonical-text`](choice-canonical-text.json) | 32 | Spellings of one media type, written as the one canonical text | the library's choice, this README |
| [`choice-obs-text`](choice-obs-text.json) | 44 | Characters beyond ASCII in a quoted value, refused | the library's choice, against RFC 9110 section 5.6.4's `obs-text` |
| [`first-fault`](first-fault.json) | 28 | Texts breaking two rules, refused for the one judged first | this README's order |
| [`media-ranges`](media-ranges.json) | 22 | `Accept`'s media ranges, and `*` beside other characters | RFC 6838 section 4.2, RFC 9110 section 12.5.1 |
| [`module-tables`](module-tables.json) | 49 | The texts the Java module's own tests state | as each case's rule |
| [`names`](names.json) | 543 | Every ASCII character first and later in the type and the subtype, and every length about 127 | RFC 6838 section 4.2 |
| [`options`](options.json) | 185 | `allow_parameters`, `types`, `suffixes`, alone and together, and refused | this README |
| [`parameters`](parameters.json) | 622 | Whitespace about `;`, empty parameters, every ASCII character in a name and a value, names and values missing, names repeated | RFC 9110 sections 5.6.2, 5.6.6, 8.3.1; RFC 6838 section 4.3 |
| [`quoted`](quoted.json) | 280 | Every ASCII character quoted and escaped, empty and unclosed strings | RFC 9110 section 5.6.4 |
| [`restricted-names`](restricted-names.json) | 326 | A `restricted-name` alone: every ASCII character first and later, every length about 127 | RFC 6838 section 4.2 |
| [`rfc-examples`](rfc-examples.json) | 64 | The media types RFC 9110, RFC 6838, RFC 6839 and RFC 2046 write, and types RFCs register | each RFC |
| [`sampled`](sampled.json) | 300 | Texts drawn at random from names, separators, parameters and quoted strings | as each case's rule |
| Total | 2,660 | | |

Every verdict and every value in the suite is computed twice: by `../tools/write_cases.py`'s
regular expressions, written from the ABNF of RFC 9110 sections 5.6 and 8.3.1 and RFC 6838 section
4.2, with its check of repeated names and its writer of the canonical text, and by its own scan,
written from this README's order, which shares nothing with them. A case is written only where the
two agree. The reason and the index are the scan's; the RFCs name neither. The expressions are run
again with `obs-text` admitted, as RFC 9110 admits it: a case on which that changes the verdict is
written only to `choice-obs-text`.

## The tools

They are in [`../tools/`](../tools/) and need Python 3.11 or later and nothing else.

```bash
python3 conformance/tools/write_cases.py        # writes the families
python3 conformance/tools/write_cases.py --check
python3 conformance/tools/check.py              # the contract, the formats, this table, the writer
python3 conformance/tools/check.py --cases DIR  # another directory, without the writer
python3 conformance/tools/ltr8cases.py plant --kind answer --out DIR  # a copy with wrong answers
python3 conformance/tools/ltr8cases.py plant --kind layout --out DIR  # a copy with breaches
ruff check conformance/tools           # the lint, by tools/ruff.toml; it needs ruff
ruff format --check conformance/tools  # the layout, by the same
```

`ltr8cases.py` and `ruff.toml` are ltr8-io-standards' shared code, copied byte for byte; they are
changed there and synced. A new case goes at the end of its group in `write_cases.py`, so that no
id moves; a new family is a new file here, written by the tool, with its row in the table above.
