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
| Rust | `lone_surrogates`: its text is UTF-8 or bytes, and neither holds one |

The Python and the Go are not written, and declare nothing yet.

## Ones that change an answer

None.

## Ones that change no answer

- **What a text is differs, and with it what an index counts.** The Java reads a `CharSequence` and
  the TypeScript a string, and an index counts UTF-16 units. The Rust has one read of a text and of
  octets, and counts bytes: it is the one port written that reads octets, and so the one that asks
  the cases of `octets`. The number is the same in each where every character before the index is
  ASCII. It parts for `MEDIA_RANGE` alone, since a `*` that is the subtype is looked for before the
  characters of the type are judged: `é/*` is refused at 2 by the Java and the TypeScript, and at 3
  by the Rust.
- **A refusal by an option holds the media type in the Java and the TypeScript, and not in the
  Rust.** The text is a media type and an option refuses it, and the two hand it over, as
  `mediaType()` and `error.mediaType`, so that a caller who takes it after all reads no text again.
  A refusal in the Rust holds nothing of the text, so that it can be logged. A caller there reads
  the text with no option on the media type, and asks `parser.violation(&media_type)` which option
  it breaks. Each names the same option, and the suite asks for no media type of a refusal.
- **The message of a refusal quotes the text in the Java and the TypeScript**, or the media type
  that an option refuses, shortened and with its controls escaped. The Rust's says what is wrong and
  where, and quotes nothing.
- **A refusal with no index says so as each host does.** It is -1 in the Java, absent in the
  TypeScript, and `None` in the Rust.
- **A part of a larger text is read as each language reads one.** The Java takes `from` and `to`,
  and an index counts from the start of the whole text. The Rust takes a slice, whose start an index
  counts from. The TypeScript has no read of a part.
- **Some entry points are not in every port**, and no answer of the suite needs one.
  - A read that answers nothing where it refuses: the Java and the TypeScript have one, and the Rust
    answers a `Result`.
  - What a parser was made of: the Rust has no name for it.
  - Every way options admit nothing, as data: the TypeScript alone has it. The message of the Java's
    exception and of the Rust's `BuildError` says one.
  - A media type made of its parts in a text, a read that hands those to a function, and a value
    held for each of a fixed set: the Java alone has them.
