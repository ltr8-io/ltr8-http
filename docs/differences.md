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
  points, and the Java's `FieldGrammar` UTF-16 units, as its media type does, and its reader
  converts them. No refusal's index parts: a character beyond ASCII is refused where it is met, so
  none stands before the character refused. The index that `token-start` and `ows-start` answer
  may follow one: `token-start` of U+1D400 and then `ab` is 1 in the suite and 2 in the Java. The
  other ports' field grammar is to come.
- **An index of `Accept` and of the list rule counts what the port's text counts**, in the same
  way. The Java's `Accept`, `MediaRange` and list questions count UTF-16 units, and its reader
  converts them. No refusal's index parts, since a range holds nothing beyond ASCII before the
  character refused. The bounds `list-elements` answers may follow one: the element after U+1F600
  and a comma begins at 2 in the suite and at 3 in the Java. The other ports' `Accept` is to come.
- **A refusal by an option holds no media type, in any port.** The rule of every ltr8 library is
  that a refusal holds nothing of the text (the contract's Judging a case), so that it can be
  logged. A caller reads the text with no option on the media type, and asks
  `parser.violation(mediaType)`, `parser.violation(media_type)`, `parser.Violation(mediaType)` or
  `parser.violation(&media_type)` which option it breaks. Each names the same option, and the suite
  asks for no media type of a refusal.
- **A refusal with no index says so as each host does.** It is -1 in the Java and the Go, absent in
  the TypeScript, and `None` in the Python and the Rust.
- **A part of a larger text is read as each language reads one.** The Java takes `from` and `to`,
  and the Python `pos` and `endpos`, and an index counts from the start of the whole text. The Go
  and the Rust take a slice, whose start an index counts from. The TypeScript has no read of a part.
- **Some entry points are not in every port**, and no answer of the suite needs one.
  - A read that answers nothing where it refuses, and one that answers whether: the Java, the
    TypeScript and the Python have them, the Python as `try_parse` and `is_valid`. The Go answers an
    `error` and has `Valid`, and the Rust answers a `Result` and has `is_valid`.
  - What a parser was made of: the Go and the Rust have no name for it.
  - Every way options admit nothing, as data: the TypeScript alone has it. The message of the Java's
    exception, of the Python's `ValueError`, of the Go's `error` and of the Rust's `BuildError` says
    one.
  - A media type made of its parts in a text, a read that hands those to a function, and a value
    held for each of a fixed set: the Java alone has them.
  - A media type as text to an encoder and from a decoder: the Go alone has it, as `MarshalText` and
    `UnmarshalText`, which reads to the default length.
- **Equality in the Go is `Equal`.** A `MediaType` holds a slice, so `==` on two does not compile,
  and the zero `MediaType`, which no read gives, is the value beside an error. The Java has
  `equals`, the TypeScript `mediaTypesEqual`, the Python `==` with `hash`, and the Rust `Eq`, each
  of the media type whatever its spelling.
- **Two parsers are equal by what each port says of them.** The Python's are equal where their
  options are once resolved, as a parser holds them: the names in lower case, without a repeat, in
  order, and each unset option at its value. The Rust's are equal where they were made of the same
  options, a list being the same names in the same order and case, and one given the default
  `max_length` is not equal to one with none. The Java's `MediaTypeParser` and the TypeScript's
  parser have no equality but that of the object itself. The Go's `MediaTypeParser` holds maps, so
  `==` on two does not compile, and it has no `Equal`. No answer of the suite asks whether two
  parsers are equal.
