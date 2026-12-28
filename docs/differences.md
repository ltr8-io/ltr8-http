# Where the ports differ on purpose

A difference between two ports is a defect in one of them unless it is listed here. An entry says
what differs, why, and whether it changes an answer: one that does has a rule in the conformance
suite, named in the entry, so that the suite expects it and nothing else.

None of them changes an answer.

## Capability declarations

A port declares each capability of the suite it lacks, and its reader skips exactly the cases a
declaration marks ([`conformance/cases/README.md`](../conformance/cases/README.md),
Capabilities).

| Port | Declares it lacks |
| --- | --- |
| Java | `octets`: every read takes a `CharSequence`, and none takes octets |
| TypeScript | `octets`: every read takes a `string`, and none takes octets |
| Python | `octets`: every read takes a `str`, and none takes octets |
| Go | `lone_surrogates`: its text is a `string` of bytes, which holds none |
| Rust | `lone_surrogates`: its text is UTF-8 or bytes, and neither holds one |

Each row is of the port at the commit of the suite it pins. The Java's pin, on its `main`, not
released, holds the suite at version 3 of the case format, and its reader reads that version alone.
So does the TypeScript's, on its `main`, not released, at `6bddb41`, since
ltr8-io/ltr8-http-typescript#22: it declares `octets` alone, its row above, and skips the 471 cases
it marks. Every other pin holds the suite at version 2, and no other port's reader reads version 3
yet. At version 3 these change:

- A port whose write takes no options declares `write_options`, and skips the 380 `value` cases that
  hold one. A port whose write's refusal carries no reason or constraint as data declares
  `write_reasons`, and one whose refusal for a length carries no count declares `count`; these two
  skip no case. The writes of 1.0.0 are each port's write of a media type: they take no option,
  refuse nothing and are held to no length, and none writes a media range, an `Accept` or a value as
  a token or quoted. Each port's format is to come but the Java's, the TypeScript's and the
  Python's.
- The Java's `main`, not released, has `MediaTypeFormat` and `AcceptFormat`, whose writes take
  their options and whose refusals carry the constraint as data, and `FieldGrammar`, whose writer's
  refusal carries `QUOTED_CHARACTER` as data, so it lacks neither `write_options` nor
  `write_reasons`. Its `MediaTypeConstraintException` and `AcceptConstraintException` carry the
  count, as `count()`, and its refusal functions are handed it, so it lacks no `count` either.
- The TypeScript's `main`, not released, has `mediaTypeFormat` and `acceptFormat`, whose writes
  take their options and whose refusals carry the constraint as data, and `tokenOrQuotedString`,
  whose refusal carries `QUOTED_CHARACTER` as data. Its `MediaTypeConstraintError` and
  `AcceptConstraintError` carry the count, as `count`, and its refusal functions are handed it. So
  it lacks neither `write_options`, `write_reasons` nor `count`, and declares none of them.
- The Python's `main`, not released, has `MediaTypeFormat` and `AcceptFormat`, whose writes take
  their options and whose refusals carry the constraint as data, and `token_or_quoted_string`,
  whose `FieldSyntaxError` carries `QUOTED_CHARACTER` as data. Its `MediaTypeConstraintError` and
  `AcceptConstraintError` carry the count, as `count`, and its refusal objects are handed it. So it
  lacks neither `write_options`, `write_reasons` nor `count`. Its pin holds the suite at version 2.
- The writes of 1.0.0 are not limited, in any port. A reader at version 3 expects the write of a
  value read refused where its canonical text breaks the case's own bound, and the README lists the
  13 accepted cases of this suite where it does (The spellings out of bounds); the Java's, the
  TypeScript's and the Python's formats refuse them.

A port that moves its pin to version 3 states its declarations here.

## Ones that change an answer

None.

## Ones that change no answer

- **What a text is differs, and with it what an index counts.** The Java reads a `CharSequence` and
  the TypeScript a string, and an index counts UTF-16 units. The Python reads a `str`, and an index
  counts code points. The Go and the Rust have one read of a text and of octets, and count bytes:
  they are the ports written that read octets, and so the ones that ask the cases of `octets`. The
  number is the same in each where every character before the index is ASCII. It parts for
  `MEDIA_RANGE` alone, since a `*` that is the subtype is looked for before the characters of the
  type are judged: `é/*` is refused at 2 by the Java, the TypeScript and the Python, and at 3 by the
  Go and the Rust. A character beyond U+FFFF there is one code point, two UTF-16 units and four
  bytes.
- **An index of the field grammar counts what the port's text counts.** The suite counts code
  points, and the Java's `FieldGrammar` and the TypeScript's field grammar UTF-16 units, as their
  media type does, and their readers convert them. No refusal's index parts: a character beyond
  ASCII is refused where it is met, so none stands before the character refused. The index that
  `token-start` and `ows-start` answer may follow one: `token-start` of U+1D400 and then `ab` is 1
  in the suite and 2 in the Java and the TypeScript. The Python's field grammar, on its `main`, not
  released, counts code points, as the suite does. The Go's and the Rust's are to come.
- **An index of `Accept` and of the list rule counts what the port's text counts**, in the same way.
  The Java's and the TypeScript's `Accept`, `MediaRange` and list questions count UTF-16 units, and
  their readers convert them. No refusal's index parts, since a range holds nothing beyond ASCII
  before the character refused. The bounds `list-elements` answers may follow one: the element after
  U+1F600 and a comma begins at 2 in the suite and at 3 in the Java and the TypeScript. The Python's
  `Accept`, `MediaRange` and list questions, on its `main`, not released, count code points, as the
  suite does. The Go's and the Rust's are to come.
- **A refusal by an option holds no media type, in any port.** The rule of every ltr8 library is
  that a refusal holds nothing of the text (the contract's Judging a case), so that it can be
  logged. A caller reads the text with no option on the media type, and asks which option it breaks:
  of 1.0.0, `parser.violation(mediaType)` in the Java and the TypeScript,
  `parser.violation(media_type)`, `parser.Violation(mediaType)` and `parser.violation(&media_type)`.
  Each names the same option, and the suite asks for no media type of a refusal. The Java's, the
  TypeScript's and the Python's `main` have no `violation`: a write of the media type by a format
  with the options refuses for the option it breaks, as the suite's `value` cases state, and
  `isWritable`, in the Python `is_writable`, answers whether it would.
- **A write by parts given parts that are not the text's is the caller's fault**, and no case states
  it (`conformance/cases/README.md`, A value written). The Java's write by parts, on its `main`,
  throws an `IllegalArgumentException`, after it has judged the length. The TypeScript's
  `writeParts`, on its `main`, throws a `RangeError`, after it has judged the length, and
  `isWritableParts` answers `false`. The Python's `write_value`, on its `main`, raises a
  `ValueError`, after it has judged the length, and `is_writable_value` answers `False`. A write by
  parts of the Go or the Rust is to come.
- **A value outside the suite's shape is each port's own.** The suite states a value of the shape a
  read gives, and a port makes its own value of it. What a write answers of a value no read gives is
  the port's. The Java's `MediaType.of` judges again the parts of a text it is given and throws an
  `IllegalArgumentException` where a read would not find them, and its `MediaRange` and `Accept` are
  made by a read alone, so its writes are given no value outside the shape. The TypeScript's writes,
  on its `main`, take any object of a media type's, a media range's or an `Accept`'s shape and
  grammar, as its reads make one, read once into a copy. One outside it is a `TypeError`, held by
  its own tests: a name in upper case, parameters out of order or repeated, a value a quoted string
  cannot hold, a `charset` value in upper case, a range's `*` type before a subtype that is no `*`,
  a parameter `q`, a weight that is no integer from 0 to 1,000. A field beyond the shape, such as
  `suffix`, is not read. The Python's `MediaType`, `MediaRange` and `Accept`, on its `main`, not
  released, are made by a read alone, and a call of the class is a `TypeError`, so its writes are
  given no value outside the shape: a write is a `TypeError` of an object of another type, told by
  its own type and not by its `__class__`. The Go's and the Rust's formats are to come.
- **A refusal with no index says so as each host does.** It is -1 in the Java and the Go, absent in
  the TypeScript, and `None` in the Python and the Rust. On the TypeScript's `main`, not released,
  it is handed as `undefined` to a caller's refusal, the media type's `NO_SLASH` the one such
  refusal.
- **A part of a larger text is read as each language reads one.** The Java takes `from` and `to`,
  and the Python `pos` and `endpos`, and an index counts from the start of the whole text. The Go
  and the Rust take a slice, whose start an index counts from. The TypeScript's 1.0.0 has no read
  of a part. Its `main`, not released, takes `from` and `to`, as the Java does, and an index counts
  from the start of the whole text.
- **Some entry points are not in every port**, and no answer of the suite needs one.
  - A read that answers nothing where it refuses, and one that answers whether: the Java, the
    TypeScript and the Python have them, the Python as `try_parse` and `is_valid` in 1.0.0, and as
    `try_read` and `is_valid` of a format on its `main`, not released. The Go answers an `error` and
    has `Valid`, and the Rust answers a `Result` and has `is_valid`.
  - What a parser was made of: the Go and the Rust have no name for it.
  - Every way options admit nothing, as data: the TypeScript alone has it. The message of the Java's
    exception, of the Python's `ValueError`, of the Go's `error` and of the Rust's `BuildError` says
    one.
  - A media type made of its parts in a text, and a value held for each of a fixed set: the Java
    alone has them. A read that hands those parts to a function: the Java, the TypeScript's `main`,
    not released, as `readValue`, and the Python's `main`, not released, as `read_value`.
  - A media type as text to an encoder and from a decoder: the Go alone has it, as `MarshalText` and
    `UnmarshalText`, which reads to the default length.
- **Equality in the Go is `Equal`.** A `MediaType` holds a slice, so `==` on two does not compile,
  and the zero `MediaType`, which no read gives, is the value beside an error. The Java has
  `equals`, the TypeScript `mediaTypesEqual`, the Python `==` with `hash`, and the Rust `Eq`, each
  of the media type whatever its spelling.
- **Two parsers are equal by what each port says of them.** The Python's parsers of 1.0.0 are equal
  where their options are once resolved, as a parser holds them: the names in lower case, without a
  repeat, in order, and each unset option at its value. Its formats, on its `main`, not released,
  are equal where their options, so resolved, and their refusals are equal, the names held as a
  `frozenset`; an object of another type is equal to none, whatever its `__class__` says. The Rust's
  are equal where they were made of the same options, a list being the same names in the same order
  and case, and one given the default `max_length` is not equal to one with none. The Java's
  `MediaTypeParser`, the TypeScript's parser, and their formats on their `main`, not released, have
  no equality but that of the object itself. The Go's `MediaTypeParser` holds maps, so `==` on two
  does not compile, and it has no `Equal`. No answer of the suite asks whether two parsers are
  equal.
