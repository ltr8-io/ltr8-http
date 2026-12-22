# The conformance suite

This directory is the conformance suite of ltr8-http: cases of texts and answers, in JSON, that
every port must answer as stated. Each port has one test, its reader, that reads every file here
and checks every case against the library. This README is everything a reader's author needs. Its
first sections are the contract every ltr8 hub's suite shares, held byte for byte with
ltr8-io-standards' `docs/case-format.md`; the later ones are this hub's formats, options, values,
reasons and families.

A port reads the suite at a pinned commit of this hub, or a checkout the hub's checker has
passed.

The cases are written to version 2 of the case format.

<!-- common: begin -->
## The version

This is version 2 of the case format. The version is raised when a reader written to the last one
would misread a case. The hub's README states the version its cases are written to on a line of
its own, before this contract, reading exactly `The cases are written to version N of the case
format.`, and the hub's checker holds that line to the version it checks. A reader states the
versions it reads. It finds that line first, and a suite with no such line, or of a version it
does not read, is refused as a fault whose message names the version found and the versions the
reader reads; no case of it is judged.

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
not asked to catch one: the hub's own checker does, and a port reads a pinned commit, or a checkout
the hub's checker has passed.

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
- `options`: absent, or an object of the options the question is asked under, each named and valued
  as this README's table of options says for the format. An option the object does not name is
  unset, and one this README gives a default then holds it. Which reads the question is asked of
  follows from the object (Judging a case). An option whose value is a list is the set the list
  holds, never a way of saying the option is unset. A list this README says admits what it holds
  admits nothing when it is empty, so no parser is made with it and the case refuses the options; a
  list that excludes what it holds excludes nothing when it is empty, and the parser is made as the
  options are written.
- At most one of:
  - `input`: a text value (below), read by the format.
  - `octets`: a string of lower-case base16 digits, the octets read by a format this README says
    reads octets. It is used only where the octets are no UTF-8 of a text; a text's octets are
    stated as its `input`.
  - `value`: a value, in the shape this README gives the format, written by it. A case that holds
    one holds no `options`, since a write is asked of no parser, unless this README says that the
    format's writer takes them.
- Then:
  - with `input` or `octets`, exactly one of `refused` and `accepted`, and `written` beside
    `accepted` exactly when this README says the format writes;
  - with `value`, exactly one of `refused` and `written`;
  - with none of the three, `refused`, holding `options`: the options build no parser.
- `refused`: an object with exactly one of these, in this order:
  - `reason`, a string, one of the format's reasons in this README, and `index`, an integer of
    zero or more. With `input` or `octets`, the port refuses the text with its syntax refusal, of
    that reason, at that index, and `index` is absent exactly where this README says the reason
    names no position. With `value`, the port's writer refuses the value, and `index` is absent: a
    value has no position. The reason is the case's name for why the value is refused, and a
    port's writer refusal need not carry it as data (Judging a case).
  - beside a `reason` and its `index`, possibly `value`, a text value. A case holds it only where
    this README says that a refusal of the format carries a value, and the value holds nothing made
    of the input, since a refusal holds nothing of it (Judging a case). The index is into the
    caller's own text.
  - `constraint`, a string, the name of the option broken, as `options` names it, which the case
    sets or which has a default; or of a rule this README lists for the format: one its parser
    holds every value to, which no option sets. The port refuses with its constraint refusal,
    naming that option or rule, and no index. What breaks it is the value read, from a text of the
    format, unless this README says that the constraint is on the text: then the text is refused
    for it whether or not it is of the format. A port names a constraint as it names the option or
    the rule, in its own casing: `allow_idn` is `ALLOW_IDN` or `allowIdn`, and nothing else.
  - `options`, the value `true`: building a parser with the case's options is refused.
- `accepted`: the value read, in the shape this README gives the format. A format that answers
  only whether a text is of it reads no value: its `accepted` is `true` where the text is of it
  and `false` where it is not, and its `refused` is only ever the options.
- `written`: a text value, the text the format writes for the value: the value read, for a case
  with `input` or `octets`, or `value`.

## Text values

A text value is a sequence of Unicode code points. Every string in a case is one: an `input`, a
`written`, and any string within a `value`, an `accepted` or an option. Each is written in one of
two ways:

- a JSON string, whose escapes the reader's JSON parser decodes. A string never holds a lone
  surrogate, escaped or not; a surrogate pair's escapes denote the one supplementary code point
  they encode.
- exactly when the text holds a lone surrogate (a code point from U+D800 to U+DFFF), a JSON array
  of its code points, each an integer from 0 to 1114111 (0x10FFFF). An array never holds a high
  surrogate directly followed by a low one.

"Exactly when" holds both ways: an array that holds no lone surrogate, the empty array among them,
is a fault where a text is, and so is a string that holds a lone surrogate. No shape a hub gives a
value holds an array of integers one of which is from 55296 to 57343 (U+D800 to U+DFFF) but as a
text, so a reader tells a text written as an array by its content. A port whose string type
cannot hold a lone surrogate declares that it lacks the capability `lone_surrogates` (below).

A text that holds a lone surrogate has no octets: no UTF-8 encodes it, and it is never read as
octets. An encoder that writes another character in its place, as JavaScript's `TextEncoder` writes
U+FFFD and Java's `String.getBytes` a question mark, gives the octets of another text, so a reader
that reads a case's `input` as its UTF-8 octets asks no such read of such an input.

## Indexes and lengths

An index counts the code points of the text read from its start, the first being 0, a
supplementary character counting as one; the end of the text is its length. Where the input is
`octets`, or a port reads a case's `input` as its UTF-8 octets, the index counts octets instead:
the octet index of the code-point index `i` is the length of the UTF-8 encoding of the text's
first `i` code points. A port whose own index counts another unit, UTF-16 units in Java and
JavaScript or octets in Go and Rust, converts it before comparing. The conversion is exact: an
index stands before a character or at the end, never inside one. A port's index that falls
outside the text, or inside a character, fails the case: the reader never reads it as no index.
A refusal's index is into the text read, the caller's own, whether or not the refusal holds a
`value`.

A length a format judges a text by, a whole number of quanta or a maximum, counts code points too,
unless this README says otherwise for the format. Most texts are ASCII, where every unit agrees. A
length an option states of the value counts the value's own unit, which this README names for the
option.

A length an option states of the text counts its code points too, in every port. A lone surrogate
counts one, and so does a surrogate pair. Where the input is `octets`, each well-formed character of
their UTF-8 counts one, and so does each maximal subpart of an ill-formed sequence (the Unicode
Standard, section 3.9), the one U+FFFD a decoder puts in its place: `E2 82` is one, and `ED A0 80`,
the octets of an encoded surrogate, three.

## Judging a case

A case with no `options` is asked of every read the port has for the format: its plain reads and a
parser made with no option. A case with `options` is asked of the parser made with them alone.
The questions a port may answer for a format are these, and the hub's `docs/surface.md` gives each
port's name for each:

- a read that raises a refusal;
- a read that answers nothing where it refuses, an absent value;
- a read that answers whether the text is of the format;
- a read of octets;
- a read of a range of a larger text, where both a refusal's index and an accepted read's end
  count from the larger text's start;
- the making of a parser from options;
- the judgement of a value by the options, which answers the option or rule it breaks, or none;
- why and where a text is refused, answered without raising;
- a write.

In a language that raises nothing, as Go and Rust, the read that raises a refusal is the one that
returns it as an error. What this contract says of a refusal raised holds of one returned.

A reader asks a case through every one of these its port has. A port that lacks a read of a range
or a refusal answered without raising skips no case for it, and declares nothing; a port that
cannot answer a case at all declares a capability (below). The reader holds each answer to the
case:

- **Refused, with a reason.** The raising read raises the port's syntax refusal for the format,
  whose reason is the case's and whose index is the case's, or has none where the case states
  none. Where this README says that a refusal of the format carries a value, it has the case's, or
  none where the case states none. The refusal answered without raising gives the same. Every other
  read refuses. A port that gives the format no raising read, only a boolean or an absent value, is
  held to the verdict alone.
- **Refused, with a constraint.** The raising read raises the port's constraint refusal, naming the
  case's option or rule, and the refusal answered without raising names the same. Every other read
  refuses. The judgement of the value names the same too. To have the value, the reader reads the
  text again with the case's options, leaving out each that names a constraint on the value. One
  that names a constraint on the text stays, and so does one that says how a text is read. The
  reader then asks the judgement of that value by all the case's options. It asks none where the
  constraint is on the text, since no value is judged, nor where no read of the port gives the
  value, as where each holds the rule that is broken.
- **Refused, the options.** Making the parser with the case's options is refused. This is a
  verdict alone: a case never states why options admit nothing, and the names a port gives to why
  are its own, in its language's idiom.
- **Accepted.** Every read accepts, and the value read equals `accepted` as this README says for
  the format; the judgement of it by the case's options names nothing. Where the case holds
  `written`, the port's writer for the format, given the value read, writes exactly that text. A
  format that answers whether answers `true` or `false` through every read, as `accepted` states.
- **A value.** The reader makes the port's value from `value`, as this README says, and writes it:
  the text is exactly `written`, or the writer refuses. A writer's refusal is held to the verdict
  alone: it is the port's own error, which need not carry the reason as data, and the reader fails
  the case only where the value is written.

What a read's refusal carries, by this contract, is its reason and its index, or its constraint, and
the value of a format whose refusals carry one. A refusal holds nothing of the input, in every port,
and is safe to log. Its message states the reason, the index, counted in the caller's own text, and
a length or a count. No message, field or cause holds a character or an octet of the input, quoted
or otherwise: no field returns the text, and no refusal keeps a host's error as its cause. An
argument the caller gave, a limit, an index or a code point, is outside the rule. A caller that
shows its text quotes it itself, with ltr8-unicode-units' quotation. The words of a message are each
port's own, and no case states them. Raising anything else, a refusal
of another type or reason, or any abnormal end, fails the case. A case passes when all of this
holds. Where this README allows a port another answer, a rule that names the port's entry in the
hub's `docs/differences.md` and allows that and nothing wider, a reader holds the port to the rule.

## Capabilities

A capability is a question some cases ask that a port may be unable to ask. A case's content marks
each capability it asks, and there are four kinds:

- `octets`: a case holding `octets`. Reading octets is optional for a port.
- `lone_surrogates`: a case holding a text written as an array of code points, anywhere.
- a writer's reason, named as the reason is: a `value` case refused for that reason. A port whose
  value cannot hold what the writer refuses for that reason lacks it.
- a capability of the hub's own, which its README states in one sentence: what in a case's content
  marks it, and what a port lacks that cannot ask it.

The hub's README lists each capability a case of its suite marks, under the heading
`## The capabilities`, in a table of one row a capability: its name in backquotes, then the number
of cases it marks. A port declares each capability it lacks, and the hub's `docs/differences.md`
states each port's declarations. A reader is given its port's declarations. It skips exactly the
cases a declaration marks, and judges every other. A declaration that marks no case of the suite
fails the reader, and so does a skip that no declaration marks. No other case is skipped.

## A limit

A limit is a refusal that no option moves (`docs/limits.md` of ltr8-io-standards): its receiver
must store the value another way, or use another reader. The case format has no kind of refusal for
it.

- The hub's README lists its limits under `## The limits`, outside this contract. A table of
  `Refusal`, `Reads`, `What it holds` and `Bound` has a row for each: the reason or constraint in
  backquotes, and the formats it applies to. A hub with no limit says `No refusal of this library
  is a limit.` in its place. A second table, of `` `max_length` of ``, `Default` and `Ceiling`,
  gives the ceiling of each format that holds a `max_length`, eight times its default.
- A case refused for a limit states its refusal as any other: a `reason`, or a `constraint`.
- A reader maps the list onto its port's kind of refusal, and the cases need no other key.
- The hub's checker holds the list to the suite: each reason or constraint is one of each format
  the row reads, and a case of each format is refused with it; each ceiling is eight times its
  default; and each format with a `max_length` has a row.

## Families

A family's name says the format it asks and what it aims at. A family whose answers rest on a
choice the library makes where its standard leaves one open, or on a place where the library
departs from its standard, is named `choice-…`, and its row in this README's table names the
document that makes the choice. Where such a choice is met within a family of the standard's
answers, this README lists it instead, under the heading `## The choices`, in a table of one row a
choice whose last cell names, each in backquotes, the ids of the cases that rest on it; the hub's
checker holds each id to the suite. Every other answer is the standard's.

A case on which a port and the standard, or the suite's own derivation, disagree is not in the
suite. It is in `../disputed/`, laid out as a family's file, each case holding after its other keys
a `dispute`: a string saying what each side answers and the clause of the standard. No reader reads
that directory; it waits for the owner's ruling, and then moves into the suite or out of the hub.

## When the suite and a reader disagree

A reader fails, as a fault of the suite and not as a case, on anything this README does not
describe:

- in the README: no line stating the version, or a version the reader does not read;
- in the directory: an entry whose name ends in `.json` that is not a regular file; no file; no
  case in any file;
- in a file: a byte that is neither printable ASCII nor a line feed, or a byte order mark; a breach
  of strict JSON, where the reader's parser can tell; `null`; a `family` that is not the file's
  name;
- a key this README does not name, in a file, a case or a refusal; a key it requires that is
  missing; a case holding two of `input`, `octets` and `value`, or two of `refused`, `accepted` and
  `written` where one is allowed;
- a value of the wrong kind: a number that is no integer, a string holding a lone surrogate, an
  array of code points holding none where a text is, an `octets` that is no lower-case base16;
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
| `restricted-name` | RFC 6838 section 4.2's `restricted-name` alone: a type, a subtype or a structured syntax suffix | whether the text is one: `true` or `false` | nothing |
| `tchar` | one code point, RFC 9110 section 5.6.2's `tchar` | whether it is one | nothing |
| `ows-char` | one code point, a field's whitespace, RFC 9110 section 5.6.3 | whether it is one | nothing |
| `token` | RFC 9110 section 5.6.2's `token` | whether the text is one | nothing |
| `field-name` | RFC 9110 section 5.1's `field-name`, a `token` | whether the text is one | nothing |
| `token-end`, `token-start` | where the run of `tchar` that begins the text ends, and where the run that ends it begins | an index, an integer | nothing |
| `ows-end`, `ows-start` | the same of a run of spaces and tabs | an index, an integer | nothing |
| `quoted-string` | RFC 9110 section 5.6.4's `quoted-string`, the whole text | the text it quotes | nothing |
| `token-or-quoted-string` | nothing: a case holds a `value`, a text | | the value as a `token` where it is one, and otherwise as a `quoted-string` |
| `field-value` | RFC 9110 section 5.5's `field-value` | the text itself | nothing |

### `media-type`

The text is `type "/" subtype parameters`:

- **The type and the subtype** are each RFC 6838 section 4.2's `restricted-name`: 1 to 127
  characters, the first a letter or a digit, each other a letter, a digit or one of
  `! # $ & - ^ _ . +`. RFC 9110 section 8.3.1 alone reads each as a `token`; this library reads
  the narrower name RFC 6838 requires of every media type name. The first `/` ends the type, and
  the subtype runs from it to the first `;`, space, tab or the end, so a second `/` is a
  character of the subtype.
- **Parameters** are RFC 9110's `*( OWS ";" OWS [ parameter ] )`: a `;` with spaces and tabs
  about it, and a parameter, `token "=" ( token / quoted-string )`, or nothing, so `text/plain;`
  and `text/plain;;a=b` are media types. Whitespace that ends the text, after no `;`, is refused.
- **A parameter's name** is RFC 9110's `token`, of any length. RFC 6838 section 4.3 gives it the
  grammar of a `restricted-name`, which has no place for the `*` of the names RFC 2231 and
  RFC 8187 make (`title*`, `name*0`); the library reads the field's own grammar.
- **A quoted string** is RFC 9110 section 5.6.4's, without `obs-text`: a character beyond ASCII,
  quoted or escaped, is refused. Every other character beyond ASCII is refused by the grammar
  itself. `obs-text` is octets, U+0080 to U+00FF one character an octet, and a port reads text:
  it cannot tell a field held one character an octet from one decoded as UTF-8. For the second
  the refusal is right; for the first it is a false refusal. The library takes the refusal for
  both. An option reading the first is recorded and not built: U+0080 to U+00FF admitted in a
  quoted value and after a `\`, everything above refused. It would move sixteen of the 44 texts of
  `choice-obs-text` to accepted, those holding nothing above U+00FF, and no text of another family.
  The 20 cases of octets there are refused by the same choice: RFC 9110 reads each of them.
- **A parameter named twice**, its names compared without ASCII case, is refused (RFC 6838
  section 4.3: "It is an error for a specific parameter to be specified more than once").
- **A media range**, a type or a subtype that is `*`, is refused: it is `Accept`'s pattern over
  media types, and `*` is no `restricted-name` character.
- **A media type is made only by a read.** No port has a value to write that was not read from a
  text, so no case holds `value`: every accepted case's `written` is the writer's answer.

The value is an object:

| Key | Holds |
|---|---|
| `type` | the type, in lower case |
| `subtype` | the subtype, in lower case |
| `parameters` | an object of each parameter's name, in lower case, to its value: a token as written, a quoted string without its quotes and with each `quoted-pair` read to the character it escapes, and the value of `charset` in lower case (RFC 9110 section 8.3.2: its values are case-insensitive) |
| `suffix` | where the subtype holds a `+`, RFC 6839's structured syntax suffix, the text after its last `+`, possibly empty; absent otherwise |

`written` is the canonical text: the type, `/`, the subtype, then for each parameter in ascending
order of its name, by the code points of its lower case, `;`, the name, `=` and the value, written
as a token where it is a non-empty run of `tchar` and otherwise as a quoted string, `"` and `\`
escaped by `\`, with no whitespace. Which spelling is canonical is the library's choice. RFC 9110
makes names case-insensitive (sections 5.6.6 and 8.3.1) and a token equal to its quoted form
(section 5.6.6). RFC 6838 section 4.3 attaches no meaning to the order of the parameters, and RFC
9110 says nothing of it. Neither makes a rule of one spelling. Every accepted case's `written` rests
on that choice, and the `choice-canonical-text` family aims at it.

### The length of a text

A parser of `media-type` holds the length of the text it reads to two options, before the text is
parsed. Each is an integer.

| Option | Admits | Where a case does not set it |
|---|---|---|
| `min_length` | a text of at least this length, 0 or more | any length |
| `max_length` | a text of at most this length, 1 to 8,192 | 1,024 |

The length is the text's code points (Indexes and lengths), of the text as it is written, its
whitespace and its quoting with it. A media type is ASCII, so the unit changes no media type's
answer, but only why a text beyond ASCII is refused: for its length where its code points break an
option, and otherwise for its form. A read of a range holds the range's length.

A text of a length they refuse is refused for that, whatever else is wrong with it, naming the
option and no index. The refusal is a constraint on the text: there is no media type to judge or to
hand back.

### A text given as octets

A port whose string is octets, as Go's is, or whose read takes either, as a read in Rust may, has
one read for a text and its octets. `media-type` and `restricted-name` read them, and so do four
formats of the field grammar (The field grammar's octets). The cases that hold `octets` are of
octets that are no UTF-8.

- **The length of a text** is its code points, each whole character and each maximal subpart one.
- **The 127 characters** that `TYPE_LENGTH` and `SUBTYPE_LENGTH` judge are counted as characters
  there too, those UTF-8 decodes the octets to: each whole character one, and each maximal subpart
  of an ill-formed sequence (Unicode section 3.9) one, the one U+FFFD a decoder puts in its place.
  So a name of 126 letters and an `é`, 128 octets, is refused for the `é` and not for its length.
  127 letters and then the octet BF, or FF, are refused for `TYPE_LENGTH`, and so are 64 letters, BF
  and 63 letters. `E2 82`, a character cut short, is one character, and `C0 80` two.
- **Every other rule takes the octets one at a time**, each in its own place. An octet beyond ASCII
  is outside every part of a media type, whether it begins a character, continues one or does
  neither, and a whole character is refused at its first octet. An index is that of the octet
  refused. A name is empty where it holds no octet, and a range where it is one octet, a `*`. So a
  type that is BF alone, one character, is refused for `TYPE_CHARACTER` at 0, as one that is `*` and
  then BF is.
- **Octets that are no UTF-8 are no `restricted-name`**, which answers `false` of them.

A `max_length` of 0 is one that a caller sets and is refused, and no option left out. A language
whose options are fields with a zero value tells the two apart, as with a pointer in Go. A port
whose type for an option cannot hold a number that a case states cannot be given it, and that is its
refusal. Two cases state one below 0, `choice-length-limit.refused.1` and `.2`, which an unsigned
integer cannot hold. Its reader passes those, as cases run and not skipped, and asserts their
number.

The default and the upper bound are the library's own: RFC 9110 bounds no field value, and RFC 6838
only a name. A limit is on a text that is read, and the canonical text is never longer than the text
it was read from. `restricted-name` has neither option, since RFC 6838 bounds a name at 127, and no
option of `types` or `suffixes` is held to them.

### `restricted-name`

A name is judged alone, as the library judges a type, a subtype or a suffix given to its options.
The format answers whether the text is a `restricted-name`: `accepted` is `true` or `false`, and
no case states a reason or an index. Why a name is not one is the media type's question: a name
that is not one is refused as a media type's type would be, for `TYPE_LENGTH` or
`TYPE_CHARACTER`.

### The field grammar

The formats from `tchar` to `field-value` are RFC 9110 section 5's grammar of a field, as questions
a caller asks of a text apart from any media type (ltr8-io/ltr8-http#52). The owner's ruling on what
they read is recorded in [`docs/surface.md`](../../docs/surface.md), The field grammar. A read of a
range of a larger text is the reader's, as for every format (Judging a case). No format of the
field grammar takes options, and none has a maximum length, by the ruling: each reads its text
once, and the reader of a field bounds the field.

`ows-char`, `ows-end` and `ows-start` await the owner's ruling. Their answers are RFC 9110's, and
the questions may change or go.

What a case of each format holds, and what a port answers:

| Format | A case holds | A port answers | Capabilities its cases mark |
|---|---|---|---|
| `tchar`, `ows-char` | `input`, one code point, and `accepted` | `true` or `false` | `lone_surrogates` |
| `token`, `field-name` | `input` or `octets`, and `accepted` | `true` or `false` | `octets`, `lone_surrogates` |
| `token-end`, `token-start`, `ows-end`, `ows-start` | `input`, and `accepted` | an index, an integer, in code points | `lone_surrogates` |
| `quoted-string` | `input` or `octets`, and `accepted` or `refused` | the text quoted, or a refusal's reason and index | `octets`, `lone_surrogates` |
| `field-value` | `input` or `octets`, and `accepted` or `refused` | the text itself, or a refusal's reason and index | `octets`, `lone_surrogates` |
| `token-or-quoted-string` | `value`, and `written` or `refused` | the text written, or a refusal, of which the case states the reason and no index | `lone_surrogates`, `QUOTED_CHARACTER` |

**A read of a range.** The suite cannot see a read that strays outside its range, so a reader
sets one up. It asks each case of every read of a range its port has, with the case's text inside a
longer one, and the answer must be the whole text's, an index shifted by where the range begins.
What stands on each side is chosen so that a read past either end changes the answer: a `tchar`
about a `token`, a field name and a run of `tchar`; a space about a run of whitespace and a field
value; a `"` about a quoted string. Before the range stands a character beyond U+FFFF as well, so
that an index in UTF-16 units or octets parts from one in code points. Text that changes no answer
when it is read catches nothing.

### `tchar` and `ows-char`

The input is one code point. `tchar` answers whether it is a `tchar` (section 5.6.2): a letter or
a digit of ASCII, or one of ``! # $ % & ' * + - . ^ _ ` | ~``. `ows-char` answers whether it is a
field's whitespace, a space or a tab, the characters of section 5.6.3's `OWS`, `RWS` and `BWS`, and
nothing else. A port whose question takes a code point is given the input's one; a lone surrogate
is a code point, and its cases mark `lone_surrogates`. The code points asked are every one to
U+00FF; those whose low 8 or 16 bits, whose fullwidth fold or whose offset as a tag is one of the
symbols of a `tchar`, `A`, `Z`, `a`, `z`, `0`, `9`, a space or a tab; the other letters, digits and
spaces a host's classes take; the ends of the surrogates; and U+10FFFF.

A port whose text is UTF-16, as Java's and JavaScript's are, gives its question the code point the
input holds, two units beyond U+FFFF. A port whose character question takes a UTF-16 unit alone,
and no code point, asks it of each unit of such a character, and each answer is `false`: no
surrogate is a `tchar` or whitespace. Every other format reads a character beyond U+FFFF as one
code point, which a port of UTF-16 holds as two units and counts as one in every index.

### `token` and `field-name`

`token` answers whether the text is one or more `tchar` (section 5.6.2), and `field-name` whether it
is a field name, which section 5.1 makes a `token`. The two formats are asked the same texts. A
field name compares without ASCII case, which neither judges. Neither is RFC 9651's Token, which
must begin with a letter or `*` and may hold `:` and `/`: the cases hold texts on which the two
part.

### `token-end`, `token-start`, `ows-end` and `ows-start`

Each answers an index into the text. `token-end` is where the run of `tchar` that begins the text
ends, and `token-start` where the run of `tchar` that ends the text begins; `ows-end` and
`ows-start` are the same of a run of spaces and tabs. A run may be empty, and none of them refuses:
`token-end` of a text that does not begin with a `tchar` is 0, and `token-start` of one that does
not end with one is its length. `accepted` is the index, counted in code points as every index is
(Indexes and lengths). A port whose index counts another unit converts it, and a read of a range
answers an index from the larger text's start, as a refusal's index is. The cases hold runs after
characters beyond U+FFFF, where code points, UTF-16 units and octets part.

### `quoted-string`

The text is the whole of one `quoted-string` (section 5.6.4): `"`, any number of `qdtext` and
`quoted-pair`, and `"`, with nothing after it. A `qdtext` is a tab, a space or a visible ASCII
character but `"` and `\`. A `quoted-pair` is `\` and a tab, a space or a visible ASCII character.
`obs-text` is refused, by the ruling (The field grammar beyond ASCII). `accepted` is the text
quoted: the characters between the quotes, each `quoted-pair` read as the character after its `\`,
since a recipient "MUST handle a quoted-pair as if it were replaced by the octet following the
backslash". A `quoted-string` is not RFC 9651's String, which admits no tab and whose `\` escapes
`"` and `\` alone.

### `token-or-quoted-string`

The writer of a value as section 5.6.6 writes a parameter's value. A case holds a `value`, a text,
and `written` is the value itself where it is a `token`. Otherwise it is `"`, the value with a `\`
before each `"` and `\` and before nothing else, and `"`, since section 5.6.4 says a sender
generates a `quoted-pair` for those two alone. The empty value is written `""`. Section 5.6.6 makes
a token and its quoted form equal; that a token is written as itself is the library's choice, the
one the issue states, and the media type writes each parameter's value by it. A value holding a
character no quoted string can hold, quoted or escaped, is refused for `QUOTED_CHARACTER`: an ASCII
control (CTL, RFC 5234, DEL among them) other than a tab, or a character beyond ASCII. It is a
writer's reason, held to the verdict alone (Judging a case). A port's writer whose refusal names an
index names the first such character of the value, counted in code points as every index is; a value
case states no index, so the port's own tests hold it. Each value written quoted is read back by
`quoted-string` to itself.

### `field-value`

`field-value` answers whether the text is a field value (section 5.5), and `accepted` is the text
itself, unchanged, by the ruling. A field value is `*field-content`: the empty text, or visible
ASCII characters, spaces and tabs that begin and end with a visible character. Whitespace at either
end is refused: "A field value does not include leading or trailing whitespace." Every ASCII control
(CTL, RFC 5234: U+0000 to U+001F and DEL) but a tab is refused. A C1 control, U+0080 to U+009F, is
beyond ASCII, and refused for `BEYOND_ASCII`. Section 5.5 calls a field value holding a CR, an LF or
a NUL "invalid and dangerous", and one holding another CTL "also invalid", though a recipient "MAY
retain such characters for the sake of robustness"; the library does not, by the ruling. `obs-text`
is refused, by the ruling.

### The field grammar beyond ASCII

RFC 9110 admits `obs-text`, the octets 0x80 to 0xFF, in a field value, in a quoted string and after
a `\`. The library refuses every character beyond ASCII in each, by the owner's ruling, as it
refuses them in a media type: a port reads text, and cannot tell a field read one character an octet
from one decoded as UTF-8. Every case whose verdict the ruling decides is in
`choice-field-obs-text`. A case that RFC 9110 refuses as well, such as a character beyond ASCII
before an ASCII control, stays in its own family, refused for the fault the library meets first. A
lone surrogate is no `obs-text`, since it has no octets, and is refused by both.

### The field grammar's octets

`token`, `field-name`, `quoted-string` and `field-value` read octets (A text given as octets). The
octets are judged one at a time, each in its own place, as a media type's are: an octet from 0x80 is
no `tchar`, no `qdtext`, nothing a `quoted-pair` escapes and no `field-vchar`, whether it begins a
character, continues one or does neither, and an index is that of the octet. So `61 c3 a9 80` is no
field value, refused for `BEYOND_ASCII` at 1.

## The reasons

`media-type`, `quoted-string`, `field-value` and the writer `token-or-quoted-string` each have
reasons of their own. No other format gives one.

### Of `media-type`

A text whose length the options refuse is refused for that, before any reason below. The order a
media type is judged in decides the reason where a text breaks two rules: the `/`; then a media
range; then the type, by its length then its characters; then the subtype, the same way; then the
parameters from the left, each wholly before the next. A name that repeats an earlier one is found
after its own value and before whatever follows that value: `text/plain;a=1;a=` is refused for
`NO_VALUE`, and `text/plain;a=1;a=2` and then a space for `DUPLICATE_PARAMETER`. Within one
parameter, faults are met from the left: a quoted value never closed that holds a character it may
not is refused for that character, `QUOTED_CHARACTER`, and not for its opening `"`. An index is
where the reason says.

| Reason | What is wrong | `index` |
|---|---|---|
| `NO_SLASH` | the text holds no `/` | absent |
| `MEDIA_RANGE` | the type or the subtype is `*` | the `*` that is the type, or else the one that is the subtype: `**/*` is refused at 3 |
| `TYPE_LENGTH` | the type is empty, of no octet, or longer than 127 characters | 0 |
| `TYPE_CHARACTER` | a character of the type a `restricted-name` may not hold where it stands | that character |
| `SUBTYPE_LENGTH` | the subtype is empty, of no octet, or longer than 127 characters | the subtype's first, after the `/` |
| `SUBTYPE_CHARACTER` | a character of the subtype a `restricted-name` may not hold where it stands | that character |
| `TRAILING_WHITESPACE` | the text ends in spaces or tabs after no `;` | the first of them |
| `SEPARATOR` | a character other than `;` where a `;` or the end belongs | that character |
| `PARAMETER_NAME` | a parameter that is not a token name followed by `=` | the first character after the name's token characters, the text's length where it ends there |
| `UNCLOSED_QUOTE` | a quoted value with no closing `"` | the opening `"` |
| `QUOTED_PAIR` | a `\` in a quoted value not followed by a tab, a space or a visible ASCII character | the `\` |
| `QUOTED_CHARACTER` | a character a quoted value may not hold: a control, DEL or a character beyond ASCII | that character |
| `NO_VALUE` | a `=` followed by neither a quoted value nor a token character | the character after the `=`, the text's length where it ends there |
| `DUPLICATE_PARAMETER` | a parameter named, without case, as an earlier one is | the later name's first character |

`restricted-name` gives no reason: it answers whether.

### Of `quoted-string`

Faults are met from the left, and the first is the reason. A text that does not begin with `"` is
refused for that, whatever follows. Within the quotes, each character and each `\` is judged in
turn, so a string never closed that holds a character it may not is refused for that character, and
not for its opening `"`. What follows the closing `"` is judged last.

| Reason | What is wrong | `index` |
|---|---|---|
| `NO_OPENING_QUOTE` | the text does not begin with `"`, the empty text among them | 0 |
| `UNCLOSED_QUOTE` | no `"` closes the string | the opening `"` |
| `QUOTED_PAIR` | a `\` not followed by a tab, a space or a visible ASCII character, the end of the text among them | the `\` |
| `QUOTED_CHARACTER` | a character no `qdtext` is: an ASCII control (CTL, RFC 5234, DEL among them) other than a tab, or a character beyond ASCII | that character |
| `AFTER_CLOSING_QUOTE` | the text goes on after the closing `"` | the character after it |

`UNCLOSED_QUOTE`, `QUOTED_PAIR` and `QUOTED_CHARACTER` are a media type's reasons of the same
names, at the same index into the quoted value. What follows a media type's closing `"` is its
`SEPARATOR`.

### Of `field-value`

A space or a tab that begins the text is met first; then each character in turn, from the left;
then the spaces and tabs that end it. A text of whitespace alone is refused for
`LEADING_WHITESPACE`.

| Reason | What is wrong | `index` |
|---|---|---|
| `LEADING_WHITESPACE` | the text begins with a space or a tab | 0 |
| `CR_LF_OR_NUL` | a CR, an LF or a NUL | that character |
| `CONTROL` | an ASCII control (CTL, RFC 5234) other than a tab, a CR, an LF or a NUL; DEL among them | that character |
| `BEYOND_ASCII` | a character beyond ASCII, a C1 control among them | that character |
| `TRAILING_WHITESPACE` | the text ends in spaces or tabs | the first of them |

### Of `token-or-quoted-string`

The writer refuses a value for `QUOTED_CHARACTER` alone, and the case names no index, since a
value's refusal names none (A case). A port's writer that names one names the first character the
value holds that no quoted string can hold (`token-or-quoted-string`).

## The options

A parser of `media-type` takes `min_length` and `max_length` (The length of a text), and the options
below, each unset until given. They judge the media type read, once the text is one: a text that is
not one is refused for that first. They are judged in the order listed, and the constraint named is
the first broken.

| Option | Value | Admits | Constraint |
|---|---|---|---|
| `allow_parameters` | a boolean; unset is `true` | where `false`, only a media type with no parameter (`text/plain;` has none) | `allow_parameters` |
| `types` | an array of names | a type that is one of them, compared without ASCII case | `types` |
| `suffixes` | an array of names | a subtype that is one of them or ends `+` and one of them, compared without ASCII case | `suffixes` |

A list is a set: one that names a thing twice, in one case or in two, admits what it would named
once.

A parser is not built, and the case is `{"options": true}`, where `types` or `suffixes` is empty,
which would admit nothing, where `min_length` is negative, where `max_length` is 0, negative or
above 8,192, where `min_length` is above `max_length`, set or by default, where `types` holds a name
that is no `restricted-name`, or where `suffixes` holds one that is none or holds a `+`. Options are
the library's own surface, which no RFC speaks of; their answers are this README's.

## The capabilities

| Capability | Cases | A port lacks it where |
|---|---:|---|
| `octets` | 471 | it has no read that takes octets |
| `lone_surrogates` | 299 | its string cannot hold a lone surrogate, or is octets |
| `QUOTED_CHARACTER` | 164 | the text it writes from cannot hold an ASCII control, DEL among them, or a character beyond ASCII |

## The families

| Family | Cases | What it aims at | Answers from |
|---|---:|---|---|
| [`beyond-ascii`](beyond-ascii.json) | 169 | Characters beyond ASCII in each part, after 126 and 127 characters of a name, and of each leading octet of UTF-8 in names of 127 characters and 128 | RFC 6838 section 4.2, RFC 9110 section 5.6.2 |
| [`choice-canonical-text`](choice-canonical-text.json) | 32 | Spellings of one media type, written as the one canonical text | the library's choice, this README |
| [`choice-field-obs-text`](choice-field-obs-text.json) | 239 | Characters beyond ASCII in a field value, in a quoted string, alone and after a `\`, and in a value to be written, refused, and octets that are no UTF-8 there | the owner's ruling, `docs/surface.md`, against RFC 9110 sections 5.5 and 5.6.4's `obs-text` |
| [`choice-length-limit`](choice-length-limit.json) | 97 | Texts at the length limit and past it in code points, by default, set lower, set higher and to its upper bound, and below and at a least length, media types and not, in ASCII and beyond it, with characters of each leading octet of UTF-8 and lone surrogates, and octets that are no UTF-8; lengths that admit nothing | this README, The length of a text |
| [`choice-obs-text`](choice-obs-text.json) | 64 | Characters beyond ASCII in a quoted value, and octets that are no UTF-8, refused | the library's choice, against RFC 9110 section 5.6.4's `obs-text` |
| [`field-octets`](field-octets.json) | 112 | Octets that are no UTF-8 alone, first, later and last in a token, a field name and a field value, beside whitespace and a control in a field value, and in each place about a quoted string's quotes | RFC 9110 sections 5.1, 5.5, 5.6.2 and 5.6.4; this README, The field grammar's octets |
| [`field-sampled`](field-sampled.json) | 305 | Quoted strings and field values drawn at random from quotes, backslashes, whitespace, separators, controls and characters beyond ASCII | RFC 9110 sections 5.5 and 5.6.4 |
| [`field-values`](field-values.json) | 803 | Every ASCII character alone, first, later and last in a field value, whitespace at each end and between, values of fields, and two faults in one text | RFC 9110 section 5.5; this README, Of `field-value` |
| [`first-fault`](first-fault.json) | 39 | Texts breaking two rules, refused for the one judged first, a name that repeats among them, before each fault that may follow its value | this README's order |
| [`host-patterns`](host-patterns.json) | 75 | Texts that a host's pattern or its classes of characters take and the grammar does not: digits of other scripts, letters that fold to ASCII's, a line's end where a pattern's `$` may match; lists of an option that name one thing twice | RFC 6838 section 4.2, RFC 9110 sections 5.6.2, 5.6.3; this README, The options |
| [`media-ranges`](media-ranges.json) | 24 | `Accept`'s media ranges, `*` beside other characters, and a type beyond ASCII before `/*` | RFC 6838 section 4.2, RFC 9110 section 12.5.1; The choices |
| [`module-tables`](module-tables.json) | 49 | Texts first stated in one port's own test tables; no port is the reference | as each case's rule |
| [`names`](names.json) | 543 | Every ASCII character first and later in the type and the subtype, and every length about 127 | RFC 6838 section 4.2, against RFC 9110's `token`: The choices |
| [`no-utf8`](no-utf8.json) | 274 | Octets that are no UTF-8: in each place of a media type and at its end, beside a whole character beyond ASCII and beside other faults, and in names of 127 characters and about it | RFC 6838 section 4.2, RFC 9110 section 5.6; this README, A text given as octets |
| [`options`](options.json) | 187 | `allow_parameters`, `types`, `suffixes`, alone and together, and refused, empty among them | this README |
| [`ows-chars`](ows-chars.json) | 382 | Whether a code point is a space or a tab: the code points of `tchars` | RFC 9110 section 5.6.3 |
| [`ows-runs`](ows-runs.json) | 542 | Where a run of spaces and tabs that begins a text ends and where one that ends it begins: every ASCII character within one, line ends and a host's other spaces, and characters beyond ASCII before and after | RFC 9110 section 5.6.3 |
| [`parameters`](parameters.json) | 636 | Whitespace about `;`, empty parameters, every ASCII character in a name and a value, names and values missing, names repeated, and among 40 names ascending and descending | RFC 9110 sections 5.6.2, 5.6.6, 8.3.1; RFC 6838 section 4.3; The choices |
| [`quoted`](quoted.json) | 280 | Every ASCII character quoted and escaped, empty and unclosed strings | RFC 9110 section 5.6.4 |
| [`quoted-strings`](quoted-strings.json) | 1,037 | Every ASCII character in a quoted string alone and between others, escaped alone and between others, after its closing quote and in one never closed; empty, unclosed and long strings; two faults in one text | RFC 9110 section 5.6.4; this README, Of `quoted-string` |
| [`restricted-names`](restricted-names.json) | 326 | Whether a text is a `restricted-name`: every ASCII character first and later, every length about 127 | RFC 6838 section 4.2 |
| [`rfc-examples`](rfc-examples.json) | 64 | The media types RFC 9110, RFC 6838, RFC 6839 and RFC 2046 write, and types RFCs register | each RFC |
| [`sampled`](sampled.json) | 300 | Texts drawn at random from names, separators, parameters and quoted strings | as each case's rule |
| [`tchars`](tchars.json) | 382 | Whether a code point is a `tchar`: every one to U+00FF, those whose narrowing, fullwidth fold or tag's offset is one of the bases the format's section names, a host's other letters, digits and spaces, the ends of the surrogates and U+10FFFF | RFC 9110 section 5.6.2 |
| [`token-or-quoted-strings`](token-or-quoted-strings.json) | 340 | Values written as a token or quoted: every ASCII character alone and between others, the empty value, long values, and values no quoted string can hold | RFC 9110 sections 5.6.4 and 5.6.6; this README, `token-or-quoted-string` |
| [`token-runs`](token-runs.json) | 542 | Where a run of `tchar` that begins a text ends and where one that ends it begins: every ASCII character within one, the empty text, and characters beyond ASCII before and after | RFC 9110 section 5.6.2 |
| [`tokens`](tokens.json) | 1,272 | Whether a text is a `token` and a field name: every ASCII character alone, first, later and last, long texts, names of fields, texts on which RFC 9651's Token and a `token` part, and characters beyond ASCII | RFC 9110 sections 5.1 and 5.6.2 |
| Total | 9,115 | | |

Every verdict and every value in the suite is computed twice: by `../tools/write_cases.py`'s
regular expressions, written from the ABNF of RFC 9110 sections 5.6 and 8.3.1 and RFC 6838 section
4.2, with its check of repeated names and its writer of the canonical text, and by its own scan,
written from this README's order, which shares nothing with them. A case is written only where the
two agree. The reason and the index are the scan's; the RFCs name neither. The expressions are run
again with `obs-text` admitted, as RFC 9110 admits it: a case on which that changes the verdict is
written only to `choice-obs-text`. They are run again with each choice below made the other way,
and a case on which that changes the verdict or the value accepted is listed with its choice.

The field grammar's answers are computed twice in the same way, by `../tools/fields.py`: by regular
expressions written from the ABNF of RFC 9110 sections 5.1, 5.5, 5.6.2, 5.6.3 and 5.6.4, with the
writer's rule, and by a scan written from this README's order, which shares nothing with them and
gives the reason and the index. A case is written only where the two agree, and a text only once
for a format. The expressions are run again with `obs-text` admitted: a case on which that changes
the verdict is written only to `choice-field-obs-text`. The writer then holds the families to what
this README says they hold, and stops where a case is missing: every ASCII character in each place
the format's section names; each reason at the first index it can have, and at a text's last
character where it can stand there; the code points about each bound of a class, U+0000, U+0009,
U+001F to U+0021, U+007E to U+0080, U+00FF and U+0100; a character beyond U+FFFF; a lone
surrogate; and the empty text.

## The limits

A limit is a refusal that no option moves, by the owner's rule of 2026-12-16
(ltr8-io-standards `docs/limits.md`): its receiver must store the value another way, or use
another reader. A case refused for a limit states its refusal as any other, and a reader maps
this list onto its port's kind of refusal.

No refusal of this library is a limit.

`max_length` is a constraint, which a caller raises up to its ceiling. A text over a
`max_length` at its ceiling can be moved no further.

| `max_length` of | Default | Ceiling |
|---|---:|---:|
| `media-type` | 1,024 | 8,192 |

## The choices

The families of the RFCs' answers hold cases whose answer rests on a choice the library makes
where the RFCs leave one open: between RFC 9110 and RFC 6838, where the two differ or one is
silent, or where neither says; and where RFC 9110 allows two spellings of one value. Each choice is
listed with every case outside the `choice-` families that rests on it: the case's verdict, the
value it accepts, or the text written, changes where the choice is made the other way. `check.py`
holds each list to the cases `write_cases.py` finds resting on its choice.

| Choice | Made by | Cases |
|---|---|---|
| The type and the subtype are RFC 6838 section 4.2's `restricted-name`, not RFC 9110 section 8.3.1's `token` | RFC 6838 section 4.2 | `names.type-first.34`, `names.subtype-first.32`, `names.type-first.36`, `names.subtype-first.34`, `names.type-first.37`, `names.subtype-first.35`, `names.type-first.38`, `names.type-later.38`, `names.subtype-first.36`, `names.subtype-later.36`, `names.type-first.39`, `names.subtype-first.37`, `names.type-first.40`, `names.type-later.40`, `names.subtype-first.38`, `names.subtype-later.38`, `names.type-first.43`, `names.type-later.43`, `names.subtype-first.41`, `names.subtype-later.41`, `names.type-first.44`, `names.subtype-first.42`, `names.type-first.46`, `names.subtype-first.44`, `names.type-first.47`, `names.subtype-first.45`, `names.type-first.94`, `names.subtype-first.92`, `names.type-first.95`, `names.subtype-first.93`, `names.type-first.96`, `names.type-later.96`, `names.subtype-first.94`, `names.subtype-later.94`, `names.type-first.124`, `names.type-later.124`, `names.subtype-first.122`, `names.subtype-later.122`, `names.type-first.126`, `names.type-later.126`, `names.subtype-first.124`, `names.subtype-later.124`, `names.type-length.6`, `names.subtype-length.6`, `names.subtype-length-params.6`, `names.type-length.7`, `names.subtype-length.7`, `names.subtype-length-params.7`, `names.type-length.8`, `names.subtype-length.8`, `names.subtype-length-params.8`, `media-ranges.range.1`, `media-ranges.range.2`, `media-ranges.range.3`, `media-ranges.range.4`, `media-ranges.range.5`, `media-ranges.range.6`, `media-ranges.range.10`, `media-ranges.range.11`, `media-ranges.range.12`, `media-ranges.range.13`, `media-ranges.range.14`, `media-ranges.range.15`, `media-ranges.range.18`, `media-ranges.range.19`, `media-ranges.range.21`, `first-fault.order.2`, `first-fault.order.3`, `first-fault.order.6`, `first-fault.order.7`, `first-fault.order.8`, `first-fault.order.9`, `options.admits.14`, `options.admits.30`, `options.admits.46`, `options.admits.62`, `options.admits.78`, `options.admits.94`, `options.admits.110`, `options.admits.126`, `options.admits.142`, `options.syntax-first.1`, `module-tables.media-type.3`, `module-tables.media-type.4`, `module-tables.media-type.5`, `module-tables.media-type.7`, `module-tables.media-type.8`, `module-tables.media-type.13`, `module-tables.media-type.14`, `sampled.drawn.9`, `sampled.drawn.46`, `sampled.drawn.118`, `sampled.drawn.163`, `sampled.drawn.168`, `sampled.drawn.290` |
| A parameter's name is RFC 9110 section 5.6.6's `token`, not RFC 6838 section 4.3's `restricted-name` | RFC 9110 section 5.6.6 | `parameters.name-first.34`, `parameters.name-first.36`, `parameters.name-first.37`, `parameters.name-first.38`, `parameters.name-later.38`, `parameters.name-first.39`, `parameters.name-first.40`, `parameters.name-later.40`, `parameters.name-first.43`, `parameters.name-later.43`, `parameters.name-first.44`, `parameters.name-first.46`, `parameters.name-first.47`, `parameters.name-first.95`, `parameters.name-first.96`, `parameters.name-first.97`, `parameters.name-later.97`, `parameters.name-first.125`, `parameters.name-later.125`, `parameters.name-first.127`, `parameters.name-later.127`, `parameters.long.1` |
| A parameter named twice is refused, by RFC 6838 section 4.3; RFC 9110 is silent | RFC 6838 section 4.3 | `parameters.repeated.1`, `parameters.repeated.2`, `parameters.repeated.3`, `parameters.repeated.4`, `parameters.repeated.5`, `parameters.repeated.6`, `parameters.repeated.10`, `parameters.repeated-among-many.1`, `parameters.repeated-among-many.2`, `parameters.repeated-among-many.3`, `parameters.repeated-among-many.4`, `parameters.repeated-among-many.5`, `parameters.repeated-among-many.6`, `parameters.repeated-among-many.7`, `parameters.repeated-among-many.8`, `parameters.repeated-among-many.9`, `parameters.repeated-among-many.10`, `parameters.repeated-among-many.11`, `parameters.repeated-among-many.12`, `module-tables.media-type.30`, `sampled.drawn.156` |
| The suffix of a subtype ending in `+` is empty, and not absent | this README | `names.both.3`, `options.admits.15`, `options.admits.31`, `options.admits.63` |
| `accepted` holds the type, the subtype and the parameters' names in lower case, and `charset`'s value folded | this README; RFC 6838 sections 4.2 and 4.3 and RFC 9110 section 8.3.2 make each case-insensitive | `rfc-examples.example.2`, `rfc-examples.example.4`, `rfc-examples.example.5`, `rfc-examples.example.60`, `names.type-first.65`, `names.type-later.65`, `names.subtype-first.63`, `names.subtype-later.63`, `names.type-first.66`, `names.type-later.66`, `names.subtype-first.64`, `names.subtype-later.64`, `names.type-first.67`, `names.type-later.67`, `names.subtype-first.65`, `names.subtype-later.65`, `names.type-first.68`, `names.type-later.68`, `names.subtype-first.66`, `names.subtype-later.66`, `names.type-first.69`, `names.type-later.69`, `names.subtype-first.67`, `names.subtype-later.67`, `names.type-first.70`, `names.type-later.70`, `names.subtype-first.68`, `names.subtype-later.68`, `names.type-first.71`, `names.type-later.71`, `names.subtype-first.69`, `names.subtype-later.69`, `names.type-first.72`, `names.type-later.72`, `names.subtype-first.70`, `names.subtype-later.70`, `names.type-first.73`, `names.type-later.73`, `names.subtype-first.71`, `names.subtype-later.71`, `names.type-first.74`, `names.type-later.74`, `names.subtype-first.72`, `names.subtype-later.72`, `names.type-first.75`, `names.type-later.75`, `names.subtype-first.73`, `names.subtype-later.73`, `names.type-first.76`, `names.type-later.76`, `names.subtype-first.74`, `names.subtype-later.74`, `names.type-first.77`, `names.type-later.77`, `names.subtype-first.75`, `names.subtype-later.75`, `names.type-first.78`, `names.type-later.78`, `names.subtype-first.76`, `names.subtype-later.76`, `names.type-first.79`, `names.type-later.79`, `names.subtype-first.77`, `names.subtype-later.77`, `names.type-first.80`, `names.type-later.80`, `names.subtype-first.78`, `names.subtype-later.78`, `names.type-first.81`, `names.type-later.81`, `names.subtype-first.79`, `names.subtype-later.79`, `names.type-first.82`, `names.type-later.82`, `names.subtype-first.80`, `names.subtype-later.80`, `names.type-first.83`, `names.type-later.83`, `names.subtype-first.81`, `names.subtype-later.81`, `names.type-first.84`, `names.type-later.84`, `names.subtype-first.82`, `names.subtype-later.82`, `names.type-first.85`, `names.type-later.85`, `names.subtype-first.83`, `names.subtype-later.83`, `names.type-first.86`, `names.type-later.86`, `names.subtype-first.84`, `names.subtype-later.84`, `names.type-first.87`, `names.type-later.87`, `names.subtype-first.85`, `names.subtype-later.85`, `names.type-first.88`, `names.type-later.88`, `names.subtype-first.86`, `names.subtype-later.86`, `names.type-first.89`, `names.type-later.89`, `names.subtype-first.87`, `names.subtype-later.87`, `names.type-first.90`, `names.type-later.90`, `names.subtype-first.88`, `names.subtype-later.88`, `names.both.3`, `parameters.name-first.66`, `parameters.name-later.66`, `parameters.name-first.67`, `parameters.name-later.67`, `parameters.name-first.68`, `parameters.name-later.68`, `parameters.name-first.69`, `parameters.name-later.69`, `parameters.name-first.70`, `parameters.name-later.70`, `parameters.name-first.71`, `parameters.name-later.71`, `parameters.name-first.72`, `parameters.name-later.72`, `parameters.name-first.73`, `parameters.name-later.73`, `parameters.name-first.74`, `parameters.name-later.74`, `parameters.name-first.75`, `parameters.name-later.75`, `parameters.name-first.76`, `parameters.name-later.76`, `parameters.name-first.77`, `parameters.name-later.77`, `parameters.name-first.78`, `parameters.name-later.78`, `parameters.name-first.79`, `parameters.name-later.79`, `parameters.name-first.80`, `parameters.name-later.80`, `parameters.name-first.81`, `parameters.name-later.81`, `parameters.name-first.82`, `parameters.name-later.82`, `parameters.name-first.83`, `parameters.name-later.83`, `parameters.name-first.84`, `parameters.name-later.84`, `parameters.name-first.85`, `parameters.name-later.85`, `parameters.name-first.86`, `parameters.name-later.86`, `parameters.name-first.87`, `parameters.name-later.87`, `parameters.name-first.88`, `parameters.name-later.88`, `parameters.name-first.89`, `parameters.name-later.89`, `parameters.name-first.90`, `parameters.name-later.90`, `parameters.name-first.91`, `parameters.name-later.91`, `options.admits.8`, `options.admits.16`, `options.admits.24`, `options.admits.32`, `options.admits.48`, `options.admits.56`, `options.admits.72`, `options.admits.88`, `options.admits.104`, `module-tables.media-type.32`, `module-tables.media-type.43`, `module-tables.media-type.44`, `sampled.drawn.1`, `sampled.drawn.17`, `sampled.drawn.27`, `sampled.drawn.35`, `sampled.drawn.75`, `sampled.drawn.77`, `sampled.drawn.80`, `sampled.drawn.117`, `sampled.drawn.172`, `sampled.drawn.178`, `sampled.drawn.186`, `sampled.drawn.248`, `sampled.drawn.270`, `sampled.drawn.295` |
| A value that is a `token` is written as itself, and not quoted; RFC 9110 section 5.6.6 makes the two equal | this README, `token-or-quoted-string` | `token-or-quoted-strings.alone.34`, `token-or-quoted-strings.inside.34`, `token-or-quoted-strings.alone.36`, `token-or-quoted-strings.inside.36`, `token-or-quoted-strings.alone.37`, `token-or-quoted-strings.inside.37`, `token-or-quoted-strings.alone.38`, `token-or-quoted-strings.inside.38`, `token-or-quoted-strings.alone.39`, `token-or-quoted-strings.inside.39`, `token-or-quoted-strings.alone.40`, `token-or-quoted-strings.inside.40`, `token-or-quoted-strings.alone.43`, `token-or-quoted-strings.inside.43`, `token-or-quoted-strings.alone.44`, `token-or-quoted-strings.inside.44`, `token-or-quoted-strings.alone.46`, `token-or-quoted-strings.inside.46`, `token-or-quoted-strings.alone.47`, `token-or-quoted-strings.inside.47`, `token-or-quoted-strings.alone.49`, `token-or-quoted-strings.inside.49`, `token-or-quoted-strings.alone.50`, `token-or-quoted-strings.inside.50`, `token-or-quoted-strings.alone.51`, `token-or-quoted-strings.inside.51`, `token-or-quoted-strings.alone.52`, `token-or-quoted-strings.inside.52`, `token-or-quoted-strings.alone.53`, `token-or-quoted-strings.inside.53`, `token-or-quoted-strings.alone.54`, `token-or-quoted-strings.inside.54`, `token-or-quoted-strings.alone.55`, `token-or-quoted-strings.inside.55`, `token-or-quoted-strings.alone.56`, `token-or-quoted-strings.inside.56`, `token-or-quoted-strings.alone.57`, `token-or-quoted-strings.inside.57`, `token-or-quoted-strings.alone.58`, `token-or-quoted-strings.inside.58`, `token-or-quoted-strings.alone.66`, `token-or-quoted-strings.inside.66`, `token-or-quoted-strings.alone.67`, `token-or-quoted-strings.inside.67`, `token-or-quoted-strings.alone.68`, `token-or-quoted-strings.inside.68`, `token-or-quoted-strings.alone.69`, `token-or-quoted-strings.inside.69`, `token-or-quoted-strings.alone.70`, `token-or-quoted-strings.inside.70`, `token-or-quoted-strings.alone.71`, `token-or-quoted-strings.inside.71`, `token-or-quoted-strings.alone.72`, `token-or-quoted-strings.inside.72`, `token-or-quoted-strings.alone.73`, `token-or-quoted-strings.inside.73`, `token-or-quoted-strings.alone.74`, `token-or-quoted-strings.inside.74`, `token-or-quoted-strings.alone.75`, `token-or-quoted-strings.inside.75`, `token-or-quoted-strings.alone.76`, `token-or-quoted-strings.inside.76`, `token-or-quoted-strings.alone.77`, `token-or-quoted-strings.inside.77`, `token-or-quoted-strings.alone.78`, `token-or-quoted-strings.inside.78`, `token-or-quoted-strings.alone.79`, `token-or-quoted-strings.inside.79`, `token-or-quoted-strings.alone.80`, `token-or-quoted-strings.inside.80`, `token-or-quoted-strings.alone.81`, `token-or-quoted-strings.inside.81`, `token-or-quoted-strings.alone.82`, `token-or-quoted-strings.inside.82`, `token-or-quoted-strings.alone.83`, `token-or-quoted-strings.inside.83`, `token-or-quoted-strings.alone.84`, `token-or-quoted-strings.inside.84`, `token-or-quoted-strings.alone.85`, `token-or-quoted-strings.inside.85`, `token-or-quoted-strings.alone.86`, `token-or-quoted-strings.inside.86`, `token-or-quoted-strings.alone.87`, `token-or-quoted-strings.inside.87`, `token-or-quoted-strings.alone.88`, `token-or-quoted-strings.inside.88`, `token-or-quoted-strings.alone.89`, `token-or-quoted-strings.inside.89`, `token-or-quoted-strings.alone.90`, `token-or-quoted-strings.inside.90`, `token-or-quoted-strings.alone.91`, `token-or-quoted-strings.inside.91`, `token-or-quoted-strings.alone.95`, `token-or-quoted-strings.inside.95`, `token-or-quoted-strings.alone.96`, `token-or-quoted-strings.inside.96`, `token-or-quoted-strings.alone.97`, `token-or-quoted-strings.inside.97`, `token-or-quoted-strings.alone.98`, `token-or-quoted-strings.inside.98`, `token-or-quoted-strings.alone.99`, `token-or-quoted-strings.inside.99`, `token-or-quoted-strings.alone.100`, `token-or-quoted-strings.inside.100`, `token-or-quoted-strings.alone.101`, `token-or-quoted-strings.inside.101`, `token-or-quoted-strings.alone.102`, `token-or-quoted-strings.inside.102`, `token-or-quoted-strings.alone.103`, `token-or-quoted-strings.inside.103`, `token-or-quoted-strings.alone.104`, `token-or-quoted-strings.inside.104`, `token-or-quoted-strings.alone.105`, `token-or-quoted-strings.inside.105`, `token-or-quoted-strings.alone.106`, `token-or-quoted-strings.inside.106`, `token-or-quoted-strings.alone.107`, `token-or-quoted-strings.inside.107`, `token-or-quoted-strings.alone.108`, `token-or-quoted-strings.inside.108`, `token-or-quoted-strings.alone.109`, `token-or-quoted-strings.inside.109`, `token-or-quoted-strings.alone.110`, `token-or-quoted-strings.inside.110`, `token-or-quoted-strings.alone.111`, `token-or-quoted-strings.inside.111`, `token-or-quoted-strings.alone.112`, `token-or-quoted-strings.inside.112`, `token-or-quoted-strings.alone.113`, `token-or-quoted-strings.inside.113`, `token-or-quoted-strings.alone.114`, `token-or-quoted-strings.inside.114`, `token-or-quoted-strings.alone.115`, `token-or-quoted-strings.inside.115`, `token-or-quoted-strings.alone.116`, `token-or-quoted-strings.inside.116`, `token-or-quoted-strings.alone.117`, `token-or-quoted-strings.inside.117`, `token-or-quoted-strings.alone.118`, `token-or-quoted-strings.inside.118`, `token-or-quoted-strings.alone.119`, `token-or-quoted-strings.inside.119`, `token-or-quoted-strings.alone.120`, `token-or-quoted-strings.inside.120`, `token-or-quoted-strings.alone.121`, `token-or-quoted-strings.inside.121`, `token-or-quoted-strings.alone.122`, `token-or-quoted-strings.inside.122`, `token-or-quoted-strings.alone.123`, `token-or-quoted-strings.inside.123`, `token-or-quoted-strings.alone.125`, `token-or-quoted-strings.inside.125`, `token-or-quoted-strings.alone.127`, `token-or-quoted-strings.inside.127`, `token-or-quoted-strings.forms.2`, `token-or-quoted-strings.forms.3`, `token-or-quoted-strings.forms.21`, `token-or-quoted-strings.forms.29`, `token-or-quoted-strings.forms.30` |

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

`fields.py` writes the field grammar's families, which `write_cases.py` writes beside the media
type's. `ltr8cases.py` and `ruff.toml` are ltr8-io-standards' shared code, copied byte for byte;
they are changed there and synced. A new case goes at the end of its group in `write_cases.py` or
`fields.py`, so that no id moves; a new family is a new file here, written by the tool, with its
row in the table above.
