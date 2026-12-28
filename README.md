# ltr8-http

ltr8-http reads the values an HTTP field carries, each to the RFC that defines it. The first is
the media type of [RFC 6838](https://www.rfc-editor.org/rfc/rfc6838), with the parameters of
[RFC 9110](https://www.rfc-editor.org/rfc/rfc9110) and the structured syntax suffix of
[RFC 6839](https://www.rfc-editor.org/rfc/rfc6839).

A media type names the format of a message's content, as a `Content-Type` field states it: a
top-level type and a subtype, as in `text/html`, a subtype that may end in a suffix naming the
syntax beneath it, as `+json` does in `application/ld+json`, and parameters, as in
`charset=utf-8`.

ltr8-http is one library for these values in several languages, and every port answers alike.
This repository is the project's hub, and holds what the ports share and none of them owns: the
issues, the conformance suite and the versions, for every language. The documentation of the ltr8
libraries is published at https://ltr8.io.

A media type longer than 1,024 code points is refused before it is read, unless the caller raises
the limit, to 8,192 at most: [`docs/surface.md`](docs/surface.md) names the option. The limits are
the library's and no standard's. A longer text takes a parser of one's own. A write is held to the
same limits, so a format writes no text its own read refuses: the Java's, the TypeScript's and the
Python's `main` do so, not released, and the Go's and the Rust's writes are not limited until their
formats come.

The grammar of a field itself, RFC 9110 section 5, is a set of questions of its own: whether a text
is a `token` or a field name, a `quoted-string` and the text it quotes, a value written as a token
where it is one and quoted otherwise, and whether a text is a field value. The conformance suite
holds its cases, and [`docs/surface.md`](docs/surface.md) its names. No port has released it.

The value of an `Accept` field, RFC 9110 section 12.5.1, is a set of questions of its own too:
where each element of a list begins and ends, a media range and its weight, a field's ranges, its
canonical text, and the weight it gives a media type. The conformance suite holds its cases, and
[`docs/surface.md`](docs/surface.md) its names, which await the owner's ruling. No port has
released it.

Every port has released 1.0.0: the Java, the TypeScript, the Python, the Go and the Rust, each in
its own repository. [`docs/surface.md`](docs/surface.md) gives each question and its name in each
language.

## The ports

| Port       | Repository                                                              | Package                           | Released      | Minimum runtime               |
| ---------- | ----------------------------------------------------------------------- | --------------------------------- | ------------- | ----------------------------- |
| Java | [ltr8-http-java](https://github.com/ltr8-io/ltr8-http-java) | [`io.ltr8:ltr8-http`](https://central.sonatype.com/artifact/io.ltr8/ltr8-http) | 1.0.0 | Java 21 |
| TypeScript | [ltr8-http-typescript](https://github.com/ltr8-io/ltr8-http-typescript) | [`@ltr8/http`](https://www.npmjs.com/package/@ltr8/http) | 1.0.0 | Node 24, or a current browser |
| Python | [ltr8-http-python](https://github.com/ltr8-io/ltr8-http-python) | [`ltr8-http`](https://pypi.org/project/ltr8-http/) | 1.0.0 | Python 3.11 |
| Go | [ltr8-http-go](https://github.com/ltr8-io/ltr8-http-go) | [`ltr8.io/http`](https://pkg.go.dev/ltr8.io/http) | 1.0.0 | Go 1.26 |
| Rust | [ltr8-http-rust](https://github.com/ltr8-io/ltr8-http-rust) | [`ltr8-http`](https://crates.io/crates/ltr8-http) | 1.0.0 | Rust 1.85 |

This table is the record of what is released, and is changed with each release. Each port's
README says how to install and use it.

## Versions

The ports agree on `MAJOR.MINOR`, and the patch is each port's own. Every port at `1.0.x` has the
same surface and gives the answers of the conformance suite at `1.0`, but for the differences
[`docs/differences.md`](docs/differences.md) lists, and a conformance run that passed between the
commits released. A minor or major version changes what a caller sees, and is released in every port
together: a port with nothing to change still releases the number. A patch is one port's, a fix that
changes nothing of the surface and no answer the suite asks for, and moves no other port's number. A
prerelease is a port's own, spelled as its ecosystem spells one, and claims no alignment with the
other ports. A new port joins at the current `MAJOR.MINOR`, with a patch of its own: normally 0, and
higher where its registry already holds that number. It does so once it passes the suite. The
conformance suite at `MAJOR.MINOR` is this repository at the tag `vMAJOR.MINOR.0`, and a patch moves
no tag here. The table below records what each port has released.

The first project version is 1.0.0, and every port has released it. This repository is tagged
`v1.0.0` at `4f2aa13`.

## Conformance

The conformance suite is kept here, under [`conformance/`](conformance/README.md). It is what "the
ports agree" means: its stated cases, in [`conformance/cases/`](conformance/cases/README.md), are
the texts every port reads and the answers it must give.

## No port is the reference

The RFCs are. A port is right where it answers as the RFC that defines the value says, and two
ports that disagree are settled by reading that RFC, never by which was written first or which is
published. The suite finds the disagreement; it does not say who is wrong.

## Reporting a problem

A report about any port, or about the project, is filed at
[ltr8-io/ltr8-http/issues](https://github.com/ltr8-io/ltr8-http/issues). The ports' own
repositories take no issues.

A useful report of a wrong answer holds the value, the question asked of it, what the RFC says
should happen, what each port you tried did, and the version of each with the runtime it ran on.
A value on which two ports disagree is a report even when you cannot tell which one is wrong. A
place where the documentation is wrong, or a proposal, is filed the same way.

## Contributing

The ports must answer alike, so a change is made by the project across every port at once, from an
issue here. Pull requests from third parties are not accepted, in this repository or in any port:
you contribute by filing an issue. [CONTRIBUTING.md](CONTRIBUTING.md) says what to file and what
happens to it.

## Licence

Copyright (c) 2026, [Litterat Pty Ltd](https://litterat.io).

Apache License 2.0; see [LICENSE](LICENSE).
