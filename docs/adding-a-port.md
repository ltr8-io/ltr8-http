# Adding a port

A port is the library in another language: the same questions, answered in that language's idiom.

A new port is written from this repository: the contract,
[`conformance/cases/README.md`](../conformance/cases/README.md), the cases beside it,
[`surface.md`](surface.md) and [`differences.md`](differences.md). No port is the reference, and no
answer is taken from another port's code. A question that these do not answer is an issue here, and
is answered here for every port.

## Before any code

1. **An issue here, labelled `new port`.**
2. **What does the platform give?** List what the language's standard library already does with a
   media type, and with a field's grammar: a token, a quoted string, a field value. Where it has an
   immutable type that holds every media type with nothing lost, that type is the port's value;
   where it has none, the port defines its own. List also where the platform's own parsers read text
   that RFC 9110 and RFC 6838 refuse, refuse what they admit, or write another spelling: the port
   answers those questions itself. What [`surface.md`](surface.md) says of Python and Go was run,
   and is to be run again at the versions the port admits. It is the port's first design decision
   and goes in its `CLAUDE.md`.
3. **How it refuses.** A read refuses with a typed error that carries a stable reason, and an index
   but for `NO_SLASH`, or the option broken. A language that raises has a typed exception, and one
   that does not returns the error: a `Result` in Rust, an `error` in Go. The reason, the index and
   the option are the contract between ports; the message is the port's own. Beside that read a port
   may have one that answers nothing where it refuses, and one that answers a boolean. The field
   grammar refuses with a typed error of its own, of no base, which carries a reason and an index
   ([`surface.md`](surface.md), The field grammar). `Accept` and a media range read alone refuse
   with a reason and an index, `NO_SLASH` among them, or the option broken
   ([`surface.md`](surface.md), Accept).
4. **What a text is**, and what an index counts: characters, code units or octets. A character
   beyond ASCII may stand before a `*` that is refused, before the index that `token-start` and
   `ows-start` answer, and before an element of a list, so the units part, and the port's reader
   converts its own to the cases'. An option's length is code points in every port, and so is a
   name's, whatever an index counts.
5. **The names**, in the language's idiom, as a column of [`surface.md`](surface.md). The
   questions are fixed; a method, a function, a builder or a record is the language's choice. A port
   need not have an entry point for every row, and an empty cell says that it has none. A column
   marked as a proposal is a start and not a ruling: the port changes it here where the language
   asks for another name.
6. **What it will not have**, and why, as entries of [`differences.md`](differences.md).

## The repository

`ltr8-io/ltr8-http-<language>`, its directory beside the others, with:

- a `CLAUDE.md` of its own: its build, the checks before a pull request, its conventions, its
  invariants each with the test that holds it, and its release steps. It says the port is managed
  from here. A worker on the port reads that and not this repository's.
- runtime dependencies of the ltr8 family alone: another ltr8 library, and nothing outside the
  family.
- a `README.md` with the siblings' sections, Issues and contributions and the Licence's copyright
  line among them, and a `CONTRIBUTING.md` that points here.
- the `LICENSE` every ltr8 repository carries, and a `NOTICE`.
- a `CHANGELOG.md`, of what each version changed for its users. It names no version until the owner
  has agreed one.
- CI on the oldest runtime the package admits and on the newest released line.

The repository is created with the siblings' settings, on the owner's word: public, Apache-2.0,
issues off, the creation of pull requests restricted to collaborators, and `main` protected so
that it takes only a pull request whose checks passed. Its package's issues URL is this
repository's.

## Joining the suite

The port has a test that reads every case of [`conformance/cases/`](../conformance/cases/) and asks
it of the library, its reader. [`conformance/cases/README.md`](../conformance/cases/README.md) is
all that its author needs.

- It reads the suite at a commit of this repository, pinned by its full SHA in the port. A script of
  the port fetches it, in CI as on a desk. A suite that was not fetched fails the test.
- It reads the version of the case format that the README's line states, 3, and refuses a suite of
  another version.
- It skips no case but those of a capability the port declares it lacks. The declaration is a row of
  [`differences.md`](differences.md), Capability declarations. `write_options` skips the `value`
  cases that hold an option, since no option is a writer's. `write_reasons` and `count` skip
  nothing: a port that declares `write_reasons` holds every refused write to the verdict alone,
  comparing no reason, constraint or kind, and one that declares `count` compares no count.
- It asks every write a case states, through every write of the format made with the case's
  options: of `media-type`, `media-range` and `accept`, the write of the value read beside
  `accepted` and of each `value`, by every host type and write by parts the port has; and of
  `token-or-quoted-string`, of each `value`. It asks the writes the contract's rules ask of other
  cases too: the write of a text of every `input` where the port has one, the write again of the
  value of a media type refused for `types` or `suffixes`, and the refused write
  of each spelling out of bounds that the README lists.
- It makes its port's value from a `value` as the README's A value written says, and asks no write
  of a host value outside the shape: what the port does with one is its own.
- A wrong answer planted in a copy of the cases is shown to fail it. `ltr8cases.py plant --kind
  answer` makes the copy, and the README's section The tools has the command.
- Its own tests prove each comparison it makes, by a planted wrong answer of each kind in place of
  the port's, which it fails: the verdict, the reason, the index, the constraint, the kind of the
  refusal, the count, the bound where the port's refusal carries one, the value read, the text
  written, the check of a write, and a refused write that appends to its sink (the README, A
  reader's own tests). A comparison that no planted answer fails compares nothing.
- The library's own refusal for a length carries its count beside its bound, in code points of the
  text read or of the text the write would have written ([`surface.md`](surface.md)). A port whose
  refusal does not carry it yet declares `count`, and its reader compares no count.
- The port's own tests hold what no case states:
  - a value that a caller cannot change: the parameters given out, and the list given to an option
    and changed after;
  - two media types that are equal have one hash, where the language has one, and one text;
  - a name of 126 letters and a character beyond ASCII, of a read that takes octets as of one that
    takes a text;
  - an option of a wrong type, where the language lets a caller write it, a text given for a list of
    names among them;
  - a read of a range of a larger text, where the port has one: what stands before and after the
    range changes no answer, the length is the range's, and an index counts from the start that
    `surface.md` says. A run of the field grammar stops at the range's ends, though a `tchar` or a
    space stands beyond them, and so does a walk of a list, though a comma stands beyond them;
  - the index of the writer's refusal, `token-or-quoted-string`, where it has one: the value's first
    character that no quoted string can hold, counted as the port counts an index. A case of a value
    states no index, so the suite cannot hold it;
  - the index of a media type's write refused for `PARAMETER` under `refuse_parameters`: the first
    parameter's first character in the text the write would have made, as a read of that text gives
    it, and where the port has a caller's write refusal, that text and that index handed to it. A
    case of a value states no index, so the suite cannot hold this either;
  - a write by parts, where the port has one, given parts that are not where a read of the text
    finds them: the caller's fault, which the port answers in its own idiom and no case states (the
    README, A value written);
  - a write of a host value outside the README's shape, where the port's write takes a value a
    caller builds: what it answers is the port's own, and `differences.md` names it.

A port is one of the ports when its reader passes every case it is asked, and every difference is
an entry of `differences.md`. The comparison of ports that
[`conformance/README.md`](../conformance/README.md) describes is not written, and a new port writes
no adapter for it.

## Joining the project

1. Its column in [`surface.md`](surface.md), with its mark as a proposal gone; its row in
   `README.md`'s table and in each of `CLAUDE.md` and [`releasing.md`](releasing.md), in place of
   "to be written"; and its option in the issue form.
2. A release candidate through a trusted publisher where the registry has one, with no token stored
   anywhere, approved by the owner. A Go module has no candidate: its tag is as public and as
   lasting as a release's.
3. The release that aligns it, on the owner's word: the current `MAJOR.MINOR`, with a patch of its
   own, normally 0 and higher where its registry already holds that number
   ([`releasing.md`](releasing.md)).
