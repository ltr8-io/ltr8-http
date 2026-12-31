# The conformance suite

This directory is the conformance suite of ltr8-http: cases of texts and answers, in JSON, that
every port must answer as stated. Each port has one test, its reader, that reads every file here
and checks every case against the library. This README is everything a reader's author needs. Its
first sections are the contract every ltr8 hub's suite shares, held byte for byte with
ltr8-io-standards' `docs/case-format.md`; the later ones are this hub's formats, options, values,
reasons and families.

A port reads the suite at a pinned commit of this hub, or a checkout the hub's checker has
passed.

The cases are written to version 3 of the case format.

<!-- common: begin -->
## The version

This is version 3 of the case format. The version is raised when a reader written to the last one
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
  as this README's table of options says for the format, for its read and its write alike. An
  option the object does not name is unset, and one this README gives a default then holds it.
  Which reads and writes the question is asked of follows from the object (Judging a case). An
  option whose value is a list is the set the list holds, never a way of saying the option is unset.
  A list this README says admits what it holds admits nothing when it is empty, so no parser is made
  with it and the case refuses the options; a list that excludes what it holds excludes nothing when
  it is empty, and the parser is made as the options are written.
- At most one of:
  - `input`: a text value (below), read by the format.
  - `octets`: a string of lower-case base16 digits, the octets read by a format this README says
    reads octets. It is used only where the octets are no UTF-8 of a text; a text's octets are
    stated as its `input`.
  - `value`: a value, in the shape this README gives the format, written by it under the case's
    `options`, or under none where it holds none.
- Then:
  - with `input` or `octets`, exactly one of `refused` and `accepted`, and `written` beside
    `accepted` exactly where this README says, of the format, that an accepted read holds it. A
    format may write values, through `value` cases, while its reads hold none, as where two hosts'
    types write two texts for one value read: one that reduces a rational and one that keeps its
    terms as read;
  - with `value`, exactly one of `refused` and `written`;
  - with none of the three, `refused`, holding `options`: the options build no parser.
- `refused`: an object with exactly one of these, in this order:
  - `reason`, a string, and `index`, an integer of zero or more. With `input` or `octets`, the
    reason is one of the format's reasons of a read in this README, and the port refuses the text
    with its syntax refusal, of that reason, at that index, and `index` is absent exactly where
    this README says the reason names no position. With `value`, the reason is a reason of a read
    of the format or one of its writer's reasons (Judging a case, A writer's reason), the port's
    write refuses the value for it, and `index` is absent: a value has no position, and the case
    states no text the write would have made. Where the reason is a read's, the port's refusal
    still carries its index into that text (Indexes and lengths), which the reader does not
    compare.
  - `constraint`, a string, the name of the option broken, as `options` names it, which the case
    sets or which has a default; or of a rule this README lists for the format: one its parser holds
    every value to, which no option sets. The port refuses with its constraint refusal, naming that
    option or rule, and no index. What breaks it is the value read, from a text of the format,
    unless this README says that the constraint is on the text, or that it is judged of the text
    before its form, as a length in the value's unit counted from the text's size: then the text is
    refused for it whether or not it is of the format, and a text not of the format gives no value.
    With `value`, the port's write refuses the value for it: the value breaks it, or the text the
    write would write breaks a length. A port names a constraint as it names the option or the rule,
    in its own casing: `max_length` is `MAX_LENGTH` or `maxLength`, and nothing else.
  - beside a `constraint` that bounds a length, `min_length`, `max_length` or `length`, and
    beside no other, `count`: an integer of zero or more, the count the bound was held to
    (Indexes and lengths). A read's refusal for a length of two units that the text is within
    holds none.
  - `options`, the value `true`: building a parser with the case's options is refused.
- `accepted`: the value read, in the shape this README gives the format. A format that answers
  only whether a text is of it reads no value: its `accepted` is `true` where the text is of it
  and `false` where it is not, and its `refused` is only ever the options.
- `written`: a text value, the text the format writes for the value under the case's options: the
  value read, for a case with `input` or `octets`, or `value`.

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
outside the text, or inside a character, fails the case; the reader takes for no index only the
port's sign of none, below.

A refusal's index has one rule, in every port. It counts from the start of the text, and not from
the start of a range of it that is read or written: of a read and of a write of a text, the text is
the caller's own. A refusal whose reason names no place carries no index: a port gives -1 where its
index is an integer that cannot be absent, as in Java and Go, and an absent index otherwise, as
`undefined` and `None`. A caller passes it through unchanged and reads no character by it. A write
of a text is refused as the read of that text, with the read's index. A write of a value refused for
a reason a read gives is refused as the read of the text the write would have made: the same reason,
and the same index, into that text. A case states no index for a writer's reason; a port's refusal
for one carries an index only where the hub's README says what it names, into the value the write
was given and counted as every index is, and no index otherwise. The index a caller's refusal is
handed counts from the start of the text it is handed with: where a write of a range hands it the
range's text, the index is into that text, and the library's own refusal, which carries the caller's
whole text, counts from that text's start. A case states the index of a read and of a write of a
text; it states none of a write of a value, since it states no text the write would have made, and
the reader compares none there, so that a port's own tests hold it.

A length a format judges a text by, a whole number of quanta or a maximum, counts code points too,
unless this README says otherwise for the format. Most texts are ASCII, where every unit agrees. A
length an option states of the value counts the value's own unit, which this README names for the
option.

A length an option states of the text counts its code points too, in every port. A lone surrogate
counts one, and so does a surrogate pair. Where the input is `octets`, each well-formed character of
their UTF-8 counts one, and so does each maximal subpart of an ill-formed sequence (the Unicode
Standard, section 3.9), the one U+FFFD a decoder puts in its place: `E2 82` is one, and `ED A0 80`,
the octets of an encoded surrogate, three.

A refusal for a length holds its `count` in the unit of the length it bounds, but as the next
paragraph says of a length of two units. Of a read, it is the code points of the text read, counted
as above, or the value's own unit where this README says the option counts the value. Of a write, it
is the same count of the text the write would have written, or of the value where the option counts
the value. The bound the count was held to is no key of a case (Judging a case, A refusal's
figures).

A length this README says counts the text in one read and the value in another, as a `max_length`
that holds a text's code points and, of a read that makes a value of more digits than its text, the
value's digits written out, is a length of two units. A refusal for one holds its `count` where the
text itself breaks the bound: the text's code points. Where the text is within the bound and the
value written out broke it, the refusal holds no `count`: the case states none, a port's refusal
carries none, which is the absent figure of its language, and a reader holds that it is absent. A
write of a text refuses as the read does. A write's refusal of a value for such a length always
holds one: the code points of the text it would have written. For an accepted text, a text written
and a write, a length of two units is a length on the text. A read whose text breaks the bound is
refused for a constraint on the text, and is not read again. A read whose text is within the bound
is refused for a constraint on the value, which broke it: it is read again and written again
(Judging a case, Refused, with a constraint), the length left out holding its default, or the figure
this README gives the read again, and not its ceiling, and the write's refusal is taken by its
constraint and a count that breaks the case's bound, since the case states none.

## Judging a case

A case with no `options` is asked of every read and every write the port has for the format: its
plain ones, and those of a parser made with no option. A case with `options` is asked of the
parser made with them alone. A parser is what a port makes from options to read the format, and to
write it where the format writes; in a port that has formats, it is the format made from them. The
questions a port may answer for a format are these, and the hub's `docs/surface.md` gives each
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
- a write of a value, of each host type the port writes for the format, into a text and, where the
  port writes octets, into octets;
- a write by parts;
- a write of a text, which writes the text as given;
- the check of a write, which answers whether a value, its parts or a text would be written.

In a language that raises nothing, as Go and Rust, the read that raises a refusal is the one that
returns it as an error. What this contract says of a refusal raised holds of one returned.

A reader asks a case through every one of these its port has. A port that lacks a question
declares nothing for it and skips no case: it may have no read of a range, no refusal answered
without raising, no write by parts, no write of a text, or no check of a write. A port that has
the question but cannot ask a case of it declares a capability (below): one whose write takes no
options declares `write_options`, and skips each `value` that holds an option this README's list
of the writer's options does not. The reader holds each answer to the case:

- **Refused, with a reason.** The raising read raises the port's syntax refusal for the format,
  whose reason is the case's and whose index is the case's, or has none where the case states none.
  The refusal answered without raising gives the same. Every other read refuses. A port that gives
  the format no raising read, only a boolean or an absent value, is held to the verdict alone.
- **Refused, with a constraint.** The raising read raises the port's constraint refusal, naming the
  case's option or rule and carrying the case's `count` where it holds one, and no count where the
  case holds none, of a length of two units, and the refusal answered without raising gives the
  same. Every other read refuses. The judgement of the value names the same too. To have the value,
  the reader reads the text again with the case's options, leaving out each that names a constraint
  on the value. One that names a constraint on the text stays, and so does one that says how a text
  is read. The reader then asks the judgement of that value by all the case's options, and writes
  that value through every write of the parser made with them all, and of no other: no bound is
  lifted for the write again, as a spelling out of bounds lifts one, and nothing it refuses is read
  back. Each write refuses as the rule of
  a write (below) says, in the read's order: the reader takes the case's constraint, with the case's
  `count` where it holds one, and of a length of two units the case holds no count for, with a count
  that breaks the case's bound, or a refusal for a length that the case sets, which the text the
  write would write breaks, and nothing else. For such a length it compares no `count`, since the
  case states no text written. A hub writes no case refused for a constraint on the value read whose
  value, written again under all the case's options, has a text that breaks a length held by its
  default, which the case does not set. Where a format has such a value, the hub states that write
  as a `value` case of its own, refused for that length with its `count`. The hub's checker cannot
  see such a case, since a refused read states no value: the hub's generator holds it. A length this
  README says counts the value is a constraint on the value as any other: its value is read again
  and written again, and the write's `count`, of the same value, is the case's. The reader asks
  neither where the constraint is on the text, as a length that counts the text is, since no value
  is judged and a write chooses its own spelling, nor where no read of the port gives the value, as
  where each holds the rule that is broken, or where the text, read without the constraint, is
  refused. Where a constraint left out is itself a length, its default holds in the read again, as
  for any option the case does not set, and not its ceiling; where this README says the read again
  sets it to a figure of its own, as the format's greatest length, the reader reads again so.
- **Refused, the options.** Making the parser with the case's options is refused. This is a
  verdict alone: a case never states why options admit nothing, and the names a port gives to why
  are its own, in its language's idiom.
- **Accepted.** Every read accepts, and the value read equals `accepted` as this README says for the
  format; the judgement of it by the case's options names nothing. Where the case holds `written`,
  every write of the parser the case is asked of, given the value read, writes exactly that text,
  but where the case is a spelling out of bounds (below). Wherever a reader asks a parser to write
  `written`, here and in a spelling out of bounds, it asks that same parser to read `written`, and
  holds the value it reads to the value the case's read gave, as the rule of a write says: the same
  value. The equality is of the values, as this README states them. Where `accepted` states a form
  and not only a value, as of a part not written or a magnitude as written, the read back is held to
  what this README says a read back of the form gives, and not to the form: a hub whose `accepted`
  is a form states that in its README. A `value` case is no part of this: its write may round. A
  format that answers whether answers `true` or `false` through every read, as `accepted` states.
- **A value.** The reader makes the port's value from `value`, as this README says, and writes it
  through every write of the parser the case is asked of: each writes exactly `written`, or each
  refuses as `refused` states. A refusal with a reason gives that reason; one with a constraint
  names it, with the case's `count` where it holds one. A write's refusal for a reason of a read
  names the index that read gives, into the text the write would have written (Indexes and
  lengths); a case names none, and the reader compares none.

**The rule of a write.** A write of a value appends a text that the same parser reads back as the
same value. It judges the value as that read would judge the text it would write, in the read's
order, a length first, once no writer's reason refuses it: it refuses where that read would refuse
the text, with the refusal the read would give, and it refuses a value the format cannot spell, for
a writer's reason (below). A writer's reason is judged first, before the lengths and every option: a
value the form cannot spell has no text to judge, and a value past the library's range is refused
for it whatever its text's length. So where a value read is refused for a `max`, and the text its
write would write is shorter than the case's `min_length`, the write is refused for `min_length`. A
write past a bound on a run of digits is refused for the reason `## The bounds of a run of digits`
gives, with the read's kind (The kind of a write's refusal), and no index is compared. Its one
exception is a spelling out of bounds. The cases state the rule, and the reader holds it by them and
by the questions below.

**The kind of a write's refusal.** A writer's reason, a row of `## The writer's reasons`, is given
with the port's refusal for a value it cannot write, whose name the hub's `docs/surface.md` gives,
whether a read has a reason of that name or not. A reason of a read that is no row of that table is
given with the port's syntax refusal, of that reason, or with its limit refusal where this README
lists the reason as a limit (A limit). A constraint is given with the port's constraint refusal,
naming it, or with its limit refusal where this README lists it as a limit. No index of a write's
refusal is compared. A write that refuses with another kind than this, or with another reason or
constraint, fails the case, and so does one that refuses where the case states `written`, or writes
where it states a refusal. A port that declares `write_reasons` is held to the verdict alone.

**A spelling out of bounds.** A case may hold a bound that judges a text's spelling, a length, a run
of digits or a text's exact value, by setting it or, but for a text's exact value, by its default,
which the text read keeps and `written` breaks: a duration read from `P1D` under a `max_length` of 3
is written `PT24H`. Then the write of the value read is refused for that bound. For a length, it is
refused with the constraint the bound is named for, and the code points of `written` as its `count`.
For a run of digits, it is refused with the reason this README gives the bound, and no index is
compared. For a text's exact value, it is refused with the constraint the bound is named for, and no
count, where the suite states it so (below). This README names each option of a format that bounds a
run of digits, and the reason a run out of bounds gives, under the heading
`## The bounds of a run of digits`, outside this contract, in a table of `Option`, `Of` and
`Reason`: the option in backquotes, the formats, each in backquotes, and the reason, a reason of a
read, in backquotes. The hub's checker holds the table and the bounds its `check.py` names to each
other. A hub whose formats bound no run of digits has no such section.

The parser that writes `written` is made with the case's options, each bound that `written` breaks
lifted: a `max_length` on the text, which the case sets or which holds by its default, to the
format's ceiling (A limit), since no parser of the format is made with more, and any other bound
that the case sets, a `min_length`, a `length`, a bound on a run of digits or of a text's exact
value, left out. It writes exactly `written`, and reads `written` back as the value read (Accepted).
Where `written` is longer than the ceiling, no parser can be made that reads it; where this README
states no ceiling for the case's options, as where each row of the format in the table of ceilings
names a `with` option the case does not set, the case has no figure to lift `max_length` to; and
where it breaks a bound but `max_length` that holds by its default, the case states no figure to
lift the default to: then the reader asks the refused write alone, and no parser is asked to write
`written` or to read it back. A length that this README says counts the value judges no spelling,
and is no part of this exception: the value read is the value written. The ceiling is this
exception's alone: the read again of a value refused for a constraint, and its write again, take
none (Refused, with a constraint).

A bound may judge a text's exact value where the value read is rounded, as a step does: a text that
is a multiple of the step may be read as a value whose own text is not. This README names each such
option of a format under the heading `## The bounds of a text's exact value`, outside this contract,
in a table of `Option` and `Of`: the option in backquotes, and the formats, each in backquotes. Such
a bound has no default. The hub's checker holds the table and the bounds its `check.py` names to
each other, and faults such a bound that has a default. For an accepted case that sets such a bound
and holds `written`, the parser made with the case's options but that one writes exactly `written`,
and reads it back as the value read (Accepted), and the write under the case's options follows the
rule of a write: it refuses as the read of `written` under those options refuses. The suite states
that read. Where the write is refused, it holds a case of the same format and options whose `input`
is that `written`, and whose `refused` is that bound alone. A reader looks for it by its format, its
options and its text among the cases refused for that bound: the accepted case itself, whose
`written` may be its `input`, is none, and nor is a case of another format or of other options.
Where there is one so refused, the reader expects the write of the value read refused for that
constraint, and compares no count; where there is none, the write writes `written`. A reader
computes no step. Where the hub gives its own `write`, the hub's checker holds that each accepted
case whose value it refuses for such a bound has that case.

**A write of a text.** For every case with `input`, a port that has a write of a text asks it of the
parser the case is asked of. Where the case is accepted, the write appends the input exactly as
given: not `accepted`, and not `written`. Where it is refused, the write refuses as the read does,
with the same reason and index, or the same constraint and `count`, and no count where the case
holds none. A case with `octets` asks no write of a text. A write of a range of a larger text counts
a refusal's index from the larger text's start, as a read of a range does; a caller's refusal handed
the range's text alone is handed the index into that text (Indexes and lengths). Which of this
README's formats a port's write of a text answers for is the hub's `docs/surface.md`'s to say. A
format whose value holds its text as given may be written by this write alone: where this README
says so of the format, and not of each case, no case of the format holds `written` or `value`, and a
port's write of its value is asked as the write of that text.

The suite asks a write of a value only of a value a read gives or a `value` case states. A hub
states, for each constraint of a format that writes a value, that a write of a value can break, at
least one `value` case refused for it, and the hub's checker holds it, so that a write that skips a
judgement of its format fails. The write again of a value refused for a constraint on the value
reaches such a write too. A write that skips a judgement only on a path that no case reaches passes
still, and a port's own tests hold it. This README lists each constraint of a format that writes a
value that no write of a value can break, and why, under the heading
`## The constraints no write breaks`, outside this contract, in a table of `Constraint`, `Of` and a
last cell that says why: the constraint in backquotes, and the formats, each in backquotes. No
`value` case is refused for one, and the hub's checker holds both. A README with none has no such
section.

**A write by parts.** Which parts a write takes, and in which types, is each port's own, as a
read's value function is, and no case states them. A port that has a write by parts asks it of
every case whose value its parts can be made from, a `value` or the value read, and holds it to the
case's answer. Parts that make no value, as a month of 13, are the port's own to refuse.

**One answer.** A refused write writes nothing: the text it appends to holds what it held before,
and a destination of octets the octets it held. Every write a port asks of a case gives the case's
one answer, through a host type, its parts, a destination of octets and the write of a text alike,
and the check of a write answers true exactly where the write succeeds.

**A host type that holds less than the value.** A write of a host type that holds less than the
value, as an instant holds no offset, is asked only of the values that type holds exactly, and of
each of those it gives the case's one answer. A value the type cannot hold exactly is no question of
that write: the reader asks it of the port's other writes. A read into such a type is held to the
part of `accepted` that the type holds. What the type loses, and how a caller keeps it, is in the
hub's `docs/differences.md`, as this README says for the format.

**A reader's own tests.** A port's reader proves each comparison it makes, by its own tests and
not by the suite. For each kind of answer it compares, a test gives it a planted answer of that
kind, wrong, in place of the port's, and the reader fails it: the verdict, the reason, the index,
the constraint, the kind of the refusal, the count, the bound where the port's refusal carries
one, the value read, the text written, the check of a write, and a refused write that appends to
its sink. A comparison that no planted answer fails compares nothing. The tests show, too:

- the name a reader records for each question is taken from the call it makes, and the names are
  held to the format's public surface both ways, by reflection, or where a language has none, by
  reading the source or the documentation's data in a test;
- each case is held to the set of entry points its shape must be asked through, and the suite to a
  tally of them;
- each entry point answering wrongly alone fails the reader;
- a ranged entry point is asked inside a larger text, with text on either side, and planted reading
  from the larger text's start and to its end, under each host type it is asked of;
- a caller's refusal, given where the port takes one, is proved to be the one that refuses;
- the end a write into octets answers is planted wrong, and fails the reader;
- a sink that holds text before an accepted write keeps it, and a write that clears it first fails
  the reader;
- every loop of the reader, and of the port's own tests, that advances by an answer of the library
  ends whatever the library answers, and a test plants each answer that would keep it going: a start
  before the last end, an end not past its start, and an end past the range. A fault of the library
  fails a case by name, and does not hang the run or exhaust its memory;
- the case a reader takes as the partner of a bound of a text's exact value is one refused for that
  bound: an accepted case whose `written` is its `input` is not taken for its own partner, and a
  case of another format or of other options is not taken;
- this README's sections are checked inside the entry point that every test uses.

**A writer's reason** is a reason this README lists under the heading `## The writer's reasons`, and
nothing else makes one. The hub lists there each reason a write gives for a value that no read of
the format gives: a year past 9999 where the form has four digits, a lone surrogate in a token. A
name is a writer's reason and a reason of a read only where it is the same fault in both, as a
magnitude past the library's range is, and it then takes a row, and a write gives it as a writer's
reason (The kind of a write's refusal). A reason of a read that a write gives for a value some read
gives, as a digit the case's options bound, takes none. The list is outside this contract and apart
from the reasons of a read, in a table of `Reason`, `Of` and `What is wrong`: the reason in
backquotes, then the formats it is of, each in backquotes. A hub whose formats have none says
`No format of this library has a writer's reason.` in its place. A case refused for a writer's
reason states no index (Indexes and lengths). Each that a case states is a capability of its own
name (Capabilities), and a reason of a read that is no writer's reason is none. The hub's checker
holds the table to the suite: each reason is a writer's reason of each format its row names, a
`value` of each is refused for it, but where its row says no case (below), and each writer's reason
of a format has a row. A reason a port's write gives only for a host value that no value of this
README's shape can state, as an offset with seconds where the shape holds minutes, is no writer's
reason of the suite and has no row: the hub's `docs/differences.md` names it, and the port's own
tests hold it. A value the shape can state is no
such value, however rare: its reason takes a row and a case.

A reason whose value no file of the suite can hold, as a value of more octets than a file is let be,
has a row whose last cell begins `no case:`, with the colon, and then says why. No case states it,
it marks no capability, and no port declares it; the hub's checker holds that no `value` is refused
for it. Each port's own tests hold it, as the hub's `docs/adding-a-port.md` says: the greatest value
written, the next refused for the reason, and the refusal holding nothing of the value. The checker
cannot tell a value no file can hold from a case no one has written. The mark is for the first
alone.

**A refusal's figures** are stated by rule, and only a length's count by a key. A length's bound is
the option the constraint names, as the case sets it or by the default this README states. A limit's
bound is the figure of this README's list of limits (A limit). A bound on the value is the option as
the case sets it, and so is a figure this README states of an option, as an integer's width. A
reader holds a port's count and its bound to these where the port's refusal carries them. Every
library's own refusal for a length carries its count beside its bound, so every port's refusal
carries the count, but a refusal for a length of two units that the value written out broke and the
text did not, which carries the absent figure; a port whose refusal does not carry it yet declares
`count` (Capabilities). The hub's checker holds a count to break its bound, and, where the length
counts the text, to be the code points of the case's text. Of a length of two units it holds a
read's refusal to hold the text's code points where the text breaks the bound and no count where the
text is within it, and a write's to hold a count that breaks the bound. It cannot count the value's
own unit, an identifier after its form or the octets an encoded text decodes to, nor the text a
refused write would have written, nor a run of digits. It cannot judge a `value` by a bound on the
value, set or by default. A hub's `check.py` may give a format its own means of a write, `write`,
and the checker then holds every `value` case of the format to it, both ways: whether it is written
or refused, the reason or the constraint, the text and the count. Without one, a `value` written
past a bound on the value, as a count of seconds past its default `max`, passes it. What else the
checker cannot see, the hub's own `check.py` holds where it can.

What a refusal carries, by this contract, is its reason and its index, or no index where the
reason names no place (Indexes and lengths); or its constraint, and a length's count. A port's own
refusal may also carry three things more that its format hands a caller's refusal beside the text
and its range: the format's form, a host's reason, and a UUID's variant and version bits. It may
carry nothing more of what a caller's refusal is handed, and no case states the three. A refusal
holds nothing of the input, in every port, and is safe to log. Its message states the reason, the
index, counted from the start of the text, and a length or a count. No message, field or cause holds
a character or an octet of the input, quoted or otherwise: no field returns the text, and no
refusal keeps a host's error as its cause. An argument the caller gave, a limit, an index or a code
point, is outside the rule, and so are the three. None of them is a character or an octet of the
input. A UUID's version is four bits of the value and its variant up to three: they are facts of
the value the constraint judged, and the rule against holding the input is of its characters and
octets. A caller that shows its text quotes it itself, with ltr8-unicode-units' quotation. The
words of a message are each port's own, and no case states them. Raising anything else, a refusal
of another type or reason, or any abnormal end, fails the case. A case passes when all of this
holds. Where this README allows a port another answer, a rule that names the port's entry in the
hub's `docs/differences.md` and allows that and nothing wider, a reader holds the port to the rule.

## Capabilities

A capability is a question some cases ask, or a part of an answer some cases state, that a port may
be unable to give. A case's content marks each capability it asks, and there are six kinds:

- `octets`: a case holding `octets`. Reading octets is optional for a port.
- `lone_surrogates`: a case holding a text written as an array of code points, anywhere.
- a writer's reason, named as the reason is: a `value` case refused for that reason, one of its
  format's writer's reasons, a reason of a read too or not. A port whose value cannot hold what the
  writer refuses for that reason lacks it. A `value` refused for a reason of a read that is no
  writer's reason marks none.
- `write_options`: a `value` case holding an option that this README's list of the writer's
  options does not hold for its format. The list is under the heading `## The writer's options`,
  outside this contract, in a table of `Option` and `Of`: the option in backquotes, then the
  formats whose every port's write takes it, each in backquotes. It holds only options this README
  listed as a writer's at version 2. A hub with none says
  `No option of this library is a writer's.` in its place. The hub's checker holds the list and
  the writer's options its `check.py` names to each other. A port whose write takes no options
  lacks `write_options`.
- a capability of the hub's own, which its README states in one sentence: what in a case's content
  marks it, and what a port lacks that cannot ask it.
- a capability of an answer: `write_reasons`, which a `value` case that is refused marks, and
  `count`, which a refusal holding `count` marks. A port lacks `write_reasons` whose write's
  refusal carries no reason or constraint as data, and `count` whose refusal for a length carries
  no count. A read's refusal for a length of two units that holds no count marks nothing.

The hub's README lists each capability a case of its suite marks, under the heading
`## The capabilities`, in a table of one row a capability: its name in backquotes, then the number
of cases it marks. The two capabilities of an answer have their rows in every README, at 0 where
no case marks one. A port declares each capability it lacks, and the hub's `docs/differences.md`
states each port's declarations. A reader is given its port's declarations. It skips exactly the
cases a declaration marks, and judges every other, but a capability of an answer skips no case: a
reader whose port declares `write_reasons` holds every refused write, of a case or asked by a rule
above, to the verdict alone, and one whose port declares `count` compares no count. A port may
declare a capability of an answer whatever the suite marks, since the rules above ask refused
writes and counts of cases that mark neither. A declaration of any other capability that marks no
case of the suite fails the reader, and so does a skip that no declaration marks. No other case is
skipped.

## A limit

A limit is a refusal that no option moves (`docs/limits.md` of ltr8-io-standards): its receiver
must store the value another way, or use another reader. The case format has no kind of refusal for
it.

- The hub's README lists its limits under `## The limits`, outside this contract. A table of
  `Refusal`, `Reads`, `What it holds` and `Bound` has a row for each: the reason or constraint in
  backquotes, and the formats it applies to. A hub with no limit says `No refusal of this library
  is a limit.` in its place. A second table, of `` `max_length` of ``, `Default` and `Ceiling`,
  gives the ceiling of each format that holds a `max_length`, eight times its default. A row's
  first cell names its formats, each in backquotes, and may go on with `with` and one or more
  options, each in backquotes, each an option of each of its formats: its default and its ceiling
  are then a case's only where the case sets each of those options, to other than `false`.
- A limit is a refusal of a read: its remedy is another reader. A writer's reason that is no
  reason of a read is no limit, and a row of one is a fault. A write refused for a limit's
  constraint, or for a limit's reason that is no writer's reason, gives the port's limit refusal,
  as its read does. A write that meets what a read calls a limit, where its name is a writer's
  reason of the format, gives it as a writer's reason (The kind of a write's refusal).
- A case refused for a limit states its refusal as any other: a `reason`, or a `constraint`.
- A reader maps the list onto its port's kind of refusal, and the cases need no other key. A
  limit's bound is the figure the list states. A refusal for a `max_length` at its ceiling holds
  its `count` as every refusal for a length does.
- A `max_length` past its ceiling builds no parser: a case that sets one holds no `input`, `octets`
  or `value`, and is refused its options. So no parser reads a text longer than the ceiling of a
  `max_length` on the text, and none writes one: a case states of such a text a refusal alone, of a
  read, of a write of a value, or of the write of the value read where its `written` is past the
  ceiling (Judging a case, A spelling out of bounds).
- The hub's checker holds the list to the suite: each reason or constraint is one of each format
  the row reads, and a text of each format is refused with it; each ceiling is eight times its
  default, and each option a row names after `with` is one of its formats; each format with a
  `max_length` has a row, whose default the hub's `check.py` names; and a case that sets a
  `max_length` past its ceiling holds no subject.

## Families

A family's name says the format it asks and what it aims at. A family whose answers rest on a
choice the library makes where its standard leaves one open, or on a place where the library
departs from its standard, is named `choice-…`, and its row in this README's table names the
document that makes the choice. Where such a choice is met within a family of the standard's
answers, this README lists it instead, under the heading `## The choices`, in a table of one row a
choice whose last cell names, each in backquotes, the ids of the cases that rest on it; the hub's
checker holds each id to the suite. A hub with no such choice has no such section. Every other
answer is the standard's.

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
- a format, an option, a reason or a constraint this README does not list for the format; a writer's
  reason that is no reason of a read of the format, beside `input` or `octets`;
- a `count` beside a refusal that is not for a length, or a refusal for a length without one, but
  a read's of a length of two units that the text is within, where a `count` is the fault;
- an id not of the form `FAMILY.NAME` of its file's family, or an id that appears twice.

A fault in a file fails the reader. Whether it goes on to judge that file's well-formed cases is
its own choice; it judges every other file.

## What a reader reports

A reader reports how many files it read, how many cases it ran, how many passed, how many it
skipped for each capability its port declares, each capability of an answer it declares, each
fault with its file, and, for each case that failed, its id and what differed: the expected and
the actual verdict, reason, index, constraint, count, value or text, and the entry point that
answered so, a write among them. It passes only when no case failed and the
suite held no fault.
<!-- common: end -->

## The formats

| Format | Reads | Value | Writes |
|---|---|---|---|
| `media-type` | a media type with its parameters, RFC 9110 section 8.3.1, its names RFC 6838 section 4.2's | an object, below | the canonical text, of the value read and of a `value`, under the case's options |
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
| `list-elements` | RFC 9110 section 5.6.1's list: where each element begins and ends | an array of objects, `from` and `to` | nothing |
| `media-range` | one element of `Accept` alone, RFC 9110 section 12.5.1: a media range and its weight | an object, below | the canonical text, of the value read and of a `value`, under the case's options |
| `accept` | the value of an `Accept` field, RFC 9110 section 12.5.1 | an array of ranges | the canonical text, of the value read and of a `value`, under the case's options |
| `accept-text` | the value of an `Accept` field | its canonical text | nothing |
| `accept-weight` | nothing: a case holds a `value`, a field and a media type | | the weight the field gives the media type, in thousandths |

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
  Under `refuse_parameters` the grammar is `*( OWS ";" OWS )`: every `;` and no parameter, so
  `text/plain;` and `text/plain; ;` are still read (The options).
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
- **A value to write** is a case's `value`, of the shape below and no wider (A value written).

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
9110 says nothing of it. Neither makes a rule of one spelling. Every `written` of the format, of a
value read or of a `value`, rests on that choice, and the `choice-canonical-text` family aims at it.

### A value written

A write of `media-type`, `media-range` or `accept` is the format's, made with the case's options:
of the value read, beside `accepted`, and of a case's `value`. It writes the canonical text, which
the same format reads back to the same value (the contract's The rule of a write). It is judged as
the read of that text would be: its length first (The length of a text, The length of an
`Accept`), then, of a media type, a parameter under `refuse_parameters`, refused for `PARAMETER`,
and the options on the value in their order (The options). A write refused writes nothing.

A `value` holds a value in the shape `accepted` holds, the shape a read gives, and nothing wider: a
type and a subtype are each a `restricted-name` in lower case, or of a range `*` where a read gives
one; a parameter's name is a `token` in lower case, and its value a text of tabs, spaces and
visible ASCII characters, the characters a quoted string holds, `charset`'s in lower case; a range
has no parameter named `q`, which is its weight; and `suffix` is there exactly where the subtype
holds a `+`, and is what follows its last one. `../tools/check.py` holds every `value` and every
`accepted` to it. Every value of the shape has a text, so these three formats have no writer's
reason (The writer's reasons). A write of a `value` is refused for a length, or of a media type for
`PARAMETER` under `refuse_parameters` or for an option on the value: the refusal its read would give
the text. A reader makes its port's value from `value` as the
port makes one. A port whose value is made only by a read, as the Java's are, reads the value's
canonical text with no bound that text breaks, and [`../../docs/surface.md`](../../docs/surface.md)
says how its reader does it.

What a port's write does with a host value outside the shape is the port's own, and no case states
it: a type that is no `restricted-name`, a name in upper case, a value holding a control, a range
with a parameter `q`, a suffix that is not its subtype's. A port whose value is made only by a read
has no such value. A port whose write takes a value a caller builds judges it before it writes, and
the refusal of one outside the shape is its own, held by its own tests and named in
[`../../docs/differences.md`](../../docs/differences.md). A value of the shape, however rare, is a
case of the suite.

**A write by parts** is each port's own, as the contract says: the Java's
`MediaTypeFormat.write(sink, text, from, to, slash, subtypeEnd)` writes the range of a text whose
type and subtype stand where the caller says, and a reader asks it of each case whose value read it
can be made from. Parts that are not where a read of the text finds them are the caller's fault and
no refusal of the format: the Java's throws an `IllegalArgumentException`, the TypeScript's a
`RangeError`, the Python's a `ValueError`, and the Go's and the Rust's panic. No case states it.
This is the manager's decision, and the owner has not ruled on it.

**A write of a text** writes the text as given, where the format's read reads it (the contract's A
write of a text). [`../../docs/surface.md`](../../docs/surface.md) says which formats each port's
write of a text answers for.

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
option and no index, and holding the text's code points as its `count`: of octets, the characters
they decode to (A text given as octets). The refusal is a constraint on the text: there is no media
type to judge or to hand back.

The lengths hold a write as they hold a read. The text a write would write, the canonical text, is
counted in code points, its escapes with it, and a write whose text breaks one is refused for that
option, naming no index, with the code points of that text as its `count`, and writes nothing. The
length is judged before the text's syntax and the options on the value: a media type with
parameters, written under `refuse_parameters` and a `max_length` its text breaks, is refused for
`max_length`.
`choice-length-limit` holds the writes, in the groups whose names begin `write-`: by default at
1,024 and 1,025 code points, at the upper bound, set lower and as a least length, a quoted value
whose every `"` is two code points written, and the length before the options.

A media type's canonical text is never longer than the text it was read from, and may be shorter,
as `a/b ; c=d` is written `a/b;c=d`. So a `min_length` the read keeps may refuse the write of the
value read. Such a case is the contract's spelling out of bounds (The spellings out of bounds).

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
only a name. A limit is on a text that is read and on a text written. `restricted-name` has neither
option, since RFC 6838 bounds a name at 127, and no option of `types` or `suffixes` is held to them.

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
| `token-or-quoted-string` | `value`, and `written` or `refused` | the text written, or a refusal, of which the case states the reason and no index | `lone_surrogates`, `QUOTED_CHARACTER`, `write_reasons` |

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
U+00FF, and beyond it a sample: U+0100, U+10000 and U+E0000 above each symbol of a `tchar`, `A`,
`Z`, `a`, `z`, `0`, `9`, a space and a tab, so that their low 8 or 16 bits or their offset as a tag
is that character; the fullwidth form of each but the space and the tab; some other letters,
digits and spaces a host's classes take; the first and last high and low surrogates; and U+10FFFF.

A port whose text is UTF-16, as Java's and JavaScript's are, gives its question the code point the
input holds, two units beyond U+FFFF. Every other format reads a character beyond U+FFFF as one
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
writer's reason (The writer's reasons), given with the port's refusal for a value it cannot write. A
port's writer whose refusal names an index names the first such character of the value, counted in
code points as every index is; a value case states no index, so the port's own tests hold it. Each
value written quoted is read back by `quoted-string` to itself. The writer takes no option.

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

### Accept

The formats from `list-elements` to `accept-weight` are RFC 9110's `Accept` field (section 12.5.1)
and the list rule it is read by (section 5.6.1), as questions of their own (ltr8-io/ltr8-http#53).
The owner has ruled that the list rule is a public question; its names and its shape, and every
other choice these formats rest on, await a ruling ([`docs/surface.md`](../../docs/surface.md),
Accept). The questions may change. Every case whose answer rests on a choice the RFCs leave open is
in a `choice-` family or listed with its choice (The choices).

What a case of each format holds, and what a port answers:

| Format | A case holds | A port answers | Capabilities its cases mark |
|---|---|---|---|
| `list-elements` | `input`, and `accepted` | where each element begins and ends: an array of objects, each `from` and `to`, in code points | `lone_surrogates` |
| `media-range` | `input`, `options` or none, and `accepted` with `written`, or `refused`; or `value`, `options` or none, and `written` or `refused` | a range and its weight, an object below, and its canonical text, or a refusal's reason and index, or the option broken and its `count` | `lone_surrogates`, `write_options`, `write_reasons`, `count` |
| `accept` | `input`, `options` or none, and `accepted` with `written`, or `refused`; or `value`, `options` or none, and `written` or `refused` | an array of ranges in the order the field lists them, and its canonical text, or a refusal | `lone_surrogates`, `write_options`, `write_reasons`, `count` |
| `accept-text` | `input`, and `accepted` | the canonical text of the field read | none |
| `accept-weight` | `value`, an object of `accept` and `media_type`, and `written` | the weight the field gives the media type, in thousandths, written as decimal digits | none |

**A read of a range.** As for the field grammar (The field grammar), a reader asks each case of
every read of a range its port has with the case's text inside a longer one, and the answer must be
the whole text's, an index shifted by where the range begins. Before the range stands a character
beyond U+FFFF, and on each side something a read past the end would take: a range's character, such
as `z`, beside a range and a field, and a `,` and a letter beside a list. A refused range or field
holds nothing beyond ASCII before the character refused, so the index after a character beyond
U+FFFF is held by this read alone, and by `list-elements`, whose elements may follow one.

### `list-elements`

The text is a list as a recipient reads one, RFC 9110 section 5.6.1.2:
`#element => [ element ] *( OWS "," OWS [ element ] )`. `accepted` is each element in order, an
object of `from`, its first character, and `to`, the character after its last, so that the element
is the text over `[from, to)`. No element is empty. The format splits and does not judge: what an
element holds is the element's reader's to judge, and no case is refused.

- **A comma outside a quoted string** separates two elements. Between two commas, and before the
  first and after the last, there may be no element: `,`, `a,,b` and `, ,` hold empty ones, which
  are no element.
- **Whitespace beside a comma is the list's.** An element ends before the spaces and tabs before
  the comma after it, and begins after those after the comma before it.
- **Whitespace at either end of the text, beside no comma, is the element's**, for the element's
  reader to refuse: ` a` is one element, `[0, 2)`, and `a ` is `[0, 2)`. Section 5.5 says "A field
  value does not include leading or trailing whitespace. When a specific version of HTTP allows such
  whitespace to appear in a message, a field parsing implementation MUST exclude such whitespace
  prior to evaluating the field value." Trimming is the RFC's instruction to the parser of a field
  line; the text these formats are handed is a field value, already trimmed, and whitespace at its
  ends is refused by the library's reading, the Java pull request's choice 8. A text of spaces and
  tabs alone is one element, the whole text; `" ,a"` is the element `a`, since its whitespace is
  beside a comma.
- **A `"` opens a quoted string wherever it stands** outside one, as section 5.5 delimits a comma
  by one in its `Example-URIs` and `Example-Dates`. Within it a `\` takes the character after it,
  and a comma separates nothing; the next `"` closes it. A quoted string never closed, one whose
  last character is a `\` among them, runs to the end of the text. A quoted string is found and not
  judged: a control or a character beyond ASCII in it, or after a `\`, is stepped over to its
  closing `"`.
- **Every other character is its element's**: a control, a CR, an LF, DEL, a character beyond
  ASCII and a lone surrogate. A comment's parentheses (section 5.6.5) delimit nothing.

It is RFC 9110's list, and not RFC 9651's List. It is for a field whose elements are tokens,
parameters and quoted strings, as `Accept`'s are, and must not be used on one whose element may hold
a `"` or a `\` that is no quoted string's. An entity-tag is one: its `etagc` may be a `\` (RFC 9110
section 8.8.3), so in `"abc\", "x"` the rule takes the `\` to escape the `"` after it, and reads one
element where `If-None-Match` holds two. Where the text is a field value whose every `"` opens a
closed quoted string at an element's start or after a `=`, the answer is RFC 9110's. The other
answers, of a text that is no field value or whose quote stands elsewhere or is never closed, are
the Java pull request's choice 17, and each such case is listed with it.

### `media-range`

The text is one element of an `Accept`, read alone: `media-range [ weight ]`, where

```
media-range = ( "*/*" / ( type "/" "*" ) / ( type "/" subtype ) ) parameters
weight      = OWS ";" OWS "q=" qvalue
qvalue      = ( "0" [ "." 0*3DIGIT ] ) / ( "1" [ "." 0*3("0") ] )
```

It is read as `accept` reads each element, with the same reasons and indexes, so that a caller who
splits a list by `list-elements` and reads each element gets the field's answer.

- **The type and the subtype** are a media type's, RFC 6838 section 4.2's `restricted-name`, but
  that the type may be `*` before the subtype `*`, and the subtype `*` alone. A `*` anywhere else is
  a character a name may not hold: `*/html` is refused for `TYPE_CHARACTER` at 0, and `text/*html`
  for `SUBTYPE_CHARACTER` at 5. `MEDIA_RANGE` has no place.
- **The parameters** are a media type's (`media-type`): a name RFC 9110's `token`, a value a token
  or a quoted string without `obs-text`, a `;` with whitespace about it and nothing between, and a
  name repeated without case refused.
- **A parameter named `q`**, in any case, is the weight wherever it stands among the parameters, as
  section 12.5.1 says a recipient should read it, and is not among the range's parameters:
  `text/html;q=0.5;level=1` is `text/html;level=1` of weight 0.5. Its value is a `qvalue`: a value
  quoted is refused, and so is a second `q`, as a repeated name.
- **`0.` and `1.` are weights**, 0 and 1, since `0*3DIGIT` admits no digit. `.5`, `00.5`, `+0.5`,
  `0.1234`, `1.001`, `2`, `1e0` and `NaN` are none.
- **Whitespace at either end is refused**, as at the ends of a field value: at the start the type's
  first character is a space or a tab, refused for `TYPE_CHARACTER` at 0, and at the end, after no
  `;`, for `TRAILING_WHITESPACE`. `a/b; ` is read, its `;` before nothing. The empty text is no
  range, `NO_SLASH` at 0.
- **A comma outside a quoted string** is a character a name or a token may not hold, and is refused
  where it stands: `a/b,c/d` for `SUBTYPE_CHARACTER` at 3.

The value is an object:

| Key | Holds |
|---|---|
| `type` | the type, in lower case, `*` for `*/*` |
| `subtype` | the subtype, in lower case, `*` for `type/*` and `*/*` |
| `parameters` | the parameters as a media type's value holds them, the weight not among them |
| `weight` | the weight in thousandths, an integer from 0 to 1,000: `q=0.5` is 500, `q=0.` 0, and a range with no `q` 1,000 |

A media range has no `suffix`: it is no media type, and is matched against one.

`written` is the range's canonical text, as `accept-text` writes a range of a field: the range as a
media type's canonical text is written, `*` as the type or the subtype where it is one, then, where
its weight is not 1,000, `;q=` and the weight in the fewest digits. A `value` of the format is such
an object, written so (A value written).

### `accept`

The text is the value of an `Accept` field, `#( media-range [ weight ] )`: the combined field value,
its lines joined in order with `, ` (sections 5.2 and 5.3), as a caller hands it over. It is read by
the list rule of `list-elements`, and each element as `media-range` reads it, an index counting from
the start of the field. `accepted` is the ranges in the order the field lists them, each a
`media-range` value. Two ranges alike are both kept: RFC 9110 reads a list's elements and says
nothing of two alike, so that is a choice of this README, and each case on which it moves the
answer is listed with it (The choices).

A text that holds no element, the empty text, `,` and `, ,` among them, is a field of no range,
`accepted` an empty array. RFC 9110 section 12.4.3 says "If no wildcard is present, values that are
not explicitly mentioned in the field are considered unacceptable." That an empty field is read so,
and not as an absent one, is the Java pull request's choice 9, and each such case is listed with it.
A text of spaces and tabs alone is one element, and refused for `NO_SLASH`.

`written` is the field's canonical text, the text `accept-text` answers for it: each range's, in
order, joined by `, `, and the empty text for a field of no range. A `value` of the format is an
array of ranges, written so (A value written).

**The order a field is judged in**, which decides the reason where a text breaks two rules:

1. A text whose length the options refuse is refused for that, naming the option, before anything
   else (`media-range`'s length, below).
2. The elements from the left, each wholly before the next. The first element refused decides,
   whatever follows it.
3. Within one element: the `/`, the first in the element; then the type, by its length then its
   characters; then the subtype, which runs from the `/` to the first `;`, space, tab or the
   element's end, the same way; then the parameters from the left, each wholly before the next, as
   a media type's are, a `q` among them: a `q`'s name, its `=` and its value's spelling as a token
   or a quoted string are judged where they stand, and a second `q` is refused for
   `DUPLICATE_PARAMETER` where its name stands.
4. Last, after every parameter, the weight's value against `qvalue`, refused for `WEIGHT`.

So `a/b;q=2;c` is refused for `PARAMETER_NAME` at 9, `a/b;q=2;q=3` for `DUPLICATE_PARAMETER` at 8,
and `a/b;q="0.5"` for `WEIGHT` at 6, the quote. An index is where the reason says (Of `accept` and
`media-range`), into the whole field. A field never refuses for its list: every text splits, and its
elements are judged.

### `accept-text`

`accepted` is the canonical text of the field read: each range written as a media type's
canonical text is (`media-type`), `*` as the type or the subtype where it is one, then, where its
weight is not 1,000, `;q=` and the weight with the fewest digits that spell it (`0`, `0.5`, `0.05`,
`0.001`), and the ranges joined by `, `. The text written reads back to the same
ranges. Which spelling is canonical is the library's choice, the Java pull
request's choice 13, and every case of the format is in `choice-accept-text`. It is the text
`accept` writes for the value read, its `written`, asked here of a field read alone and with no
option, by every read of `accept` the port has and then its write.

### `accept-weight`

A case holds a `value`, an object: `accept`, a field `accept` reads, and `media_type`, a text
`media-type` reads. `written` is the weight the field gives the media type, by section 12.5.1, in
thousandths, as decimal digits with no sign and no leading zero: `"0"` to `"1000"`.

- **A range matches** a media type whose type it names or whose type it leaves `*`, whose subtype it
  names or leaves `*`, and that has each of the range's parameters with an equal value. The media
  type may have other parameters. Names compare without ASCII case, and values as the two values
  hold them: a quoted value equal to its token, `charset`'s value without case, and every other
  value exactly.
- **The most specific match gives the weight**: the kind first, `type/subtype` over `type/*` over
  `*/*`, then the number of its parameters. Of two equally specific, the first in the field.
- **A media type no range matches has the weight 0**, by section 12.4.3, and so does every media
  type of a field of no range.

The cases hold section 12.5.1's examples and its Table 5, which is read as its verified erratum
7138 corrects it: `text/html;level=3` has the weight 0.3 and not the 0.7 printed. Precedence by the
number of parameters, the tie, and how values compare are the Java pull request's choice 10; each
case that another way of it would answer otherwise is listed with it.

### The length of an `Accept`

A parser of `media-range` and of `accept` holds the length of its text to `min_length` and
`max_length`, as a media type's parser does (The length of a text): 1,024 code points by default,
and at most 8,192, a `max_length` of 0, negative or above 8,192 refused, and so is a `min_length`
negative or above `max_length`. A text of a length they refuse is refused for that, naming the
option and no index, whatever else is wrong with it, with the text's code points as its `count`. The
bound is the Java pull request's choice 4, and every case of a length or an option is in
`choice-accept-length`. No other case's input is longer than 1,024 code points. `list-elements`
has no length: it reads its text once, and the reader of a field bounds the field.
`accept-weight`'s field is read with no option.

The lengths hold a write of a range and of a field as they hold a read, as a media type's do (The
length of a text): the canonical text the write would write is counted in code points, a range's
weight and the `, ` between two ranges with it, and a write whose text breaks a bound is refused
for it, naming no index, with that count. `choice-accept-length` holds the writes, in the groups
whose names begin `write-`: a range of a long value, a weighted range, and a field of many ranges
ending in a weighted one, by default at 1,024 and 1,025 code points, at the upper bound, and set
lower and as a least length; and each weight's spelling, `, ` and a field of no range at a bound.
No bound counts a field's ranges: a field of any number of them is held only to its length.

A range's canonical text is never longer than the text read, and may be shorter: `a/b;q=0.500` is
written `a/b;q=0.5`. A field's may be longer, by a space after each comma: `a/b,c/d`, of 7 code
points, is written `a/b, c/d`, of 8. So a length the read keeps may refuse the write of the value
read (The spellings out of bounds).

### The spellings out of bounds

An accepted case whose `written` breaks a length of its own, set or by default, is the contract's
spelling out of bounds, and its write of the value read is refused for that length, with the code
points of `written` as its `count`. These are the cases of the suite that are the contract's
spelling out of bounds: `choice-length-limit.spelling.2`, `choice-length-limit.spelling.3`,
`choice-length-limit.spelling.5`, `choice-length-limit.spelling.6`,
`choice-accept-length.default.9`, `choice-accept-length.spelling.2`,
`choice-accept-length.spelling.3`, `choice-accept-length.spelling.5`,
`choice-accept-length.spelling.6`, `choice-accept-length.spelling.9`,
`choice-accept-length.spelling.11`, `choice-accept-length.spelling.12` and
`choice-accept-length.spelling.14`. A reader expects each write refused so; `../tools/check.py`
holds the list to the cases, both ways. `choice-accept-length.default.9` is refused by the default
`max_length`: 256 ranges joined by bare commas, a field of 1,024 code points, are written in 1,279.

## The reasons

`media-type`, `quoted-string`, `field-value`, the writer `token-or-quoted-string`, and `media-range`
with `accept`, each have reasons of their own. No other format gives one.

### Of `media-type`

A text whose length the options refuse is refused for that, before any reason below. The order a
media type is judged in decides the reason where a text breaks two rules: the `/`; then a media
range; then the type, by its length then its characters; then the subtype, the same way; then the
parameters from the left, each wholly before the next. Under `refuse_parameters` a parameter is
refused at its first character, before any fault of its own: `text/html;a` is refused for
`PARAMETER` at 10, and not for `PARAMETER_NAME` at 11. A name that repeats an earlier one is found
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
| `SEPARATOR` | a character other than `;` where a `;` or the end belongs, but a parameter's first under `refuse_parameters`, which is `PARAMETER` | that character |
| `PARAMETER` | under `refuse_parameters`, a parameter: after a `;` and the spaces and tabs that follow it, a character other than `;` | that character, the parameter's first |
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

### Of `accept` and `media-range`

The two read one element alike, and an index counts from the start of the text read, into the
whole field. The order they are judged in is `accept`'s. The reasons a media type has keep their
names and their meaning, where they are a range's.

| Reason | What is wrong | `index` |
|---|---|---|
| `NO_SLASH` | the element holds no `/` | the element's first character |
| `TYPE_LENGTH` | the type is empty or longer than 127 characters | the element's first character |
| `TYPE_CHARACTER` | a character of the type a `restricted-name` may not hold where it stands, a `*` that is not the type of `*/*` among them | that character |
| `SUBTYPE_LENGTH` | the subtype is empty or longer than 127 characters | the subtype's first, after the `/` |
| `SUBTYPE_CHARACTER` | a character of the subtype a `restricted-name` may not hold where it stands, a `*` that is not the whole subtype among them | that character |
| `TRAILING_WHITESPACE` | the element ends in spaces or tabs after no `;`: the last of a field, or a range read alone | the first of them |
| `SEPARATOR` | a character other than `;` where a `;` or the element's end belongs | that character |
| `PARAMETER_NAME` | a parameter that is not a token name followed by `=` | the first character after the name's token characters, the element's end where it ends there |
| `UNCLOSED_QUOTE` | a quoted value with no closing `"` | the opening `"` |
| `QUOTED_PAIR` | a `\` in a quoted value not followed by a tab, a space or a visible ASCII character | the `\` |
| `QUOTED_CHARACTER` | a character a quoted value may not hold: a control, DEL or a character beyond ASCII | that character |
| `NO_VALUE` | a `=` followed by neither a quoted value nor a token character | the character after the `=`, the element's end where it ends there |
| `DUPLICATE_PARAMETER` | a parameter named, without case, as an earlier one is, a second `q` among them | the later name's first character |
| `WEIGHT` | the value of `q` is no `qvalue`: a quoted value, or a token it does not spell | the first character the `qvalue` grammar does not admit where it stands: the quote of a quoted value, `1e0`'s `e`, `0.1234`'s `4`, `2`'s `2` |

A text whose length the options refuse is refused for that, before any reason. `list-elements`,
`accept-text` and `accept-weight` give no reason.

### Of `token-or-quoted-string`

The writer refuses a value for `QUOTED_CHARACTER` alone, a writer's reason (The writer's reasons),
and the case names no index, since a value's refusal names none (A case). A port's writer that
names one names the first character the value holds that no quoted string can hold
(`token-or-quoted-string`).

## The options

A parser of `media-type` takes `min_length` and `max_length` (The length of a text), and the options
below, each unset until given. `refuse_parameters` changes what the grammar reads: a media type with
a parameter is no text of the format, refused for `PARAMETER` at the parameter's first character, in
the read's order (The reasons, Of `media-type`), and a write of a media type with a parameter is
refused for the same reason, as the read of its text would be, at the index of the parameter's first
character in the text the write would have made. It names no constraint, and the read again of a
value refused for `types` or `suffixes` keeps it, as an option that says how a text is read (the
contract's Judging a case). `types` and `suffixes` judge the media type read, once the text is one:
a text that is not one is refused for that first. They judge a media type written as well, once the
length of its text and its syntax are judged (A value written). They are judged in the order listed,
and the constraint named is the first broken. Each holds the cases of a write in `options`, in the
groups `write-admits` and `write-order`: of `types` and `suffixes`, a name at each member of a list,
a name between two members and beside one, a name a member begins or ends, and a member in another
case; and of `refuse_parameters`, a media type with parameters and one with none, set and set to
`false`.

| Option | Value | Admits | Constraint |
|---|---|---|---|
| `refuse_parameters` | a boolean; unset is `false` | where `true`, only a media type with no parameter (`text/plain;` has none); a parameter is refused as the text's syntax, for `PARAMETER` | none |
| `types` | an array of names | a type that is one of them, compared without ASCII case | `types` |
| `suffixes` | an array of names | a subtype that is one of them or ends `+` and one of them, compared without ASCII case | `suffixes` |

A list is a set: one that names a thing twice, in one case or in two, admits what it would named
once, and the order of its members changes nothing. `options.sets` reads, and `write-admits`
writes, under a list with a member twice and under one out of order.

A parser is not built, and the case is `{"options": true}`, where `types` or `suffixes` is empty,
which would admit nothing, where `min_length` is negative, where `max_length` is 0, negative or
above 8,192, where `min_length` is above `max_length`, set or by default, where `types` holds a name
that is no `restricted-name`, or where `suffixes` holds one that is none or holds a `+`. Options are
the library's own surface, which no RFC speaks of; their answers are this README's.

A media type refused for `types` or `suffixes` is refused for a constraint on the value read, and
the reader writes that value again under all the case's options (the contract's Judging a case). Its
canonical text is never longer than the text read, so it breaks no default length.
`../tools/write_cases.py` holds this, and stops where it fails.

## The writer's reasons

A write refuses a value that no text of its format spells, for this reason. A case states no index
for it, and a port's refusal names the first such character of the value, counted in code points as
every index is:

| Reason | Of | What is wrong |
|---|---|---|
| `QUOTED_CHARACTER` | `token-or-quoted-string` | a character no quoted string can hold, quoted or escaped: an ASCII control (CTL, RFC 5234, DEL among them) other than a tab, or a character beyond ASCII, a lone surrogate among them |

`token-or-quoted-string` reads nothing, so its reason is a writer's alone, given with the port's
refusal for a value it cannot write, which [`../../docs/surface.md`](../../docs/surface.md) names.
It takes no option, so no case holds the reason under one. `media-type`'s `QUOTED_CHARACTER` is a
reason of a read, of a quoted value holding such a character, at the character.

`media-type`, `media-range` and `accept` have no writer's reason: every value of their shape has a
text (A value written). A write of one is refused for a length, or of a media type for `PARAMETER`,
a reason of the read, under `refuse_parameters`, or for `types` or `suffixes`, and for nothing
else.

## The writer's options

A write takes every option of its format: `min_length` and `max_length` of `media-type`,
`media-range` and `accept`, and `refuse_parameters`, `types` and `suffixes` of `media-type`. No
option was a writer's at version 2 of the case format, when a write took none:

No option of this library is a writer's.

A `value` case holding any option marks `write_options` (The capabilities).

## The capabilities

`QUOTED_CHARACTER` is a writer's reason, and marks each `value` refused for it (The writer's
reasons). `write_options` marks a `value` case that holds an option, since no option is a writer's
(The writer's options). `write_reasons` and `count` are capabilities of an answer, which skip no
case: a port that declares `write_reasons` is held to the verdict alone of every write refused, and
one that declares `count` compares no count.

| Capability | Cases | A port lacks it where |
|---|---:|---|
| `octets` | 471 | it has no read that takes octets |
| `lone_surrogates` | 385 | its string cannot hold a lone surrogate, or is octets |
| `QUOTED_CHARACTER` | 164 | the text it writes from cannot hold an ASCII control, DEL among them, or a character beyond ASCII |
| `write_options` | 380 | its write takes no options |
| `write_reasons` | 421 | its write's refusal carries no reason or constraint as data |
| `count` | 197 | its refusal for a length carries no count |

Each port's declarations are in [`../../docs/differences.md`](../../docs/differences.md).

## The families

| Family | Cases | What it aims at | Answers from |
|---|---:|---|---|
| [`accept-first-fault`](accept-first-fault.json) | 279 | Accept fields of two faults, refused for the one the README judges first: every ordered pair of reasons in two elements, but where the first is one only a field's last element can hold, and in one element every pair its head and its parameters can hold, a weight's beside each fault of a later parameter | this README, `accept`'s order; The choices |
| [`accept-lists`](accept-lists.json) | 1,447 | Accept fields, RFC 9110 section 12.5.1: its examples and a browser's, empty fields and elements, whitespace beside commas and at either end, every ASCII character in each place of a list, each reason in a first, a middle and a last element, quoted values holding commas, quotes outside a value, characters beyond ASCII, and long lists, an index into the whole field | RFC 9110 sections 5.6.1 and 12.5.1; this README, `accept`; The choices |
| [`accept-names`](accept-names.json) | 1,019 | Accept fields of one media range: every ASCII character first and later in its type and its subtype, a star in each place, every length about 127, and characters beyond ASCII and beyond the Basic Multilingual Plane, names of 127 and of 128 of them among them | RFC 6838 section 4.2, RFC 9110 section 12.5.1; The choices |
| [`accept-parameters`](accept-parameters.json) | 1,079 | Accept fields of one media range and its parameters: whitespace about each ';', empty parameters, every ASCII character in a name and in a token and a quoted value, names and values missing, names repeated, a q in every place among other parameters, in either case, twice and quoted, and characters beyond ASCII | RFC 9110 sections 5.6.6 and 12.5.1; RFC 6838 section 4.3; The choices |
| [`accept-qvalues`](accept-qvalues.json) | 2,266 | Accept fields of one media range and its weight, RFC 9110 section 12.4.2's qvalue, read by its grammar and by no parser of floating point: every text of 0, 1, 9 and a point to five characters, each digit in each place to four decimals, every ASCII character after each part, and the forms a host's parser of a number takes | RFC 9110 section 12.4.2; The choices |
| [`accept-sampled`](accept-sampled.json) | 271 | Accept fields drawn at random from ranges, stars, commas, whitespace, parameters, weights, quotes, backslashes, controls and characters beyond ASCII, seeded so that every run draws the same | as each case's rule |
| [`accept-weights`](accept-weights.json) | 262 | The weight an Accept gives a media type, RFC 9110 section 12.5.1: its examples, Table 5 as its verified erratum 7138 corrects it, every ordered pair of the nine shapes of range that match one media type, parameters matched in every order and case, quoted and folded, a media type no range matches, a weight of 0, and the empty field | RFC 9110 sections 12.4.3 and 12.5.1, erratum 7138; The choices |
| [`beyond-ascii`](beyond-ascii.json) | 169 | Characters beyond ASCII in each part, after 126 and 127 characters of a name, and of each leading octet of UTF-8 in names of 127 characters and 128 | RFC 6838 section 4.2, RFC 9110 section 5.6.2 |
| [`choice-accept-length`](choice-accept-length.json) | 249 | Accept fields and media ranges at the length limit and past it in code points, by default, set lower, set higher and to its upper bound, and below and at a least length, in ASCII and beyond it; lengths that admit nothing; values written under the same lengths, a weight and the joins counted; and values read whose canonical text a length the read kept refuses | the Java pull request's choice 4, awaiting the owner's ruling; this README, The length of an `Accept` |
| [`choice-accept-text`](choice-accept-text.json) | 61 | Spellings of one Accept written as the one canonical text: each range as a media type is written, then ';q=' and its weight in the fewest digits where it is not 1, the ranges joined by ', '; and ranges and fields written from a value | the Java pull request's choice 13, awaiting the owner's ruling; this README, `accept-text` |
| [`choice-canonical-text`](choice-canonical-text.json) | 50 | Spellings of one media type, written as the one canonical text; and media types written from a value | the library's choice, this README |
| [`choice-field-obs-text`](choice-field-obs-text.json) | 239 | Characters beyond ASCII in a field value, in a quoted string, alone and after a `\`, and in a value to be written, refused, and octets that are no UTF-8 there | the owner's ruling, `docs/surface.md`, against RFC 9110 sections 5.5 and 5.6.4's `obs-text` |
| [`choice-length-limit`](choice-length-limit.json) | 143 | Texts at the length limit and past it in code points, by default, set lower, set higher and to its upper bound, and below and at a least length, media types and not, in ASCII and beyond it, with characters of each leading octet of UTF-8 and lone surrogates, and octets that are no UTF-8; lengths that admit nothing; values written under the same lengths, an escape counted, and the length before the options; and values read whose canonical text a least length the read kept refuses | this README, The length of a text |
| [`choice-obs-text`](choice-obs-text.json) | 64 | Characters beyond ASCII in a quoted value, and octets that are no UTF-8, refused | the library's choice, against RFC 9110 section 5.6.4's `obs-text` |
| [`field-octets`](field-octets.json) | 112 | Octets that are no UTF-8 alone, first, later and last in a token, a field name and a field value, beside whitespace and a control in a field value, and in each place about a quoted string's quotes | RFC 9110 sections 5.1, 5.5, 5.6.2 and 5.6.4; this README, The field grammar's octets |
| [`field-sampled`](field-sampled.json) | 305 | Quoted strings and field values drawn at random from quotes, backslashes, whitespace, separators, controls and characters beyond ASCII | RFC 9110 sections 5.5 and 5.6.4 |
| [`field-values`](field-values.json) | 803 | Every ASCII character alone, first, later and last in a field value, whitespace at each end and between, values of fields, and two faults in one text | RFC 9110 section 5.5; this README, Of `field-value` |
| [`first-fault`](first-fault.json) | 39 | Texts breaking two rules, refused for the one judged first, a name that repeats among them, before each fault that may follow its value | this README's order |
| [`host-patterns`](host-patterns.json) | 75 | Texts that a host's pattern or its classes of characters take and the grammar does not: digits of other scripts, letters that fold to ASCII's, a line's end where a pattern's `$` may match; lists of an option that name one thing twice | RFC 6838 section 4.2, RFC 9110 sections 5.6.2, 5.6.3; this README, The options |
| [`list-elements`](list-elements.json) | 1,231 | Where each element of a list begins and ends, RFC 9110 section 5.6.1: its examples and section 5.5's, every ASCII character alone, in an element, between elements, quoted and escaped, whitespace beside commas and at either end, empty elements, quoted strings holding commas, never closed and refused, controls and characters beyond ASCII, and long lists, an index counting code points | RFC 9110 sections 5.5 and 5.6.1; this README, `list-elements`; The choices |
| [`media-ranges`](media-ranges.json) | 24 | `Accept`'s media ranges, `*` beside other characters, and a type beyond ASCII before `/*` | RFC 6838 section 4.2, RFC 9110 section 12.5.1; The choices |
| [`module-tables`](module-tables.json) | 49 | Texts first stated in one port's own test tables; no port is the reference | as each case's rule |
| [`names`](names.json) | 543 | Every ASCII character first and later in the type and the subtype, and every length about 127 | RFC 6838 section 4.2, against RFC 9110's `token`: The choices |
| [`no-utf8`](no-utf8.json) | 274 | Octets that are no UTF-8: in each place of a media type and at its end, beside a whole character beyond ASCII and beside other faults, and in names of 127 characters and about it | RFC 6838 section 4.2, RFC 9110 section 5.6; this README, A text given as octets |
| [`options`](options.json) | 510 | `refuse_parameters`, `types`, `suffixes`, alone and together, and refused, empty among them; where a parameter begins under `refuse_parameters`, beside the same texts with it false and unset; values written under them, at each member of a list and between two, and in their order; and lists with a member twice or out of order, read and written | this README |
| [`ows-chars`](ows-chars.json) | 382 | Whether a code point is a space or a tab: the code points of `tchars` | RFC 9110 section 5.6.3 |
| [`ows-runs`](ows-runs.json) | 542 | Where a run of spaces and tabs that begins a text ends and where one that ends it begins: every ASCII character within one, line ends and a host's other spaces, and characters beyond ASCII before and after | RFC 9110 section 5.6.3 |
| [`parameters`](parameters.json) | 636 | Whitespace about `;`, empty parameters, every ASCII character in a name and a value, names and values missing, names repeated, and among 40 names ascending and descending | RFC 9110 sections 5.6.2, 5.6.6, 8.3.1; RFC 6838 section 4.3; The choices |
| [`quoted`](quoted.json) | 280 | Every ASCII character quoted and escaped, empty and unclosed strings | RFC 9110 section 5.6.4 |
| [`quoted-strings`](quoted-strings.json) | 1,037 | Every ASCII character in a quoted string alone and between others, escaped alone and between others, after its closing quote and in one never closed; empty, unclosed and long strings; two faults in one text | RFC 9110 section 5.6.4; this README, Of `quoted-string` |
| [`ranges-alone`](ranges-alone.json) | 793 | A media range read alone, as one element of an Accept list is read, with its weight: each reason at its first index and at the end, each kind of range, every ASCII character alone, before and after a range and in a value and a weight, a comma and whitespace that a list would take, the empty text, weights, two faults, characters beyond ASCII and names of 127 and 128 characters beyond the Basic Multilingual Plane | RFC 9110 section 12.5.1; this README, `media-range`; The choices |
| [`restricted-names`](restricted-names.json) | 326 | Whether a text is a `restricted-name`: every ASCII character first and later, every length about 127 | RFC 6838 section 4.2 |
| [`rfc-examples`](rfc-examples.json) | 64 | The media types RFC 9110, RFC 6838, RFC 6839 and RFC 2046 write, and types RFCs register | each RFC |
| [`sampled`](sampled.json) | 300 | Texts drawn at random from names, separators, parameters and quoted strings | as each case's rule |
| [`tchars`](tchars.json) | 382 | Whether a code point is a `tchar`: every one to U+00FF, those whose narrowing, fullwidth fold or tag's offset is one of the bases the format's section names, a host's other letters, digits and spaces, the ends of the surrogates and U+10FFFF | RFC 9110 section 5.6.2 |
| [`token-or-quoted-strings`](token-or-quoted-strings.json) | 340 | Values written as a token or quoted: every ASCII character alone and between others, the empty value, long values, and values no quoted string can hold | RFC 9110 sections 5.6.4 and 5.6.6; this README, `token-or-quoted-string` |
| [`token-runs`](token-runs.json) | 542 | Where a run of `tchar` that begins a text ends and where one that ends it begins: every ASCII character within one, the empty text, and characters beyond ASCII before and after | RFC 9110 section 5.6.2 |
| [`tokens`](tokens.json) | 1,272 | Whether a text is a `token` and a field name: every ASCII character alone, first, later and last, long texts, names of fields, texts on which RFC 9651's Token and a `token` part, and characters beyond ASCII | RFC 9110 sections 5.1 and 5.6.2 |
| Total | 18,459 | | |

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

`Accept`'s answers are computed twice in the same way, by `../tools/accept.py`: by regular
expressions written from the ABNF of RFC 9110 sections 5.6.1, 5.6.6, 12.4.2 and 12.5.1, with the
weight's rule, the check of repeated names and the rule of a match, and by a scan written from this
README's order, which shares nothing with them and gives the reason and the index. A case is written
only where the two agree. The canonical text written is read back to the same ranges. Each answer is
computed again with each choice the Java pull request names made each other way, by both, and a case
on which that moves its answer is listed with its choice (The choices). The writer then holds the
families to what this README says they hold, and stops where a case is missing: each reason, in
`media-range` and in `accept`, at the first index it can have and at a text's last character or its
end; each reason in a first, a middle and a last element of three, or the last alone where only the
last can hold it; every ordered pair of reasons in two elements, refused for the first, but where
only a last element can hold the first; every text of `0`, `1`, `9` and `.` to five characters as a
weight; every ordered pair of nine ranges of the three kinds matched against one media type; a
range's parameters and a media type's in every order and case; every ASCII character in each place
this README names; the code points about each bound of a class; a character beyond U+FFFF, and an
element of a list after one; a lone surrogate; the empty text; names of 127 and 128 characters
beyond U+FFFF; and in `choice-accept-length`, each bound on a length at its figure and one past it,
by default, at the upper bound, set lower and set as a least length, a length of code points beyond
U+FFFF, and each way options make no parser.

A write is computed twice in the same way. The text written, of a value read and of a `value`, is
the canonical text of `write_cases.py` or `accept.py`, read back to the same value by the regular
expressions and by the scan; its length is counted as that text's code points and again as a sum
over the value's parts, each parameter's value as `fields.py`'s writer spells it, and a case is
written only where the two agree. The length is judged first, then a media type's options, by the
same rules as a read's. `write_cases.py` stops where a case refused for an option on the value read
has a value whose text breaks the default length, and where a `value` setting no `max_length` is
refused otherwise than by the default, and where `choice-length-limit` lacks a write of a media
type at each bound and one past it, with escapes and without, or a value refused for a length that
breaks an option too; `accept.py` stops where `choice-accept-length` lacks a write of a range, a
weighted range or a field at each bound and one past it. `../tools/check.py` holds every `value`
case of `media-type`, `media-range`, `accept` and `token-or-quoted-string` to a third means, its
own `write`, which spells a value by regular expressions and a weight by its decimal digits,
states the defaults and the bounds again, folds a name in ASCII alone, and judges in the README's
order. It holds every value to the shape of A value written, every accepted case's `written` to
its own spelling of the value read, and the options of every case of the three formats to its own
judgement of whether they make a parser. It gives `accept-weight`, which takes no option and no
refusal and is computed twice by `accept.py`, none.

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
| `media-range` | 1,024 | 8,192 |
| `accept` | 1,024 | 8,192 |

## The choices

The families of the RFCs' answers hold cases whose answer rests on a choice the library makes
where the RFCs leave one open: between RFC 9110 and RFC 6838, where the two differ or one is
silent, or where neither says; and where RFC 9110 allows two spellings of one value. Each choice is
listed with every case outside the `choice-` families that rests on it: the case's verdict, the
value it accepts, or the text written, changes where the choice is made the other way. `check.py`
holds each list to the cases `write_cases.py` finds resting on its choice.

The rows from `q` to the list rule's shape are choices of the Java pull request for
ltr8-io/ltr8-http#53, which await the owner's ruling ([`docs/surface.md`](../../docs/surface.md),
Accept). A case of `list-elements`, `media-range`, `accept`, `accept-text` or `accept-weight` is
listed with one where its verdict, its reason, its index, its value or its weight changes with the
choice made each other way the pull request names. The three rows of a parameter's name, a name
repeated and folding hold those cases of `media-range` and `accept` as well, counted as those rows
count: where the verdict or the value accepted changes, and not where the reason or the index alone
does. The last row, of two ranges alike, is this README's. A case of `choice-accept-length` or
`choice-accept-text` rests on its family's choice and on no row, with three exceptions: the ranges
of both are read or written alone, and `choice-accept-length.default.9`,
`choice-accept-text.spelling.40` and `choice-accept-text.spelling.41` hold ranges alike. No row
lists a case for its `written`: every `written` of `media-range` and `accept` rests on choice 13, as
every `accepted` of `accept-text` does, and every `written` of `media-type` on its canonical text
(`media-type`). A `value` case rests on no row: a choice of a read moves no write of a value.

| Choice | Made by | Cases |
|---|---|---|
| The type and the subtype are RFC 6838 section 4.2's `restricted-name`, not RFC 9110 section 8.3.1's `token` | RFC 6838 section 4.2 | `names.type-first.34`, `names.subtype-first.32`, `names.type-first.36`, `names.subtype-first.34`, `names.type-first.37`, `names.subtype-first.35`, `names.type-first.38`, `names.type-later.38`, `names.subtype-first.36`, `names.subtype-later.36`, `names.type-first.39`, `names.subtype-first.37`, `names.type-first.40`, `names.type-later.40`, `names.subtype-first.38`, `names.subtype-later.38`, `names.type-first.43`, `names.type-later.43`, `names.subtype-first.41`, `names.subtype-later.41`, `names.type-first.44`, `names.subtype-first.42`, `names.type-first.46`, `names.subtype-first.44`, `names.type-first.47`, `names.subtype-first.45`, `names.type-first.94`, `names.subtype-first.92`, `names.type-first.95`, `names.subtype-first.93`, `names.type-first.96`, `names.type-later.96`, `names.subtype-first.94`, `names.subtype-later.94`, `names.type-first.124`, `names.type-later.124`, `names.subtype-first.122`, `names.subtype-later.122`, `names.type-first.126`, `names.type-later.126`, `names.subtype-first.124`, `names.subtype-later.124`, `names.type-length.6`, `names.subtype-length.6`, `names.subtype-length-params.6`, `names.type-length.7`, `names.subtype-length.7`, `names.subtype-length-params.7`, `names.type-length.8`, `names.subtype-length.8`, `names.subtype-length-params.8`, `media-ranges.range.1`, `media-ranges.range.2`, `media-ranges.range.3`, `media-ranges.range.4`, `media-ranges.range.5`, `media-ranges.range.6`, `media-ranges.range.10`, `media-ranges.range.11`, `media-ranges.range.12`, `media-ranges.range.13`, `media-ranges.range.14`, `media-ranges.range.15`, `media-ranges.range.18`, `media-ranges.range.19`, `media-ranges.range.21`, `first-fault.order.2`, `first-fault.order.3`, `first-fault.order.6`, `first-fault.order.7`, `first-fault.order.8`, `first-fault.order.9`, `options.admits.14`, `options.admits.30`, `options.admits.46`, `options.admits.62`, `options.admits.78`, `options.admits.94`, `options.admits.110`, `options.admits.126`, `options.admits.142`, `options.syntax-first.1`, `options.sets.14`, `options.sets.30`, `options.sets.46`, `module-tables.media-type.3`, `module-tables.media-type.4`, `module-tables.media-type.5`, `module-tables.media-type.7`, `module-tables.media-type.8`, `module-tables.media-type.13`, `module-tables.media-type.14`, `sampled.drawn.9`, `sampled.drawn.46`, `sampled.drawn.118`, `sampled.drawn.163`, `sampled.drawn.168`, `sampled.drawn.290` |
| A parameter's name is RFC 9110 section 5.6.6's `token`, not RFC 6838 section 4.3's `restricted-name` | RFC 9110 section 5.6.6 | `parameters.name-first.34`, `parameters.name-first.36`, `parameters.name-first.37`, `parameters.name-first.38`, `parameters.name-later.38`, `parameters.name-first.39`, `parameters.name-first.40`, `parameters.name-later.40`, `parameters.name-first.43`, `parameters.name-later.43`, `parameters.name-first.44`, `parameters.name-first.46`, `parameters.name-first.47`, `parameters.name-first.95`, `parameters.name-first.96`, `parameters.name-first.97`, `parameters.name-later.97`, `parameters.name-first.125`, `parameters.name-later.125`, `parameters.name-first.127`, `parameters.name-later.127`, `parameters.long.1`, `accept-parameters.name-first.32`, `accept-parameters.name-first.34`, `accept-parameters.name-first.35`, `accept-parameters.name-first.36`, `accept-parameters.name-later.38`, `accept-parameters.name-first.37`, `accept-parameters.name-first.38`, `accept-parameters.name-later.40`, `accept-parameters.name-first.41`, `accept-parameters.name-later.43`, `accept-parameters.name-first.42`, `accept-parameters.name-first.44`, `accept-parameters.name-first.45`, `accept-parameters.name-first.93`, `accept-parameters.name-first.94`, `accept-parameters.name-first.95`, `accept-parameters.name-later.97`, `accept-parameters.name-first.123`, `accept-parameters.name-later.124`, `accept-parameters.name-first.125`, `accept-parameters.name-later.126`, `accept-parameters.many.2`, `accept-sampled.drawn.209` |
| A parameter named twice is refused, by RFC 6838 section 4.3; RFC 9110 is silent | RFC 6838 section 4.3 | `parameters.repeated.1`, `parameters.repeated.2`, `parameters.repeated.3`, `parameters.repeated.4`, `parameters.repeated.5`, `parameters.repeated.6`, `parameters.repeated.10`, `parameters.repeated-among-many.1`, `parameters.repeated-among-many.2`, `parameters.repeated-among-many.3`, `parameters.repeated-among-many.4`, `parameters.repeated-among-many.5`, `parameters.repeated-among-many.6`, `parameters.repeated-among-many.7`, `parameters.repeated-among-many.8`, `parameters.repeated-among-many.9`, `parameters.repeated-among-many.10`, `parameters.repeated-among-many.11`, `parameters.repeated-among-many.12`, `module-tables.media-type.30`, `sampled.drawn.156`, `accept-parameters.repeated.1`, `accept-parameters.repeated.2`, `accept-parameters.repeated.3`, `accept-parameters.repeated.4`, `accept-parameters.repeated.7`, `ranges-alone.reasons.16`, `ranges-alone.reasons.30`, `accept-lists.last.141`, `accept-lists.first.11`, `accept-lists.middle.11`, `accept-lists.alone.135`, `accept-lists.edges.9`, `accept-first-fault.elements.153`, `accept-first-fault.parameters.52` |
| The suffix of a subtype ending in `+` is empty, and not absent | this README | `names.both.3`, `options.admits.15`, `options.admits.31`, `options.admits.63` |
| `accepted` holds the type, the subtype and the parameters' names in lower case, and `charset`'s value folded | this README; RFC 6838 sections 4.2 and 4.3 and RFC 9110 section 8.3.2 make each case-insensitive | `rfc-examples.example.2`, `rfc-examples.example.4`, `rfc-examples.example.5`, `rfc-examples.example.60`, `names.type-first.65`, `names.type-later.65`, `names.subtype-first.63`, `names.subtype-later.63`, `names.type-first.66`, `names.type-later.66`, `names.subtype-first.64`, `names.subtype-later.64`, `names.type-first.67`, `names.type-later.67`, `names.subtype-first.65`, `names.subtype-later.65`, `names.type-first.68`, `names.type-later.68`, `names.subtype-first.66`, `names.subtype-later.66`, `names.type-first.69`, `names.type-later.69`, `names.subtype-first.67`, `names.subtype-later.67`, `names.type-first.70`, `names.type-later.70`, `names.subtype-first.68`, `names.subtype-later.68`, `names.type-first.71`, `names.type-later.71`, `names.subtype-first.69`, `names.subtype-later.69`, `names.type-first.72`, `names.type-later.72`, `names.subtype-first.70`, `names.subtype-later.70`, `names.type-first.73`, `names.type-later.73`, `names.subtype-first.71`, `names.subtype-later.71`, `names.type-first.74`, `names.type-later.74`, `names.subtype-first.72`, `names.subtype-later.72`, `names.type-first.75`, `names.type-later.75`, `names.subtype-first.73`, `names.subtype-later.73`, `names.type-first.76`, `names.type-later.76`, `names.subtype-first.74`, `names.subtype-later.74`, `names.type-first.77`, `names.type-later.77`, `names.subtype-first.75`, `names.subtype-later.75`, `names.type-first.78`, `names.type-later.78`, `names.subtype-first.76`, `names.subtype-later.76`, `names.type-first.79`, `names.type-later.79`, `names.subtype-first.77`, `names.subtype-later.77`, `names.type-first.80`, `names.type-later.80`, `names.subtype-first.78`, `names.subtype-later.78`, `names.type-first.81`, `names.type-later.81`, `names.subtype-first.79`, `names.subtype-later.79`, `names.type-first.82`, `names.type-later.82`, `names.subtype-first.80`, `names.subtype-later.80`, `names.type-first.83`, `names.type-later.83`, `names.subtype-first.81`, `names.subtype-later.81`, `names.type-first.84`, `names.type-later.84`, `names.subtype-first.82`, `names.subtype-later.82`, `names.type-first.85`, `names.type-later.85`, `names.subtype-first.83`, `names.subtype-later.83`, `names.type-first.86`, `names.type-later.86`, `names.subtype-first.84`, `names.subtype-later.84`, `names.type-first.87`, `names.type-later.87`, `names.subtype-first.85`, `names.subtype-later.85`, `names.type-first.88`, `names.type-later.88`, `names.subtype-first.86`, `names.subtype-later.86`, `names.type-first.89`, `names.type-later.89`, `names.subtype-first.87`, `names.subtype-later.87`, `names.type-first.90`, `names.type-later.90`, `names.subtype-first.88`, `names.subtype-later.88`, `names.both.3`, `parameters.name-first.66`, `parameters.name-later.66`, `parameters.name-first.67`, `parameters.name-later.67`, `parameters.name-first.68`, `parameters.name-later.68`, `parameters.name-first.69`, `parameters.name-later.69`, `parameters.name-first.70`, `parameters.name-later.70`, `parameters.name-first.71`, `parameters.name-later.71`, `parameters.name-first.72`, `parameters.name-later.72`, `parameters.name-first.73`, `parameters.name-later.73`, `parameters.name-first.74`, `parameters.name-later.74`, `parameters.name-first.75`, `parameters.name-later.75`, `parameters.name-first.76`, `parameters.name-later.76`, `parameters.name-first.77`, `parameters.name-later.77`, `parameters.name-first.78`, `parameters.name-later.78`, `parameters.name-first.79`, `parameters.name-later.79`, `parameters.name-first.80`, `parameters.name-later.80`, `parameters.name-first.81`, `parameters.name-later.81`, `parameters.name-first.82`, `parameters.name-later.82`, `parameters.name-first.83`, `parameters.name-later.83`, `parameters.name-first.84`, `parameters.name-later.84`, `parameters.name-first.85`, `parameters.name-later.85`, `parameters.name-first.86`, `parameters.name-later.86`, `parameters.name-first.87`, `parameters.name-later.87`, `parameters.name-first.88`, `parameters.name-later.88`, `parameters.name-first.89`, `parameters.name-later.89`, `parameters.name-first.90`, `parameters.name-later.90`, `parameters.name-first.91`, `parameters.name-later.91`, `options.admits.8`, `options.admits.16`, `options.admits.24`, `options.admits.32`, `options.admits.48`, `options.admits.56`, `options.admits.72`, `options.admits.88`, `options.admits.104`, `options.sets.16`, `options.sets.24`, `options.sets.40`, `module-tables.media-type.32`, `module-tables.media-type.43`, `module-tables.media-type.44`, `sampled.drawn.1`, `sampled.drawn.17`, `sampled.drawn.27`, `sampled.drawn.35`, `sampled.drawn.75`, `sampled.drawn.77`, `sampled.drawn.80`, `sampled.drawn.117`, `sampled.drawn.172`, `sampled.drawn.178`, `sampled.drawn.186`, `sampled.drawn.248`, `sampled.drawn.270`, `sampled.drawn.295`, `accept-names.type-first.65`, `accept-names.type-later.65`, `accept-names.type-star.65`, `accept-names.subtype-first.63`, `accept-names.subtype-later.63`, `accept-names.type-first.66`, `accept-names.type-later.66`, `accept-names.type-star.66`, `accept-names.subtype-first.64`, `accept-names.subtype-later.64`, `accept-names.type-first.67`, `accept-names.type-later.67`, `accept-names.type-star.67`, `accept-names.subtype-first.65`, `accept-names.subtype-later.65`, `accept-names.type-first.68`, `accept-names.type-later.68`, `accept-names.type-star.68`, `accept-names.subtype-first.66`, `accept-names.subtype-later.66`, `accept-names.type-first.69`, `accept-names.type-later.69`, `accept-names.type-star.69`, `accept-names.subtype-first.67`, `accept-names.subtype-later.67`, `accept-names.type-first.70`, `accept-names.type-later.70`, `accept-names.type-star.70`, `accept-names.subtype-first.68`, `accept-names.subtype-later.68`, `accept-names.type-first.71`, `accept-names.type-later.71`, `accept-names.type-star.71`, `accept-names.subtype-first.69`, `accept-names.subtype-later.69`, `accept-names.type-first.72`, `accept-names.type-later.72`, `accept-names.type-star.72`, `accept-names.subtype-first.70`, `accept-names.subtype-later.70`, `accept-names.type-first.73`, `accept-names.type-later.73`, `accept-names.type-star.73`, `accept-names.subtype-first.71`, `accept-names.subtype-later.71`, `accept-names.type-first.74`, `accept-names.type-later.74`, `accept-names.type-star.74`, `accept-names.subtype-first.72`, `accept-names.subtype-later.72`, `accept-names.type-first.75`, `accept-names.type-later.75`, `accept-names.type-star.75`, `accept-names.subtype-first.73`, `accept-names.subtype-later.73`, `accept-names.type-first.76`, `accept-names.type-later.76`, `accept-names.type-star.76`, `accept-names.subtype-first.74`, `accept-names.subtype-later.74`, `accept-names.type-first.77`, `accept-names.type-later.77`, `accept-names.type-star.77`, `accept-names.subtype-first.75`, `accept-names.subtype-later.75`, `accept-names.type-first.78`, `accept-names.type-later.78`, `accept-names.type-star.78`, `accept-names.subtype-first.76`, `accept-names.subtype-later.76`, `accept-names.type-first.79`, `accept-names.type-later.79`, `accept-names.type-star.79`, `accept-names.subtype-first.77`, `accept-names.subtype-later.77`, `accept-names.type-first.80`, `accept-names.type-later.80`, `accept-names.type-star.80`, `accept-names.subtype-first.78`, `accept-names.subtype-later.78`, `accept-names.type-first.81`, `accept-names.type-later.81`, `accept-names.type-star.81`, `accept-names.subtype-first.79`, `accept-names.subtype-later.79`, `accept-names.type-first.82`, `accept-names.type-later.82`, `accept-names.type-star.82`, `accept-names.subtype-first.80`, `accept-names.subtype-later.80`, `accept-names.type-first.83`, `accept-names.type-later.83`, `accept-names.type-star.83`, `accept-names.subtype-first.81`, `accept-names.subtype-later.81`, `accept-names.type-first.84`, `accept-names.type-later.84`, `accept-names.type-star.84`, `accept-names.subtype-first.82`, `accept-names.subtype-later.82`, `accept-names.type-first.85`, `accept-names.type-later.85`, `accept-names.type-star.85`, `accept-names.subtype-first.83`, `accept-names.subtype-later.83`, `accept-names.type-first.86`, `accept-names.type-later.86`, `accept-names.type-star.86`, `accept-names.subtype-first.84`, `accept-names.subtype-later.84`, `accept-names.type-first.87`, `accept-names.type-later.87`, `accept-names.type-star.87`, `accept-names.subtype-first.85`, `accept-names.subtype-later.85`, `accept-names.type-first.88`, `accept-names.type-later.88`, `accept-names.type-star.88`, `accept-names.subtype-first.86`, `accept-names.subtype-later.86`, `accept-names.type-first.89`, `accept-names.type-later.89`, `accept-names.type-star.89`, `accept-names.subtype-first.87`, `accept-names.subtype-later.87`, `accept-names.type-first.90`, `accept-names.type-later.90`, `accept-names.type-star.90`, `accept-names.subtype-first.88`, `accept-names.subtype-later.88`, `accept-names.forms.16`, `accept-names.forms.17`, `accept-names.both.2`, `accept-parameters.name-first.64`, `accept-parameters.name-later.66`, `accept-parameters.name-first.65`, `accept-parameters.name-later.67`, `accept-parameters.name-first.66`, `accept-parameters.name-later.68`, `accept-parameters.name-first.67`, `accept-parameters.name-later.69`, `accept-parameters.name-first.68`, `accept-parameters.name-later.70`, `accept-parameters.name-first.69`, `accept-parameters.name-later.71`, `accept-parameters.name-first.70`, `accept-parameters.name-later.72`, `accept-parameters.name-first.71`, `accept-parameters.name-later.73`, `accept-parameters.name-first.72`, `accept-parameters.name-later.74`, `accept-parameters.name-first.73`, `accept-parameters.name-later.75`, `accept-parameters.name-first.74`, `accept-parameters.name-later.76`, `accept-parameters.name-first.75`, `accept-parameters.name-later.77`, `accept-parameters.name-first.76`, `accept-parameters.name-later.78`, `accept-parameters.name-first.77`, `accept-parameters.name-later.79`, `accept-parameters.name-first.78`, `accept-parameters.name-later.80`, `accept-parameters.name-first.79`, `accept-parameters.name-later.81`, `accept-parameters.name-first.80`, `accept-parameters.name-later.82`, `accept-parameters.name-first.81`, `accept-parameters.name-later.83`, `accept-parameters.name-first.82`, `accept-parameters.name-later.84`, `accept-parameters.name-first.83`, `accept-parameters.name-later.85`, `accept-parameters.name-first.84`, `accept-parameters.name-later.86`, `accept-parameters.name-first.85`, `accept-parameters.name-later.87`, `accept-parameters.name-first.86`, `accept-parameters.name-later.88`, `accept-parameters.name-first.87`, `accept-parameters.name-later.89`, `accept-parameters.name-first.88`, `accept-parameters.name-later.90`, `accept-parameters.name-first.89`, `accept-parameters.name-later.91`, `accept-parameters.forms.23`, `accept-parameters.forms.24`, `accept-parameters.forms.25`, `ranges-alone.forms.6`, `ranges-alone.after.62`, `ranges-alone.before.63`, `ranges-alone.after.63`, `ranges-alone.before.64`, `ranges-alone.after.64`, `ranges-alone.before.65`, `ranges-alone.after.65`, `ranges-alone.before.66`, `ranges-alone.after.66`, `ranges-alone.before.67`, `ranges-alone.after.67`, `ranges-alone.before.68`, `ranges-alone.after.68`, `ranges-alone.before.69`, `ranges-alone.after.69`, `ranges-alone.before.70`, `ranges-alone.after.70`, `ranges-alone.before.71`, `ranges-alone.after.71`, `ranges-alone.before.72`, `ranges-alone.after.72`, `ranges-alone.before.73`, `ranges-alone.after.73`, `ranges-alone.before.74`, `ranges-alone.after.74`, `ranges-alone.before.75`, `ranges-alone.after.75`, `ranges-alone.before.76`, `ranges-alone.after.76`, `ranges-alone.before.77`, `ranges-alone.after.77`, `ranges-alone.before.78`, `ranges-alone.after.78`, `ranges-alone.before.79`, `ranges-alone.after.79`, `ranges-alone.before.80`, `ranges-alone.after.80`, `ranges-alone.before.81`, `ranges-alone.after.81`, `ranges-alone.before.82`, `ranges-alone.after.82`, `ranges-alone.before.83`, `ranges-alone.after.83`, `ranges-alone.before.84`, `ranges-alone.after.84`, `ranges-alone.before.85`, `ranges-alone.after.85`, `ranges-alone.before.86`, `ranges-alone.after.86`, `ranges-alone.before.87`, `ranges-alone.after.87`, `ranges-alone.before.88`, `accept-lists.before.66`, `accept-lists.after.64`, `accept-lists.next.63`, `accept-lists.last.66`, `accept-lists.before.67`, `accept-lists.after.65`, `accept-lists.next.64`, `accept-lists.last.67`, `accept-lists.before.68`, `accept-lists.after.66`, `accept-lists.next.65`, `accept-lists.last.68`, `accept-lists.before.69`, `accept-lists.after.67`, `accept-lists.next.66`, `accept-lists.last.69`, `accept-lists.before.70`, `accept-lists.after.68`, `accept-lists.next.67`, `accept-lists.last.70`, `accept-lists.before.71`, `accept-lists.after.69`, `accept-lists.next.68`, `accept-lists.last.71`, `accept-lists.before.72`, `accept-lists.after.70`, `accept-lists.next.69`, `accept-lists.last.72`, `accept-lists.before.73`, `accept-lists.after.71`, `accept-lists.next.70`, `accept-lists.last.73`, `accept-lists.before.74`, `accept-lists.after.72`, `accept-lists.next.71`, `accept-lists.last.74`, `accept-lists.before.75`, `accept-lists.after.73`, `accept-lists.next.72`, `accept-lists.last.75`, `accept-lists.before.76`, `accept-lists.after.74`, `accept-lists.next.73`, `accept-lists.last.76`, `accept-lists.before.77`, `accept-lists.after.75`, `accept-lists.next.74`, `accept-lists.last.77`, `accept-lists.before.78`, `accept-lists.after.76`, `accept-lists.next.75`, `accept-lists.last.78`, `accept-lists.before.79`, `accept-lists.after.77`, `accept-lists.next.76`, `accept-lists.last.79`, `accept-lists.before.80`, `accept-lists.after.78`, `accept-lists.next.77`, `accept-lists.last.80`, `accept-lists.before.81`, `accept-lists.after.79`, `accept-lists.next.78`, `accept-lists.last.81`, `accept-lists.before.82`, `accept-lists.after.80`, `accept-lists.next.79`, `accept-lists.last.82`, `accept-lists.before.83`, `accept-lists.after.81`, `accept-lists.next.80`, `accept-lists.last.83`, `accept-lists.before.84`, `accept-lists.after.82`, `accept-lists.next.81`, `accept-lists.last.84`, `accept-lists.before.85`, `accept-lists.after.83`, `accept-lists.next.82`, `accept-lists.last.85`, `accept-lists.before.86`, `accept-lists.after.84`, `accept-lists.next.83`, `accept-lists.last.86`, `accept-lists.before.87`, `accept-lists.after.85`, `accept-lists.next.84`, `accept-lists.last.87`, `accept-lists.before.88`, `accept-lists.after.86`, `accept-lists.next.85`, `accept-lists.last.88`, `accept-lists.before.89`, `accept-lists.after.87`, `accept-lists.next.86`, `accept-lists.last.89`, `accept-lists.before.90`, `accept-lists.after.88`, `accept-lists.next.87`, `accept-lists.last.90`, `accept-lists.before.91`, `accept-lists.after.89`, `accept-lists.next.88`, `accept-lists.last.91`, `accept-lists.weights.5` |
| A value that is a `token` is written as itself, and not quoted; RFC 9110 section 5.6.6 makes the two equal | this README, `token-or-quoted-string` | `token-or-quoted-strings.alone.34`, `token-or-quoted-strings.inside.34`, `token-or-quoted-strings.alone.36`, `token-or-quoted-strings.inside.36`, `token-or-quoted-strings.alone.37`, `token-or-quoted-strings.inside.37`, `token-or-quoted-strings.alone.38`, `token-or-quoted-strings.inside.38`, `token-or-quoted-strings.alone.39`, `token-or-quoted-strings.inside.39`, `token-or-quoted-strings.alone.40`, `token-or-quoted-strings.inside.40`, `token-or-quoted-strings.alone.43`, `token-or-quoted-strings.inside.43`, `token-or-quoted-strings.alone.44`, `token-or-quoted-strings.inside.44`, `token-or-quoted-strings.alone.46`, `token-or-quoted-strings.inside.46`, `token-or-quoted-strings.alone.47`, `token-or-quoted-strings.inside.47`, `token-or-quoted-strings.alone.49`, `token-or-quoted-strings.inside.49`, `token-or-quoted-strings.alone.50`, `token-or-quoted-strings.inside.50`, `token-or-quoted-strings.alone.51`, `token-or-quoted-strings.inside.51`, `token-or-quoted-strings.alone.52`, `token-or-quoted-strings.inside.52`, `token-or-quoted-strings.alone.53`, `token-or-quoted-strings.inside.53`, `token-or-quoted-strings.alone.54`, `token-or-quoted-strings.inside.54`, `token-or-quoted-strings.alone.55`, `token-or-quoted-strings.inside.55`, `token-or-quoted-strings.alone.56`, `token-or-quoted-strings.inside.56`, `token-or-quoted-strings.alone.57`, `token-or-quoted-strings.inside.57`, `token-or-quoted-strings.alone.58`, `token-or-quoted-strings.inside.58`, `token-or-quoted-strings.alone.66`, `token-or-quoted-strings.inside.66`, `token-or-quoted-strings.alone.67`, `token-or-quoted-strings.inside.67`, `token-or-quoted-strings.alone.68`, `token-or-quoted-strings.inside.68`, `token-or-quoted-strings.alone.69`, `token-or-quoted-strings.inside.69`, `token-or-quoted-strings.alone.70`, `token-or-quoted-strings.inside.70`, `token-or-quoted-strings.alone.71`, `token-or-quoted-strings.inside.71`, `token-or-quoted-strings.alone.72`, `token-or-quoted-strings.inside.72`, `token-or-quoted-strings.alone.73`, `token-or-quoted-strings.inside.73`, `token-or-quoted-strings.alone.74`, `token-or-quoted-strings.inside.74`, `token-or-quoted-strings.alone.75`, `token-or-quoted-strings.inside.75`, `token-or-quoted-strings.alone.76`, `token-or-quoted-strings.inside.76`, `token-or-quoted-strings.alone.77`, `token-or-quoted-strings.inside.77`, `token-or-quoted-strings.alone.78`, `token-or-quoted-strings.inside.78`, `token-or-quoted-strings.alone.79`, `token-or-quoted-strings.inside.79`, `token-or-quoted-strings.alone.80`, `token-or-quoted-strings.inside.80`, `token-or-quoted-strings.alone.81`, `token-or-quoted-strings.inside.81`, `token-or-quoted-strings.alone.82`, `token-or-quoted-strings.inside.82`, `token-or-quoted-strings.alone.83`, `token-or-quoted-strings.inside.83`, `token-or-quoted-strings.alone.84`, `token-or-quoted-strings.inside.84`, `token-or-quoted-strings.alone.85`, `token-or-quoted-strings.inside.85`, `token-or-quoted-strings.alone.86`, `token-or-quoted-strings.inside.86`, `token-or-quoted-strings.alone.87`, `token-or-quoted-strings.inside.87`, `token-or-quoted-strings.alone.88`, `token-or-quoted-strings.inside.88`, `token-or-quoted-strings.alone.89`, `token-or-quoted-strings.inside.89`, `token-or-quoted-strings.alone.90`, `token-or-quoted-strings.inside.90`, `token-or-quoted-strings.alone.91`, `token-or-quoted-strings.inside.91`, `token-or-quoted-strings.alone.95`, `token-or-quoted-strings.inside.95`, `token-or-quoted-strings.alone.96`, `token-or-quoted-strings.inside.96`, `token-or-quoted-strings.alone.97`, `token-or-quoted-strings.inside.97`, `token-or-quoted-strings.alone.98`, `token-or-quoted-strings.inside.98`, `token-or-quoted-strings.alone.99`, `token-or-quoted-strings.inside.99`, `token-or-quoted-strings.alone.100`, `token-or-quoted-strings.inside.100`, `token-or-quoted-strings.alone.101`, `token-or-quoted-strings.inside.101`, `token-or-quoted-strings.alone.102`, `token-or-quoted-strings.inside.102`, `token-or-quoted-strings.alone.103`, `token-or-quoted-strings.inside.103`, `token-or-quoted-strings.alone.104`, `token-or-quoted-strings.inside.104`, `token-or-quoted-strings.alone.105`, `token-or-quoted-strings.inside.105`, `token-or-quoted-strings.alone.106`, `token-or-quoted-strings.inside.106`, `token-or-quoted-strings.alone.107`, `token-or-quoted-strings.inside.107`, `token-or-quoted-strings.alone.108`, `token-or-quoted-strings.inside.108`, `token-or-quoted-strings.alone.109`, `token-or-quoted-strings.inside.109`, `token-or-quoted-strings.alone.110`, `token-or-quoted-strings.inside.110`, `token-or-quoted-strings.alone.111`, `token-or-quoted-strings.inside.111`, `token-or-quoted-strings.alone.112`, `token-or-quoted-strings.inside.112`, `token-or-quoted-strings.alone.113`, `token-or-quoted-strings.inside.113`, `token-or-quoted-strings.alone.114`, `token-or-quoted-strings.inside.114`, `token-or-quoted-strings.alone.115`, `token-or-quoted-strings.inside.115`, `token-or-quoted-strings.alone.116`, `token-or-quoted-strings.inside.116`, `token-or-quoted-strings.alone.117`, `token-or-quoted-strings.inside.117`, `token-or-quoted-strings.alone.118`, `token-or-quoted-strings.inside.118`, `token-or-quoted-strings.alone.119`, `token-or-quoted-strings.inside.119`, `token-or-quoted-strings.alone.120`, `token-or-quoted-strings.inside.120`, `token-or-quoted-strings.alone.121`, `token-or-quoted-strings.inside.121`, `token-or-quoted-strings.alone.122`, `token-or-quoted-strings.inside.122`, `token-or-quoted-strings.alone.123`, `token-or-quoted-strings.inside.123`, `token-or-quoted-strings.alone.125`, `token-or-quoted-strings.inside.125`, `token-or-quoted-strings.alone.127`, `token-or-quoted-strings.inside.127`, `token-or-quoted-strings.forms.2`, `token-or-quoted-strings.forms.3`, `token-or-quoted-strings.forms.21`, `token-or-quoted-strings.forms.29`, `token-or-quoted-strings.forms.30` |
| A parameter named `q`, in any case, is a range's weight wherever it stands among its parameters, and not a parameter; a second `q` is refused for `DUPLICATE_PARAMETER`, and a quoted one for `WEIGHT` | the Java pull request's choice 6, awaiting the owner's ruling; RFC 9110 section 12.5.1 says a recipient SHOULD read a `q` so, and its grammar has no quoted weight | `accept-parameters.repeated.8`, `accept-parameters.repeated.9`, `accept-parameters.repeated.10`, `accept-parameters.repeated.11`, `accept-parameters.repeated.14`, `accept-parameters.q-placed.1`, `accept-parameters.q-placed.2`, `accept-parameters.q-placed.3`, `accept-parameters.q-placed.4`, `accept-parameters.q-placed.7`, `accept-parameters.q-placed.8`, `accept-parameters.q-placed.9`, `accept-parameters.q-placed.10`, `accept-parameters.q-placed.13`, `accept-parameters.q-placed.14`, `accept-parameters.q-placed.15`, `accept-parameters.q-placed.16`, `accept-parameters.q-placed.17`, `accept-parameters.q-placed.18`, `accept-parameters.q-placed.19`, `accept-parameters.q-placed.20`, `accept-parameters.q-placed.21`, `accept-parameters.q-placed.22`, `accept-parameters.q-placed.25`, `accept-parameters.q-placed.26`, `accept-parameters.q-placed.27`, `accept-parameters.q-placed.28`, `accept-parameters.q-named.6`, `accept-qvalues.forms.28`, `accept-qvalues.forms.29`, `accept-qvalues.forms.30`, `accept-qvalues.forms.32`, `ranges-alone.weights.15`, `ranges-alone.weights.16`, `ranges-alone.weights.17`, `accept-lists.quotes.18`, `accept-lists.quotes.19`, `accept-first-fault.parameters.62` |
| `WEIGHT`'s index is the first character of `q`'s value that the `qvalue` grammar does not admit where it stands | the Java pull request's choice 7, awaiting the owner's ruling; RFC 9110 names no index. The row marks every case refused for `WEIGHT`, the whole class and not only those whose index would change | `accept-parameters.q-placed.13`, `accept-parameters.q-placed.14`, `accept-parameters.q-placed.15`, `accept-parameters.q-placed.16`, `accept-parameters.q-placed.17`, `accept-parameters.q-placed.18`, `accept-parameters.q-placed.19`, `accept-parameters.q-placed.20`, `accept-parameters.q-placed.21`, `accept-parameters.q-placed.22`, `accept-parameters.q-placed.23`, `accept-parameters.q-placed.24`, `accept-parameters.q-placed.25`, `accept-parameters.q-placed.26`, `accept-parameters.q-placed.27`, `accept-parameters.q-placed.28`, `accept-parameters.q-placed.29`, `accept-parameters.q-placed.30`, `accept-qvalues.every.4`, `accept-qvalues.every.5`, `accept-qvalues.every.6`, `accept-qvalues.every.7`, `accept-qvalues.every.8`, `accept-qvalues.every.10`, `accept-qvalues.every.11`, `accept-qvalues.every.12`, `accept-qvalues.every.14`, `accept-qvalues.every.15`, `accept-qvalues.every.16`, `accept-qvalues.every.17`, `accept-qvalues.every.18`, `accept-qvalues.every.19`, `accept-qvalues.every.20`, `accept-qvalues.every.21`, `accept-qvalues.every.22`, `accept-qvalues.every.23`, `accept-qvalues.every.24`, `accept-qvalues.every.25`, `accept-qvalues.every.26`, `accept-qvalues.every.27`, `accept-qvalues.every.28`, `accept-qvalues.every.29`, `accept-qvalues.every.30`, `accept-qvalues.every.31`, `accept-qvalues.every.32`, `accept-qvalues.every.33`, `accept-qvalues.every.37`, `accept-qvalues.every.38`, `accept-qvalues.every.39`, `accept-qvalues.every.40`, `accept-qvalues.every.41`, `accept-qvalues.every.42`, `accept-qvalues.every.43`, `accept-qvalues.every.44`, `accept-qvalues.every.45`, `accept-qvalues.every.46`, `accept-qvalues.every.47`, `accept-qvalues.every.48`, `accept-qvalues.every.49`, `accept-qvalues.every.51`, `accept-qvalues.every.52`, `accept-qvalues.every.53`, `accept-qvalues.every.54`, `accept-qvalues.every.55`, `accept-qvalues.every.56`, `accept-qvalues.every.57`, `accept-qvalues.every.58`, `accept-qvalues.every.59`, `accept-qvalues.every.60`, `accept-qvalues.every.61`, `accept-qvalues.every.62`, `accept-qvalues.every.63`, `accept-qvalues.every.64`, `accept-qvalues.every.65`, `accept-qvalues.every.66`, `accept-qvalues.every.67`, `accept-qvalues.every.68`, `accept-qvalues.every.69`, `accept-qvalues.every.70`, `accept-qvalues.every.71`, `accept-qvalues.every.72`, `accept-qvalues.every.73`, `accept-qvalues.every.74`, `accept-qvalues.every.75`, `accept-qvalues.every.76`, `accept-qvalues.every.77`, `accept-qvalues.every.78`, `accept-qvalues.every.79`, `accept-qvalues.every.80`, `accept-qvalues.every.81`, `accept-qvalues.every.82`, `accept-qvalues.every.83`, `accept-qvalues.every.84`, `accept-qvalues.every.85`, `accept-qvalues.every.86`, `accept-qvalues.every.87`, `accept-qvalues.every.88`, `accept-qvalues.every.89`, `accept-qvalues.every.90`, `accept-qvalues.every.91`, `accept-qvalues.every.92`, `accept-qvalues.every.93`, `accept-qvalues.every.94`, `accept-qvalues.every.95`, `accept-qvalues.every.96`, `accept-qvalues.every.97`, `accept-qvalues.every.98`, `accept-qvalues.every.99`, `accept-qvalues.every.100`, `accept-qvalues.every.101`, `accept-qvalues.every.102`, `accept-qvalues.every.103`, `accept-qvalues.every.104`, `accept-qvalues.every.105`, `accept-qvalues.every.106`, `accept-qvalues.every.107`, `accept-qvalues.every.108`, `accept-qvalues.every.109`, `accept-qvalues.every.110`, `accept-qvalues.every.111`, `accept-qvalues.every.112`, `accept-qvalues.every.113`, `accept-qvalues.every.114`, `accept-qvalues.every.115`, `accept-qvalues.every.116`, `accept-qvalues.every.117`, `accept-qvalues.every.118`, `accept-qvalues.every.119`, `accept-qvalues.every.120`, `accept-qvalues.every.121`, `accept-qvalues.every.122`, `accept-qvalues.every.123`, `accept-qvalues.every.124`, `accept-qvalues.every.125`, `accept-qvalues.every.126`, `accept-qvalues.every.127`, `accept-qvalues.every.128`, `accept-qvalues.every.129`, `accept-qvalues.every.130`, `accept-qvalues.every.131`, `accept-qvalues.every.132`, `accept-qvalues.every.133`, `accept-qvalues.every.137`, `accept-qvalues.every.141`, `accept-qvalues.every.145`, `accept-qvalues.every.146`, `accept-qvalues.every.147`, `accept-qvalues.every.148`, `accept-qvalues.every.149`, `accept-qvalues.every.150`, `accept-qvalues.every.151`, `accept-qvalues.every.152`, `accept-qvalues.every.153`, `accept-qvalues.every.154`, `accept-qvalues.every.155`, `accept-qvalues.every.156`, `accept-qvalues.every.157`, `accept-qvalues.every.158`, `accept-qvalues.every.159`, `accept-qvalues.every.160`, `accept-qvalues.every.161`, `accept-qvalues.every.162`, `accept-qvalues.every.163`, `accept-qvalues.every.164`, `accept-qvalues.every.165`, `accept-qvalues.every.166`, `accept-qvalues.every.167`, `accept-qvalues.every.168`, `accept-qvalues.every.169`, `accept-qvalues.every.170`, `accept-qvalues.every.171`, `accept-qvalues.every.172`, `accept-qvalues.every.173`, `accept-qvalues.every.174`, `accept-qvalues.every.175`, `accept-qvalues.every.176`, `accept-qvalues.every.177`, `accept-qvalues.every.178`, `accept-qvalues.every.179`, `accept-qvalues.every.180`, `accept-qvalues.every.181`, `accept-qvalues.every.182`, `accept-qvalues.every.183`, `accept-qvalues.every.184`, `accept-qvalues.every.185`, `accept-qvalues.every.186`, `accept-qvalues.every.187`, `accept-qvalues.every.188`, `accept-qvalues.every.189`, `accept-qvalues.every.190`, `accept-qvalues.every.191`, `accept-qvalues.every.192`, `accept-qvalues.every.193`, `accept-qvalues.every.194`, `accept-qvalues.every.195`, `accept-qvalues.every.196`, `accept-qvalues.every.197`, `accept-qvalues.every.199`, `accept-qvalues.every.200`, `accept-qvalues.every.201`, `accept-qvalues.every.202`, `accept-qvalues.every.203`, `accept-qvalues.every.204`, `accept-qvalues.every.205`, `accept-qvalues.every.206`, `accept-qvalues.every.207`, `accept-qvalues.every.208`, `accept-qvalues.every.209`, `accept-qvalues.every.210`, `accept-qvalues.every.211`, `accept-qvalues.every.212`, `accept-qvalues.every.213`, `accept-qvalues.every.214`, `accept-qvalues.every.215`, `accept-qvalues.every.216`, `accept-qvalues.every.217`, `accept-qvalues.every.218`, `accept-qvalues.every.219`, `accept-qvalues.every.220`, `accept-qvalues.every.221`, `accept-qvalues.every.222`, `accept-qvalues.every.223`, `accept-qvalues.every.224`, `accept-qvalues.every.225`, `accept-qvalues.every.226`, `accept-qvalues.every.227`, `accept-qvalues.every.228`, `accept-qvalues.every.229`, `accept-qvalues.every.230`, `accept-qvalues.every.231`, `accept-qvalues.every.232`, `accept-qvalues.every.233`, `accept-qvalues.every.234`, `accept-qvalues.every.235`, `accept-qvalues.every.236`, `accept-qvalues.every.237`, `accept-qvalues.every.238`, `accept-qvalues.every.239`, `accept-qvalues.every.240`, `accept-qvalues.every.241`, `accept-qvalues.every.242`, `accept-qvalues.every.243`, `accept-qvalues.every.244`, `accept-qvalues.every.245`, `accept-qvalues.every.246`, `accept-qvalues.every.247`, `accept-qvalues.every.248`, `accept-qvalues.every.249`, `accept-qvalues.every.250`, `accept-qvalues.every.251`, `accept-qvalues.every.252`, `accept-qvalues.every.253`, `accept-qvalues.every.254`, `accept-qvalues.every.255`, `accept-qvalues.every.256`, `accept-qvalues.every.257`, `accept-qvalues.every.258`, `accept-qvalues.every.259`, `accept-qvalues.every.260`, `accept-qvalues.every.261`, `accept-qvalues.every.262`, `accept-qvalues.every.263`, `accept-qvalues.every.264`, `accept-qvalues.every.265`, `accept-qvalues.every.266`, `accept-qvalues.every.267`, `accept-qvalues.every.268`, `accept-qvalues.every.269`, `accept-qvalues.every.270`, `accept-qvalues.every.271`, `accept-qvalues.every.272`, `accept-qvalues.every.273`, `accept-qvalues.every.274`, `accept-qvalues.every.275`, `accept-qvalues.every.276`, `accept-qvalues.every.277`, `accept-qvalues.every.278`, `accept-qvalues.every.279`, `accept-qvalues.every.280`, `accept-qvalues.every.281`, `accept-qvalues.every.282`, `accept-qvalues.every.283`, `accept-qvalues.every.284`, `accept-qvalues.every.285`, `accept-qvalues.every.286`, `accept-qvalues.every.287`, `accept-qvalues.every.288`, `accept-qvalues.every.289`, `accept-qvalues.every.290`, `accept-qvalues.every.291`, `accept-qvalues.every.292`, `accept-qvalues.every.293`, `accept-qvalues.every.294`, `accept-qvalues.every.295`, `accept-qvalues.every.296`, `accept-qvalues.every.297`, `accept-qvalues.every.298`, `accept-qvalues.every.299`, `accept-qvalues.every.300`, `accept-qvalues.every.301`, `accept-qvalues.every.302`, `accept-qvalues.every.303`, `accept-qvalues.every.304`, `accept-qvalues.every.305`, `accept-qvalues.every.306`, `accept-qvalues.every.307`, `accept-qvalues.every.308`, `accept-qvalues.every.309`, `accept-qvalues.every.310`, `accept-qvalues.every.311`, `accept-qvalues.every.312`, `accept-qvalues.every.313`, `accept-qvalues.every.314`, `accept-qvalues.every.315`, `accept-qvalues.every.316`, `accept-qvalues.every.317`, `accept-qvalues.every.318`, `accept-qvalues.every.319`, `accept-qvalues.every.320`, `accept-qvalues.every.321`, `accept-qvalues.every.322`, `accept-qvalues.every.323`, `accept-qvalues.every.324`, `accept-qvalues.every.325`, `accept-qvalues.every.326`, `accept-qvalues.every.327`, `accept-qvalues.every.328`, `accept-qvalues.every.329`, `accept-qvalues.every.330`, `accept-qvalues.every.331`, `accept-qvalues.every.332`, `accept-qvalues.every.333`, `accept-qvalues.every.334`, `accept-qvalues.every.335`, `accept-qvalues.every.336`, `accept-qvalues.every.337`, `accept-qvalues.every.338`, `accept-qvalues.every.339`, `accept-qvalues.every.340`, `accept-qvalues.every.341`, `accept-qvalues.every.342`, `accept-qvalues.every.343`, `accept-qvalues.every.344`, `accept-qvalues.every.345`, `accept-qvalues.every.346`, `accept-qvalues.every.347`, `accept-qvalues.every.348`, `accept-qvalues.every.349`, `accept-qvalues.every.350`, `accept-qvalues.every.351`, `accept-qvalues.every.352`, `accept-qvalues.every.353`, `accept-qvalues.every.354`, `accept-qvalues.every.355`, `accept-qvalues.every.356`, `accept-qvalues.every.357`, `accept-qvalues.every.358`, `accept-qvalues.every.359`, `accept-qvalues.every.360`, `accept-qvalues.every.361`, `accept-qvalues.every.362`, `accept-qvalues.every.363`, `accept-qvalues.every.364`, `accept-qvalues.every.365`, `accept-qvalues.every.366`, `accept-qvalues.every.367`, `accept-qvalues.every.368`, `accept-qvalues.every.369`, `accept-qvalues.every.370`, `accept-qvalues.every.371`, `accept-qvalues.every.372`, `accept-qvalues.every.373`, `accept-qvalues.every.374`, `accept-qvalues.every.375`, `accept-qvalues.every.376`, `accept-qvalues.every.377`, `accept-qvalues.every.378`, `accept-qvalues.every.379`, `accept-qvalues.every.380`, `accept-qvalues.every.381`, `accept-qvalues.every.382`, `accept-qvalues.every.383`, `accept-qvalues.every.384`, `accept-qvalues.every.385`, `accept-qvalues.every.386`, `accept-qvalues.every.387`, `accept-qvalues.every.388`, `accept-qvalues.every.389`, `accept-qvalues.every.390`, `accept-qvalues.every.391`, `accept-qvalues.every.392`, `accept-qvalues.every.393`, `accept-qvalues.every.394`, `accept-qvalues.every.395`, `accept-qvalues.every.396`, `accept-qvalues.every.397`, `accept-qvalues.every.398`, `accept-qvalues.every.399`, `accept-qvalues.every.400`, `accept-qvalues.every.401`, `accept-qvalues.every.402`, `accept-qvalues.every.403`, `accept-qvalues.every.404`, `accept-qvalues.every.405`, `accept-qvalues.every.406`, `accept-qvalues.every.407`, `accept-qvalues.every.408`, `accept-qvalues.every.409`, `accept-qvalues.every.410`, `accept-qvalues.every.411`, `accept-qvalues.every.412`, `accept-qvalues.every.413`, `accept-qvalues.every.414`, `accept-qvalues.every.415`, `accept-qvalues.every.416`, `accept-qvalues.every.417`, `accept-qvalues.every.418`, `accept-qvalues.every.419`, `accept-qvalues.every.420`, `accept-qvalues.every.421`, `accept-qvalues.every.422`, `accept-qvalues.every.423`, `accept-qvalues.every.424`, `accept-qvalues.every.425`, `accept-qvalues.every.426`, `accept-qvalues.every.427`, `accept-qvalues.every.428`, `accept-qvalues.every.429`, `accept-qvalues.every.430`, `accept-qvalues.every.431`, `accept-qvalues.every.432`, `accept-qvalues.every.433`, `accept-qvalues.every.434`, `accept-qvalues.every.435`, `accept-qvalues.every.436`, `accept-qvalues.every.437`, `accept-qvalues.every.438`, `accept-qvalues.every.439`, `accept-qvalues.every.440`, `accept-qvalues.every.441`, `accept-qvalues.every.442`, `accept-qvalues.every.443`, `accept-qvalues.every.444`, `accept-qvalues.every.445`, `accept-qvalues.every.446`, `accept-qvalues.every.447`, `accept-qvalues.every.448`, `accept-qvalues.every.449`, `accept-qvalues.every.450`, `accept-qvalues.every.451`, `accept-qvalues.every.452`, `accept-qvalues.every.453`, `accept-qvalues.every.454`, `accept-qvalues.every.455`, `accept-qvalues.every.456`, `accept-qvalues.every.457`, `accept-qvalues.every.458`, `accept-qvalues.every.459`, `accept-qvalues.every.460`, `accept-qvalues.every.461`, `accept-qvalues.every.462`, `accept-qvalues.every.463`, `accept-qvalues.every.464`, `accept-qvalues.every.465`, `accept-qvalues.every.466`, `accept-qvalues.every.467`, `accept-qvalues.every.468`, `accept-qvalues.every.469`, `accept-qvalues.every.470`, `accept-qvalues.every.471`, `accept-qvalues.every.472`, `accept-qvalues.every.473`, `accept-qvalues.every.474`, `accept-qvalues.every.475`, `accept-qvalues.every.476`, `accept-qvalues.every.477`, `accept-qvalues.every.478`, `accept-qvalues.every.479`, `accept-qvalues.every.480`, `accept-qvalues.every.481`, `accept-qvalues.every.482`, `accept-qvalues.every.483`, `accept-qvalues.every.484`, `accept-qvalues.every.485`, `accept-qvalues.every.486`, `accept-qvalues.every.487`, `accept-qvalues.every.488`, `accept-qvalues.every.489`, `accept-qvalues.every.490`, `accept-qvalues.every.491`, `accept-qvalues.every.492`, `accept-qvalues.every.493`, `accept-qvalues.every.494`, `accept-qvalues.every.495`, `accept-qvalues.every.496`, `accept-qvalues.every.497`, `accept-qvalues.every.498`, `accept-qvalues.every.499`, `accept-qvalues.every.500`, `accept-qvalues.every.501`, `accept-qvalues.every.502`, `accept-qvalues.every.503`, `accept-qvalues.every.504`, `accept-qvalues.every.505`, `accept-qvalues.every.506`, `accept-qvalues.every.507`, `accept-qvalues.every.508`, `accept-qvalues.every.509`, `accept-qvalues.every.510`, `accept-qvalues.every.511`, `accept-qvalues.every.512`, `accept-qvalues.every.513`, `accept-qvalues.every.514`, `accept-qvalues.every.515`, `accept-qvalues.every.516`, `accept-qvalues.every.517`, `accept-qvalues.every.518`, `accept-qvalues.every.519`, `accept-qvalues.every.520`, `accept-qvalues.every.521`, `accept-qvalues.every.522`, `accept-qvalues.every.523`, `accept-qvalues.every.524`, `accept-qvalues.every.525`, `accept-qvalues.every.526`, `accept-qvalues.every.527`, `accept-qvalues.every.528`, `accept-qvalues.every.529`, `accept-qvalues.every.530`, `accept-qvalues.every.531`, `accept-qvalues.every.532`, `accept-qvalues.every.533`, `accept-qvalues.every.537`, `accept-qvalues.every.541`, `accept-qvalues.every.545`, `accept-qvalues.every.546`, `accept-qvalues.every.547`, `accept-qvalues.every.548`, `accept-qvalues.every.549`, `accept-qvalues.every.553`, `accept-qvalues.every.557`, `accept-qvalues.every.561`, `accept-qvalues.every.562`, `accept-qvalues.every.563`, `accept-qvalues.every.564`, `accept-qvalues.every.565`, `accept-qvalues.every.569`, `accept-qvalues.every.573`, `accept-qvalues.every.577`, `accept-qvalues.every.578`, `accept-qvalues.every.579`, `accept-qvalues.every.580`, `accept-qvalues.every.581`, `accept-qvalues.every.582`, `accept-qvalues.every.583`, `accept-qvalues.every.584`, `accept-qvalues.every.585`, `accept-qvalues.every.586`, `accept-qvalues.every.587`, `accept-qvalues.every.588`, `accept-qvalues.every.589`, `accept-qvalues.every.590`, `accept-qvalues.every.591`, `accept-qvalues.every.592`, `accept-qvalues.every.593`, `accept-qvalues.every.594`, `accept-qvalues.every.595`, `accept-qvalues.every.596`, `accept-qvalues.every.597`, `accept-qvalues.every.598`, `accept-qvalues.every.599`, `accept-qvalues.every.600`, `accept-qvalues.every.601`, `accept-qvalues.every.602`, `accept-qvalues.every.603`, `accept-qvalues.every.604`, `accept-qvalues.every.605`, `accept-qvalues.every.606`, `accept-qvalues.every.607`, `accept-qvalues.every.608`, `accept-qvalues.every.609`, `accept-qvalues.every.610`, `accept-qvalues.every.611`, `accept-qvalues.every.612`, `accept-qvalues.every.613`, `accept-qvalues.every.614`, `accept-qvalues.every.615`, `accept-qvalues.every.616`, `accept-qvalues.every.617`, `accept-qvalues.every.618`, `accept-qvalues.every.619`, `accept-qvalues.every.620`, `accept-qvalues.every.621`, `accept-qvalues.every.622`, `accept-qvalues.every.623`, `accept-qvalues.every.624`, `accept-qvalues.every.625`, `accept-qvalues.every.626`, `accept-qvalues.every.627`, `accept-qvalues.every.628`, `accept-qvalues.every.629`, `accept-qvalues.every.630`, `accept-qvalues.every.631`, `accept-qvalues.every.632`, `accept-qvalues.every.633`, `accept-qvalues.every.634`, `accept-qvalues.every.635`, `accept-qvalues.every.636`, `accept-qvalues.every.637`, `accept-qvalues.every.638`, `accept-qvalues.every.639`, `accept-qvalues.every.640`, `accept-qvalues.every.641`, `accept-qvalues.every.642`, `accept-qvalues.every.643`, `accept-qvalues.every.644`, `accept-qvalues.every.645`, `accept-qvalues.every.646`, `accept-qvalues.every.647`, `accept-qvalues.every.648`, `accept-qvalues.every.649`, `accept-qvalues.every.650`, `accept-qvalues.every.651`, `accept-qvalues.every.652`, `accept-qvalues.every.653`, `accept-qvalues.every.654`, `accept-qvalues.every.655`, `accept-qvalues.every.656`, `accept-qvalues.every.657`, `accept-qvalues.every.658`, `accept-qvalues.every.659`, `accept-qvalues.every.660`, `accept-qvalues.every.661`, `accept-qvalues.every.662`, `accept-qvalues.every.663`, `accept-qvalues.every.664`, `accept-qvalues.every.665`, `accept-qvalues.every.666`, `accept-qvalues.every.667`, `accept-qvalues.every.668`, `accept-qvalues.every.669`, `accept-qvalues.every.670`, `accept-qvalues.every.671`, `accept-qvalues.every.672`, `accept-qvalues.every.673`, `accept-qvalues.every.674`, `accept-qvalues.every.675`, `accept-qvalues.every.676`, `accept-qvalues.every.677`, `accept-qvalues.every.678`, `accept-qvalues.every.679`, `accept-qvalues.every.680`, `accept-qvalues.every.681`, `accept-qvalues.every.682`, `accept-qvalues.every.683`, `accept-qvalues.every.684`, `accept-qvalues.every.685`, `accept-qvalues.every.686`, `accept-qvalues.every.687`, `accept-qvalues.every.688`, `accept-qvalues.every.689`, `accept-qvalues.every.690`, `accept-qvalues.every.691`, `accept-qvalues.every.692`, `accept-qvalues.every.693`, `accept-qvalues.every.694`, `accept-qvalues.every.695`, `accept-qvalues.every.696`, `accept-qvalues.every.697`, `accept-qvalues.every.698`, `accept-qvalues.every.699`, `accept-qvalues.every.700`, `accept-qvalues.every.701`, `accept-qvalues.every.702`, `accept-qvalues.every.703`, `accept-qvalues.every.704`, `accept-qvalues.every.705`, `accept-qvalues.every.706`, `accept-qvalues.every.707`, `accept-qvalues.every.708`, `accept-qvalues.every.709`, `accept-qvalues.every.710`, `accept-qvalues.every.711`, `accept-qvalues.every.712`, `accept-qvalues.every.713`, `accept-qvalues.every.714`, `accept-qvalues.every.715`, `accept-qvalues.every.716`, `accept-qvalues.every.717`, `accept-qvalues.every.718`, `accept-qvalues.every.719`, `accept-qvalues.every.720`, `accept-qvalues.every.721`, `accept-qvalues.every.722`, `accept-qvalues.every.723`, `accept-qvalues.every.724`, `accept-qvalues.every.725`, `accept-qvalues.every.726`, `accept-qvalues.every.727`, `accept-qvalues.every.728`, `accept-qvalues.every.729`, `accept-qvalues.every.730`, `accept-qvalues.every.731`, `accept-qvalues.every.732`, `accept-qvalues.every.733`, `accept-qvalues.every.734`, `accept-qvalues.every.735`, `accept-qvalues.every.736`, `accept-qvalues.every.737`, `accept-qvalues.every.738`, `accept-qvalues.every.739`, `accept-qvalues.every.740`, `accept-qvalues.every.741`, `accept-qvalues.every.742`, `accept-qvalues.every.743`, `accept-qvalues.every.744`, `accept-qvalues.every.745`, `accept-qvalues.every.746`, `accept-qvalues.every.747`, `accept-qvalues.every.748`, `accept-qvalues.every.749`, `accept-qvalues.every.750`, `accept-qvalues.every.751`, `accept-qvalues.every.752`, `accept-qvalues.every.753`, `accept-qvalues.every.754`, `accept-qvalues.every.755`, `accept-qvalues.every.756`, `accept-qvalues.every.757`, `accept-qvalues.every.758`, `accept-qvalues.every.759`, `accept-qvalues.every.760`, `accept-qvalues.every.761`, `accept-qvalues.every.762`, `accept-qvalues.every.763`, `accept-qvalues.every.764`, `accept-qvalues.every.765`, `accept-qvalues.every.766`, `accept-qvalues.every.767`, `accept-qvalues.every.768`, `accept-qvalues.every.769`, `accept-qvalues.every.770`, `accept-qvalues.every.771`, `accept-qvalues.every.772`, `accept-qvalues.every.773`, `accept-qvalues.every.774`, `accept-qvalues.every.775`, `accept-qvalues.every.776`, `accept-qvalues.every.777`, `accept-qvalues.every.778`, `accept-qvalues.every.779`, `accept-qvalues.every.780`, `accept-qvalues.every.781`, `accept-qvalues.every.782`, `accept-qvalues.every.783`, `accept-qvalues.every.784`, `accept-qvalues.every.785`, `accept-qvalues.every.786`, `accept-qvalues.every.787`, `accept-qvalues.every.788`, `accept-qvalues.every.789`, `accept-qvalues.every.791`, `accept-qvalues.every.792`, `accept-qvalues.every.793`, `accept-qvalues.every.794`, `accept-qvalues.every.795`, `accept-qvalues.every.796`, `accept-qvalues.every.797`, `accept-qvalues.every.798`, `accept-qvalues.every.799`, `accept-qvalues.every.800`, `accept-qvalues.every.801`, `accept-qvalues.every.802`, `accept-qvalues.every.803`, `accept-qvalues.every.804`, `accept-qvalues.every.805`, `accept-qvalues.every.806`, `accept-qvalues.every.807`, `accept-qvalues.every.808`, `accept-qvalues.every.809`, `accept-qvalues.every.810`, `accept-qvalues.every.811`, `accept-qvalues.every.812`, `accept-qvalues.every.813`, `accept-qvalues.every.814`, `accept-qvalues.every.815`, `accept-qvalues.every.816`, `accept-qvalues.every.817`, `accept-qvalues.every.818`, `accept-qvalues.every.819`, `accept-qvalues.every.820`, `accept-qvalues.every.821`, `accept-qvalues.every.822`, `accept-qvalues.every.823`, `accept-qvalues.every.824`, `accept-qvalues.every.825`, `accept-qvalues.every.826`, `accept-qvalues.every.827`, `accept-qvalues.every.828`, `accept-qvalues.every.829`, `accept-qvalues.every.830`, `accept-qvalues.every.831`, `accept-qvalues.every.832`, `accept-qvalues.every.833`, `accept-qvalues.every.834`, `accept-qvalues.every.835`, `accept-qvalues.every.836`, `accept-qvalues.every.837`, `accept-qvalues.every.838`, `accept-qvalues.every.839`, `accept-qvalues.every.840`, `accept-qvalues.every.841`, `accept-qvalues.every.842`, `accept-qvalues.every.843`, `accept-qvalues.every.844`, `accept-qvalues.every.845`, `accept-qvalues.every.846`, `accept-qvalues.every.847`, `accept-qvalues.every.848`, `accept-qvalues.every.849`, `accept-qvalues.every.850`, `accept-qvalues.every.851`, `accept-qvalues.every.852`, `accept-qvalues.every.853`, `accept-qvalues.every.854`, `accept-qvalues.every.855`, `accept-qvalues.every.856`, `accept-qvalues.every.857`, `accept-qvalues.every.858`, `accept-qvalues.every.859`, `accept-qvalues.every.860`, `accept-qvalues.every.861`, `accept-qvalues.every.862`, `accept-qvalues.every.863`, `accept-qvalues.every.864`, `accept-qvalues.every.865`, `accept-qvalues.every.866`, `accept-qvalues.every.867`, `accept-qvalues.every.868`, `accept-qvalues.every.869`, `accept-qvalues.every.870`, `accept-qvalues.every.871`, `accept-qvalues.every.872`, `accept-qvalues.every.873`, `accept-qvalues.every.874`, `accept-qvalues.every.875`, `accept-qvalues.every.876`, `accept-qvalues.every.877`, `accept-qvalues.every.878`, `accept-qvalues.every.879`, `accept-qvalues.every.880`, `accept-qvalues.every.881`, `accept-qvalues.every.882`, `accept-qvalues.every.883`, `accept-qvalues.every.884`, `accept-qvalues.every.885`, `accept-qvalues.every.886`, `accept-qvalues.every.887`, `accept-qvalues.every.888`, `accept-qvalues.every.889`, `accept-qvalues.every.890`, `accept-qvalues.every.891`, `accept-qvalues.every.892`, `accept-qvalues.every.893`, `accept-qvalues.every.894`, `accept-qvalues.every.895`, `accept-qvalues.every.896`, `accept-qvalues.every.897`, `accept-qvalues.every.898`, `accept-qvalues.every.899`, `accept-qvalues.every.900`, `accept-qvalues.every.901`, `accept-qvalues.every.902`, `accept-qvalues.every.903`, `accept-qvalues.every.904`, `accept-qvalues.every.905`, `accept-qvalues.every.906`, `accept-qvalues.every.907`, `accept-qvalues.every.908`, `accept-qvalues.every.909`, `accept-qvalues.every.910`, `accept-qvalues.every.911`, `accept-qvalues.every.912`, `accept-qvalues.every.913`, `accept-qvalues.every.914`, `accept-qvalues.every.915`, `accept-qvalues.every.916`, `accept-qvalues.every.917`, `accept-qvalues.every.918`, `accept-qvalues.every.919`, `accept-qvalues.every.920`, `accept-qvalues.every.921`, `accept-qvalues.every.922`, `accept-qvalues.every.923`, `accept-qvalues.every.924`, `accept-qvalues.every.925`, `accept-qvalues.every.926`, `accept-qvalues.every.927`, `accept-qvalues.every.928`, `accept-qvalues.every.929`, `accept-qvalues.every.930`, `accept-qvalues.every.931`, `accept-qvalues.every.932`, `accept-qvalues.every.933`, `accept-qvalues.every.934`, `accept-qvalues.every.935`, `accept-qvalues.every.936`, `accept-qvalues.every.937`, `accept-qvalues.every.938`, `accept-qvalues.every.939`, `accept-qvalues.every.940`, `accept-qvalues.every.941`, `accept-qvalues.every.942`, `accept-qvalues.every.943`, `accept-qvalues.every.944`, `accept-qvalues.every.945`, `accept-qvalues.every.946`, `accept-qvalues.every.947`, `accept-qvalues.every.948`, `accept-qvalues.every.949`, `accept-qvalues.every.950`, `accept-qvalues.every.951`, `accept-qvalues.every.952`, `accept-qvalues.every.953`, `accept-qvalues.every.954`, `accept-qvalues.every.955`, `accept-qvalues.every.956`, `accept-qvalues.every.957`, `accept-qvalues.every.958`, `accept-qvalues.every.959`, `accept-qvalues.every.960`, `accept-qvalues.every.961`, `accept-qvalues.every.962`, `accept-qvalues.every.963`, `accept-qvalues.every.964`, `accept-qvalues.every.965`, `accept-qvalues.every.966`, `accept-qvalues.every.967`, `accept-qvalues.every.968`, `accept-qvalues.every.969`, `accept-qvalues.every.970`, `accept-qvalues.every.971`, `accept-qvalues.every.972`, `accept-qvalues.every.973`, `accept-qvalues.every.974`, `accept-qvalues.every.975`, `accept-qvalues.every.976`, `accept-qvalues.every.977`, `accept-qvalues.every.978`, `accept-qvalues.every.979`, `accept-qvalues.every.980`, `accept-qvalues.every.981`, `accept-qvalues.every.982`, `accept-qvalues.every.983`, `accept-qvalues.every.984`, `accept-qvalues.every.985`, `accept-qvalues.every.986`, `accept-qvalues.every.987`, `accept-qvalues.every.988`, `accept-qvalues.every.989`, `accept-qvalues.every.990`, `accept-qvalues.every.991`, `accept-qvalues.every.992`, `accept-qvalues.every.993`, `accept-qvalues.every.994`, `accept-qvalues.every.995`, `accept-qvalues.every.996`, `accept-qvalues.every.997`, `accept-qvalues.every.998`, `accept-qvalues.every.999`, `accept-qvalues.every.1000`, `accept-qvalues.every.1001`, `accept-qvalues.every.1002`, `accept-qvalues.every.1003`, `accept-qvalues.every.1004`, `accept-qvalues.every.1005`, `accept-qvalues.every.1006`, `accept-qvalues.every.1007`, `accept-qvalues.every.1008`, `accept-qvalues.every.1009`, `accept-qvalues.every.1010`, `accept-qvalues.every.1011`, `accept-qvalues.every.1012`, `accept-qvalues.every.1013`, `accept-qvalues.every.1014`, `accept-qvalues.every.1015`, `accept-qvalues.every.1016`, `accept-qvalues.every.1017`, `accept-qvalues.every.1018`, `accept-qvalues.every.1019`, `accept-qvalues.every.1020`, `accept-qvalues.every.1021`, `accept-qvalues.every.1022`, `accept-qvalues.every.1023`, `accept-qvalues.every.1024`, `accept-qvalues.every.1025`, `accept-qvalues.every.1026`, `accept-qvalues.every.1027`, `accept-qvalues.every.1028`, `accept-qvalues.every.1029`, `accept-qvalues.every.1030`, `accept-qvalues.every.1031`, `accept-qvalues.every.1032`, `accept-qvalues.every.1033`, `accept-qvalues.every.1034`, `accept-qvalues.every.1035`, `accept-qvalues.every.1036`, `accept-qvalues.every.1037`, `accept-qvalues.every.1038`, `accept-qvalues.every.1039`, `accept-qvalues.every.1040`, `accept-qvalues.every.1041`, `accept-qvalues.every.1042`, `accept-qvalues.every.1043`, `accept-qvalues.every.1044`, `accept-qvalues.every.1045`, `accept-qvalues.every.1046`, `accept-qvalues.every.1047`, `accept-qvalues.every.1048`, `accept-qvalues.every.1049`, `accept-qvalues.every.1050`, `accept-qvalues.every.1051`, `accept-qvalues.every.1052`, `accept-qvalues.every.1053`, `accept-qvalues.every.1054`, `accept-qvalues.every.1055`, `accept-qvalues.every.1056`, `accept-qvalues.every.1057`, `accept-qvalues.every.1058`, `accept-qvalues.every.1059`, `accept-qvalues.every.1060`, `accept-qvalues.every.1061`, `accept-qvalues.every.1062`, `accept-qvalues.every.1063`, `accept-qvalues.every.1064`, `accept-qvalues.every.1065`, `accept-qvalues.every.1066`, `accept-qvalues.every.1067`, `accept-qvalues.every.1068`, `accept-qvalues.every.1069`, `accept-qvalues.every.1070`, `accept-qvalues.every.1071`, `accept-qvalues.every.1072`, `accept-qvalues.every.1073`, `accept-qvalues.every.1074`, `accept-qvalues.every.1075`, `accept-qvalues.every.1076`, `accept-qvalues.every.1077`, `accept-qvalues.every.1078`, `accept-qvalues.every.1079`, `accept-qvalues.every.1080`, `accept-qvalues.every.1081`, `accept-qvalues.every.1082`, `accept-qvalues.every.1083`, `accept-qvalues.every.1084`, `accept-qvalues.every.1085`, `accept-qvalues.every.1086`, `accept-qvalues.every.1087`, `accept-qvalues.every.1088`, `accept-qvalues.every.1089`, `accept-qvalues.every.1090`, `accept-qvalues.every.1091`, `accept-qvalues.every.1092`, `accept-qvalues.every.1093`, `accept-qvalues.every.1094`, `accept-qvalues.every.1095`, `accept-qvalues.every.1096`, `accept-qvalues.every.1097`, `accept-qvalues.every.1098`, `accept-qvalues.every.1099`, `accept-qvalues.every.1100`, `accept-qvalues.every.1101`, `accept-qvalues.every.1102`, `accept-qvalues.every.1103`, `accept-qvalues.every.1104`, `accept-qvalues.every.1105`, `accept-qvalues.every.1106`, `accept-qvalues.every.1107`, `accept-qvalues.every.1108`, `accept-qvalues.every.1109`, `accept-qvalues.every.1110`, `accept-qvalues.every.1111`, `accept-qvalues.every.1112`, `accept-qvalues.every.1113`, `accept-qvalues.every.1114`, `accept-qvalues.every.1115`, `accept-qvalues.every.1116`, `accept-qvalues.every.1117`, `accept-qvalues.every.1118`, `accept-qvalues.every.1119`, `accept-qvalues.every.1120`, `accept-qvalues.every.1121`, `accept-qvalues.every.1122`, `accept-qvalues.every.1123`, `accept-qvalues.every.1124`, `accept-qvalues.every.1125`, `accept-qvalues.every.1126`, `accept-qvalues.every.1127`, `accept-qvalues.every.1128`, `accept-qvalues.every.1129`, `accept-qvalues.every.1130`, `accept-qvalues.every.1131`, `accept-qvalues.every.1132`, `accept-qvalues.every.1133`, `accept-qvalues.every.1134`, `accept-qvalues.every.1135`, `accept-qvalues.every.1136`, `accept-qvalues.every.1137`, `accept-qvalues.every.1138`, `accept-qvalues.every.1139`, `accept-qvalues.every.1140`, `accept-qvalues.every.1141`, `accept-qvalues.every.1142`, `accept-qvalues.every.1143`, `accept-qvalues.every.1144`, `accept-qvalues.every.1145`, `accept-qvalues.every.1146`, `accept-qvalues.every.1147`, `accept-qvalues.every.1148`, `accept-qvalues.every.1149`, `accept-qvalues.every.1150`, `accept-qvalues.every.1151`, `accept-qvalues.every.1152`, `accept-qvalues.every.1153`, `accept-qvalues.every.1154`, `accept-qvalues.every.1155`, `accept-qvalues.every.1156`, `accept-qvalues.every.1157`, `accept-qvalues.every.1158`, `accept-qvalues.every.1159`, `accept-qvalues.every.1160`, `accept-qvalues.every.1161`, `accept-qvalues.every.1162`, `accept-qvalues.every.1163`, `accept-qvalues.every.1164`, `accept-qvalues.every.1165`, `accept-qvalues.every.1166`, `accept-qvalues.every.1167`, `accept-qvalues.every.1168`, `accept-qvalues.every.1169`, `accept-qvalues.every.1170`, `accept-qvalues.every.1171`, `accept-qvalues.every.1172`, `accept-qvalues.every.1173`, `accept-qvalues.every.1174`, `accept-qvalues.every.1175`, `accept-qvalues.every.1176`, `accept-qvalues.every.1177`, `accept-qvalues.every.1178`, `accept-qvalues.every.1179`, `accept-qvalues.every.1180`, `accept-qvalues.every.1181`, `accept-qvalues.every.1182`, `accept-qvalues.every.1183`, `accept-qvalues.every.1184`, `accept-qvalues.every.1185`, `accept-qvalues.every.1186`, `accept-qvalues.every.1187`, `accept-qvalues.every.1188`, `accept-qvalues.every.1189`, `accept-qvalues.every.1190`, `accept-qvalues.every.1191`, `accept-qvalues.every.1192`, `accept-qvalues.every.1193`, `accept-qvalues.every.1194`, `accept-qvalues.every.1195`, `accept-qvalues.every.1196`, `accept-qvalues.every.1197`, `accept-qvalues.every.1198`, `accept-qvalues.every.1199`, `accept-qvalues.every.1200`, `accept-qvalues.every.1201`, `accept-qvalues.every.1202`, `accept-qvalues.every.1203`, `accept-qvalues.every.1204`, `accept-qvalues.every.1205`, `accept-qvalues.every.1206`, `accept-qvalues.every.1207`, `accept-qvalues.every.1208`, `accept-qvalues.every.1209`, `accept-qvalues.every.1210`, `accept-qvalues.every.1211`, `accept-qvalues.every.1212`, `accept-qvalues.every.1213`, `accept-qvalues.every.1214`, `accept-qvalues.every.1215`, `accept-qvalues.every.1216`, `accept-qvalues.every.1217`, `accept-qvalues.every.1218`, `accept-qvalues.every.1219`, `accept-qvalues.every.1220`, `accept-qvalues.every.1221`, `accept-qvalues.every.1222`, `accept-qvalues.every.1223`, `accept-qvalues.every.1224`, `accept-qvalues.every.1225`, `accept-qvalues.every.1226`, `accept-qvalues.every.1227`, `accept-qvalues.every.1228`, `accept-qvalues.every.1229`, `accept-qvalues.every.1230`, `accept-qvalues.every.1231`, `accept-qvalues.every.1232`, `accept-qvalues.every.1233`, `accept-qvalues.every.1234`, `accept-qvalues.every.1235`, `accept-qvalues.every.1236`, `accept-qvalues.every.1237`, `accept-qvalues.every.1238`, `accept-qvalues.every.1239`, `accept-qvalues.every.1240`, `accept-qvalues.every.1241`, `accept-qvalues.every.1242`, `accept-qvalues.every.1243`, `accept-qvalues.every.1244`, `accept-qvalues.every.1245`, `accept-qvalues.every.1246`, `accept-qvalues.every.1247`, `accept-qvalues.every.1248`, `accept-qvalues.every.1249`, `accept-qvalues.every.1250`, `accept-qvalues.every.1251`, `accept-qvalues.every.1252`, `accept-qvalues.every.1253`, `accept-qvalues.every.1254`, `accept-qvalues.every.1255`, `accept-qvalues.every.1256`, `accept-qvalues.every.1257`, `accept-qvalues.every.1258`, `accept-qvalues.every.1259`, `accept-qvalues.every.1260`, `accept-qvalues.every.1261`, `accept-qvalues.every.1262`, `accept-qvalues.every.1263`, `accept-qvalues.every.1264`, `accept-qvalues.every.1265`, `accept-qvalues.every.1266`, `accept-qvalues.every.1267`, `accept-qvalues.every.1268`, `accept-qvalues.every.1269`, `accept-qvalues.every.1270`, `accept-qvalues.every.1271`, `accept-qvalues.every.1272`, `accept-qvalues.every.1273`, `accept-qvalues.every.1274`, `accept-qvalues.every.1275`, `accept-qvalues.every.1276`, `accept-qvalues.every.1277`, `accept-qvalues.every.1278`, `accept-qvalues.every.1279`, `accept-qvalues.every.1280`, `accept-qvalues.every.1281`, `accept-qvalues.every.1282`, `accept-qvalues.every.1283`, `accept-qvalues.every.1284`, `accept-qvalues.every.1285`, `accept-qvalues.every.1286`, `accept-qvalues.every.1287`, `accept-qvalues.every.1288`, `accept-qvalues.every.1289`, `accept-qvalues.every.1290`, `accept-qvalues.every.1291`, `accept-qvalues.every.1292`, `accept-qvalues.every.1293`, `accept-qvalues.every.1294`, `accept-qvalues.every.1295`, `accept-qvalues.every.1296`, `accept-qvalues.every.1297`, `accept-qvalues.every.1298`, `accept-qvalues.every.1299`, `accept-qvalues.every.1300`, `accept-qvalues.every.1301`, `accept-qvalues.every.1302`, `accept-qvalues.every.1303`, `accept-qvalues.every.1304`, `accept-qvalues.every.1305`, `accept-qvalues.every.1306`, `accept-qvalues.every.1307`, `accept-qvalues.every.1308`, `accept-qvalues.every.1309`, `accept-qvalues.every.1310`, `accept-qvalues.every.1311`, `accept-qvalues.every.1312`, `accept-qvalues.every.1313`, `accept-qvalues.every.1314`, `accept-qvalues.every.1315`, `accept-qvalues.every.1316`, `accept-qvalues.every.1317`, `accept-qvalues.every.1318`, `accept-qvalues.every.1319`, `accept-qvalues.every.1320`, `accept-qvalues.every.1321`, `accept-qvalues.every.1322`, `accept-qvalues.every.1323`, `accept-qvalues.every.1324`, `accept-qvalues.every.1325`, `accept-qvalues.every.1326`, `accept-qvalues.every.1327`, `accept-qvalues.every.1328`, `accept-qvalues.every.1329`, `accept-qvalues.every.1330`, `accept-qvalues.every.1331`, `accept-qvalues.every.1332`, `accept-qvalues.every.1333`, `accept-qvalues.every.1334`, `accept-qvalues.every.1335`, `accept-qvalues.every.1336`, `accept-qvalues.every.1337`, `accept-qvalues.every.1338`, `accept-qvalues.every.1339`, `accept-qvalues.every.1340`, `accept-qvalues.every.1341`, `accept-qvalues.every.1342`, `accept-qvalues.every.1343`, `accept-qvalues.every.1344`, `accept-qvalues.every.1345`, `accept-qvalues.every.1346`, `accept-qvalues.every.1347`, `accept-qvalues.every.1348`, `accept-qvalues.every.1349`, `accept-qvalues.every.1350`, `accept-qvalues.every.1351`, `accept-qvalues.every.1352`, `accept-qvalues.every.1353`, `accept-qvalues.every.1354`, `accept-qvalues.every.1355`, `accept-qvalues.every.1356`, `accept-qvalues.every.1357`, `accept-qvalues.every.1358`, `accept-qvalues.every.1359`, `accept-qvalues.every.1360`, `accept-qvalues.every.1361`, `accept-qvalues.every.1362`, `accept-qvalues.every.1363`, `accept-qvalues.every.1364`, `accept-qvalues.every.1365`, `accept-qvalues.digits.1`, `accept-qvalues.digits.2`, `accept-qvalues.digits.3`, `accept-qvalues.digits.4`, `accept-qvalues.digits.5`, `accept-qvalues.digits.6`, `accept-qvalues.digits.7`, `accept-qvalues.digits.8`, `accept-qvalues.digits.12`, `accept-qvalues.digits.13`, `accept-qvalues.digits.14`, `accept-qvalues.digits.15`, `accept-qvalues.digits.16`, `accept-qvalues.digits.18`, `accept-qvalues.digits.19`, `accept-qvalues.digits.20`, `accept-qvalues.digits.21`, `accept-qvalues.digits.22`, `accept-qvalues.digits.26`, `accept-qvalues.digits.27`, `accept-qvalues.digits.28`, `accept-qvalues.digits.29`, `accept-qvalues.digits.30`, `accept-qvalues.digits.32`, `accept-qvalues.digits.33`, `accept-qvalues.digits.34`, `accept-qvalues.digits.35`, `accept-qvalues.digits.36`, `accept-qvalues.digits.40`, `accept-qvalues.digits.41`, `accept-qvalues.digits.42`, `accept-qvalues.digits.43`, `accept-qvalues.digits.44`, `accept-qvalues.digits.46`, `accept-qvalues.digits.47`, `accept-qvalues.digits.48`, `accept-qvalues.digits.49`, `accept-qvalues.digits.50`, `accept-qvalues.digits.54`, `accept-qvalues.digits.55`, `accept-qvalues.digits.56`, `accept-qvalues.digits.57`, `accept-qvalues.digits.58`, `accept-qvalues.digits.60`, `accept-qvalues.digits.61`, `accept-qvalues.digits.62`, `accept-qvalues.digits.63`, `accept-qvalues.digits.64`, `accept-qvalues.digits.68`, `accept-qvalues.digits.69`, `accept-qvalues.digits.70`, `accept-qvalues.digits.71`, `accept-qvalues.digits.72`, `accept-qvalues.digits.74`, `accept-qvalues.digits.75`, `accept-qvalues.digits.76`, `accept-qvalues.digits.77`, `accept-qvalues.digits.78`, `accept-qvalues.digits.82`, `accept-qvalues.digits.83`, `accept-qvalues.digits.84`, `accept-qvalues.digits.85`, `accept-qvalues.digits.86`, `accept-qvalues.digits.88`, `accept-qvalues.digits.89`, `accept-qvalues.digits.90`, `accept-qvalues.digits.91`, `accept-qvalues.digits.92`, `accept-qvalues.digits.96`, `accept-qvalues.digits.97`, `accept-qvalues.digits.98`, `accept-qvalues.digits.99`, `accept-qvalues.digits.100`, `accept-qvalues.digits.102`, `accept-qvalues.digits.103`, `accept-qvalues.digits.104`, `accept-qvalues.digits.105`, `accept-qvalues.digits.106`, `accept-qvalues.after.199`, `accept-qvalues.after.200`, `accept-qvalues.after.201`, `accept-qvalues.after.202`, `accept-qvalues.after.203`, `accept-qvalues.after.204`, `accept-qvalues.after.211`, `accept-qvalues.after.212`, `accept-qvalues.after.213`, `accept-qvalues.after.214`, `accept-qvalues.after.215`, `accept-qvalues.after.216`, `accept-qvalues.after.217`, `accept-qvalues.after.218`, `accept-qvalues.after.219`, `accept-qvalues.after.220`, `accept-qvalues.after.221`, `accept-qvalues.after.222`, `accept-qvalues.after.223`, `accept-qvalues.after.224`, `accept-qvalues.after.225`, `accept-qvalues.after.226`, `accept-qvalues.after.227`, `accept-qvalues.after.228`, `accept-qvalues.after.229`, `accept-qvalues.after.230`, `accept-qvalues.after.231`, `accept-qvalues.after.232`, `accept-qvalues.after.233`, `accept-qvalues.after.234`, `accept-qvalues.after.235`, `accept-qvalues.after.236`, `accept-qvalues.after.237`, `accept-qvalues.after.238`, `accept-qvalues.after.239`, `accept-qvalues.after.240`, `accept-qvalues.after.253`, `accept-qvalues.after.254`, `accept-qvalues.after.255`, `accept-qvalues.after.256`, `accept-qvalues.after.257`, `accept-qvalues.after.258`, `accept-qvalues.after.259`, `accept-qvalues.after.260`, `accept-qvalues.after.261`, `accept-qvalues.after.262`, `accept-qvalues.after.263`, `accept-qvalues.after.264`, `accept-qvalues.after.271`, `accept-qvalues.after.272`, `accept-qvalues.after.273`, `accept-qvalues.after.274`, `accept-qvalues.after.275`, `accept-qvalues.after.276`, `accept-qvalues.after.277`, `accept-qvalues.after.278`, `accept-qvalues.after.287`, `accept-qvalues.after.289`, `accept-qvalues.after.290`, `accept-qvalues.after.292`, `accept-qvalues.after.293`, `accept-qvalues.after.295`, `accept-qvalues.after.296`, `accept-qvalues.after.298`, `accept-qvalues.after.299`, `accept-qvalues.after.301`, `accept-qvalues.after.302`, `accept-qvalues.after.304`, `accept-qvalues.after.305`, `accept-qvalues.after.307`, `accept-qvalues.after.351`, `accept-qvalues.after.352`, `accept-qvalues.after.353`, `accept-qvalues.after.354`, `accept-qvalues.after.355`, `accept-qvalues.after.356`, `accept-qvalues.after.357`, `accept-qvalues.after.358`, `accept-qvalues.after.359`, `accept-qvalues.after.360`, `accept-qvalues.after.361`, `accept-qvalues.after.362`, `accept-qvalues.after.363`, `accept-qvalues.after.364`, `accept-qvalues.after.365`, `accept-qvalues.after.366`, `accept-qvalues.after.367`, `accept-qvalues.after.368`, `accept-qvalues.after.369`, `accept-qvalues.after.370`, `accept-qvalues.after.371`, `accept-qvalues.after.372`, `accept-qvalues.after.373`, `accept-qvalues.after.374`, `accept-qvalues.after.375`, `accept-qvalues.after.376`, `accept-qvalues.after.377`, `accept-qvalues.after.378`, `accept-qvalues.after.379`, `accept-qvalues.after.380`, `accept-qvalues.after.381`, `accept-qvalues.after.382`, `accept-qvalues.after.383`, `accept-qvalues.after.384`, `accept-qvalues.after.385`, `accept-qvalues.after.386`, `accept-qvalues.after.387`, `accept-qvalues.after.388`, `accept-qvalues.after.389`, `accept-qvalues.after.390`, `accept-qvalues.after.391`, `accept-qvalues.after.392`, `accept-qvalues.after.393`, `accept-qvalues.after.394`, `accept-qvalues.after.395`, `accept-qvalues.after.396`, `accept-qvalues.after.397`, `accept-qvalues.after.398`, `accept-qvalues.after.399`, `accept-qvalues.after.400`, `accept-qvalues.after.401`, `accept-qvalues.after.402`, `accept-qvalues.after.403`, `accept-qvalues.after.404`, `accept-qvalues.after.405`, `accept-qvalues.after.406`, `accept-qvalues.after.407`, `accept-qvalues.after.408`, `accept-qvalues.after.409`, `accept-qvalues.after.410`, `accept-qvalues.after.411`, `accept-qvalues.after.412`, `accept-qvalues.after.413`, `accept-qvalues.after.414`, `accept-qvalues.after.415`, `accept-qvalues.after.416`, `accept-qvalues.after.417`, `accept-qvalues.after.418`, `accept-qvalues.after.419`, `accept-qvalues.after.420`, `accept-qvalues.after.421`, `accept-qvalues.after.422`, `accept-qvalues.after.423`, `accept-qvalues.after.424`, `accept-qvalues.after.425`, `accept-qvalues.after.426`, `accept-qvalues.after.427`, `accept-qvalues.after.428`, `accept-qvalues.after.429`, `accept-qvalues.after.430`, `accept-qvalues.after.431`, `accept-qvalues.after.432`, `accept-qvalues.after.433`, `accept-qvalues.after.434`, `accept-qvalues.after.435`, `accept-qvalues.after.436`, `accept-qvalues.after.437`, `accept-qvalues.after.438`, `accept-qvalues.after.439`, `accept-qvalues.after.440`, `accept-qvalues.after.441`, `accept-qvalues.after.442`, `accept-qvalues.after.443`, `accept-qvalues.after.444`, `accept-qvalues.after.445`, `accept-qvalues.after.446`, `accept-qvalues.after.447`, `accept-qvalues.after.448`, `accept-qvalues.after.449`, `accept-qvalues.after.450`, `accept-qvalues.after.451`, `accept-qvalues.after.452`, `accept-qvalues.after.453`, `accept-qvalues.after.454`, `accept-qvalues.after.455`, `accept-qvalues.after.456`, `accept-qvalues.after.457`, `accept-qvalues.after.458`, `accept-qvalues.after.459`, `accept-qvalues.after.460`, `accept-qvalues.after.461`, `accept-qvalues.after.462`, `accept-qvalues.after.463`, `accept-qvalues.after.464`, `accept-qvalues.after.465`, `accept-qvalues.after.466`, `accept-qvalues.after.467`, `accept-qvalues.after.468`, `accept-qvalues.after.469`, `accept-qvalues.after.470`, `accept-qvalues.after.471`, `accept-qvalues.after.472`, `accept-qvalues.after.473`, `accept-qvalues.after.474`, `accept-qvalues.after.475`, `accept-qvalues.after.476`, `accept-qvalues.after.477`, `accept-qvalues.after.478`, `accept-qvalues.after.479`, `accept-qvalues.after.480`, `accept-qvalues.after.481`, `accept-qvalues.after.482`, `accept-qvalues.after.483`, `accept-qvalues.after.484`, `accept-qvalues.after.485`, `accept-qvalues.after.486`, `accept-qvalues.after.487`, `accept-qvalues.after.488`, `accept-qvalues.after.489`, `accept-qvalues.after.490`, `accept-qvalues.after.491`, `accept-qvalues.after.492`, `accept-qvalues.after.493`, `accept-qvalues.after.494`, `accept-qvalues.after.495`, `accept-qvalues.after.496`, `accept-qvalues.after.497`, `accept-qvalues.after.498`, `accept-qvalues.after.499`, `accept-qvalues.after.500`, `accept-qvalues.after.501`, `accept-qvalues.after.502`, `accept-qvalues.after.503`, `accept-qvalues.after.504`, `accept-qvalues.after.505`, `accept-qvalues.after.506`, `accept-qvalues.after.525`, `accept-qvalues.after.526`, `accept-qvalues.after.527`, `accept-qvalues.after.528`, `accept-qvalues.after.529`, `accept-qvalues.after.530`, `accept-qvalues.after.531`, `accept-qvalues.after.532`, `accept-qvalues.after.533`, `accept-qvalues.after.534`, `accept-qvalues.after.535`, `accept-qvalues.after.536`, `accept-qvalues.after.537`, `accept-qvalues.after.538`, `accept-qvalues.after.539`, `accept-qvalues.after.540`, `accept-qvalues.after.541`, `accept-qvalues.after.542`, `accept-qvalues.after.543`, `accept-qvalues.after.544`, `accept-qvalues.after.545`, `accept-qvalues.after.546`, `accept-qvalues.after.547`, `accept-qvalues.after.548`, `accept-qvalues.after.549`, `accept-qvalues.after.550`, `accept-qvalues.after.551`, `accept-qvalues.after.552`, `accept-qvalues.after.553`, `accept-qvalues.after.554`, `accept-qvalues.after.555`, `accept-qvalues.after.556`, `accept-qvalues.after.557`, `accept-qvalues.after.558`, `accept-qvalues.after.559`, `accept-qvalues.after.560`, `accept-qvalues.after.561`, `accept-qvalues.after.562`, `accept-qvalues.after.563`, `accept-qvalues.after.564`, `accept-qvalues.after.565`, `accept-qvalues.after.566`, `accept-qvalues.after.567`, `accept-qvalues.after.568`, `accept-qvalues.after.569`, `accept-qvalues.after.570`, `accept-qvalues.after.571`, `accept-qvalues.after.572`, `accept-qvalues.after.573`, `accept-qvalues.after.574`, `accept-qvalues.after.575`, `accept-qvalues.after.576`, `accept-qvalues.after.577`, `accept-qvalues.after.578`, `accept-qvalues.after.579`, `accept-qvalues.after.580`, `accept-qvalues.after.581`, `accept-qvalues.after.582`, `accept-qvalues.after.583`, `accept-qvalues.after.584`, `accept-qvalues.after.585`, `accept-qvalues.after.586`, `accept-qvalues.after.587`, `accept-qvalues.after.588`, `accept-qvalues.after.589`, `accept-qvalues.after.590`, `accept-qvalues.after.591`, `accept-qvalues.after.592`, `accept-qvalues.after.593`, `accept-qvalues.after.594`, `accept-qvalues.after.595`, `accept-qvalues.after.596`, `accept-qvalues.after.597`, `accept-qvalues.after.598`, `accept-qvalues.after.599`, `accept-qvalues.after.600`, `accept-qvalues.after.601`, `accept-qvalues.after.602`, `accept-qvalues.after.603`, `accept-qvalues.after.604`, `accept-qvalues.after.605`, `accept-qvalues.after.606`, `accept-qvalues.after.607`, `accept-qvalues.after.608`, `accept-qvalues.after.609`, `accept-qvalues.after.610`, `accept-qvalues.after.611`, `accept-qvalues.after.612`, `accept-qvalues.after.613`, `accept-qvalues.after.614`, `accept-qvalues.after.615`, `accept-qvalues.after.616`, `accept-qvalues.after.617`, `accept-qvalues.after.618`, `accept-qvalues.after.619`, `accept-qvalues.after.620`, `accept-qvalues.after.621`, `accept-qvalues.after.622`, `accept-qvalues.after.623`, `accept-qvalues.after.624`, `accept-qvalues.after.625`, `accept-qvalues.after.626`, `accept-qvalues.after.627`, `accept-qvalues.after.628`, `accept-qvalues.after.629`, `accept-qvalues.after.630`, `accept-qvalues.after.631`, `accept-qvalues.after.632`, `accept-qvalues.after.633`, `accept-qvalues.after.634`, `accept-qvalues.after.635`, `accept-qvalues.after.636`, `accept-qvalues.after.637`, `accept-qvalues.after.638`, `accept-qvalues.after.639`, `accept-qvalues.after.640`, `accept-qvalues.after.641`, `accept-qvalues.after.642`, `accept-qvalues.after.643`, `accept-qvalues.after.644`, `accept-qvalues.after.645`, `accept-qvalues.after.646`, `accept-qvalues.after.647`, `accept-qvalues.after.648`, `accept-qvalues.after.649`, `accept-qvalues.after.650`, `accept-qvalues.after.651`, `accept-qvalues.after.652`, `accept-qvalues.after.653`, `accept-qvalues.after.654`, `accept-qvalues.after.655`, `accept-qvalues.after.656`, `accept-qvalues.after.657`, `accept-qvalues.after.658`, `accept-qvalues.after.659`, `accept-qvalues.after.660`, `accept-qvalues.after.661`, `accept-qvalues.after.662`, `accept-qvalues.after.663`, `accept-qvalues.after.664`, `accept-qvalues.after.665`, `accept-qvalues.after.666`, `accept-qvalues.after.667`, `accept-qvalues.after.668`, `accept-qvalues.after.669`, `accept-qvalues.after.670`, `accept-qvalues.after.671`, `accept-qvalues.after.672`, `accept-qvalues.after.673`, `accept-qvalues.after.674`, `accept-qvalues.after.675`, `accept-qvalues.after.676`, `accept-qvalues.after.677`, `accept-qvalues.after.678`, `accept-qvalues.after.679`, `accept-qvalues.after.680`, `accept-qvalues.after.681`, `accept-qvalues.after.682`, `accept-qvalues.after.683`, `accept-qvalues.after.684`, `accept-qvalues.after.685`, `accept-qvalues.after.686`, `accept-qvalues.after.687`, `accept-qvalues.after.688`, `accept-qvalues.after.689`, `accept-qvalues.after.690`, `accept-qvalues.after.691`, `accept-qvalues.after.692`, `accept-qvalues.after.693`, `accept-qvalues.after.694`, `accept-qvalues.after.695`, `accept-qvalues.after.696`, `accept-qvalues.after.697`, `accept-qvalues.after.698`, `accept-qvalues.after.705`, `accept-qvalues.after.706`, `accept-qvalues.after.707`, `accept-qvalues.after.708`, `accept-qvalues.after.709`, `accept-qvalues.after.710`, `accept-qvalues.after.717`, `accept-qvalues.after.718`, `accept-qvalues.after.719`, `accept-qvalues.after.720`, `accept-qvalues.after.721`, `accept-qvalues.after.722`, `accept-qvalues.forms.1`, `accept-qvalues.forms.2`, `accept-qvalues.forms.3`, `accept-qvalues.forms.4`, `accept-qvalues.forms.5`, `accept-qvalues.forms.6`, `accept-qvalues.forms.7`, `accept-qvalues.forms.8`, `accept-qvalues.forms.9`, `accept-qvalues.forms.10`, `accept-qvalues.forms.11`, `accept-qvalues.forms.12`, `accept-qvalues.forms.13`, `accept-qvalues.forms.14`, `accept-qvalues.forms.15`, `accept-qvalues.forms.16`, `accept-qvalues.forms.17`, `accept-qvalues.forms.18`, `accept-qvalues.forms.19`, `accept-qvalues.forms.20`, `accept-qvalues.forms.21`, `accept-qvalues.forms.22`, `accept-qvalues.forms.28`, `accept-qvalues.forms.29`, `accept-qvalues.forms.30`, `accept-qvalues.forms.31`, `accept-qvalues.kinds.21`, `accept-qvalues.kinds.22`, `accept-qvalues.kinds.23`, `accept-qvalues.kinds.24`, `accept-qvalues.kinds.25`, `accept-qvalues.kinds.26`, `accept-qvalues.kinds.27`, `accept-qvalues.kinds.28`, `accept-qvalues.kinds.29`, `accept-qvalues.kinds.30`, `accept-qvalues.kinds.31`, `accept-qvalues.kinds.32`, `accept-qvalues.kinds.33`, `accept-qvalues.kinds.34`, `accept-qvalues.kinds.35`, `ranges-alone.reasons.17`, `ranges-alone.reasons.21`, `ranges-alone.reasons.31`, `ranges-alone.weight.34`, `ranges-alone.weight.36`, `ranges-alone.weight.37`, `ranges-alone.weight.38`, `ranges-alone.weight.39`, `ranges-alone.weight.40`, `ranges-alone.weight.43`, `ranges-alone.weight.44`, `ranges-alone.weight.46`, `ranges-alone.weight.47`, `ranges-alone.weight.66`, `ranges-alone.weight.67`, `ranges-alone.weight.68`, `ranges-alone.weight.69`, `ranges-alone.weight.70`, `ranges-alone.weight.71`, `ranges-alone.weight.72`, `ranges-alone.weight.73`, `ranges-alone.weight.74`, `ranges-alone.weight.75`, `ranges-alone.weight.76`, `ranges-alone.weight.77`, `ranges-alone.weight.78`, `ranges-alone.weight.79`, `ranges-alone.weight.80`, `ranges-alone.weight.81`, `ranges-alone.weight.82`, `ranges-alone.weight.83`, `ranges-alone.weight.84`, `ranges-alone.weight.85`, `ranges-alone.weight.86`, `ranges-alone.weight.87`, `ranges-alone.weight.88`, `ranges-alone.weight.89`, `ranges-alone.weight.90`, `ranges-alone.weight.91`, `ranges-alone.weight.95`, `ranges-alone.weight.96`, `ranges-alone.weight.97`, `ranges-alone.weight.98`, `ranges-alone.weight.99`, `ranges-alone.weight.100`, `ranges-alone.weight.101`, `ranges-alone.weight.102`, `ranges-alone.weight.103`, `ranges-alone.weight.104`, `ranges-alone.weight.105`, `ranges-alone.weight.106`, `ranges-alone.weight.107`, `ranges-alone.weight.108`, `ranges-alone.weight.109`, `ranges-alone.weight.110`, `ranges-alone.weight.111`, `ranges-alone.weight.112`, `ranges-alone.weight.113`, `ranges-alone.weight.114`, `ranges-alone.weight.115`, `ranges-alone.weight.116`, `ranges-alone.weight.117`, `ranges-alone.weight.118`, `ranges-alone.weight.119`, `ranges-alone.weight.120`, `ranges-alone.weight.121`, `ranges-alone.weight.122`, `ranges-alone.weight.123`, `ranges-alone.weight.125`, `ranges-alone.weight.127`, `ranges-alone.weights.8`, `ranges-alone.weights.9`, `ranges-alone.weights.10`, `ranges-alone.weights.11`, `ranges-alone.weights.12`, `ranges-alone.weights.13`, `ranges-alone.weights.14`, `ranges-alone.weights.15`, `accept-lists.last.142`, `accept-lists.first.12`, `accept-lists.middle.12`, `accept-lists.quotes.18`, `accept-lists.quotes.19`, `accept-lists.edges.13`, `accept-first-fault.elements.155`, `accept-first-fault.elements.156`, `accept-first-fault.elements.157`, `accept-first-fault.elements.158`, `accept-first-fault.elements.159`, `accept-first-fault.elements.160`, `accept-first-fault.elements.161`, `accept-first-fault.elements.162`, `accept-first-fault.elements.163`, `accept-first-fault.elements.164`, `accept-first-fault.elements.165`, `accept-first-fault.elements.166`, `accept-first-fault.elements.167`, `accept-first-fault.elements.168` |
| Whitespace at either end of a field, beside no comma, is its element's and refused, and whitespace beside a comma is the list's | the Java pull request's choice 8, awaiting the owner's ruling; RFC 9110 section 5.5 says "A field value does not include leading or trailing whitespace" and that "a field parsing implementation MUST exclude such whitespace prior to evaluating the field value", so trimming is the field line's parser's, and refusing is the library's reading of a value handed over trimmed; section 5.6.1.2's rule admits whitespace beside a comma. The row marks every case whose field begins or ends in a space or a tab, the whole class and not only those whose answer would change | `accept-names.type-first.10`, `accept-names.type-star.10`, `accept-names.type-first.33`, `accept-names.type-star.33`, `accept-names.forms.28`, `accept-names.forms.29`, `accept-names.forms.34`, `accept-names.forms.35`, `accept-names.forms.36`, `accept-names.forms.37`, `accept-names.forms.38`, `accept-names.forms.39`, `accept-names.forms.40`, `accept-names.forms.41`, `accept-parameters.whitespace-empty.2`, `accept-parameters.whitespace-empty.3`, `accept-parameters.whitespace-empty.4`, `accept-parameters.whitespace-end.2`, `accept-parameters.whitespace-empty.6`, `accept-parameters.whitespace-empty.7`, `accept-parameters.whitespace-empty.8`, `accept-parameters.whitespace-end.3`, `accept-parameters.whitespace-empty.10`, `accept-parameters.whitespace-empty.11`, `accept-parameters.whitespace-empty.12`, `accept-parameters.whitespace-end.4`, `accept-parameters.whitespace-empty.14`, `accept-parameters.whitespace-empty.15`, `accept-parameters.whitespace-empty.16`, `accept-parameters.whitespace-end.5`, `accept-parameters.whitespace-empty.18`, `accept-parameters.whitespace-empty.19`, `accept-parameters.whitespace-empty.20`, `accept-parameters.separators.5`, `accept-parameters.separators.14`, `accept-parameters.separators.15`, `accept-parameters.value-later.10`, `accept-parameters.value-later.33`, `accept-qvalues.after.55`, `accept-qvalues.after.56`, `accept-qvalues.after.57`, `accept-qvalues.after.58`, `accept-qvalues.after.59`, `accept-qvalues.after.60`, `accept-qvalues.after.193`, `accept-qvalues.after.194`, `accept-qvalues.after.195`, `accept-qvalues.after.196`, `accept-qvalues.after.197`, `accept-qvalues.after.198`, `accept-lists.ends.4`, `accept-lists.ends.5`, `accept-lists.ends.6`, `accept-lists.ends.7`, `accept-lists.ends.8`, `accept-lists.ends.9`, `accept-lists.ends.10`, `accept-lists.ends.11`, `accept-lists.ends.12`, `accept-lists.ends.13`, `accept-lists.ends.14`, `accept-lists.ends.15`, `accept-lists.ends.16`, `accept-lists.ends.17`, `accept-lists.ends.18`, `accept-lists.ends.19`, `accept-lists.ends.20`, `accept-lists.ends.21`, `accept-lists.ends.22`, `accept-lists.ends.23`, `accept-lists.ends.24`, `accept-lists.ends.25`, `accept-lists.ends.26`, `accept-lists.ends.27`, `accept-lists.ends.28`, `accept-lists.ends.29`, `accept-lists.ends.30`, `accept-lists.ends.31`, `accept-lists.ends.32`, `accept-lists.ends.33`, `accept-lists.ends.34`, `accept-lists.ends.35`, `accept-lists.ends.36`, `accept-lists.ends.37`, `accept-lists.ends.38`, `accept-lists.ends.39`, `accept-lists.ends.40`, `accept-lists.ends.41`, `accept-lists.ends.42`, `accept-lists.ends.43`, `accept-lists.ends.44`, `accept-lists.ends.45`, `accept-lists.ends.46`, `accept-lists.ends.47`, `accept-lists.ends.48`, `accept-lists.ends.49`, `accept-lists.ends.50`, `accept-lists.ends.51`, `accept-lists.ends.52`, `accept-lists.ends.53`, `accept-lists.ends.54`, `accept-lists.ends.55`, `accept-lists.ends.56`, `accept-lists.ends.57`, `accept-lists.ends.58`, `accept-lists.ends.59`, `accept-lists.ends.60`, `accept-lists.ends.61`, `accept-lists.ends.62`, `accept-lists.ends.63`, `accept-lists.ends.64`, `accept-lists.ends.65`, `accept-lists.ends.66`, `accept-lists.ends.67`, `accept-lists.ends.68`, `accept-lists.ends.69`, `accept-lists.ends.70`, `accept-lists.ends.71`, `accept-lists.ends.72`, `accept-lists.ends.73`, `accept-lists.ends.74`, `accept-lists.ends.75`, `accept-lists.ends.76`, `accept-lists.ends.77`, `accept-lists.ends.78`, `accept-lists.ends.79`, `accept-lists.ends.80`, `accept-lists.ends.81`, `accept-lists.ends.82`, `accept-lists.ends.83`, `accept-lists.ends.84`, `accept-lists.ends.85`, `accept-lists.ends.86`, `accept-lists.ends.87`, `accept-lists.ends.88`, `accept-lists.ends.89`, `accept-lists.ends.90`, `accept-lists.ends.91`, `accept-lists.ends.92`, `accept-lists.ends.93`, `accept-lists.ends.94`, `accept-lists.ends.95`, `accept-lists.ends.96`, `accept-lists.ends.97`, `accept-lists.ends.98`, `accept-lists.ends.99`, `accept-lists.ends.100`, `accept-lists.ends.101`, `accept-lists.ends.102`, `accept-lists.ends.103`, `accept-lists.ends.104`, `accept-lists.ends.105`, `accept-lists.ends.106`, `accept-lists.ends.107`, `accept-lists.ends.108`, `accept-lists.ends.109`, `accept-lists.ends.110`, `accept-lists.ends.111`, `accept-lists.ends.112`, `accept-lists.ends.113`, `accept-lists.ends.114`, `accept-lists.ends.115`, `accept-lists.ends.116`, `accept-lists.ends.117`, `accept-lists.ends.118`, `accept-lists.ends.119`, `accept-lists.ends.120`, `accept-lists.ends.121`, `accept-lists.ends.122`, `accept-lists.ends.123`, `accept-lists.ends.124`, `accept-lists.ends.125`, `accept-lists.ends.126`, `accept-lists.ends.127`, `accept-lists.ends.128`, `accept-lists.ends.129`, `accept-lists.before.10`, `accept-lists.last.10`, `accept-lists.before.33`, `accept-lists.last.33`, `accept-lists.last.134`, `accept-first-fault.elements.6`, `accept-first-fault.elements.20`, `accept-first-fault.elements.34`, `accept-first-fault.elements.48`, `accept-first-fault.elements.62`, `accept-first-fault.elements.76`, `accept-first-fault.elements.90`, `accept-first-fault.elements.104`, `accept-first-fault.elements.118`, `accept-first-fault.elements.132`, `accept-first-fault.elements.146`, `accept-first-fault.elements.160`, `accept-first-fault.head-parameter.9`, `accept-first-fault.head-parameter.18`, `accept-first-fault.head-parameter.27`, `accept-first-fault.head-parameter.36`, `accept-first-fault.head-parameter.45`, `accept-first-fault.parameters.9`, `accept-first-fault.parameters.18`, `accept-first-fault.parameters.27`, `accept-first-fault.parameters.36`, `accept-first-fault.parameters.45`, `accept-first-fault.parameters.54`, `accept-first-fault.parameters.63`, `accept-sampled.drawn.1`, `accept-sampled.drawn.13`, `accept-sampled.drawn.19`, `accept-sampled.drawn.22`, `accept-sampled.drawn.26`, `accept-sampled.drawn.27`, `accept-sampled.drawn.31`, `accept-sampled.drawn.32`, `accept-sampled.drawn.36`, `accept-sampled.drawn.41`, `accept-sampled.drawn.44`, `accept-sampled.drawn.47`, `accept-sampled.drawn.59`, `accept-sampled.drawn.65`, `accept-sampled.drawn.66`, `accept-sampled.drawn.78`, `accept-sampled.drawn.82`, `accept-sampled.drawn.84`, `accept-sampled.drawn.89`, `accept-sampled.drawn.96`, `accept-sampled.drawn.99`, `accept-sampled.drawn.102`, `accept-sampled.drawn.104`, `accept-sampled.drawn.106`, `accept-sampled.drawn.107`, `accept-sampled.drawn.116`, `accept-sampled.drawn.117`, `accept-sampled.drawn.118`, `accept-sampled.drawn.119`, `accept-sampled.drawn.120`, `accept-sampled.drawn.123`, `accept-sampled.drawn.129`, `accept-sampled.drawn.132`, `accept-sampled.drawn.137`, `accept-sampled.drawn.147`, `accept-sampled.drawn.149`, `accept-sampled.drawn.151`, `accept-sampled.drawn.152`, `accept-sampled.drawn.154`, `accept-sampled.drawn.159`, `accept-sampled.drawn.162`, `accept-sampled.drawn.168`, `accept-sampled.drawn.170`, `accept-sampled.drawn.173`, `accept-sampled.drawn.174`, `accept-sampled.drawn.180`, `accept-sampled.drawn.182`, `accept-sampled.drawn.183`, `accept-sampled.drawn.184`, `accept-sampled.drawn.189`, `accept-sampled.drawn.191`, `accept-sampled.drawn.192`, `accept-sampled.drawn.196`, `accept-sampled.drawn.201`, `accept-sampled.drawn.205`, `accept-sampled.drawn.208`, `accept-sampled.drawn.210`, `accept-sampled.drawn.213`, `accept-sampled.drawn.221`, `accept-sampled.drawn.225`, `accept-sampled.drawn.231`, `accept-sampled.drawn.234`, `accept-sampled.drawn.236`, `accept-sampled.drawn.238`, `accept-sampled.drawn.239`, `accept-sampled.drawn.245`, `accept-sampled.drawn.251`, `accept-sampled.drawn.256`, `accept-sampled.drawn.262`, `accept-sampled.drawn.264`, `accept-sampled.drawn.268` |
| A field of no element, `""` and `,` among them, is a field of no range, which gives every media type the weight 0 | the Java pull request's choice 9, awaiting the owner's ruling; RFC 9110 section 12.4.3 | `accept-names.forms.26`, `accept-lists.empty.1`, `accept-lists.empty.2`, `accept-lists.empty.3`, `accept-lists.empty.4`, `accept-weights.forms.26`, `accept-weights.forms.27`, `accept-weights.forms.28`, `accept-sampled.drawn.96`, `accept-sampled.drawn.159`, `accept-sampled.drawn.213`, `accept-sampled.drawn.234` |
| A range matches a media type that has each of its parameters with an equal value, `charset`'s without case; of the ranges that match, the most specific by its kind and then by its number of parameters gives the weight, and of two as specific the first in the field | the Java pull request's choice 10, awaiting the owner's ruling; RFC 9110 section 12.5.1 names the kind and the parameters, and no tie | `accept-weights.rfc.10`, `accept-weights.table-5.6`, `accept-weights.precedence.1`, `accept-weights.precedence.2`, `accept-weights.precedence.4`, `accept-weights.precedence.5`, `accept-weights.precedence.7`, `accept-weights.precedence.8`, `accept-weights.precedence.10`, `accept-weights.precedence.11`, `accept-weights.precedence.12`, `accept-weights.precedence.13`, `accept-weights.precedence.14`, `accept-weights.precedence.16`, `accept-weights.precedence.17`, `accept-weights.precedence.21`, `accept-weights.precedence.22`, `accept-weights.precedence.23`, `accept-weights.precedence.25`, `accept-weights.precedence.26`, `accept-weights.precedence.28`, `accept-weights.precedence.29`, `accept-weights.precedence.30`, `accept-weights.precedence.31`, `accept-weights.precedence.32`, `accept-weights.precedence.34`, `accept-weights.precedence.35`, `accept-weights.precedence.37`, `accept-weights.precedence.38`, `accept-weights.precedence.39`, `accept-weights.precedence.40`, `accept-weights.precedence.41`, `accept-weights.precedence.42`, `accept-weights.precedence.43`, `accept-weights.precedence.44`, `accept-weights.precedence.51`, `accept-weights.precedence.52`, `accept-weights.precedence.53`, `accept-weights.precedence.55`, `accept-weights.precedence.56`, `accept-weights.precedence.57`, `accept-weights.precedence.58`, `accept-weights.precedence.59`, `accept-weights.precedence.60`, `accept-weights.precedence.61`, `accept-weights.precedence.62`, `accept-weights.precedence.64`, `accept-weights.precedence.65`, `accept-weights.precedence.66`, `accept-weights.precedence.67`, `accept-weights.precedence.68`, `accept-weights.precedence.69`, `accept-weights.precedence.70`, `accept-weights.precedence.71`, `accept-weights.precedence.72`, `accept-weights.precedence.81`, `accept-weights.shape.1`, `accept-weights.shape.2`, `accept-weights.shape.3`, `accept-weights.shape.5`, `accept-weights.shape.6`, `accept-weights.shape.7`, `accept-weights.shape.8`, `accept-weights.shape.9`, `accept-weights.shape.12`, `accept-weights.shape.13`, `accept-weights.shape.14`, `accept-weights.shape.21`, `accept-weights.shape.22`, `accept-weights.shape.23`, `accept-weights.shape.24`, `accept-weights.shape.26`, `accept-weights.shape.28`, `accept-weights.shape.29`, `accept-weights.shape.30`, `accept-weights.shape.33`, `accept-weights.shape.35`, `accept-weights.shape.42`, `accept-weights.shape.43`, `accept-weights.shape.44`, `accept-weights.shape.45`, `accept-weights.shape.49`, `accept-weights.shape.50`, `accept-weights.shape.51`, `accept-weights.shape.56`, `accept-weights.shape.63`, `accept-weights.order.5`, `accept-weights.order.6`, `accept-weights.order.11`, `accept-weights.order.12`, `accept-weights.order.17`, `accept-weights.order.18`, `accept-weights.order.23`, `accept-weights.order.24`, `accept-weights.matched.7`, `accept-weights.matched.8`, `accept-weights.matched.9`, `accept-weights.matched.10`, `accept-weights.matched.11`, `accept-weights.matched.12`, `accept-weights.matched.34`, `accept-weights.matched.37`, `accept-weights.matched.38`, `accept-weights.matched.39`, `accept-weights.matched.40`, `accept-weights.forms.10`, `accept-weights.forms.11`, `accept-weights.forms.12`, `accept-weights.forms.13`, `accept-weights.forms.14`, `accept-weights.forms.15`, `accept-weights.forms.16`, `accept-weights.forms.17`, `accept-weights.forms.18`, `accept-weights.forms.20`, `accept-weights.forms.21`, `accept-weights.forms.22`, `accept-weights.forms.23`, `accept-weights.forms.29`, `accept-weights.forms.32` |
| A range's type and subtype are RFC 6838 section 4.2's `restricted-name`, not RFC 9110's `token`, so that `*/html` is refused | the Java pull request's choice 11, awaiting the owner's ruling | `accept-names.subtype-star.1`, `accept-names.subtype-star.2`, `accept-names.subtype-star.3`, `accept-names.subtype-star.4`, `accept-names.subtype-star.5`, `accept-names.subtype-star.6`, `accept-names.subtype-star.7`, `accept-names.subtype-star.8`, `accept-names.subtype-star.9`, `accept-names.subtype-star.10`, `accept-names.subtype-star.11`, `accept-names.subtype-star.12`, `accept-names.subtype-star.13`, `accept-names.subtype-star.14`, `accept-names.subtype-star.15`, `accept-names.subtype-star.16`, `accept-names.subtype-star.17`, `accept-names.subtype-star.18`, `accept-names.subtype-star.19`, `accept-names.subtype-star.20`, `accept-names.subtype-star.21`, `accept-names.subtype-star.22`, `accept-names.subtype-star.23`, `accept-names.subtype-star.24`, `accept-names.subtype-star.25`, `accept-names.subtype-star.26`, `accept-names.subtype-star.27`, `accept-names.subtype-star.28`, `accept-names.subtype-star.29`, `accept-names.subtype-star.30`, `accept-names.subtype-star.31`, `accept-names.type-first.34`, `accept-names.type-star.34`, `accept-names.subtype-first.32`, `accept-names.subtype-star.32`, `accept-names.subtype-star.33`, `accept-names.type-first.36`, `accept-names.type-star.36`, `accept-names.subtype-first.34`, `accept-names.subtype-star.34`, `accept-names.type-first.37`, `accept-names.type-star.37`, `accept-names.subtype-first.35`, `accept-names.subtype-star.35`, `accept-names.type-first.38`, `accept-names.type-later.38`, `accept-names.type-star.38`, `accept-names.subtype-first.36`, `accept-names.subtype-later.36`, `accept-names.subtype-star.36`, `accept-names.type-first.39`, `accept-names.type-star.39`, `accept-names.subtype-first.37`, `accept-names.subtype-star.37`, `accept-names.type-first.40`, `accept-names.type-later.40`, `accept-names.type-star.40`, `accept-names.subtype-first.38`, `accept-names.subtype-later.38`, `accept-names.subtype-star.38`, `accept-names.subtype-star.39`, `accept-names.subtype-star.40`, `accept-names.type-first.43`, `accept-names.type-later.43`, `accept-names.subtype-first.41`, `accept-names.subtype-later.41`, `accept-names.type-first.44`, `accept-names.type-star.44`, `accept-names.subtype-first.42`, `accept-names.subtype-star.41`, `accept-names.subtype-star.42`, `accept-names.type-first.46`, `accept-names.type-star.46`, `accept-names.subtype-first.44`, `accept-names.subtype-star.43`, `accept-names.type-first.47`, `accept-names.type-star.47`, `accept-names.subtype-first.45`, `accept-names.subtype-star.44`, `accept-names.subtype-star.45`, `accept-names.subtype-star.46`, `accept-names.subtype-star.47`, `accept-names.subtype-star.48`, `accept-names.subtype-star.49`, `accept-names.subtype-star.50`, `accept-names.subtype-star.51`, `accept-names.subtype-star.52`, `accept-names.subtype-star.53`, `accept-names.subtype-star.54`, `accept-names.subtype-star.55`, `accept-names.subtype-star.56`, `accept-names.subtype-star.57`, `accept-names.subtype-star.58`, `accept-names.subtype-star.59`, `accept-names.subtype-star.60`, `accept-names.subtype-star.61`, `accept-names.subtype-star.62`, `accept-names.subtype-star.63`, `accept-names.subtype-star.64`, `accept-names.subtype-star.65`, `accept-names.subtype-star.66`, `accept-names.subtype-star.67`, `accept-names.subtype-star.68`, `accept-names.subtype-star.69`, `accept-names.subtype-star.70`, `accept-names.subtype-star.71`, `accept-names.subtype-star.72`, `accept-names.subtype-star.73`, `accept-names.subtype-star.74`, `accept-names.subtype-star.75`, `accept-names.subtype-star.76`, `accept-names.subtype-star.77`, `accept-names.subtype-star.78`, `accept-names.subtype-star.79`, `accept-names.subtype-star.80`, `accept-names.subtype-star.81`, `accept-names.subtype-star.82`, `accept-names.subtype-star.83`, `accept-names.subtype-star.84`, `accept-names.subtype-star.85`, `accept-names.subtype-star.86`, `accept-names.subtype-star.87`, `accept-names.subtype-star.88`, `accept-names.subtype-star.89`, `accept-names.subtype-star.90`, `accept-names.type-first.94`, `accept-names.type-star.94`, `accept-names.subtype-first.92`, `accept-names.subtype-star.91`, `accept-names.type-first.95`, `accept-names.type-star.95`, `accept-names.subtype-first.93`, `accept-names.subtype-star.92`, `accept-names.type-first.96`, `accept-names.type-later.96`, `accept-names.type-star.96`, `accept-names.subtype-first.94`, `accept-names.subtype-later.94`, `accept-names.subtype-star.93`, `accept-names.subtype-star.94`, `accept-names.subtype-star.95`, `accept-names.subtype-star.96`, `accept-names.subtype-star.97`, `accept-names.subtype-star.98`, `accept-names.subtype-star.99`, `accept-names.subtype-star.100`, `accept-names.subtype-star.101`, `accept-names.subtype-star.102`, `accept-names.subtype-star.103`, `accept-names.subtype-star.104`, `accept-names.subtype-star.105`, `accept-names.subtype-star.106`, `accept-names.subtype-star.107`, `accept-names.subtype-star.108`, `accept-names.subtype-star.109`, `accept-names.subtype-star.110`, `accept-names.subtype-star.111`, `accept-names.subtype-star.112`, `accept-names.subtype-star.113`, `accept-names.subtype-star.114`, `accept-names.subtype-star.115`, `accept-names.subtype-star.116`, `accept-names.subtype-star.117`, `accept-names.subtype-star.118`, `accept-names.subtype-star.119`, `accept-names.subtype-star.120`, `accept-names.type-first.123`, `accept-names.type-later.123`, `accept-names.type-star.124`, `accept-names.subtype-first.121`, `accept-names.subtype-later.122`, `accept-names.subtype-star.121`, `accept-names.subtype-star.122`, `accept-names.type-first.125`, `accept-names.type-later.125`, `accept-names.type-star.126`, `accept-names.subtype-first.123`, `accept-names.subtype-later.124`, `accept-names.subtype-star.123`, `accept-names.subtype-star.124`, `accept-names.forms.2`, `accept-names.forms.3`, `accept-names.forms.4`, `accept-names.forms.5`, `accept-names.forms.6`, `accept-names.forms.7`, `accept-names.forms.8`, `accept-names.forms.9`, `accept-names.forms.19`, `accept-names.forms.20`, `accept-names.forms.21`, `accept-names.type-length.9`, `accept-names.type-length.10`, `accept-names.subtype-length.11`, `accept-names.subtype-length.12`, `accept-names.type-length.11`, `accept-names.type-length.12`, `accept-names.subtype-length.13`, `accept-names.subtype-length.14`, `accept-names.type-length.13`, `accept-names.type-length.14`, `accept-names.subtype-length.15`, `accept-names.subtype-length.16`, `accept-names.beyond-ascii.6`, `accept-names.beyond-ascii.7`, `accept-names.beyond-ascii.10`, `accept-names.beyond-ascii.11`, `accept-names.beyond-ascii.17`, `accept-names.beyond-ascii.18`, `accept-names.beyond-ascii.21`, `accept-names.beyond-ascii.22`, `accept-names.beyond-ascii.28`, `accept-names.beyond-ascii.29`, `accept-names.beyond-ascii.32`, `accept-names.beyond-ascii.33`, `accept-names.beyond-ascii.39`, `accept-names.beyond-ascii.40`, `accept-names.beyond-ascii.43`, `accept-names.beyond-ascii.44`, `accept-names.beyond-ascii.50`, `accept-names.beyond-ascii.51`, `accept-names.beyond-ascii.54`, `accept-names.beyond-ascii.55`, `accept-names.beyond-ascii.61`, `accept-names.beyond-ascii.62`, `accept-names.beyond-ascii.65`, `accept-names.beyond-ascii.66`, `accept-names.beyond-ascii.72`, `accept-names.beyond-ascii.73`, `accept-names.beyond-ascii.76`, `accept-names.beyond-ascii.77`, `accept-names.beyond-ascii.83`, `accept-names.beyond-ascii.84`, `accept-names.beyond-ascii.87`, `accept-names.beyond-ascii.88`, `accept-names.beyond-ascii.94`, `accept-names.beyond-ascii.95`, `accept-names.beyond-ascii.98`, `accept-names.beyond-ascii.99`, `accept-names.beyond-ascii.105`, `accept-names.beyond-ascii.106`, `accept-names.beyond-ascii.109`, `accept-names.beyond-ascii.110`, `accept-names.beyond-ascii.116`, `accept-names.beyond-ascii.117`, `accept-names.beyond-ascii.120`, `accept-names.beyond-ascii.121`, `accept-names.beyond-ascii.127`, `accept-names.beyond-ascii.128`, `accept-names.beyond-ascii.131`, `accept-names.beyond-ascii.132`, `accept-names.beyond-ascii.138`, `accept-names.beyond-ascii.139`, `accept-names.beyond-ascii.142`, `accept-names.beyond-ascii.143`, `accept-names.beyond-ascii.149`, `accept-names.beyond-ascii.150`, `accept-names.beyond-ascii.153`, `accept-names.beyond-ascii.154`, `accept-names.beyond-ascii.160`, `accept-names.beyond-ascii.161`, `accept-names.beyond-ascii.164`, `accept-names.beyond-ascii.165`, `accept-names.beyond-ascii.171`, `accept-names.beyond-ascii.172`, `accept-names.beyond-ascii.175`, `accept-names.beyond-ascii.176`, `accept-names.wide-names.4`, `accept-names.wide-names.5`, `accept-names.wide-names.6`, `accept-names.wide-names.10`, `accept-names.wide-names.11`, `accept-names.wide-names.12`, `accept-names.wide-names.16`, `accept-names.wide-names.17`, `accept-names.wide-names.18`, `ranges-alone.forms.7`, `ranges-alone.forms.8`, `ranges-alone.forms.9`, `ranges-alone.forms.10`, `ranges-alone.forms.30`, `ranges-alone.before.32`, `ranges-alone.before.34`, `ranges-alone.before.35`, `ranges-alone.after.36`, `ranges-alone.before.36`, `ranges-alone.before.37`, `ranges-alone.after.38`, `ranges-alone.before.38`, `ranges-alone.after.41`, `ranges-alone.before.41`, `ranges-alone.before.42`, `ranges-alone.before.43`, `ranges-alone.before.44`, `ranges-alone.before.92`, `ranges-alone.before.93`, `ranges-alone.after.93`, `ranges-alone.before.94`, `ranges-alone.after.121`, `ranges-alone.before.122`, `ranges-alone.after.123`, `ranges-alone.before.124`, `ranges-alone.wide-names.3`, `ranges-alone.wide-names.4`, `accept-lists.before.34`, `accept-lists.next.32`, `accept-lists.before.36`, `accept-lists.next.34`, `accept-lists.before.37`, `accept-lists.next.35`, `accept-lists.before.38`, `accept-lists.after.36`, `accept-lists.next.36`, `accept-lists.last.38`, `accept-lists.before.39`, `accept-lists.next.37`, `accept-lists.before.40`, `accept-lists.after.38`, `accept-lists.next.38`, `accept-lists.last.40`, `accept-lists.before.43`, `accept-lists.after.41`, `accept-lists.next.41`, `accept-lists.last.43`, `accept-lists.before.44`, `accept-lists.next.42`, `accept-lists.before.46`, `accept-lists.next.43`, `accept-lists.before.47`, `accept-lists.next.44`, `accept-lists.before.95`, `accept-lists.next.92`, `accept-lists.before.96`, `accept-lists.next.93`, `accept-lists.before.97`, `accept-lists.after.95`, `accept-lists.next.94`, `accept-lists.last.97`, `accept-lists.before.125`, `accept-lists.after.123`, `accept-lists.next.122`, `accept-lists.last.125`, `accept-lists.before.127`, `accept-lists.after.125`, `accept-lists.next.124`, `accept-lists.last.127`, `accept-lists.wide-names.3`, `accept-lists.wide-names.4`, `accept-lists.wide-names.7`, `accept-lists.wide-names.8`, `accept-sampled.drawn.5`, `accept-sampled.drawn.7`, `accept-sampled.drawn.9`, `accept-sampled.drawn.26`, `accept-sampled.drawn.51`, `accept-sampled.drawn.53`, `accept-sampled.drawn.63`, `accept-sampled.drawn.65`, `accept-sampled.drawn.66`, `accept-sampled.drawn.69`, `accept-sampled.drawn.74`, `accept-sampled.drawn.86`, `accept-sampled.drawn.90`, `accept-sampled.drawn.95`, `accept-sampled.drawn.98`, `accept-sampled.drawn.126`, `accept-sampled.drawn.133`, `accept-sampled.drawn.138`, `accept-sampled.drawn.139`, `accept-sampled.drawn.150`, `accept-sampled.drawn.161`, `accept-sampled.drawn.166`, `accept-sampled.drawn.176`, `accept-sampled.drawn.186`, `accept-sampled.drawn.202`, `accept-sampled.drawn.205`, `accept-sampled.drawn.226`, `accept-sampled.drawn.242`, `accept-sampled.drawn.253` |
| A field's elements are judged from the left and the first refused decides; within one the weight's value is judged after every parameter; `NO_SLASH` names the element's first character | the Java pull request's choice 12, awaiting the owner's ruling; RFC 9110 names no reason and no index. The row marks every case refused for `NO_SLASH`, the whole class, and beside them those whose answer another order would change | `accept-names.type-later.45`, `accept-names.subtype-first.43`, `accept-names.subtype-later.43`, `accept-names.forms.11`, `accept-names.forms.27`, `accept-names.forms.28`, `accept-names.forms.29`, `accept-names.forms.30`, `accept-names.beyond-ascii.8`, `accept-names.beyond-ascii.19`, `accept-names.beyond-ascii.30`, `accept-names.beyond-ascii.41`, `accept-names.beyond-ascii.52`, `accept-names.beyond-ascii.63`, `accept-names.beyond-ascii.74`, `accept-names.beyond-ascii.85`, `accept-names.beyond-ascii.96`, `accept-names.beyond-ascii.107`, `accept-names.beyond-ascii.118`, `accept-names.beyond-ascii.129`, `accept-names.beyond-ascii.140`, `accept-names.beyond-ascii.151`, `accept-names.beyond-ascii.162`, `accept-names.beyond-ascii.173`, `accept-parameters.separators.7`, `accept-parameters.separators.8`, `accept-parameters.name-first.43`, `accept-parameters.name-later.45`, `accept-parameters.value-first.45`, `accept-parameters.repeated.11`, `accept-parameters.q-placed.37`, `accept-parameters.q-placed.38`, `accept-parameters.q-placed.39`, `accept-parameters.q-placed.40`, `accept-parameters.q-placed.41`, `accept-parameters.q-placed.42`, `accept-qvalues.forms.23`, `ranges-alone.reasons.1`, `ranges-alone.reasons.2`, `ranges-alone.reasons.22`, `ranges-alone.forms.12`, `ranges-alone.forms.13`, `ranges-alone.forms.14`, `ranges-alone.forms.15`, `ranges-alone.forms.24`, `ranges-alone.forms.25`, `ranges-alone.forms.26`, `ranges-alone.alone.1`, `ranges-alone.alone.2`, `ranges-alone.alone.3`, `ranges-alone.alone.4`, `ranges-alone.alone.5`, `ranges-alone.alone.6`, `ranges-alone.alone.7`, `ranges-alone.alone.8`, `ranges-alone.alone.9`, `ranges-alone.alone.10`, `ranges-alone.alone.11`, `ranges-alone.alone.12`, `ranges-alone.alone.13`, `ranges-alone.alone.14`, `ranges-alone.alone.15`, `ranges-alone.alone.16`, `ranges-alone.alone.17`, `ranges-alone.alone.18`, `ranges-alone.alone.19`, `ranges-alone.alone.20`, `ranges-alone.alone.21`, `ranges-alone.alone.22`, `ranges-alone.alone.23`, `ranges-alone.alone.24`, `ranges-alone.alone.25`, `ranges-alone.alone.26`, `ranges-alone.alone.27`, `ranges-alone.alone.28`, `ranges-alone.alone.29`, `ranges-alone.alone.30`, `ranges-alone.alone.31`, `ranges-alone.alone.32`, `ranges-alone.alone.33`, `ranges-alone.alone.34`, `ranges-alone.alone.35`, `ranges-alone.alone.36`, `ranges-alone.alone.37`, `ranges-alone.alone.38`, `ranges-alone.alone.39`, `ranges-alone.alone.40`, `ranges-alone.alone.41`, `ranges-alone.alone.42`, `ranges-alone.alone.43`, `ranges-alone.alone.44`, `ranges-alone.alone.45`, `ranges-alone.alone.46`, `ranges-alone.alone.47`, `ranges-alone.alone.48`, `ranges-alone.alone.49`, `ranges-alone.alone.50`, `ranges-alone.alone.51`, `ranges-alone.alone.52`, `ranges-alone.alone.53`, `ranges-alone.alone.54`, `ranges-alone.alone.55`, `ranges-alone.alone.56`, `ranges-alone.alone.57`, `ranges-alone.alone.58`, `ranges-alone.alone.59`, `ranges-alone.alone.60`, `ranges-alone.alone.61`, `ranges-alone.alone.62`, `ranges-alone.alone.63`, `ranges-alone.alone.64`, `ranges-alone.alone.65`, `ranges-alone.alone.66`, `ranges-alone.alone.67`, `ranges-alone.alone.68`, `ranges-alone.alone.69`, `ranges-alone.alone.70`, `ranges-alone.alone.71`, `ranges-alone.alone.72`, `ranges-alone.alone.73`, `ranges-alone.alone.74`, `ranges-alone.alone.75`, `ranges-alone.alone.76`, `ranges-alone.alone.77`, `ranges-alone.alone.78`, `ranges-alone.alone.79`, `ranges-alone.alone.80`, `ranges-alone.alone.81`, `ranges-alone.alone.82`, `ranges-alone.alone.83`, `ranges-alone.alone.84`, `ranges-alone.alone.85`, `ranges-alone.alone.86`, `ranges-alone.alone.87`, `ranges-alone.alone.88`, `ranges-alone.alone.89`, `ranges-alone.alone.90`, `ranges-alone.alone.91`, `ranges-alone.alone.92`, `ranges-alone.alone.93`, `ranges-alone.alone.94`, `ranges-alone.alone.95`, `ranges-alone.alone.96`, `ranges-alone.alone.97`, `ranges-alone.alone.98`, `ranges-alone.alone.99`, `ranges-alone.alone.100`, `ranges-alone.alone.101`, `ranges-alone.alone.102`, `ranges-alone.alone.103`, `ranges-alone.alone.104`, `ranges-alone.alone.105`, `ranges-alone.alone.106`, `ranges-alone.alone.107`, `ranges-alone.alone.108`, `ranges-alone.alone.109`, `ranges-alone.alone.110`, `ranges-alone.alone.111`, `ranges-alone.alone.112`, `ranges-alone.alone.113`, `ranges-alone.alone.114`, `ranges-alone.alone.115`, `ranges-alone.alone.116`, `ranges-alone.alone.117`, `ranges-alone.alone.118`, `ranges-alone.alone.119`, `ranges-alone.alone.120`, `ranges-alone.alone.121`, `ranges-alone.alone.122`, `ranges-alone.beyond-ascii.1`, `ranges-alone.beyond-ascii.6`, `ranges-alone.beyond-ascii.11`, `ranges-alone.beyond-ascii.16`, `ranges-alone.beyond-ascii.21`, `ranges-alone.beyond-ascii.26`, `ranges-alone.beyond-ascii.31`, `ranges-alone.beyond-ascii.36`, `ranges-alone.beyond-ascii.41`, `ranges-alone.beyond-ascii.46`, `ranges-alone.beyond-ascii.51`, `ranges-alone.beyond-ascii.56`, `ranges-alone.beyond-ascii.61`, `ranges-alone.beyond-ascii.66`, `ranges-alone.beyond-ascii.71`, `ranges-alone.beyond-ascii.76`, `accept-lists.ends.12`, `accept-lists.ends.16`, `accept-lists.ends.20`, `accept-lists.ends.33`, `accept-lists.ends.37`, `accept-lists.ends.41`, `accept-lists.ends.51`, `accept-lists.ends.55`, `accept-lists.ends.59`, `accept-lists.ends.63`, `accept-lists.ends.76`, `accept-lists.ends.80`, `accept-lists.ends.84`, `accept-lists.ends.94`, `accept-lists.ends.98`, `accept-lists.ends.102`, `accept-lists.ends.106`, `accept-lists.ends.119`, `accept-lists.ends.123`, `accept-lists.ends.127`, `accept-lists.ends.129`, `accept-lists.alone.1`, `accept-lists.element.1`, `accept-lists.alone.2`, `accept-lists.element.2`, `accept-lists.alone.3`, `accept-lists.element.3`, `accept-lists.alone.4`, `accept-lists.element.4`, `accept-lists.alone.5`, `accept-lists.element.5`, `accept-lists.alone.6`, `accept-lists.element.6`, `accept-lists.alone.7`, `accept-lists.element.7`, `accept-lists.alone.8`, `accept-lists.element.8`, `accept-lists.alone.9`, `accept-lists.element.9`, `accept-lists.alone.10`, `accept-lists.element.11`, `accept-lists.alone.11`, `accept-lists.element.12`, `accept-lists.alone.12`, `accept-lists.element.13`, `accept-lists.alone.13`, `accept-lists.element.14`, `accept-lists.alone.14`, `accept-lists.element.15`, `accept-lists.alone.15`, `accept-lists.element.16`, `accept-lists.alone.16`, `accept-lists.element.17`, `accept-lists.alone.17`, `accept-lists.element.18`, `accept-lists.alone.18`, `accept-lists.element.19`, `accept-lists.alone.19`, `accept-lists.element.20`, `accept-lists.alone.20`, `accept-lists.element.21`, `accept-lists.alone.21`, `accept-lists.element.22`, `accept-lists.alone.22`, `accept-lists.element.23`, `accept-lists.alone.23`, `accept-lists.element.24`, `accept-lists.alone.24`, `accept-lists.element.25`, `accept-lists.alone.25`, `accept-lists.element.26`, `accept-lists.alone.26`, `accept-lists.element.27`, `accept-lists.alone.27`, `accept-lists.element.28`, `accept-lists.alone.28`, `accept-lists.element.29`, `accept-lists.alone.29`, `accept-lists.element.30`, `accept-lists.alone.30`, `accept-lists.element.31`, `accept-lists.alone.31`, `accept-lists.element.32`, `accept-lists.alone.32`, `accept-lists.element.34`, `accept-lists.alone.33`, `accept-lists.alone.34`, `accept-lists.element.36`, `accept-lists.alone.35`, `accept-lists.element.37`, `accept-lists.alone.36`, `accept-lists.element.38`, `accept-lists.alone.37`, `accept-lists.element.39`, `accept-lists.alone.38`, `accept-lists.element.40`, `accept-lists.alone.39`, `accept-lists.element.41`, `accept-lists.alone.40`, `accept-lists.element.42`, `accept-lists.element.43`, `accept-lists.alone.41`, `accept-lists.element.44`, `accept-lists.alone.42`, `accept-lists.element.46`, `accept-lists.alone.43`, `accept-lists.element.47`, `accept-lists.alone.44`, `accept-lists.element.49`, `accept-lists.alone.45`, `accept-lists.element.50`, `accept-lists.alone.46`, `accept-lists.element.51`, `accept-lists.alone.47`, `accept-lists.element.52`, `accept-lists.alone.48`, `accept-lists.element.53`, `accept-lists.alone.49`, `accept-lists.element.54`, `accept-lists.alone.50`, `accept-lists.element.55`, `accept-lists.alone.51`, `accept-lists.element.56`, `accept-lists.alone.52`, `accept-lists.element.57`, `accept-lists.alone.53`, `accept-lists.element.58`, `accept-lists.alone.54`, `accept-lists.element.59`, `accept-lists.alone.55`, `accept-lists.element.60`, `accept-lists.alone.56`, `accept-lists.element.61`, `accept-lists.alone.57`, `accept-lists.element.62`, `accept-lists.alone.58`, `accept-lists.element.63`, `accept-lists.alone.59`, `accept-lists.element.64`, `accept-lists.alone.60`, `accept-lists.element.65`, `accept-lists.alone.61`, `accept-lists.element.66`, `accept-lists.alone.62`, `accept-lists.element.67`, `accept-lists.alone.63`, `accept-lists.element.68`, `accept-lists.alone.64`, `accept-lists.element.69`, `accept-lists.alone.65`, `accept-lists.element.70`, `accept-lists.alone.66`, `accept-lists.element.71`, `accept-lists.alone.67`, `accept-lists.element.72`, `accept-lists.alone.68`, `accept-lists.element.73`, `accept-lists.alone.69`, `accept-lists.element.74`, `accept-lists.alone.70`, `accept-lists.element.75`, `accept-lists.alone.71`, `accept-lists.element.76`, `accept-lists.alone.72`, `accept-lists.element.77`, `accept-lists.alone.73`, `accept-lists.element.78`, `accept-lists.alone.74`, `accept-lists.element.79`, `accept-lists.alone.75`, `accept-lists.element.80`, `accept-lists.alone.76`, `accept-lists.element.81`, `accept-lists.alone.77`, `accept-lists.element.82`, `accept-lists.alone.78`, `accept-lists.element.83`, `accept-lists.alone.79`, `accept-lists.element.84`, `accept-lists.alone.80`, `accept-lists.element.85`, `accept-lists.alone.81`, `accept-lists.element.86`, `accept-lists.alone.82`, `accept-lists.element.87`, `accept-lists.alone.83`, `accept-lists.element.88`, `accept-lists.alone.84`, `accept-lists.element.89`, `accept-lists.alone.85`, `accept-lists.element.90`, `accept-lists.alone.86`, `accept-lists.element.91`, `accept-lists.alone.87`, `accept-lists.element.92`, `accept-lists.alone.88`, `accept-lists.element.93`, `accept-lists.alone.89`, `accept-lists.element.94`, `accept-lists.alone.90`, `accept-lists.element.95`, `accept-lists.alone.91`, `accept-lists.element.96`, `accept-lists.alone.92`, `accept-lists.element.97`, `accept-lists.alone.93`, `accept-lists.element.98`, `accept-lists.alone.94`, `accept-lists.element.99`, `accept-lists.alone.95`, `accept-lists.element.100`, `accept-lists.alone.96`, `accept-lists.element.101`, `accept-lists.alone.97`, `accept-lists.element.102`, `accept-lists.alone.98`, `accept-lists.element.103`, `accept-lists.alone.99`, `accept-lists.element.104`, `accept-lists.alone.100`, `accept-lists.element.105`, `accept-lists.alone.101`, `accept-lists.element.106`, `accept-lists.alone.102`, `accept-lists.element.107`, `accept-lists.alone.103`, `accept-lists.element.108`, `accept-lists.alone.104`, `accept-lists.element.109`, `accept-lists.alone.105`, `accept-lists.element.110`, `accept-lists.alone.106`, `accept-lists.element.111`, `accept-lists.alone.107`, `accept-lists.element.112`, `accept-lists.alone.108`, `accept-lists.element.113`, `accept-lists.alone.109`, `accept-lists.element.114`, `accept-lists.alone.110`, `accept-lists.element.115`, `accept-lists.alone.111`, `accept-lists.element.116`, `accept-lists.alone.112`, `accept-lists.element.117`, `accept-lists.alone.113`, `accept-lists.element.118`, `accept-lists.alone.114`, `accept-lists.element.119`, `accept-lists.alone.115`, `accept-lists.element.120`, `accept-lists.alone.116`, `accept-lists.element.121`, `accept-lists.alone.117`, `accept-lists.element.122`, `accept-lists.alone.118`, `accept-lists.element.123`, `accept-lists.alone.119`, `accept-lists.element.124`, `accept-lists.alone.120`, `accept-lists.element.125`, `accept-lists.alone.121`, `accept-lists.element.126`, `accept-lists.alone.122`, `accept-lists.element.127`, `accept-lists.alone.123`, `accept-lists.element.128`, `accept-lists.last.129`, `accept-lists.first.1`, `accept-lists.middle.1`, `accept-lists.alone.124`, `accept-lists.quotes.10`, `accept-lists.beyond-ascii.1`, `accept-lists.beyond-ascii.2`, `accept-lists.beyond-ascii.8`, `accept-lists.beyond-ascii.9`, `accept-lists.beyond-ascii.15`, `accept-lists.beyond-ascii.16`, `accept-lists.beyond-ascii.22`, `accept-lists.beyond-ascii.23`, `accept-lists.beyond-ascii.29`, `accept-lists.beyond-ascii.30`, `accept-lists.beyond-ascii.36`, `accept-lists.beyond-ascii.37`, `accept-lists.beyond-ascii.43`, `accept-lists.beyond-ascii.44`, `accept-lists.beyond-ascii.50`, `accept-lists.beyond-ascii.51`, `accept-lists.beyond-ascii.57`, `accept-lists.beyond-ascii.58`, `accept-lists.beyond-ascii.64`, `accept-lists.beyond-ascii.65`, `accept-lists.beyond-ascii.71`, `accept-lists.beyond-ascii.72`, `accept-lists.beyond-ascii.78`, `accept-lists.beyond-ascii.79`, `accept-lists.beyond-ascii.85`, `accept-lists.beyond-ascii.86`, `accept-lists.beyond-ascii.92`, `accept-lists.beyond-ascii.93`, `accept-lists.beyond-ascii.99`, `accept-lists.beyond-ascii.100`, `accept-lists.beyond-ascii.106`, `accept-lists.beyond-ascii.107`, `accept-lists.edges.10`, `accept-first-fault.elements.1`, `accept-first-fault.elements.2`, `accept-first-fault.elements.3`, `accept-first-fault.elements.4`, `accept-first-fault.elements.5`, `accept-first-fault.elements.6`, `accept-first-fault.elements.7`, `accept-first-fault.elements.8`, `accept-first-fault.elements.9`, `accept-first-fault.elements.10`, `accept-first-fault.elements.11`, `accept-first-fault.elements.12`, `accept-first-fault.elements.13`, `accept-first-fault.elements.14`, `accept-first-fault.elements.15`, `accept-first-fault.elements.16`, `accept-first-fault.elements.17`, `accept-first-fault.elements.18`, `accept-first-fault.elements.19`, `accept-first-fault.elements.20`, `accept-first-fault.elements.21`, `accept-first-fault.elements.22`, `accept-first-fault.elements.23`, `accept-first-fault.elements.24`, `accept-first-fault.elements.25`, `accept-first-fault.elements.26`, `accept-first-fault.elements.27`, `accept-first-fault.elements.28`, `accept-first-fault.elements.29`, `accept-first-fault.elements.30`, `accept-first-fault.elements.31`, `accept-first-fault.elements.32`, `accept-first-fault.elements.33`, `accept-first-fault.elements.34`, `accept-first-fault.elements.35`, `accept-first-fault.elements.36`, `accept-first-fault.elements.37`, `accept-first-fault.elements.38`, `accept-first-fault.elements.39`, `accept-first-fault.elements.40`, `accept-first-fault.elements.41`, `accept-first-fault.elements.42`, `accept-first-fault.elements.43`, `accept-first-fault.elements.44`, `accept-first-fault.elements.45`, `accept-first-fault.elements.46`, `accept-first-fault.elements.47`, `accept-first-fault.elements.48`, `accept-first-fault.elements.49`, `accept-first-fault.elements.50`, `accept-first-fault.elements.51`, `accept-first-fault.elements.52`, `accept-first-fault.elements.53`, `accept-first-fault.elements.54`, `accept-first-fault.elements.55`, `accept-first-fault.elements.56`, `accept-first-fault.elements.57`, `accept-first-fault.elements.58`, `accept-first-fault.elements.59`, `accept-first-fault.elements.60`, `accept-first-fault.elements.61`, `accept-first-fault.elements.62`, `accept-first-fault.elements.63`, `accept-first-fault.elements.64`, `accept-first-fault.elements.65`, `accept-first-fault.elements.66`, `accept-first-fault.elements.67`, `accept-first-fault.elements.68`, `accept-first-fault.elements.69`, `accept-first-fault.elements.70`, `accept-first-fault.elements.71`, `accept-first-fault.elements.72`, `accept-first-fault.elements.73`, `accept-first-fault.elements.74`, `accept-first-fault.elements.75`, `accept-first-fault.elements.76`, `accept-first-fault.elements.77`, `accept-first-fault.elements.78`, `accept-first-fault.elements.79`, `accept-first-fault.elements.80`, `accept-first-fault.elements.81`, `accept-first-fault.elements.82`, `accept-first-fault.elements.83`, `accept-first-fault.elements.84`, `accept-first-fault.elements.85`, `accept-first-fault.elements.86`, `accept-first-fault.elements.87`, `accept-first-fault.elements.88`, `accept-first-fault.elements.89`, `accept-first-fault.elements.90`, `accept-first-fault.elements.91`, `accept-first-fault.elements.92`, `accept-first-fault.elements.93`, `accept-first-fault.elements.94`, `accept-first-fault.elements.95`, `accept-first-fault.elements.96`, `accept-first-fault.elements.97`, `accept-first-fault.elements.98`, `accept-first-fault.elements.99`, `accept-first-fault.elements.100`, `accept-first-fault.elements.101`, `accept-first-fault.elements.102`, `accept-first-fault.elements.103`, `accept-first-fault.elements.104`, `accept-first-fault.elements.105`, `accept-first-fault.elements.106`, `accept-first-fault.elements.107`, `accept-first-fault.elements.108`, `accept-first-fault.elements.109`, `accept-first-fault.elements.110`, `accept-first-fault.elements.111`, `accept-first-fault.elements.112`, `accept-first-fault.elements.113`, `accept-first-fault.elements.114`, `accept-first-fault.elements.115`, `accept-first-fault.elements.116`, `accept-first-fault.elements.117`, `accept-first-fault.elements.118`, `accept-first-fault.elements.119`, `accept-first-fault.elements.120`, `accept-first-fault.elements.121`, `accept-first-fault.elements.122`, `accept-first-fault.elements.123`, `accept-first-fault.elements.124`, `accept-first-fault.elements.125`, `accept-first-fault.elements.126`, `accept-first-fault.elements.127`, `accept-first-fault.elements.128`, `accept-first-fault.elements.129`, `accept-first-fault.elements.130`, `accept-first-fault.elements.131`, `accept-first-fault.elements.132`, `accept-first-fault.elements.133`, `accept-first-fault.elements.134`, `accept-first-fault.elements.135`, `accept-first-fault.elements.136`, `accept-first-fault.elements.137`, `accept-first-fault.elements.138`, `accept-first-fault.elements.139`, `accept-first-fault.elements.140`, `accept-first-fault.elements.141`, `accept-first-fault.elements.142`, `accept-first-fault.elements.143`, `accept-first-fault.elements.144`, `accept-first-fault.elements.145`, `accept-first-fault.elements.146`, `accept-first-fault.elements.147`, `accept-first-fault.elements.148`, `accept-first-fault.elements.149`, `accept-first-fault.elements.150`, `accept-first-fault.elements.151`, `accept-first-fault.elements.152`, `accept-first-fault.elements.153`, `accept-first-fault.elements.154`, `accept-first-fault.elements.155`, `accept-first-fault.elements.156`, `accept-first-fault.elements.157`, `accept-first-fault.elements.158`, `accept-first-fault.elements.159`, `accept-first-fault.elements.160`, `accept-first-fault.elements.161`, `accept-first-fault.elements.162`, `accept-first-fault.elements.163`, `accept-first-fault.elements.164`, `accept-first-fault.elements.165`, `accept-first-fault.elements.166`, `accept-first-fault.elements.167`, `accept-first-fault.elements.168`, `accept-first-fault.head-parameter.1`, `accept-first-fault.head-parameter.2`, `accept-first-fault.head-parameter.3`, `accept-first-fault.head-parameter.4`, `accept-first-fault.head-parameter.5`, `accept-first-fault.head-parameter.6`, `accept-first-fault.head-parameter.7`, `accept-first-fault.head-parameter.8`, `accept-first-fault.head-parameter.9`, `accept-first-fault.parameters.55`, `accept-first-fault.parameters.56`, `accept-first-fault.parameters.57`, `accept-first-fault.parameters.58`, `accept-first-fault.parameters.59`, `accept-first-fault.parameters.60`, `accept-first-fault.parameters.61`, `accept-first-fault.parameters.62`, `accept-first-fault.parameters.63`, `accept-sampled.drawn.1`, `accept-sampled.drawn.2`, `accept-sampled.drawn.3`, `accept-sampled.drawn.4`, `accept-sampled.drawn.6`, `accept-sampled.drawn.8`, `accept-sampled.drawn.11`, `accept-sampled.drawn.12`, `accept-sampled.drawn.13`, `accept-sampled.drawn.14`, `accept-sampled.drawn.16`, `accept-sampled.drawn.17`, `accept-sampled.drawn.18`, `accept-sampled.drawn.19`, `accept-sampled.drawn.20`, `accept-sampled.drawn.21`, `accept-sampled.drawn.23`, `accept-sampled.drawn.25`, `accept-sampled.drawn.27`, `accept-sampled.drawn.28`, `accept-sampled.drawn.29`, `accept-sampled.drawn.30`, `accept-sampled.drawn.31`, `accept-sampled.drawn.32`, `accept-sampled.drawn.33`, `accept-sampled.drawn.35`, `accept-sampled.drawn.36`, `accept-sampled.drawn.37`, `accept-sampled.drawn.38`, `accept-sampled.drawn.39`, `accept-sampled.drawn.40`, `accept-sampled.drawn.41`, `accept-sampled.drawn.42`, `accept-sampled.drawn.44`, `accept-sampled.drawn.48`, `accept-sampled.drawn.49`, `accept-sampled.drawn.50`, `accept-sampled.drawn.55`, `accept-sampled.drawn.57`, `accept-sampled.drawn.58`, `accept-sampled.drawn.59`, `accept-sampled.drawn.64`, `accept-sampled.drawn.65`, `accept-sampled.drawn.66`, `accept-sampled.drawn.68`, `accept-sampled.drawn.70`, `accept-sampled.drawn.71`, `accept-sampled.drawn.72`, `accept-sampled.drawn.73`, `accept-sampled.drawn.75`, `accept-sampled.drawn.76`, `accept-sampled.drawn.77`, `accept-sampled.drawn.78`, `accept-sampled.drawn.80`, `accept-sampled.drawn.81`, `accept-sampled.drawn.82`, `accept-sampled.drawn.83`, `accept-sampled.drawn.84`, `accept-sampled.drawn.85`, `accept-sampled.drawn.90`, `accept-sampled.drawn.91`, `accept-sampled.drawn.92`, `accept-sampled.drawn.97`, `accept-sampled.drawn.99`, `accept-sampled.drawn.100`, `accept-sampled.drawn.103`, `accept-sampled.drawn.104`, `accept-sampled.drawn.107`, `accept-sampled.drawn.108`, `accept-sampled.drawn.109`, `accept-sampled.drawn.110`, `accept-sampled.drawn.113`, `accept-sampled.drawn.114`, `accept-sampled.drawn.115`, `accept-sampled.drawn.118`, `accept-sampled.drawn.120`, `accept-sampled.drawn.122`, `accept-sampled.drawn.123`, `accept-sampled.drawn.124`, `accept-sampled.drawn.125`, `accept-sampled.drawn.127`, `accept-sampled.drawn.128`, `accept-sampled.drawn.129`, `accept-sampled.drawn.130`, `accept-sampled.drawn.131`, `accept-sampled.drawn.132`, `accept-sampled.drawn.136`, `accept-sampled.drawn.137`, `accept-sampled.drawn.140`, `accept-sampled.drawn.142`, `accept-sampled.drawn.144`, `accept-sampled.drawn.146`, `accept-sampled.drawn.147`, `accept-sampled.drawn.148`, `accept-sampled.drawn.149`, `accept-sampled.drawn.152`, `accept-sampled.drawn.153`, `accept-sampled.drawn.156`, `accept-sampled.drawn.157`, `accept-sampled.drawn.158`, `accept-sampled.drawn.160`, `accept-sampled.drawn.162`, `accept-sampled.drawn.163`, `accept-sampled.drawn.164`, `accept-sampled.drawn.168`, `accept-sampled.drawn.169`, `accept-sampled.drawn.170`, `accept-sampled.drawn.171`, `accept-sampled.drawn.172`, `accept-sampled.drawn.174`, `accept-sampled.drawn.175`, `accept-sampled.drawn.176`, `accept-sampled.drawn.178`, `accept-sampled.drawn.179`, `accept-sampled.drawn.180`, `accept-sampled.drawn.181`, `accept-sampled.drawn.182`, `accept-sampled.drawn.183`, `accept-sampled.drawn.186`, `accept-sampled.drawn.188`, `accept-sampled.drawn.189`, `accept-sampled.drawn.190`, `accept-sampled.drawn.191`, `accept-sampled.drawn.192`, `accept-sampled.drawn.194`, `accept-sampled.drawn.197`, `accept-sampled.drawn.199`, `accept-sampled.drawn.200`, `accept-sampled.drawn.203`, `accept-sampled.drawn.208`, `accept-sampled.drawn.211`, `accept-sampled.drawn.215`, `accept-sampled.drawn.218`, `accept-sampled.drawn.219`, `accept-sampled.drawn.220`, `accept-sampled.drawn.222`, `accept-sampled.drawn.223`, `accept-sampled.drawn.224`, `accept-sampled.drawn.225`, `accept-sampled.drawn.227`, `accept-sampled.drawn.229`, `accept-sampled.drawn.230`, `accept-sampled.drawn.231`, `accept-sampled.drawn.232`, `accept-sampled.drawn.233`, `accept-sampled.drawn.235`, `accept-sampled.drawn.236`, `accept-sampled.drawn.237`, `accept-sampled.drawn.238`, `accept-sampled.drawn.239`, `accept-sampled.drawn.241`, `accept-sampled.drawn.243`, `accept-sampled.drawn.245`, `accept-sampled.drawn.246`, `accept-sampled.drawn.247`, `accept-sampled.drawn.250`, `accept-sampled.drawn.251`, `accept-sampled.drawn.254`, `accept-sampled.drawn.256`, `accept-sampled.drawn.258`, `accept-sampled.drawn.260`, `accept-sampled.drawn.264`, `accept-sampled.drawn.265`, `accept-sampled.drawn.266`, `accept-sampled.drawn.267`, `accept-sampled.drawn.269`, `accept-sampled.drawn.270`, `accept-sampled.drawn.271` |
| A media range is read alone, as one element of a field is, with its weight, `Accept`'s reasons and its length | the Java pull request's choice 16, awaiting the owner's ruling | `ranges-alone.reasons.1`, `ranges-alone.reasons.2`, `ranges-alone.reasons.3`, `ranges-alone.reasons.4`, `ranges-alone.reasons.5`, `ranges-alone.reasons.6`, `ranges-alone.reasons.7`, `ranges-alone.reasons.8`, `ranges-alone.reasons.9`, `ranges-alone.reasons.10`, `ranges-alone.reasons.11`, `ranges-alone.reasons.12`, `ranges-alone.reasons.13`, `ranges-alone.reasons.14`, `ranges-alone.reasons.15`, `ranges-alone.reasons.16`, `ranges-alone.reasons.17`, `ranges-alone.reasons.18`, `ranges-alone.reasons.19`, `ranges-alone.reasons.20`, `ranges-alone.reasons.21`, `ranges-alone.reasons.22`, `ranges-alone.reasons.23`, `ranges-alone.reasons.24`, `ranges-alone.reasons.25`, `ranges-alone.reasons.26`, `ranges-alone.reasons.27`, `ranges-alone.reasons.28`, `ranges-alone.reasons.29`, `ranges-alone.reasons.30`, `ranges-alone.reasons.31`, `ranges-alone.reasons.32`, `ranges-alone.reasons.33`, `ranges-alone.reasons.34`, `ranges-alone.forms.1`, `ranges-alone.forms.2`, `ranges-alone.forms.3`, `ranges-alone.forms.4`, `ranges-alone.forms.5`, `ranges-alone.forms.6`, `ranges-alone.forms.7`, `ranges-alone.forms.8`, `ranges-alone.forms.9`, `ranges-alone.forms.10`, `ranges-alone.forms.11`, `ranges-alone.forms.12`, `ranges-alone.forms.13`, `ranges-alone.forms.14`, `ranges-alone.forms.15`, `ranges-alone.forms.16`, `ranges-alone.forms.17`, `ranges-alone.forms.18`, `ranges-alone.forms.19`, `ranges-alone.forms.20`, `ranges-alone.forms.21`, `ranges-alone.forms.22`, `ranges-alone.forms.23`, `ranges-alone.forms.24`, `ranges-alone.forms.25`, `ranges-alone.forms.26`, `ranges-alone.forms.27`, `ranges-alone.forms.28`, `ranges-alone.forms.29`, `ranges-alone.forms.30`, `ranges-alone.alone.1`, `ranges-alone.after.1`, `ranges-alone.before.1`, `ranges-alone.value.1`, `ranges-alone.weight.1`, `ranges-alone.alone.2`, `ranges-alone.after.2`, `ranges-alone.before.2`, `ranges-alone.value.2`, `ranges-alone.weight.2`, `ranges-alone.alone.3`, `ranges-alone.after.3`, `ranges-alone.before.3`, `ranges-alone.value.3`, `ranges-alone.weight.3`, `ranges-alone.alone.4`, `ranges-alone.after.4`, `ranges-alone.before.4`, `ranges-alone.value.4`, `ranges-alone.weight.4`, `ranges-alone.alone.5`, `ranges-alone.after.5`, `ranges-alone.before.5`, `ranges-alone.value.5`, `ranges-alone.weight.5`, `ranges-alone.alone.6`, `ranges-alone.after.6`, `ranges-alone.before.6`, `ranges-alone.value.6`, `ranges-alone.weight.6`, `ranges-alone.alone.7`, `ranges-alone.after.7`, `ranges-alone.before.7`, `ranges-alone.value.7`, `ranges-alone.weight.7`, `ranges-alone.alone.8`, `ranges-alone.after.8`, `ranges-alone.before.8`, `ranges-alone.value.8`, `ranges-alone.weight.8`, `ranges-alone.alone.9`, `ranges-alone.after.9`, `ranges-alone.before.9`, `ranges-alone.value.9`, `ranges-alone.weight.9`, `ranges-alone.value.10`, `ranges-alone.weight.10`, `ranges-alone.alone.10`, `ranges-alone.after.10`, `ranges-alone.before.10`, `ranges-alone.value.11`, `ranges-alone.weight.11`, `ranges-alone.alone.11`, `ranges-alone.after.11`, `ranges-alone.before.11`, `ranges-alone.value.12`, `ranges-alone.weight.12`, `ranges-alone.alone.12`, `ranges-alone.after.12`, `ranges-alone.before.12`, `ranges-alone.value.13`, `ranges-alone.weight.13`, `ranges-alone.alone.13`, `ranges-alone.after.13`, `ranges-alone.before.13`, `ranges-alone.value.14`, `ranges-alone.weight.14`, `ranges-alone.alone.14`, `ranges-alone.after.14`, `ranges-alone.before.14`, `ranges-alone.value.15`, `ranges-alone.weight.15`, `ranges-alone.alone.15`, `ranges-alone.after.15`, `ranges-alone.before.15`, `ranges-alone.value.16`, `ranges-alone.weight.16`, `ranges-alone.alone.16`, `ranges-alone.after.16`, `ranges-alone.before.16`, `ranges-alone.value.17`, `ranges-alone.weight.17`, `ranges-alone.alone.17`, `ranges-alone.after.17`, `ranges-alone.before.17`, `ranges-alone.value.18`, `ranges-alone.weight.18`, `ranges-alone.alone.18`, `ranges-alone.after.18`, `ranges-alone.before.18`, `ranges-alone.value.19`, `ranges-alone.weight.19`, `ranges-alone.alone.19`, `ranges-alone.after.19`, `ranges-alone.before.19`, `ranges-alone.value.20`, `ranges-alone.weight.20`, `ranges-alone.alone.20`, `ranges-alone.after.20`, `ranges-alone.before.20`, `ranges-alone.value.21`, `ranges-alone.weight.21`, `ranges-alone.alone.21`, `ranges-alone.after.21`, `ranges-alone.before.21`, `ranges-alone.value.22`, `ranges-alone.weight.22`, `ranges-alone.alone.22`, `ranges-alone.after.22`, `ranges-alone.before.22`, `ranges-alone.value.23`, `ranges-alone.weight.23`, `ranges-alone.alone.23`, `ranges-alone.after.23`, `ranges-alone.before.23`, `ranges-alone.value.24`, `ranges-alone.weight.24`, `ranges-alone.alone.24`, `ranges-alone.after.24`, `ranges-alone.before.24`, `ranges-alone.value.25`, `ranges-alone.weight.25`, `ranges-alone.alone.25`, `ranges-alone.after.25`, `ranges-alone.before.25`, `ranges-alone.value.26`, `ranges-alone.weight.26`, `ranges-alone.alone.26`, `ranges-alone.after.26`, `ranges-alone.before.26`, `ranges-alone.value.27`, `ranges-alone.weight.27`, `ranges-alone.alone.27`, `ranges-alone.after.27`, `ranges-alone.before.27`, `ranges-alone.value.28`, `ranges-alone.weight.28`, `ranges-alone.alone.28`, `ranges-alone.after.28`, `ranges-alone.before.28`, `ranges-alone.value.29`, `ranges-alone.weight.29`, `ranges-alone.alone.29`, `ranges-alone.after.29`, `ranges-alone.before.29`, `ranges-alone.value.30`, `ranges-alone.weight.30`, `ranges-alone.alone.30`, `ranges-alone.after.30`, `ranges-alone.before.30`, `ranges-alone.value.31`, `ranges-alone.weight.31`, `ranges-alone.alone.31`, `ranges-alone.after.31`, `ranges-alone.before.31`, `ranges-alone.value.32`, `ranges-alone.weight.32`, `ranges-alone.value.33`, `ranges-alone.weight.33`, `ranges-alone.alone.32`, `ranges-alone.after.32`, `ranges-alone.before.32`, `ranges-alone.value.34`, `ranges-alone.weight.34`, `ranges-alone.alone.33`, `ranges-alone.after.33`, `ranges-alone.before.33`, `ranges-alone.weight.35`, `ranges-alone.alone.34`, `ranges-alone.after.34`, `ranges-alone.before.34`, `ranges-alone.value.35`, `ranges-alone.weight.36`, `ranges-alone.alone.35`, `ranges-alone.after.35`, `ranges-alone.before.35`, `ranges-alone.value.36`, `ranges-alone.weight.37`, `ranges-alone.alone.36`, `ranges-alone.after.36`, `ranges-alone.before.36`, `ranges-alone.value.37`, `ranges-alone.weight.38`, `ranges-alone.alone.37`, `ranges-alone.after.37`, `ranges-alone.before.37`, `ranges-alone.value.38`, `ranges-alone.weight.39`, `ranges-alone.alone.38`, `ranges-alone.after.38`, `ranges-alone.before.38`, `ranges-alone.value.39`, `ranges-alone.weight.40`, `ranges-alone.alone.39`, `ranges-alone.after.39`, `ranges-alone.before.39`, `ranges-alone.value.40`, `ranges-alone.weight.41`, `ranges-alone.alone.40`, `ranges-alone.after.40`, `ranges-alone.before.40`, `ranges-alone.value.41`, `ranges-alone.weight.42`, `ranges-alone.after.41`, `ranges-alone.before.41`, `ranges-alone.value.42`, `ranges-alone.weight.43`, `ranges-alone.alone.41`, `ranges-alone.after.42`, `ranges-alone.before.42`, `ranges-alone.value.43`, `ranges-alone.weight.44`, `ranges-alone.value.44`, `ranges-alone.weight.45`, `ranges-alone.alone.42`, `ranges-alone.after.43`, `ranges-alone.before.43`, `ranges-alone.value.45`, `ranges-alone.weight.46`, `ranges-alone.alone.43`, `ranges-alone.after.44`, `ranges-alone.before.44`, `ranges-alone.value.46`, `ranges-alone.weight.47`, `ranges-alone.after.45`, `ranges-alone.before.45`, `ranges-alone.value.47`, `ranges-alone.weight.48`, `ranges-alone.alone.44`, `ranges-alone.after.46`, `ranges-alone.before.46`, `ranges-alone.value.48`, `ranges-alone.weight.49`, `ranges-alone.alone.45`, `ranges-alone.after.47`, `ranges-alone.before.47`, `ranges-alone.value.49`, `ranges-alone.weight.50`, `ranges-alone.alone.46`, `ranges-alone.after.48`, `ranges-alone.before.48`, `ranges-alone.value.50`, `ranges-alone.weight.51`, `ranges-alone.alone.47`, `ranges-alone.after.49`, `ranges-alone.before.49`, `ranges-alone.value.51`, `ranges-alone.weight.52`, `ranges-alone.alone.48`, `ranges-alone.after.50`, `ranges-alone.before.50`, `ranges-alone.value.52`, `ranges-alone.weight.53`, `ranges-alone.alone.49`, `ranges-alone.after.51`, `ranges-alone.before.51`, `ranges-alone.value.53`, `ranges-alone.weight.54`, `ranges-alone.alone.50`, `ranges-alone.after.52`, `ranges-alone.before.52`, `ranges-alone.value.54`, `ranges-alone.weight.55`, `ranges-alone.alone.51`, `ranges-alone.after.53`, `ranges-alone.before.53`, `ranges-alone.value.55`, `ranges-alone.weight.56`, `ranges-alone.alone.52`, `ranges-alone.after.54`, `ranges-alone.before.54`, `ranges-alone.value.56`, `ranges-alone.weight.57`, `ranges-alone.alone.53`, `ranges-alone.after.55`, `ranges-alone.before.55`, `ranges-alone.value.57`, `ranges-alone.weight.58`, `ranges-alone.alone.54`, `ranges-alone.after.56`, `ranges-alone.before.56`, `ranges-alone.value.58`, `ranges-alone.weight.59`, `ranges-alone.alone.55`, `ranges-alone.after.57`, `ranges-alone.before.57`, `ranges-alone.value.59`, `ranges-alone.weight.60`, `ranges-alone.alone.56`, `ranges-alone.after.58`, `ranges-alone.before.58`, `ranges-alone.value.60`, `ranges-alone.weight.61`, `ranges-alone.alone.57`, `ranges-alone.after.59`, `ranges-alone.before.59`, `ranges-alone.value.61`, `ranges-alone.weight.62`, `ranges-alone.alone.58`, `ranges-alone.after.60`, `ranges-alone.before.60`, `ranges-alone.value.62`, `ranges-alone.weight.63`, `ranges-alone.alone.59`, `ranges-alone.after.61`, `ranges-alone.before.61`, `ranges-alone.value.63`, `ranges-alone.weight.64`, `ranges-alone.alone.60`, `ranges-alone.before.62`, `ranges-alone.value.64`, `ranges-alone.weight.65`, `ranges-alone.alone.61`, `ranges-alone.after.62`, `ranges-alone.before.63`, `ranges-alone.value.65`, `ranges-alone.weight.66`, `ranges-alone.alone.62`, `ranges-alone.after.63`, `ranges-alone.before.64`, `ranges-alone.value.66`, `ranges-alone.weight.67`, `ranges-alone.alone.63`, `ranges-alone.after.64`, `ranges-alone.before.65`, `ranges-alone.value.67`, `ranges-alone.weight.68`, `ranges-alone.alone.64`, `ranges-alone.after.65`, `ranges-alone.before.66`, `ranges-alone.value.68`, `ranges-alone.weight.69`, `ranges-alone.alone.65`, `ranges-alone.after.66`, `ranges-alone.before.67`, `ranges-alone.value.69`, `ranges-alone.weight.70`, `ranges-alone.alone.66`, `ranges-alone.after.67`, `ranges-alone.before.68`, `ranges-alone.value.70`, `ranges-alone.weight.71`, `ranges-alone.alone.67`, `ranges-alone.after.68`, `ranges-alone.before.69`, `ranges-alone.value.71`, `ranges-alone.weight.72`, `ranges-alone.alone.68`, `ranges-alone.after.69`, `ranges-alone.before.70`, `ranges-alone.value.72`, `ranges-alone.weight.73`, `ranges-alone.alone.69`, `ranges-alone.after.70`, `ranges-alone.before.71`, `ranges-alone.value.73`, `ranges-alone.weight.74`, `ranges-alone.alone.70`, `ranges-alone.after.71`, `ranges-alone.before.72`, `ranges-alone.value.74`, `ranges-alone.weight.75`, `ranges-alone.alone.71`, `ranges-alone.after.72`, `ranges-alone.before.73`, `ranges-alone.value.75`, `ranges-alone.weight.76`, `ranges-alone.alone.72`, `ranges-alone.after.73`, `ranges-alone.before.74`, `ranges-alone.value.76`, `ranges-alone.weight.77`, `ranges-alone.alone.73`, `ranges-alone.after.74`, `ranges-alone.before.75`, `ranges-alone.value.77`, `ranges-alone.weight.78`, `ranges-alone.alone.74`, `ranges-alone.after.75`, `ranges-alone.before.76`, `ranges-alone.value.78`, `ranges-alone.weight.79`, `ranges-alone.alone.75`, `ranges-alone.after.76`, `ranges-alone.before.77`, `ranges-alone.value.79`, `ranges-alone.weight.80`, `ranges-alone.alone.76`, `ranges-alone.after.77`, `ranges-alone.before.78`, `ranges-alone.value.80`, `ranges-alone.weight.81`, `ranges-alone.alone.77`, `ranges-alone.after.78`, `ranges-alone.before.79`, `ranges-alone.value.81`, `ranges-alone.weight.82`, `ranges-alone.alone.78`, `ranges-alone.after.79`, `ranges-alone.before.80`, `ranges-alone.value.82`, `ranges-alone.weight.83`, `ranges-alone.alone.79`, `ranges-alone.after.80`, `ranges-alone.before.81`, `ranges-alone.value.83`, `ranges-alone.weight.84`, `ranges-alone.alone.80`, `ranges-alone.after.81`, `ranges-alone.before.82`, `ranges-alone.value.84`, `ranges-alone.weight.85`, `ranges-alone.alone.81`, `ranges-alone.after.82`, `ranges-alone.before.83`, `ranges-alone.value.85`, `ranges-alone.weight.86`, `ranges-alone.alone.82`, `ranges-alone.after.83`, `ranges-alone.before.84`, `ranges-alone.value.86`, `ranges-alone.weight.87`, `ranges-alone.alone.83`, `ranges-alone.after.84`, `ranges-alone.before.85`, `ranges-alone.value.87`, `ranges-alone.weight.88`, `ranges-alone.alone.84`, `ranges-alone.after.85`, `ranges-alone.before.86`, `ranges-alone.value.88`, `ranges-alone.weight.89`, `ranges-alone.alone.85`, `ranges-alone.after.86`, `ranges-alone.before.87`, `ranges-alone.value.89`, `ranges-alone.weight.90`, `ranges-alone.alone.86`, `ranges-alone.after.87`, `ranges-alone.before.88`, `ranges-alone.value.90`, `ranges-alone.weight.91`, `ranges-alone.alone.87`, `ranges-alone.after.88`, `ranges-alone.before.89`, `ranges-alone.value.91`, `ranges-alone.weight.92`, `ranges-alone.alone.88`, `ranges-alone.after.89`, `ranges-alone.before.90`, `ranges-alone.value.92`, `ranges-alone.weight.93`, `ranges-alone.alone.89`, `ranges-alone.after.90`, `ranges-alone.before.91`, `ranges-alone.value.93`, `ranges-alone.weight.94`, `ranges-alone.alone.90`, `ranges-alone.after.91`, `ranges-alone.before.92`, `ranges-alone.value.94`, `ranges-alone.weight.95`, `ranges-alone.alone.91`, `ranges-alone.after.92`, `ranges-alone.before.93`, `ranges-alone.value.95`, `ranges-alone.weight.96`, `ranges-alone.alone.92`, `ranges-alone.after.93`, `ranges-alone.before.94`, `ranges-alone.value.96`, `ranges-alone.weight.97`, `ranges-alone.alone.93`, `ranges-alone.after.94`, `ranges-alone.before.95`, `ranges-alone.value.97`, `ranges-alone.weight.98`, `ranges-alone.alone.94`, `ranges-alone.after.95`, `ranges-alone.before.96`, `ranges-alone.value.98`, `ranges-alone.weight.99`, `ranges-alone.alone.95`, `ranges-alone.after.96`, `ranges-alone.before.97`, `ranges-alone.value.99`, `ranges-alone.weight.100`, `ranges-alone.alone.96`, `ranges-alone.after.97`, `ranges-alone.before.98`, `ranges-alone.value.100`, `ranges-alone.weight.101`, `ranges-alone.alone.97`, `ranges-alone.after.98`, `ranges-alone.before.99`, `ranges-alone.value.101`, `ranges-alone.weight.102`, `ranges-alone.alone.98`, `ranges-alone.after.99`, `ranges-alone.before.100`, `ranges-alone.value.102`, `ranges-alone.weight.103`, `ranges-alone.alone.99`, `ranges-alone.after.100`, `ranges-alone.before.101`, `ranges-alone.value.103`, `ranges-alone.weight.104`, `ranges-alone.alone.100`, `ranges-alone.after.101`, `ranges-alone.before.102`, `ranges-alone.value.104`, `ranges-alone.weight.105`, `ranges-alone.alone.101`, `ranges-alone.after.102`, `ranges-alone.before.103`, `ranges-alone.value.105`, `ranges-alone.weight.106`, `ranges-alone.alone.102`, `ranges-alone.after.103`, `ranges-alone.before.104`, `ranges-alone.value.106`, `ranges-alone.weight.107`, `ranges-alone.alone.103`, `ranges-alone.after.104`, `ranges-alone.before.105`, `ranges-alone.value.107`, `ranges-alone.weight.108`, `ranges-alone.alone.104`, `ranges-alone.after.105`, `ranges-alone.before.106`, `ranges-alone.value.108`, `ranges-alone.weight.109`, `ranges-alone.alone.105`, `ranges-alone.after.106`, `ranges-alone.before.107`, `ranges-alone.value.109`, `ranges-alone.weight.110`, `ranges-alone.alone.106`, `ranges-alone.after.107`, `ranges-alone.before.108`, `ranges-alone.value.110`, `ranges-alone.weight.111`, `ranges-alone.alone.107`, `ranges-alone.after.108`, `ranges-alone.before.109`, `ranges-alone.value.111`, `ranges-alone.weight.112`, `ranges-alone.alone.108`, `ranges-alone.after.109`, `ranges-alone.before.110`, `ranges-alone.value.112`, `ranges-alone.weight.113`, `ranges-alone.alone.109`, `ranges-alone.after.110`, `ranges-alone.before.111`, `ranges-alone.value.113`, `ranges-alone.weight.114`, `ranges-alone.alone.110`, `ranges-alone.after.111`, `ranges-alone.before.112`, `ranges-alone.value.114`, `ranges-alone.weight.115`, `ranges-alone.alone.111`, `ranges-alone.after.112`, `ranges-alone.before.113`, `ranges-alone.value.115`, `ranges-alone.weight.116`, `ranges-alone.alone.112`, `ranges-alone.after.113`, `ranges-alone.before.114`, `ranges-alone.value.116`, `ranges-alone.weight.117`, `ranges-alone.alone.113`, `ranges-alone.after.114`, `ranges-alone.before.115`, `ranges-alone.value.117`, `ranges-alone.weight.118`, `ranges-alone.alone.114`, `ranges-alone.after.115`, `ranges-alone.before.116`, `ranges-alone.value.118`, `ranges-alone.weight.119`, `ranges-alone.alone.115`, `ranges-alone.after.116`, `ranges-alone.before.117`, `ranges-alone.value.119`, `ranges-alone.weight.120`, `ranges-alone.after.117`, `ranges-alone.before.118`, `ranges-alone.value.120`, `ranges-alone.weight.121`, `ranges-alone.alone.116`, `ranges-alone.after.118`, `ranges-alone.before.119`, `ranges-alone.value.121`, `ranges-alone.weight.122`, `ranges-alone.alone.117`, `ranges-alone.after.119`, `ranges-alone.before.120`, `ranges-alone.value.122`, `ranges-alone.weight.123`, `ranges-alone.alone.118`, `ranges-alone.after.120`, `ranges-alone.before.121`, `ranges-alone.value.123`, `ranges-alone.weight.124`, `ranges-alone.alone.119`, `ranges-alone.after.121`, `ranges-alone.before.122`, `ranges-alone.value.124`, `ranges-alone.weight.125`, `ranges-alone.alone.120`, `ranges-alone.after.122`, `ranges-alone.before.123`, `ranges-alone.value.125`, `ranges-alone.weight.126`, `ranges-alone.alone.121`, `ranges-alone.after.123`, `ranges-alone.before.124`, `ranges-alone.value.126`, `ranges-alone.weight.127`, `ranges-alone.alone.122`, `ranges-alone.after.124`, `ranges-alone.before.125`, `ranges-alone.value.127`, `ranges-alone.weight.128`, `ranges-alone.weights.1`, `ranges-alone.weights.2`, `ranges-alone.weights.3`, `ranges-alone.weights.4`, `ranges-alone.weights.5`, `ranges-alone.weights.6`, `ranges-alone.weights.7`, `ranges-alone.weights.8`, `ranges-alone.weights.9`, `ranges-alone.weights.10`, `ranges-alone.weights.11`, `ranges-alone.weights.12`, `ranges-alone.weights.13`, `ranges-alone.weights.14`, `ranges-alone.weights.15`, `ranges-alone.weights.16`, `ranges-alone.weights.17`, `ranges-alone.weights.18`, `ranges-alone.weights.19`, `ranges-alone.beyond-ascii.1`, `ranges-alone.beyond-ascii.2`, `ranges-alone.beyond-ascii.3`, `ranges-alone.beyond-ascii.4`, `ranges-alone.beyond-ascii.5`, `ranges-alone.beyond-ascii.6`, `ranges-alone.beyond-ascii.7`, `ranges-alone.beyond-ascii.8`, `ranges-alone.beyond-ascii.9`, `ranges-alone.beyond-ascii.10`, `ranges-alone.beyond-ascii.11`, `ranges-alone.beyond-ascii.12`, `ranges-alone.beyond-ascii.13`, `ranges-alone.beyond-ascii.14`, `ranges-alone.beyond-ascii.15`, `ranges-alone.beyond-ascii.16`, `ranges-alone.beyond-ascii.17`, `ranges-alone.beyond-ascii.18`, `ranges-alone.beyond-ascii.19`, `ranges-alone.beyond-ascii.20`, `ranges-alone.beyond-ascii.21`, `ranges-alone.beyond-ascii.22`, `ranges-alone.beyond-ascii.23`, `ranges-alone.beyond-ascii.24`, `ranges-alone.beyond-ascii.25`, `ranges-alone.beyond-ascii.26`, `ranges-alone.beyond-ascii.27`, `ranges-alone.beyond-ascii.28`, `ranges-alone.beyond-ascii.29`, `ranges-alone.beyond-ascii.30`, `ranges-alone.beyond-ascii.31`, `ranges-alone.beyond-ascii.32`, `ranges-alone.beyond-ascii.33`, `ranges-alone.beyond-ascii.34`, `ranges-alone.beyond-ascii.35`, `ranges-alone.beyond-ascii.36`, `ranges-alone.beyond-ascii.37`, `ranges-alone.beyond-ascii.38`, `ranges-alone.beyond-ascii.39`, `ranges-alone.beyond-ascii.40`, `ranges-alone.beyond-ascii.41`, `ranges-alone.beyond-ascii.42`, `ranges-alone.beyond-ascii.43`, `ranges-alone.beyond-ascii.44`, `ranges-alone.beyond-ascii.45`, `ranges-alone.beyond-ascii.46`, `ranges-alone.beyond-ascii.47`, `ranges-alone.beyond-ascii.48`, `ranges-alone.beyond-ascii.49`, `ranges-alone.beyond-ascii.50`, `ranges-alone.beyond-ascii.51`, `ranges-alone.beyond-ascii.52`, `ranges-alone.beyond-ascii.53`, `ranges-alone.beyond-ascii.54`, `ranges-alone.beyond-ascii.55`, `ranges-alone.beyond-ascii.56`, `ranges-alone.beyond-ascii.57`, `ranges-alone.beyond-ascii.58`, `ranges-alone.beyond-ascii.59`, `ranges-alone.beyond-ascii.60`, `ranges-alone.beyond-ascii.61`, `ranges-alone.beyond-ascii.62`, `ranges-alone.beyond-ascii.63`, `ranges-alone.beyond-ascii.64`, `ranges-alone.beyond-ascii.65`, `ranges-alone.beyond-ascii.66`, `ranges-alone.beyond-ascii.67`, `ranges-alone.beyond-ascii.68`, `ranges-alone.beyond-ascii.69`, `ranges-alone.beyond-ascii.70`, `ranges-alone.beyond-ascii.71`, `ranges-alone.beyond-ascii.72`, `ranges-alone.beyond-ascii.73`, `ranges-alone.beyond-ascii.74`, `ranges-alone.beyond-ascii.75`, `ranges-alone.beyond-ascii.76`, `ranges-alone.beyond-ascii.77`, `ranges-alone.beyond-ascii.78`, `ranges-alone.beyond-ascii.79`, `ranges-alone.beyond-ascii.80`, `ranges-alone.wide-names.1`, `ranges-alone.wide-names.2`, `ranges-alone.wide-names.3`, `ranges-alone.wide-names.4` |
| The list rule's answer for a text that is no field value, or whose `"` opens a quoted string that is never closed, is refused, or stands neither at an element's start nor after `=`: a `"` opens a quoted string wherever it stands, a `\` takes the character after it, and one never closed runs to the end | the Java pull request's choice 17, awaiting the owner's ruling; the owner ruled on 2026-12-22 that the list rule is public, and not its shape | `list-elements.alone.1`, `list-elements.first.1`, `list-elements.middle.1`, `list-elements.last.1`, `list-elements.between.1`, `list-elements.quoted.1`, `list-elements.escaped.1`, `list-elements.alone.2`, `list-elements.first.2`, `list-elements.middle.2`, `list-elements.last.2`, `list-elements.between.2`, `list-elements.quoted.2`, `list-elements.escaped.2`, `list-elements.alone.3`, `list-elements.first.3`, `list-elements.middle.3`, `list-elements.last.3`, `list-elements.between.3`, `list-elements.quoted.3`, `list-elements.escaped.3`, `list-elements.alone.4`, `list-elements.first.4`, `list-elements.middle.4`, `list-elements.last.4`, `list-elements.between.4`, `list-elements.quoted.4`, `list-elements.escaped.4`, `list-elements.alone.5`, `list-elements.first.5`, `list-elements.middle.5`, `list-elements.last.5`, `list-elements.between.5`, `list-elements.quoted.5`, `list-elements.escaped.5`, `list-elements.alone.6`, `list-elements.first.6`, `list-elements.middle.6`, `list-elements.last.6`, `list-elements.between.6`, `list-elements.quoted.6`, `list-elements.escaped.6`, `list-elements.alone.7`, `list-elements.first.7`, `list-elements.middle.7`, `list-elements.last.7`, `list-elements.between.7`, `list-elements.quoted.7`, `list-elements.escaped.7`, `list-elements.alone.8`, `list-elements.first.8`, `list-elements.middle.8`, `list-elements.last.8`, `list-elements.between.8`, `list-elements.quoted.8`, `list-elements.escaped.8`, `list-elements.alone.9`, `list-elements.first.9`, `list-elements.middle.9`, `list-elements.last.9`, `list-elements.between.9`, `list-elements.quoted.9`, `list-elements.escaped.9`, `list-elements.alone.10`, `list-elements.first.10`, `list-elements.last.10`, `list-elements.alone.11`, `list-elements.first.11`, `list-elements.middle.11`, `list-elements.last.11`, `list-elements.between.11`, `list-elements.quoted.11`, `list-elements.escaped.11`, `list-elements.alone.12`, `list-elements.first.12`, `list-elements.middle.12`, `list-elements.last.12`, `list-elements.between.12`, `list-elements.quoted.12`, `list-elements.escaped.12`, `list-elements.alone.13`, `list-elements.first.13`, `list-elements.middle.13`, `list-elements.last.13`, `list-elements.between.13`, `list-elements.quoted.13`, `list-elements.escaped.13`, `list-elements.alone.14`, `list-elements.first.14`, `list-elements.middle.14`, `list-elements.last.14`, `list-elements.between.14`, `list-elements.quoted.14`, `list-elements.escaped.14`, `list-elements.alone.15`, `list-elements.first.15`, `list-elements.middle.15`, `list-elements.last.15`, `list-elements.between.15`, `list-elements.quoted.15`, `list-elements.escaped.15`, `list-elements.alone.16`, `list-elements.first.16`, `list-elements.middle.16`, `list-elements.last.16`, `list-elements.between.16`, `list-elements.quoted.16`, `list-elements.escaped.16`, `list-elements.alone.17`, `list-elements.first.17`, `list-elements.middle.17`, `list-elements.last.17`, `list-elements.between.17`, `list-elements.quoted.17`, `list-elements.escaped.17`, `list-elements.alone.18`, `list-elements.first.18`, `list-elements.middle.18`, `list-elements.last.18`, `list-elements.between.18`, `list-elements.quoted.18`, `list-elements.escaped.18`, `list-elements.alone.19`, `list-elements.first.19`, `list-elements.middle.19`, `list-elements.last.19`, `list-elements.between.19`, `list-elements.quoted.19`, `list-elements.escaped.19`, `list-elements.alone.20`, `list-elements.first.20`, `list-elements.middle.20`, `list-elements.last.20`, `list-elements.between.20`, `list-elements.quoted.20`, `list-elements.escaped.20`, `list-elements.alone.21`, `list-elements.first.21`, `list-elements.middle.21`, `list-elements.last.21`, `list-elements.between.21`, `list-elements.quoted.21`, `list-elements.escaped.21`, `list-elements.alone.22`, `list-elements.first.22`, `list-elements.middle.22`, `list-elements.last.22`, `list-elements.between.22`, `list-elements.quoted.22`, `list-elements.escaped.22`, `list-elements.alone.23`, `list-elements.first.23`, `list-elements.middle.23`, `list-elements.last.23`, `list-elements.between.23`, `list-elements.quoted.23`, `list-elements.escaped.23`, `list-elements.alone.24`, `list-elements.first.24`, `list-elements.middle.24`, `list-elements.last.24`, `list-elements.between.24`, `list-elements.quoted.24`, `list-elements.escaped.24`, `list-elements.alone.25`, `list-elements.first.25`, `list-elements.middle.25`, `list-elements.last.25`, `list-elements.between.25`, `list-elements.quoted.25`, `list-elements.escaped.25`, `list-elements.alone.26`, `list-elements.first.26`, `list-elements.middle.26`, `list-elements.last.26`, `list-elements.between.26`, `list-elements.quoted.26`, `list-elements.escaped.26`, `list-elements.alone.27`, `list-elements.first.27`, `list-elements.middle.27`, `list-elements.last.27`, `list-elements.between.27`, `list-elements.quoted.27`, `list-elements.escaped.27`, `list-elements.alone.28`, `list-elements.first.28`, `list-elements.middle.28`, `list-elements.last.28`, `list-elements.between.28`, `list-elements.quoted.28`, `list-elements.escaped.28`, `list-elements.alone.29`, `list-elements.first.29`, `list-elements.middle.29`, `list-elements.last.29`, `list-elements.between.29`, `list-elements.quoted.29`, `list-elements.escaped.29`, `list-elements.alone.30`, `list-elements.first.30`, `list-elements.middle.30`, `list-elements.last.30`, `list-elements.between.30`, `list-elements.quoted.30`, `list-elements.escaped.30`, `list-elements.alone.31`, `list-elements.first.31`, `list-elements.middle.31`, `list-elements.last.31`, `list-elements.between.31`, `list-elements.quoted.31`, `list-elements.escaped.31`, `list-elements.alone.32`, `list-elements.first.32`, `list-elements.middle.32`, `list-elements.last.32`, `list-elements.between.32`, `list-elements.quoted.32`, `list-elements.escaped.32`, `list-elements.alone.33`, `list-elements.first.33`, `list-elements.last.33`, `list-elements.alone.35`, `list-elements.first.35`, `list-elements.middle.35`, `list-elements.last.35`, `list-elements.between.35`, `list-elements.quoted.35`, `list-elements.quoted.93`, `list-elements.alone.127`, `list-elements.first.128`, `list-elements.middle.128`, `list-elements.last.128`, `list-elements.between.128`, `list-elements.quoted.128`, `list-elements.escaped.128`, `list-elements.ends.3`, `list-elements.ends.4`, `list-elements.ends.5`, `list-elements.ends.6`, `list-elements.ends.7`, `list-elements.ends.8`, `list-elements.ends.9`, `list-elements.ends.10`, `list-elements.ends.11`, `list-elements.ends.12`, `list-elements.ends.13`, `list-elements.ends.14`, `list-elements.ends.15`, `list-elements.ends.16`, `list-elements.ends.17`, `list-elements.ends.18`, `list-elements.ends.19`, `list-elements.ends.20`, `list-elements.ends.21`, `list-elements.ends.22`, `list-elements.ends.23`, `list-elements.ends.24`, `list-elements.ends.25`, `list-elements.ends.26`, `list-elements.ends.27`, `list-elements.ends.28`, `list-elements.ends.29`, `list-elements.ends.30`, `list-elements.ends.31`, `list-elements.ends.32`, `list-elements.ends.33`, `list-elements.ends.34`, `list-elements.ends.35`, `list-elements.ends.36`, `list-elements.ends.37`, `list-elements.ends.38`, `list-elements.ends.39`, `list-elements.ends.40`, `list-elements.ends.41`, `list-elements.ends.42`, `list-elements.ends.43`, `list-elements.ends.44`, `list-elements.ends.45`, `list-elements.ends.46`, `list-elements.ends.47`, `list-elements.ends.48`, `list-elements.ends.49`, `list-elements.ends.50`, `list-elements.ends.51`, `list-elements.ends.52`, `list-elements.ends.53`, `list-elements.ends.54`, `list-elements.ends.55`, `list-elements.ends.56`, `list-elements.ends.57`, `list-elements.ends.58`, `list-elements.ends.59`, `list-elements.ends.60`, `list-elements.ends.61`, `list-elements.ends.62`, `list-elements.ends.63`, `list-elements.ends.64`, `list-elements.ends.65`, `list-elements.ends.66`, `list-elements.ends.67`, `list-elements.ends.68`, `list-elements.ends.69`, `list-elements.ends.70`, `list-elements.ends.71`, `list-elements.ends.72`, `list-elements.ends.73`, `list-elements.ends.74`, `list-elements.ends.75`, `list-elements.ends.76`, `list-elements.ends.77`, `list-elements.ends.78`, `list-elements.ends.79`, `list-elements.ends.80`, `list-elements.ends.81`, `list-elements.ends.82`, `list-elements.ends.83`, `list-elements.ends.84`, `list-elements.ends.85`, `list-elements.ends.86`, `list-elements.ends.87`, `list-elements.ends.88`, `list-elements.ends.89`, `list-elements.ends.90`, `list-elements.ends.91`, `list-elements.ends.92`, `list-elements.ends.93`, `list-elements.ends.94`, `list-elements.ends.95`, `list-elements.ends.96`, `list-elements.ends.97`, `list-elements.ends.98`, `list-elements.ends.99`, `list-elements.ends.100`, `list-elements.ends.101`, `list-elements.ends.102`, `list-elements.ends.103`, `list-elements.ends.104`, `list-elements.ends.105`, `list-elements.ends.106`, `list-elements.ends.107`, `list-elements.ends.108`, `list-elements.ends.109`, `list-elements.ends.110`, `list-elements.ends.111`, `list-elements.ends.112`, `list-elements.ends.113`, `list-elements.ends.114`, `list-elements.ends.115`, `list-elements.ends.116`, `list-elements.ends.117`, `list-elements.ends.118`, `list-elements.ends.119`, `list-elements.ends.120`, `list-elements.ends.121`, `list-elements.ends.122`, `list-elements.ends.123`, `list-elements.ends.124`, `list-elements.ends.125`, `list-elements.ends.126`, `list-elements.ends.127`, `list-elements.empty.7`, `list-elements.empty.8`, `list-elements.quoted.133`, `list-elements.quoted.139`, `list-elements.quoted.140`, `list-elements.quoted.141`, `list-elements.quoted.142`, `list-elements.quoted.145`, `list-elements.quoted.146`, `list-elements.quoted.147`, `list-elements.quoted.148`, `list-elements.quoted.149`, `list-elements.quoted.150`, `list-elements.quoted.151`, `list-elements.quoted.152`, `list-elements.quoted.153`, `list-elements.quoted.154`, `list-elements.quoted.155`, `list-elements.quoted.156`, `list-elements.quoted.157`, `list-elements.quoted.158`, `list-elements.quoted.159`, `list-elements.quoted.160`, `list-elements.controls.1`, `list-elements.controls.2`, `list-elements.controls.3`, `list-elements.controls.4`, `list-elements.controls.5`, `list-elements.controls.6`, `list-elements.controls.7`, `list-elements.controls.8`, `list-elements.controls.9`, `list-elements.beyond-ascii.1`, `list-elements.beyond-ascii.2`, `list-elements.beyond-ascii.3`, `list-elements.beyond-ascii.4`, `list-elements.beyond-ascii.5`, `list-elements.beyond-ascii.6`, `list-elements.beyond-ascii.7`, `list-elements.beyond-ascii.8`, `list-elements.beyond-ascii.9`, `list-elements.beyond-ascii.10`, `list-elements.beyond-ascii.11`, `list-elements.beyond-ascii.12`, `list-elements.beyond-ascii.13`, `list-elements.beyond-ascii.14`, `list-elements.beyond-ascii.15`, `list-elements.beyond-ascii.16`, `list-elements.beyond-ascii.17`, `list-elements.beyond-ascii.18`, `list-elements.beyond-ascii.19`, `list-elements.beyond-ascii.20`, `list-elements.beyond-ascii.21`, `list-elements.beyond-ascii.22`, `list-elements.beyond-ascii.23`, `list-elements.beyond-ascii.24`, `list-elements.beyond-ascii.25`, `list-elements.beyond-ascii.26`, `list-elements.beyond-ascii.27`, `list-elements.beyond-ascii.28`, `list-elements.beyond-ascii.29`, `list-elements.beyond-ascii.30`, `list-elements.beyond-ascii.31`, `list-elements.beyond-ascii.32`, `list-elements.beyond-ascii.33`, `list-elements.beyond-ascii.34`, `list-elements.beyond-ascii.35`, `list-elements.beyond-ascii.36`, `list-elements.beyond-ascii.37`, `list-elements.beyond-ascii.38`, `list-elements.beyond-ascii.39`, `list-elements.beyond-ascii.40`, `list-elements.beyond-ascii.41`, `list-elements.beyond-ascii.42`, `list-elements.beyond-ascii.43`, `list-elements.beyond-ascii.44`, `list-elements.beyond-ascii.45`, `list-elements.beyond-ascii.46`, `list-elements.beyond-ascii.47`, `list-elements.beyond-ascii.48`, `list-elements.beyond-ascii.49`, `list-elements.beyond-ascii.50`, `list-elements.beyond-ascii.51`, `list-elements.beyond-ascii.52`, `list-elements.beyond-ascii.53`, `list-elements.beyond-ascii.54`, `list-elements.beyond-ascii.55`, `list-elements.beyond-ascii.56`, `list-elements.beyond-ascii.57`, `list-elements.beyond-ascii.58`, `list-elements.beyond-ascii.59`, `list-elements.beyond-ascii.60`, `list-elements.beyond-ascii.61`, `list-elements.beyond-ascii.62`, `list-elements.beyond-ascii.63`, `list-elements.beyond-ascii.64`, `list-elements.beyond-ascii.65`, `list-elements.beyond-ascii.66`, `list-elements.beyond-ascii.67`, `list-elements.beyond-ascii.68`, `list-elements.beyond-ascii.69`, `list-elements.beyond-ascii.70`, `list-elements.beyond-ascii.71`, `list-elements.beyond-ascii.72`, `list-elements.beyond-ascii.73`, `list-elements.beyond-ascii.74`, `list-elements.beyond-ascii.75`, `list-elements.beyond-ascii.76`, `list-elements.beyond-ascii.77`, `list-elements.beyond-ascii.78`, `list-elements.beyond-ascii.79`, `list-elements.beyond-ascii.80`, `list-elements.beyond-ascii.81`, `list-elements.beyond-ascii.82`, `list-elements.beyond-ascii.83`, `list-elements.beyond-ascii.84`, `list-elements.beyond-ascii.85`, `list-elements.beyond-ascii.86`, `list-elements.beyond-ascii.87`, `list-elements.beyond-ascii.88`, `list-elements.beyond-ascii.89`, `list-elements.beyond-ascii.90`, `list-elements.beyond-ascii.91`, `list-elements.beyond-ascii.92`, `list-elements.beyond-ascii.93`, `list-elements.beyond-ascii.94`, `list-elements.beyond-ascii.95`, `list-elements.beyond-bmp.1`, `list-elements.beyond-bmp.2`, `list-elements.beyond-bmp.3`, `list-elements.beyond-bmp.4`, `list-elements.beyond-bmp.5`, `list-elements.beyond-bmp.6`, `accept-lists.element.35`, `accept-lists.quotes.4`, `accept-lists.quotes.5`, `accept-sampled.drawn.42`, `accept-sampled.drawn.62`, `accept-sampled.drawn.117`, `accept-sampled.drawn.141`, `accept-sampled.drawn.173`, `accept-sampled.drawn.177`, `accept-sampled.drawn.206`, `accept-sampled.drawn.212` |
| Two ranges alike, of one type, subtype and parameters, are both kept, in the field's order; the other way keeps the first | this README; RFC 9110 reads a list's elements and says nothing of two alike | `accept-lists.weights.2`, `accept-lists.weights.5` |

## The tools

They are in [`../tools/`](../tools/) and need Python 3.11 or later and nothing else.

```bash
python3 conformance/tools/write_cases.py        # writes the families
python3 conformance/tools/write_cases.py --check
python3 conformance/tools/check.py              # the contract, the formats, this table, the writer
python3 conformance/tools/check.py --cases DIR  # another directory, without the writer
python3 conformance/tools/ltr8cases.py plant --kind answer --out DIR  # a copy with wrong answers
python3 conformance/tools/ltr8cases.py plant --kind layout --out DIR  # a copy with breaches
python3 conformance/tools/ltr8cases.py plant --kind write --out DIR   # a copy with faults of writes
ruff check conformance/tools           # the lint, by tools/ruff.toml; it needs ruff
ruff format --check conformance/tools  # the layout, by the same
```

`fields.py` writes the field grammar's families, and `accept.py` `Accept`'s, which
`write_cases.py` writes beside the media type's. `ltr8cases.py` and `ruff.toml` are
ltr8-io-standards' shared code, copied byte for byte; they are changed there and synced. A new case
goes at the end of its group in `write_cases.py`, `fields.py` or `accept.py`, so that no id moves; a
new family is a new file here, written by the tool, with its row in the table above.
