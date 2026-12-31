# The questions, and what each port calls them

A port is the same questions in its language's idiom. This is the map: a question in the first
column is asked of every port, under the name its row gives. A name a port adds or changes is
added or changed here in the same change. An empty cell says the port has no such entry point.

The entry points are those the case format names, so that a port's reader asks each case through
every one its port has. Its writes are among them: a write of a value through each write of the
format made with a case's options, the write of a text and the write by parts where the port has
them, and the check of a write. A refused write is held to its constraint and its count, or to the
writer's reason ([`../conformance/cases/README.md`](../conformance/cases/README.md), A value
written).

The names are those of 1.0.0, which every port has released, but for the field grammar's and
`Accept`'s, which no port has released. Every port's `main`, not released, holds formats in place of
its parser: the Java's since ltr8-io/ltr8-http-java#29, the TypeScript's since
ltr8-io/ltr8-http-typescript#21, the Python's since ltr8-io/ltr8-http-python#12 and
ltr8-io/ltr8-http-python#13, the Go's since ltr8-io/ltr8-http-go#13 and ltr8-io/ltr8-http-go#14, and
the Rust's since ltr8-io/ltr8-http-rust#13 and ltr8-io/ltr8-http-rust#14. Their names are under A
format, and the rows below that name a port's `main` say what became of each. What goes with the
names of the Python, the Go and the Rust is below, under Beside the names.

Before a port's first version its names are free; after it, a rename is a major version.

## The value

| Question | Java | TypeScript | Python | Go | Rust |
| --- | --- | --- | --- | --- | --- |
| A media type | `MediaType`, a final class | `MediaType`, frozen plain data under a branded type | `MediaType`, a class that does not change, made by a read alone, and of no subclass | `MediaType`, a struct whose fields are not exported; the zero `MediaType` is none | `MediaType`, a struct whose fields are private |
| Its type and its subtype, in lower case | `type()`, `subtype()` | `mediaType.type`, `mediaType.subtype` | `media_type.type`, `media_type.subtype` | `mediaType.Type()`, `mediaType.Subtype()` | `media_type.type_()`, `media_type.subtype()` |
| Its parameters, by name, no name twice | `parameters()`, a sorted `Map<String, String>` | `mediaType.parameters`, a frozen array of `MediaTypeParameter`, `{ name, value }`, in name order | `media_type.parameters`, a read-only mapping in name order | `mediaType.Parameters()`, an `iter.Seq2[string, string]` in name order | `media_type.parameters()`, a `Parameters`, an iterator of `(&str, &str)` in name order |
| One parameter's value, by its name in any case | `parameters().get(name)`, the name in lower case | `mediaTypeParameter(mediaType, name)` | `media_type.parameter(name)`, a `str` or `None` | `mediaType.Parameter(name)`, and whether there is one | `media_type.parameter(name)`, an `Option<&str>` |
| Its structured syntax suffix, or none | `suffix()` → `Optional<String>` | `mediaTypeSuffix(mediaType)` → `string` or `undefined` | `media_type.suffix`, a `str` or `None` | `mediaType.Suffix()`, and whether there is one | `media_type.suffix()`, an `Option<&str>` |
| Equality | `equals`, `hashCode` | `mediaTypesEqual(a, b)` | `==`, `hash` | `mediaType.Equal(other)`; `==` does not compile | `Eq`, `Hash` |
| A media type made from where its parts stand in a text | `MediaType.of(text, from, to, slash, subtypeEnd)` | | | | |

## The media type format

| Question | Java | TypeScript | Python | Go | Rust |
| --- | --- | --- | --- | --- | --- |
| A read that raises a refusal | `MediaType.parse(text)`, `parser.parse(text)`. On the Java's `main`, not released, removed, and in its place `format.readMediaType(text)` (A format) | `parseMediaType(text)`, `parser.parse(text)`. On the TypeScript's `main`, not released, removed, and in its place `format.read(text)` (A format) | `MediaType.parse(text)`, `parser.parse(text)`. On the Python's `main`, not released, removed, and in its place `fmt.read(text)` (A format) | `ParseMediaType(text)`, `parser.Parse(text)`, and an `error`. On the Go's `main`, not released, removed, and in its place `f.Parse(text)` (A format) | `MediaType::parse(text)`, `parser.parse(text)`, a `Result`, and `FromStr`. On the Rust's `main`, not released, `MediaType::parse` and the parser removed, `FromStr` kept as the read of `MediaTypeFormat::STANDARD`, and in its place `format.read(text)` (A format) |
| A read that answers nothing where it refuses | `MediaType.tryParse(text)`, `parser.tryParse(text)` → `Optional<T>`. On the Java's `main`, not released, removed, and in its place `format.tryReadMediaType(text)` | `tryParseMediaType(text)`, `parser.tryParse(text)` → `undefined`. On the TypeScript's `main`, not released, removed, and in its place `format.tryRead(text)` | `MediaType.try_parse(text)`, `parser.try_parse(text)`, which answer `None`. On the Python's `main`, not released, removed, and in its place `fmt.try_read(text)` | On the Go's `main`, not released, `f.TryParse(text)`, which answers `false` and makes no error | `.ok()` of the `Result`, the language's. On the Rust's `main`, not released, `format.try_read(text)` → `None` |
| A read that answers whether the text is one | `MediaType.isValid(text)`, `parser.isValid(text)`. On the Java's `main`, not released, removed, and in its place `format.isValid(text)` | `isValidMediaType(text)`, `parser.isValid(text)`. On the TypeScript's `main`, not released, removed, and in its place `format.isValid(text)` | `MediaType.is_valid(text)`, `parser.is_valid(text)`. On the Python's `main`, not released, removed, and in its place `fmt.is_valid(text)` | `ValidMediaType(text)`, `parser.Valid(text)`. On the Go's `main`, not released, removed, and in its place `f.Valid(text)` | `MediaType::is_valid(text)`, `parser.is_valid(text)`. On the Rust's `main`, not released, removed, and in its place `format.is_valid(text)` |
| A read of octets | | | | `ParseMediaType(string(octets))`: a `string` holds any octets. On the Go's `main`, not released, `f.ParseBytes(octets, from, to)` beside each read, and `f.Parse(string(octets))` | `parse(octets)`, the same read. On the Rust's `main`, not released, each read of a format, of a `str` or of octets |
| A read of a range of a larger text | `parser.parse(text, from, to)`. On the Java's `main`, not released, removed, and in its place each read of a format, of `(text, from, to)` | On the TypeScript's `main`, not released, each read of a format, of `(text, from, to)`, `from` and `to` each optional; an index counts from the whole text's start | `pos` and `endpos` of every read, as the standard library's `re` takes them; an index counts from the whole text's start | a slice of the text, whose start an index counts from. On the Go's `main`, not released, `ParseRange(text, from, to)` and `ParseBytes(text, from, to)` beside each read of a format; an index counts from the whole text's start | a slice of the text, whose start an index counts from, or a slice of its bytes |
| Why and where a text is refused, answered without raising | a parser built with `MediaType.parser()…reading(value, refusal)`, a `MediaTypeRefusal`. On the Java's `main`, not released, `MediaTypeRefusal` is removed: a format built with a `ReadRefusal` and a `WriteRefusal` (A format) | `mediaTypeRefusal(text)`, `parser.refusal(text)`, frozen data or `undefined`. On the TypeScript's `main`, not released, removed: a format made with a `readRefusal` and a `writeRefusal` (A format) | On the Python's `main`, not released, a format made with a `read_refusal` and a `write_refusal` (A format) | the `error` of every read. On the Go's `main`, not released, the `error` of every read, or a format made with a `ReadRefusal` and a `WriteRefusal` (A format) | the `Err` of every read |
| The refusal that raises as `parse` does | `MediaTypeRefusal.throwing()`. On the Java's `main`, not released, removed, and in its place `MediaTypeFormat.ReadRefusal.throwing()` and `WriteRefusal.throwing()` | On the TypeScript's `main`, not released, `MEDIA_TYPE_READ_REFUSAL` and `MEDIA_TYPE_WRITE_REFUSAL`, frozen, for a caller to spread | On the Python's `main`, not released, `MediaTypeFormat.DEFAULT_READ_REFUSAL` and `DEFAULT_WRITE_REFUSAL` | On the Go's `main`, not released, a `ReadRefusal` and a `WriteRefusal` left `nil`, which make the library's errors | |
| The value a read makes, the caller's own | `MediaTypeValue`, given the text and where its parts stand, and given to `Builder.reading`. On the Java's `main`, not released, given at the read, to `format.readValue(text, value)` | On the TypeScript's `main`, not released, a `MediaTypeValue<T>`, given the text, the range and where the `/` and the subtype's end stand, given at the read, to `format.readValue(text, value, from, to)` | On the Python's `main`, not released, a function given the text, the range and where the `/` and the subtype's end stand, `value(text, pos, endpos, slash, subtype_end)`, given at the read, to `fmt.read_value(text, value, pos, endpos)` | On the Go's `main`, not released, a `MediaTypeValue[V]`, `func(text string, from, to, slash, subtypeEnd int) V`, given the text, the range and where the `/` and the subtype's end stand, given at the read, to `ParseMediaTypeValue(f, text, value)` and its `Range` and `Bytes` | On the Rust's `main`, not released, a function given the text and where the `/` and the subtype's end stand, `FnOnce(&str, usize, usize) -> V`, given at the read, to `format.read_value(text, value)` |
| A value that is one of a fixed set of media types where it equals one | `HeldMediaTypes.holding(...)`, `HeldMediaTypes.COMMON`; `mediaTypes()`, `parse(text)`, `parse(text, from, to)`, `of`. On the Java's `main`, not released, kept, a `MediaTypeValue` given to `readValue` | | | | |
| The write: the canonical text | `toString()`. On the Java's `main`, not released, kept, and `format.write(sink, mediaType)`, held to the format's options (A format) | `mediaTypeText(mediaType)`. On the TypeScript's `main`, not released, kept, and `format.write(mediaType)`, held to the format's options (A format) | `str(media_type)`. On the Python's `main`, not released, kept, and `fmt.write(media_type)`, held to the format's options (A format) | `mediaType.String()`. On the Go's `main`, not released, kept, and `f.Append(dst, mediaType)`, held to the format's options (A format) | `Display`, `media_type.to_string()`. On the Rust's `main`, not released, kept, held to no length, and `format.write(sink, &media_type)`, held to the format's options (A format) |
| The media type as text to an encoder, and read from text by a decoder | | | | `mediaType.MarshalText()`, which refuses the zero `MediaType`; `mediaType.UnmarshalText(text)`, which reads as `ParseMediaType` does, to the default length | |

## A format

A format reads and writes one type under one set of options. The Java's `main` has two, not
released, in place of its parser (ltr8-io/ltr8-http-java#29): `MediaTypeFormat`, of `media-type`,
and `AcceptFormat`, of `media-range` and `accept`. The TypeScript's `main` has the same two, not
released, in place of its parser (ltr8-io/ltr8-http-typescript#21): `mediaTypeFormat` and
`acceptFormat`. The Python's `main` has the same two, not released, in place of its parser
(ltr8-io/ltr8-http-python#12 and ltr8-io/ltr8-http-python#13): `MediaTypeFormat` and `AcceptFormat`.
So do the Go's (ltr8-io/ltr8-http-go#13 and ltr8-io/ltr8-http-go#14), used as a `*MediaTypeFormat`
and an `*AcceptFormat`, and the Rust's (ltr8-io/ltr8-http-rust#13 and ltr8-io/ltr8-http-rust#14):
`MediaTypeFormat` and `AcceptFormat`.

| Question | Java's `main`, not released | TypeScript's `main`, not released | Python's `main`, not released | Go's `main`, not released | Rust's `main`, not released |
| --- | --- | --- | --- | --- | --- |
| A format made from options | `MediaTypeFormat.builder().minLength(n).maxLength(n).refuseParameters(b).types(names).suffixes(names).readRefusal(r).writeRefusal(w).build()` → `MediaTypeFormat`; `AcceptFormat.builder().minLength(n).maxLength(n).readRefusal(r).writeRefusal(w).build()` → `AcceptFormat`; `STANDARD` of each, the format of no option | `mediaTypeFormat({ minLength, maxLength, refuseParameters, types, suffixes, readRefusal, writeRefusal })` → `MediaTypeFormat`; `acceptFormat({ minLength, maxLength, readRefusal, writeRefusal })` → `AcceptFormat`, each option optional; `STANDARD_MEDIA_TYPE_FORMAT` and `STANDARD_ACCEPT_FORMAT`, the format of no option | `MediaTypeFormat(min_length=n, max_length=n, refuse_parameters=b, types=names, suffixes=names, read_refusal=r, write_refusal=w)` → `MediaTypeFormat`; `AcceptFormat(min_length=n, max_length=n, read_refusal=r, write_refusal=w)` → `AcceptFormat`; each option by keyword, and unset where it is `None`; `MediaTypeFormat.STANDARD` and `AcceptFormat.STANDARD`, the format of no option | `NewMediaTypeFormat(MediaTypeOptions{MinLength, MaxLength, RefuseParameters, Types, Suffixes, ReadRefusal, WriteRefusal})` → `*MediaTypeFormat` and an `error`; `NewAcceptFormat(AcceptOptions{MinLength, MaxLength, ReadRefusal, WriteRefusal})` → `*AcceptFormat` and an `error`; each length an `*int64`, unset where `nil`, and `RefuseParameters` a `bool`, false where unset; `StandardMediaType` and `StandardAccept`, the format of no option | `MediaTypeFormat::builder().min_length(n).max_length(n).refuse_parameters(b).types(names).suffixes(names).build()` → a `Result` of `MediaTypeFormat`; `AcceptFormat::builder().min_length(n).max_length(n).build()` → a `Result` of `AcceptFormat`; each length a `u64`; `STANDARD` of each, the format of no option, which `Default` answers too |
| Options that admit nothing make no format | `IllegalArgumentException` from `build()` | `RangeError` from `mediaTypeFormat` and `acceptFormat`, or `TypeError` for an option of the wrong type, or for 1.0's `allowParameters` to `mediaTypeFormat` (Options) | `ValueError` from `MediaTypeFormat` and `AcceptFormat`, or `TypeError` for an option of the wrong type or a refusal that lacks a method | the `error` of `NewMediaTypeFormat` and `NewAcceptFormat`, beside a `nil` format | `BuildError` from `build()` |
| What it was made of | `minLength()` and `maxLength()`, a `long` each, and `maxLengthCeiling()`, a `long`, 8,192, the greatest `maxLength` the builder takes; of a media type `refuseParameters()`, a `boolean`, and `types()` and `suffixes()`, an `Optional` of the list, empty where unset | `format.options`, frozen: `minLength` and `maxLength`, a `number` each; of a media type `refuseParameters`, and `types` and `suffixes` as given, absent where unset | `fmt.min_length` and `fmt.max_length`, an `int` each; of a media type `fmt.refuse_parameters`, a `bool`, and `fmt.types` and `fmt.suffixes`, a `frozenset` of the names in lower case, or `None` where unset | `MinLength()` and `MaxLength()`, an `int64` each; of a media type `RefuseParameters()`, a `bool`, and `Types()` and `Suffixes()`, a copy of the list as given and `false` where unset | `min_length()` and `max_length()`, a `u64` each; of a media type `refuse_parameters()`, a `bool`, and `types()` and `suffixes()`, the list as given, or `None` where unset |
| `media-type`: a read | `readMediaType`, `readValue` with a `MediaTypeValue<T>`, `readString`, the text as given; each of a `CharSequence` or a range of one | `read`, `readValue` with a `MediaTypeValue<T>`, `readString`, the text as given; each of a `string` or a range of one | `read`, `read_value` with a function of `(text, pos, endpos, slash, subtype_end)`, `read_str`, the text as given; each of a `str` or a range of one | `Parse`, `ParseMediaTypeValue(f, text, value)` with a `MediaTypeValue[V]`, `ParseString`, the text as given; each of a `string`, with `Range` of a range of one and `Bytes` of a range of a `[]byte` | `read`, `read_value` with a function of `(text, slash, subtype_end)`, `read_str`, the text as given and borrowed; each of a `str` or of octets, a range being a slice |
| `media-range` and `accept`: a read | `readMediaRange`, `readAccept`, and `readString`, the field as given; each of a `CharSequence` or a range of one | `readMediaRange`, `read`, and `readString`, the field as given; each of a `string` or a range of one | `read_media_range`, `read`, and `read_str`, the field as given; each of a `str` or a range of one | `ParseMediaRange`, `Parse`, and `ParseString`, the field as given; each of a `string`, with `Range` and `Bytes` | `read_media_range`, `read`, and `read_str`, the field as given; each of a `str` or of octets |
| The same, or nothing where it is refused | `tryRead` beside each read → an `Optional` | `tryRead`, `tryReadValue`, `tryReadString` and `tryReadMediaRange` beside each read → `undefined` | `try_read`, `try_read_value`, `try_read_str` and `try_read_media_range` beside each read → `None` | `TryParse`, `TryParseString`, `TryParseMediaRange` and `TryParseMediaTypeValue` beside each read, with `Range` and `Bytes` → `false`, and no error | `try_read`, `try_read_value`, `try_read_str` and `try_read_media_range` beside each read → `None` |
| Whether a text is of the format | `isValid`, and `AcceptFormat.isValidMediaRange`, each of a text or a range | `isValid`, and `isValidMediaRange` of an `AcceptFormat`, each of a text or a range | `is_valid`, and `is_valid_media_range` of an `AcceptFormat`, each of a text or a range | `Valid`, and `ValidMediaRange` of an `AcceptFormat`, each with `Range` and `Bytes` | `is_valid`, and `is_valid_media_range` of an `AcceptFormat`, each of a `str` or of octets |
| `media-type`: the write of a value, the canonical text, under the options | `write(StringBuilder, MediaType)` | `write(mediaType)` → `string` | `write(media_type)` → `str` | `Append(dst, mediaType)` → the `[]byte` and an `error` | `write(sink, &media_type)`, into a `String` or a `Vec<u8>`, each a `Sink` |
| `media-type`: the write by parts, of the parts a read of a text finds | `write(StringBuilder, text, from, to, slash, subtypeEnd)`; parts a read would not find are an `IllegalArgumentException`, the caller's fault, after the length is judged | `writeParts(text, from, to, slash, subtypeEnd)` → `string`; parts a read would not find are a `RangeError`, the caller's fault, after the length is judged | `write_value(text, pos, endpos, slash, subtype_end)` → `str`; parts a read would not find are a `ValueError`, the caller's fault, after the length is judged | `AppendParts(dst, text, from, to, slash, subtypeEnd)`; parts a read would not find panic, the caller's fault, after the length is judged | `write_parts(sink, text, slash, subtype_end)`, of a whole `str`; parts a read would not find panic, the caller's fault, after the length is judged |
| `media-range` and `accept`: the write of a value, the canonical text, under the lengths | `write(StringBuilder, MediaRange)`, `write(StringBuilder, Accept)` | `writeMediaRange(range)`, `write(accept)` → `string` | `write_media_range(media_range)`, `write(accept)` → `str` | `AppendMediaRange(dst, range)`, `Append(dst, accept)` | `write_media_range(sink, &range)`, `write(sink, &accept)` |
| A text written as given, where the read admits it | `write(StringBuilder, String)`: of a media type by `MediaTypeFormat`, and of a field by `AcceptFormat` | `writeString(text)`: of a media type by a `MediaTypeFormat`, and of a field by an `AcceptFormat` | `write_str(text)`: of a media type by a `MediaTypeFormat`, and of a field by an `AcceptFormat` | `AppendString(dst, text)`: of a media type by a `MediaTypeFormat`, and of a field by an `AcceptFormat` | `write_str(sink, text)`: of a media type by a `MediaTypeFormat`, and of a field by an `AcceptFormat` |
| Whether a write would succeed | `isWritable` of each write's arguments | `isWritable`, `isWritableParts`, `isWritableString` and `isWritableMediaRange`, each of its write's arguments, `false` for what is no value, no parts or no string of the format | `is_writable`, `is_writable_value`, `is_writable_str` and `is_writable_media_range`, each of its write's arguments, `False` for parts a read would not find; an argument of a wrong type is a `TypeError` | `Writable`, `WritableParts`, `WritableString` and `WritableMediaRange`, each of its write's arguments, `false` for parts a read would not find | `is_writable`, `is_writable_parts`, `is_writable_str` and `is_writable_media_range`, each of its write's arguments, `false`, and no panic, for parts a read would not find |
| A value made for a write | `MediaType.of(text, from, to, slash, subtypeEnd)`, which judges the parts again and holds the text to no length; a `MediaRange` and an `Accept` are made by a read alone, of a format whose `maxLength` is 8,192 at most, so no public read makes a value whose canonical text is longer, as `choice-accept-length.write-upper-bound.11` and `.12` are, 8,193 code points; the Java's reader, in the package `io.ltr8.http`, makes them by the package-private `MediaRange.read(text, from, to, into)` and `new Accept(List)` | none: a write takes any object of a media type's, a media range's or an `Accept`'s shape and grammar, as a read makes one, read once into a frozen copy; any other object is a `TypeError` | none: `MediaType`, `MediaRange` and `Accept` are made by a read alone, of a format whose `max_length` is 8,192 at most, and a call of the class is a `TypeError`; a write of an object of another type, told by its own type, is a `TypeError`; its reader makes a value whose canonical text is longer than 8,192 code points by the private `MediaType._of`, `MediaRange._made` and `Accept._of` | none: `MediaType`, `MediaRange` and `Accept` are made by a read alone, of a format whose `MaxLength` is 8,192 at most, and their zero values are none; the reader asks nothing of a `value` whose canonical text is longer, and says why | none: `MediaType`, `MediaRange` and `Accept` are made by a read alone, of a format whose `max_length` is 8,192 at most; the reader asks nothing of a `value` whose canonical text is longer, and says why |
| A refused read or write, as the caller's exception | `ReadRefusal`, `syntax`, `length` and, of a media type, `constraint`, each handed the text read and the format, `length` the count and the bound; `WriteRefusal`, `syntax` of a `String` or of parts, handed the text, `length`, handed the format, the constraint, the count and the bound and no text, and, of a media type, `constraint`, handed the text the write would have written; `throwing()` of each, the library's own | the options `readRefusal` and `writeRefusal`, objects of the methods `syntax`, `length` and, of a media type, `constraint`; a read's each handed the text read, the range and the format, `length` the count and the bound; a write's `syntax` handed the text, `length` handed the format, the constraint, the count and the bound and no text, and, of a media type, `constraint`, handed the text the write would have written; `MEDIA_TYPE_READ_REFUSAL`, `MEDIA_TYPE_WRITE_REFUSAL`, `ACCEPT_READ_REFUSAL` and `ACCEPT_WRITE_REFUSAL`, the library's own | the options `read_refusal` and `write_refusal`, objects of the protocols `MediaTypeFormat.ReadRefusal` and `.WriteRefusal`, of the methods `syntax`, `length` and `constraint`, and `AcceptFormat.ReadRefusal` and `.WriteRefusal`, of `syntax` and `length`, each method called by position and answering the exception to raise; a read's each handed the very `str` read, the range and the format, `length` the count and the bound; a write's `syntax` handed the text, `length` handed the format, the constraint, the count and the bound and no text, and, of a media type, `constraint`, handed the text the write would have written; `DEFAULT_READ_REFUSAL` and `DEFAULT_WRITE_REFUSAL` of each format, the library's own | the options `ReadRefusal` and `WriteRefusal`, the interfaces `MediaTypeReadRefusal` and `MediaTypeWriteRefusal`, of the methods `Syntax`, `Length` and `Constraint`, and `AcceptReadRefusal` and `AcceptWriteRefusal`, of `Syntax` and `Length`, each method answering the `error` to return; a read's each handed the very `string` read, the range and the format, `Length` the count and the bound, and `Constraint` where the `/` and the subtype's end stand; a write's `Syntax` and `Constraint` handed the text the write would have written, and `Length` the format, the constraint, the count and the bound and no text; a refusal left `nil` is the library's own, and one that answers a `nil` error panics | |
| The refusal of a write for a length or an option | `MediaTypeConstraintException` and `AcceptConstraintException`, as a read's: `constraint()`, and `bound()` and `count()`, a `long` each: of a length, the bound and the code points of the text the write would have written, and of an option -1 each | `MediaTypeConstraintError` and `AcceptConstraintError`, as a read's: `constraint`, and `bound` and `count`, a `number` each: of a length, the bound and the code points of the text the write would have written, and of an option both absent | `MediaTypeConstraintError` and `AcceptConstraintError`, as a read's: `constraint`, and `bound` and `count`, an `int` each: of a length, the bound and the code points of the text the write would have written, and of an option `None` each | `*MediaTypeConstraintError` and `*AcceptConstraintError`, as a read's: `Constraint`, and `Count` and `Bound`, an `int64` each: of a length, the code points of the text the write would have written and the bound, and of an option -1 each | `MediaTypeParserError::Length` and `AcceptParserError::Length`, as a read's: `constraint`, and `count` and `bound`, a `u64` each, the code points of the text the write would have written and the bound; of an option on the media type, `MediaTypeParserError::Constraint`: `constraint`, and `slash` and `subtype_end`, where the `/` and the subtype's end stand in the text the write would have written |

A write is refused where the format's read would refuse the text it would write: for a length, with
the code points of that text as its count, and then, of a media type, for `PARAMETER` under
`refuse_parameters`, a reason of the read, and for `types` or `suffixes`. A write refused for
`PARAMETER` is the port's syntax refusal, at the index of the parameter's first character in the
text the write would have made, as the read of that text gives it: in the canonical text, the
character after the type, the `/`, the subtype and the `;`. A caller's write refusal is handed that
text and that index, in the Java, the TypeScript, the Python and the Go; the Rust takes none, and
its own `Syntax` carries the index as `Some`. A value has a text in every format, and only
`token-or-quoted-string` has a writer's reason. A refused write leaves its sink as it was. The
Java's own exceptions carry the count, as `count()`, by the family's rule that every library's own
refusal for a length carries one. Of a write by parts of a range of a larger text, the Java's own
refusal counts its index from the larger text's start, as a read of the range does, and a
`WriteRefusal` of the caller's is handed the range's text, with its index from that text's start.
The TypeScript's own errors carry the count too, as `count`. Of a write by parts of a range, on its
`main`, not released, since ltr8-io/ltr8-http-typescript#22, its own error counts its index from the
larger text's start, as a read of the range does, and a write refusal of the caller's is handed the
range's text, with its index from that text's start, as the Java's are. A format given the library's
own refusal by name, as `MEDIA_TYPE_WRITE_REFUSAL`, is the format given none; a copy of one, as
`{ ...MEDIA_TYPE_WRITE_REFUSAL }`, is a caller's. The Python's own errors carry the count too, as
`count`. Of a write by parts of a range, on its `main`, not released, its own error counts its index
from the larger text's start, and a write refusal of the caller's is handed the range's text, with
its index from that text's start. The Go's own errors carry the count, as `Count`, and the Rust's,
as `count`. Of the Go's `AppendParts` of a range, on its `main`, not released, its own error counts
its index from the larger text's start, and a `WriteRefusal` of the caller's is handed the range's
text, with its index from that text's start. The Rust's `write_parts` is of a whole `str`, a range
being a slice, and its index counts from that slice's start; it takes no refusal of the caller's.

A value function may not answer null, and a read through one never takes a null for a refusal
(`docs/project-model.md` of ltr8-io-standards, A format, The reads). The Java's `readValue` and
`tryReadValue`, whole and ranged, throw a `NullPointerException` whose message is `the value
function answered null`. The TypeScript's `readValue` and `tryReadValue` throw a `TypeError` for a
function that answers `null` or `undefined`, and the Python's `read_value` and `try_read_value` one
for `None`. A text refused calls no function, and its quiet read answers nothing. The Go and the
Rust tell a value from a refusal by their types: the Go's `ParseMediaTypeValue` answers a `nil`
the function made with a `nil` error, and `TryParseMediaTypeValue` with `true`; the Rust's
`read_value` answers a `None` the function made as `Ok(None)`, and `try_read_value` as `Some(None)`.
`AcceptFormat` takes no value function in any port.

The Java's `MediaTypeFormat` and `AcceptFormat` answer their ceiling, `maxLengthCeiling()`, a
`long`: 8,192, the greatest `maxLength` the builder takes. A `MAX_LENGTH` refusal whose `bound()`
is the format's `maxLengthCeiling()` cannot be moved by raising the option (`docs/limits.md` of
ltr8-io-standards, The limits). The TypeScript's, the Python's, the Go's and the Rust's formats
answer no ceiling of their own.

## The restricted-name format

| Question | Java | TypeScript | Python | Go | Rust |
| --- | --- | --- | --- | --- | --- |
| Whether a text is a `restricted-name` | `MediaType.isRestrictedName(name)` | `isMediaTypeName(name)` | `is_media_type_name(text)` | `ValidMediaTypeName(text)` | `is_media_type_name(text)` |

## Options

The suite states the option on a media type's parameters as `refuse_parameters`, a boolean that is
`false` where unset, by ltr8-io/ltr8-http#56. Where it is `true`, a media type with a parameter is
no text of the format, refused for the reason `PARAMETER` at the parameter's first character, and
no constraint is named for it (`conformance/cases/README.md`, The options). 1.0.0's option is
`allow_parameters`, `true` where unset, whose `false` refuses a media type with a parameter for the
constraint `allow_parameters`. Every port's `main`, not released, has `refuse_parameters` in its
place, and no constraint named for the old option: the Java's since ltr8-io/ltr8-http-java#33, the
TypeScript's since ltr8-io/ltr8-http-typescript#25, the Python's since ltr8-io/ltr8-http-python#18,
the Go's since ltr8-io/ltr8-http-go#17 and the Rust's since ltr8-io/ltr8-http-rust#16.

The old name is refused on each `main`, and never honoured. The TypeScript's `mediaTypeFormat` and
`mediaTypeOptionViolations` throw a `TypeError` for the removed key `allowParameters` of any value
but `undefined`, `allowParameters is removed: refuseParameters takes its place`, before any other
option is read, so that a JavaScript caller that still sets it is not read more widely with no sign.
Its `acceptFormat` ignores the key, which it never took. The Python raises a `TypeError` for the
keyword `allow_parameters`, as for any keyword it does not take. The Java's builder, the Go's
`MediaTypeOptions` and the Rust's builder have no member of the old name, so code that sets it does
not compile. That the TypeScript throws for the key is the manager's recommendation, and it is kept
(ltr8-io/ltr8-io-standards#118).

| Question | Java | TypeScript | Python | Go | Rust |
| --- | --- | --- | --- | --- | --- |
| The making of a parser from options | `MediaType.parser()` … `reading(value, refusal)` … `build()` → `MediaTypeParser<T>`. On the Java's `main`, not released, removed, and in its place `MediaTypeFormat.builder()` … `build()` → `MediaTypeFormat` (A format) | `mediaTypeParser(options)`. On the TypeScript's `main`, not released, removed, and in its place `mediaTypeFormat(options)` → `MediaTypeFormat` (A format) | `MediaTypeParser(max_length=..., types=...)`, each by keyword. On the Python's `main`, not released, removed, and in its place `MediaTypeFormat(max_length=..., types=...)` → `MediaTypeFormat` (A format) | `NewMediaTypeParser(MediaTypeParserOptions{Types: ...})`, and an `error`. On the Go's `main`, not released, removed, and in its place `NewMediaTypeFormat(MediaTypeOptions{Types: ...})` → `*MediaTypeFormat`, and an `error` (A format) | `MediaTypeParser::builder()`, a `MediaTypeParserBuilder`, then the setters below and `.build()`, a `Result`. On the Rust's `main`, not released, removed, and in its place `MediaTypeFormat::builder()`, a `MediaTypeFormatBuilder`, then the setters below and `.build()`, a `Result` (A format) |
| The greatest length of a text, in code points, 1,024 unless it is set and 8,192 at most | `Builder.maxLength`. On the Java's `main`, not released, `MediaTypeFormat.Builder.maxLength`, of a `long` | `maxLength` of `MediaTypeParserOptions`. On the TypeScript's `main`, not released, of `MediaTypeFormatOptions` | `max_length` | `MaxLength`. On the Go's `main`, not released, `MaxLength` of `MediaTypeOptions`, an `*int64` | `max_length(n)`. On the Rust's `main`, not released, `max_length(n)` of `MediaTypeFormatBuilder`, of a `u64` |
| The least length of a text, in the same code points | `Builder.minLength`. On the Java's `main`, not released, `MediaTypeFormat.Builder.minLength`, of a `long` | `minLength` | `min_length` | `MinLength`. On the Go's `main`, not released, `MinLength` of `MediaTypeOptions`, an `*int64` | `min_length(n)`. On the Rust's `main`, not released, `min_length(n)` of `MediaTypeFormatBuilder`, of a `u64` |
| The options on the media type | `Builder.allowParameters`, `types`, `suffixes`. On the Java's `main`, not released, `refuseParameters`, `types` and `suffixes` of `MediaTypeFormat.Builder` | `allowParameters`, `types`, `suffixes`. On the TypeScript's `main`, not released, `refuseParameters`, `types` and `suffixes` | `allow_parameters`, `types`, `suffixes`. On the Python's `main`, not released, `refuse_parameters`, `types` and `suffixes` | `AllowParameters`, `Types`, `Suffixes`. On the Go's `main`, not released, `RefuseParameters`, `Types` and `Suffixes` of `MediaTypeOptions` | `allow_parameters(b)`, `types(names)`, `suffixes(names)`, each list a `&[&str]`. On the Rust's `main`, not released, `refuse_parameters(b)`, `types(names)` and `suffixes(names)` of `MediaTypeFormatBuilder` |
| The options as the parser holds them | `minLength()`, `maxLength()`, `allowParameters()`, `types()`, `suffixes()`. On the Java's `main`, not released, a format's: `minLength()` and `maxLength()` a `long`, `refuseParameters()` a `boolean`, `types()` and `suffixes()` an `Optional` of the list, empty where unset | `parser.options`, a `ResolvedMediaTypeParserOptions`. On the TypeScript's `main`, not released, `format.options`, a `ResolvedMediaTypeFormatOptions`, which states `minLength`, 0 where it was not given | `parser.min_length` and the four others, as the parser holds them: each unset one at its value, and the names in lower case, without a repeat, in ascending order. On the Python's `main`, not released, a format's: `fmt.min_length` and the four others, each unset one at its value, `types` and `suffixes` a `frozenset` of the names in lower case | On the Go's `main`, not released, a format's: `MinLength()` and `MaxLength()` an `int64`, each unset one at its value, `RefuseParameters()`, and `Types()` and `Suffixes()` a copy of the list as given, and `false` where unset | On the Rust's `main`, not released, a format's: `min_length()` and `max_length()` a `u64`, each unset one at its value, `refuse_parameters()`, and `types()` and `suffixes()` the list as given, or `None` where unset |
| The parser with no option set | `MediaTypeParser.ANY`, a `MediaTypeParser<MediaType>`. On the Java's `main`, not released, removed, and in its place `MediaTypeFormat.STANDARD` | `mediaTypeParser()`, the parser behind `parseMediaType`. On the TypeScript's `main`, not released, removed, and in its place `STANDARD_MEDIA_TYPE_FORMAT` | `MediaTypeParser()`. On the Python's `main`, not released, removed, and in its place `MediaTypeFormat.STANDARD` | `MediaTypeParser{}`, the zero value, which `NewMediaTypeParser` makes of no option. On the Go's `main`, not released, removed, and in its place `StandardMediaType` | `MediaTypeParser::ANY`. On the Rust's `main`, not released, removed, and in its place `MediaTypeFormat::STANDARD` |
| The judgement of a value by the options | `parser.violation(mediaType)` → `Optional<Constraint>`. On the Java's `main`, not released, removed, and a format has none: `isWritable(mediaType)` says whether a write would succeed, and a refused write names the constraint | `parser.violation(mediaType)` → the constraint or `undefined`. On the TypeScript's `main`, not released, removed, and a format has none: `isWritable(mediaType)` says whether a write would succeed, and a refused write names the constraint | `parser.violation(media_type)`, a string or `None`. On the Python's `main`, not released, removed, and a format has none: `fmt.is_writable(media_type)` says whether a write would succeed, and a refused write names the constraint | `parser.Violation(mediaType)`, a `MediaTypeConstraint` and whether there is one. On the Go's `main`, not released, removed, and a format has none: `f.Writable(mediaType)` says whether a write would succeed, and a refused write names the constraint | `parser.violation(&media_type)`, an `Option<Constraint>`. On the Rust's `main`, not released, removed, and a format has none: `format.is_writable(&media_type)` says whether a write would succeed, and a refused write names the constraint |
| Options no parser is made with | `build()` throws `IllegalArgumentException`. On the Java's `main`, not released, the same, from `MediaTypeFormat.Builder.build()` | `mediaTypeParser` throws `RangeError`. On the TypeScript's `main`, not released, `mediaTypeFormat` throws `RangeError`, or `TypeError` for an option of the wrong type | `ValueError`, or `TypeError` for a wrong type. On the Python's `main`, not released, the same, from `MediaTypeFormat` | the `error` of `NewMediaTypeParser`. On the Go's `main`, not released, the `error` of `NewMediaTypeFormat`, beside a `nil` format | `BuildError` from `build()`. On the Rust's `main`, not released, the same, from `MediaTypeFormatBuilder::build()` |
| Every way options admit nothing, as data | | `mediaTypeOptionViolations(options)`, each a `MediaTypeOptionViolation`: `rule`, a `MediaTypeOptionRule`, `option`, a `MediaTypeOption`, and `message` | | | |

## A refusal

The rows give the names of 1.0.0, which every port has released, and where a port's `main`, not
released, differs, its cell says what the `main` has.

| Question | Java | TypeScript | Python | Go | Rust |
| --- | --- | --- | --- | --- | --- |
| A text that is no media type | `MediaTypeSyntaxException` | `MediaTypeSyntaxError`, a `SyntaxError` | `MediaTypeSyntaxError` | `*MediaTypeSyntaxError` | `MediaTypeParserError::Syntax` |
| Why | `reason()` → `MediaTypeSyntaxException.Reason` | `error.reason`, a `MediaTypeSyntaxReason` | `error.reason`, whose type is `Reason` | `Reason`, a `MediaTypeReason` | `reason`, a `Reason` |
| The reasons, fourteen in 1.0.0 | `NO_SLASH` … `DUPLICATE_PARAMETER`. On the Java's `main`, not released, fifteen, `PARAMETER` after `SEPARATOR` | the same fourteen, as strings. On the TypeScript's `main`, not released, fifteen, `'PARAMETER'` after `'SEPARATOR'` | the same fourteen, as strings. On the Python's `main`, not released, fifteen, `"PARAMETER"` after `"SEPARATOR"` | `MediaTypeReasonNoSlash` ... `MediaTypeReasonDuplicateParameter`, whose text is the suite's. On the Go's `main`, not released, fifteen, `MediaTypeReasonParameter` after `MediaTypeReasonSeparator` | `NoSlash` ... `DuplicateParameter`. On the Rust's `main`, not released, fifteen, `Parameter` after `Separator` |
| Where, or no position | `index()`, -1 for none | `error.index`, absent for none | `error.index`, `None` for none | `Index`, -1 for none | `index`, an `Option<usize>` |
| What is wrong, in words | `detail()`; `MediaTypeSyntaxException.detail(text, from, to, reason, index)` of a refusal's arguments | `error.detail`, and `detail` of a refusal. On the TypeScript's `main`, not released, `error.detail` alone | the error's message | the error's message | the error's message |
| A media type the options refuse, or a text of a length they refuse | `MediaTypeConstraintException` | `MediaTypeConstraintError`, a `RangeError` | `MediaTypeConstraintError` | `*MediaTypeConstraintError` | `MediaTypeParserError::Constraint`. On the Rust's `main`, not released, `MediaTypeParserError::Length` for a length, and `MediaTypeParserError::Constraint` for an option on the media type |
| Every refusal of a parse | `MediaTypeParserException`, sealed and abstract, an `IllegalArgumentException`: a `MediaTypeSyntaxException` or a `MediaTypeConstraintException`, and no other; a `switch` over it needs no default | `MediaTypeParserError`, the type `MediaTypeSyntaxError \| MediaTypeConstraintError`, and `isMediaTypeParserError(e)`, a guard that stands for catching the base: `instanceof` narrows over the union, and a later minor version may add a kind, so a caller keeps a default arm | `MediaTypeParserError`, a `ValueError`: a `MediaTypeSyntaxError` or a `MediaTypeConstraintError`, and no other | `MediaTypeParserError`, an interface that `*MediaTypeSyntaxError` and `*MediaTypeConstraintError` alone implement, the target of `errors.As`; a type switch over it has a `default` | `MediaTypeParserError`, the enum of `Syntax` and `Constraint`, `#[non_exhaustive]`, so a `match` on it has an arm for the rest. On the Rust's `main`, not released, the enum of `Syntax`, `Length` and `Constraint` |
| Which option or rule | `constraint()` → `Constraint`: `MIN_LENGTH`, `MAX_LENGTH`, `ALLOW_PARAMETERS`, `TYPES`, `SUFFIXES`; `bound()`, the figure a text's length was held to, or -1 where the constraint has none. On the Java's `main`, not released, `Constraint` is `MIN_LENGTH`, `MAX_LENGTH`, `TYPES`, `SUFFIXES`, `bound()` answers a `long`, and `count()`, a `long`, the code points of the text a length was held to, or -1 where the constraint is on the media type | `error.constraint`, a `MediaTypeConstraint`, the same names; `error.bound?`, a `number`: the figure a length was held to, absent for every other constraint. On the TypeScript's `main`, not released, the names are `MIN_LENGTH`, `MAX_LENGTH`, `TYPES`, `SUFFIXES`, and `error.count?` is there too, a `number`, the code points of the text a length was held to, absent for every other constraint | `error.constraint`, the same names, as strings, whose type is `Constraint`; `error.bound`, the figure a length was held to, an `int`, or `None` for every other constraint. On the Python's `main`, not released, the names are `MIN_LENGTH`, `MAX_LENGTH`, `TYPES`, `SUFFIXES`, and `error.count` is there too, an `int`, the code points of the text a length was held to, `None` for every other constraint | `Constraint`, a `MediaTypeConstraint`, whose text is the field's name: `AllowParameters`; `Bound`, the figure a length was held to, or -1 for every other constraint. On the Go's `main`, not released, `MediaTypeConstraintMinLength`, `MediaTypeConstraintMaxLength`, `MediaTypeConstraintTypes` and `MediaTypeConstraintSuffixes`, `Bound` an `int64`, and `Count`, an `int64`, the code points of the text a length was held to, or -1 for every other constraint | `constraint`, a `Constraint`: `AllowParameters`; `bound`, the figure a length was held to, an `Option<usize>`, `None` for every other constraint. On the Rust's `main`, not released, `Length`'s `constraint`, `MinLength` or `MaxLength`, and its `count` and `bound`, a `u64` each, the code points of the text a length was held to and the figure; `Constraint`'s `constraint`, `Types` or `Suffixes`, and its `slash` and `subtype_end`, where the `/` and the subtype's end stand |
| The media type the options refused, or none where its length was refused | none: the refusal holds no media type. A read with no option on the media type gives it, and `parser.violation(mediaType)` the option it breaks. On the Java's `main`, not released, a write of the media type by a format with the options refuses for the option on the value it breaks, or as syntax for `PARAMETER` under `refuseParameters`, and `isWritable(mediaType)` answers whether it would | none: the refusal holds no media type. A read with no option on the media type gives it, and `parser.violation(mediaType)` the option it breaks. On the TypeScript's `main`, not released, a write of the media type by a format with the options refuses for the option on the value it breaks, or as syntax for `PARAMETER` under `refuseParameters`, and `isWritable(mediaType)` answers whether it would | none: the refusal holds no media type. A read with no option on the media type gives it, and `parser.violation(media_type)` the option it breaks. On the Python's `main`, not released, a write of the media type by a format with the options refuses for the option on the value it breaks, or as syntax for `PARAMETER` under `refuse_parameters`, and `fmt.is_writable(media_type)` answers whether it would | none: the refusal holds no media type. A read with no option on the media type gives it, and `parser.Violation(mediaType)` the option it breaks. On the Go's `main`, not released, a write of the media type by a format with the options refuses for the option on the value it breaks, or as syntax for `PARAMETER` under `RefuseParameters`, and `f.Writable(mediaType)` answers whether it would | none: the refusal holds no media type. A read with no option on the media type gives it, and `parser.violation(&media_type)` the option it breaks. On the Rust's `main`, not released, a write of the media type by a format with the options refuses for the option on the value it breaks, or as syntax for `PARAMETER` under `refuse_parameters`, and `format.is_writable(&media_type)` answers whether it would |
| A refusal answered without raising, as data | the arguments of `MediaTypeRefusal`'s `syntax`, `length` and `constraint`, each required; `MediaTypeRefusal.of(syntax, length, constraint)` takes one function for each; `length` is handed the figure as `bound`. On the Java's `main`, not released, `MediaTypeRefusal` is removed: the arguments of a format's `ReadRefusal` and `WriteRefusal`, whose `length` is handed the count and the bound (A format) | `MediaTypeSyntaxRefusal`, `MediaTypeConstraintRefusal`; the constraint refusal has `bound?` too, and an `index?` is absent where a refusal names no place. On the TypeScript's `main`, not released, removed: the arguments of a format's `readRefusal` and `writeRefusal`, whose `length` is handed the count and the bound, and whose `syntax` is handed `undefined` where a refusal names no place (A format) | On the Python's `main`, not released, the arguments of a format's `read_refusal` and `write_refusal`, whose `length` is handed the count and the bound, and whose `syntax` is handed `None` where a refusal names no place (A format) | On the Go's `main`, not released, the arguments of a format's `ReadRefusal` and `WriteRefusal`, whose `Length` is handed the count and the bound, and whose `Syntax` is handed -1 where a refusal names no place (A format) | |

The suite's reasons of a media type are fifteen: these fourteen, and `PARAMETER`, of
`refuse_parameters` (Options). Every port's `main`, not released, gives the fifteen: the Java's
`MediaTypeSyntaxException.Reason.PARAMETER`, the TypeScript's and the Python's `'PARAMETER'`, the
Go's `MediaTypeReasonParameter` and the Rust's `Reason::Parameter`. Its constraints are of the
lengths, `types` and `suffixes`, and none is named for the old option. The reason, the index and the
constraint are the same in every port, and the constraint is named as its option is, in the port's
own casing. The message is each port's own. By the rule of every
ltr8 library it holds nothing of the text, and nor does a field or a cause (Differences, A refusal
by an option).

Either refusal is a `MediaTypeParserError`, a `ValueError`, in the Python. In the Go each is a type
of its own, a pointer that `errors.AsType` and `errors.As` find, and each is a
`MediaTypeParserError`, an interface the two alone implement. In the Rust the two are the members of
one enum, `MediaTypeParserError`, and on its `main`, not released, three are: `Syntax`, `Length` and
`Constraint`. It, `Reason` and `Constraint` are `#[non_exhaustive]`, so a
`match` on one has an arm for the rest. A later version may add a kind of refusal, as it may a
reason, so a caller of the Python, the Go or the Rust keeps a default arm.

## The field grammar

RFC 9110 section 5's grammar of a field, as questions a caller asks of a text apart from any media
type (ltr8-io/ltr8-http#52): whether a code point is a `tchar`, whether a text is a `token` or a
field name and where a run of `tchar` ends, a `quoted-string` and the text it quotes, a value
written as a token where it is one and quoted otherwise, and whether a text is a field value. Each
row names the suite's format first.

The Java's names are those of its `main`, not released, from its pull request for the issue,
[ltr8-io/ltr8-http-java#26](https://github.com/ltr8-io/ltr8-http-java/pull/26). The TypeScript's are
those of its `main`, not released, since ltr8-io/ltr8-http-typescript#21, the Python's of its
`main`, not released, since ltr8-io/ltr8-http-python#13, the Go's since ltr8-io/ltr8-http-go#14, and
the Rust's since ltr8-io/ltr8-http-rust#14. An empty cell says, as elsewhere, that the port has no
such entry point.

**The ruling.** The Java's pull request listed eight choices of its writer. A caller of the library,
tson-java-http, reviewed it and agreed with or accepted each
([the review](https://github.com/ltr8-io/ltr8-http-java/pull/26#issuecomment-7934786522)). The
owner said of them, on 2026-12-22: "I agree with the review's eight choices." The pull request
says "Choices 1 to 8 are ruled as they are stated here." Each is quoted from it below, its
statement without the alternatives it weighs and the reasons it gives:

1. "The names, and the class they sit on. One final class of static questions, `FieldGrammar`, and
   one refusal, `FieldSyntaxException`; `parse…`/`tryParse…`/`is…` as the media type's three
   forms."
2. "`obs-text` is refused, in a quoted string, after a `\` and in a field value, as the media type
   refuses it [...]. A `char` from U+0080 to U+00FF is refused as one above U+00FF is, and a
   surrogate at its first unit."
3. "The other controls of a field value are refused, by §5.5's grammar (`field-vchar = VCHAR /
   obs-text`), with a reason of their own, `CONTROL`, apart from `CR_LF_OR_NUL` [...]."
4. "No question has a maximum length."
5. "The refusal is one kind with no base. It is not a `MediaTypeParserException` [...]."
6. "Every text question takes a range `(text, from, to)` as well as a whole text, its index into the
   caller's buffer, as `MediaTypeParser.parse` does. `tokenEnd` and `tokenStart` are public, as
   scans, since a reader of a field (TSON's diagnostics, `Accept`) finds a token's ends inside a
   larger text. The writer takes a whole value only."
7. "`isTchar` takes an `int`, a code point or a widened `char`, so a caller reading code points asks
   it too."
8. "The field value's value is the text as a `String`, unchanged; there is no type for it."

**Awaiting a ruling.** The questions of a field's whitespace, `isOwsChar`, `owsEnd` and `owsStart`
in the Java, were added after the review, as the pull request's choice 9, and the owner has not
ruled on them. The suite asks them, as `ows-char`, `ows-end` and `ows-start`, and they may change or
go.

| Question | Java | TypeScript | Python | Go | Rust |
| --- | --- | --- | --- | --- | --- |
| `tchar`: whether a code point is a `tchar` | `FieldGrammar.isTchar(c)`, of an `int`, a code point or a widened `char` | `isTchar(c)`, of a `number`, a code point | `is_tchar(char)`, of a `str` of one character | `IsTchar(c)`, of a `rune` | `field::is_tchar(c)`, of a `char` |
| `token`: whether a text is a `token` | `FieldGrammar.isToken(text)`, `isToken(text, from, to)` | `isToken(text, from?, to?)` | `is_token(text)`, `is_token(text, pos, endpos)` | `ValidToken(text)`, `ValidTokenRange(text, from, to)` | `field::is_token(text)` |
| `field-name`: whether a text is a field name | `FieldGrammar.isFieldName(text)`, `isFieldName(text, from, to)` | `isFieldName(text, from?, to?)` | `is_field_name(text)`, `is_field_name(text, pos, endpos)` | `ValidFieldName(text)`, `ValidFieldNameRange(text, from, to)` | `field::is_field_name(text)` |
| `token-end`: where the run of `tchar` from an index ends | `FieldGrammar.tokenEnd(text, from, to)` | `tokenEnd(text, from?, to?)` | `token_end(text, pos, endpos)` | `TokenEnd(text, from, to)` | `field::token_end(text)`, of the run that begins the text |
| `token-start`: where the run of `tchar` that ends at an index begins | `FieldGrammar.tokenStart(text, from, end)` | `tokenStart(text, from?, end?)` | `token_start(text, pos, endpos)` | `TokenStart(text, from, end)` | `field::token_start(text)`, of the run that ends the text |
| `quoted-string`: a read that raises a refusal, answering the text quoted | `FieldGrammar.parseQuotedString(text)`, `parseQuotedString(text, from, to)` → `String` | `parseQuotedString(text, from?, to?)` → `string` | `parse_quoted_string(text)`, `parse_quoted_string(text, pos, endpos)` → `str` | `ParseQuotedString(text)`, `ParseQuotedStringRange(text, from, to)` → `string`, and an `error` | `field::read_quoted_string(text)` → a `Result` of a `Cow<str>` |
| `quoted-string`: a read that answers nothing where it refuses | `FieldGrammar.tryParseQuotedString(text)`, `tryParseQuotedString(text, from, to)` → `Optional<String>` | `tryParseQuotedString(text, from?, to?)` → `string` or `undefined` | `try_parse_quoted_string(text)`, `try_parse_quoted_string(text, pos, endpos)` → `str` or `None` | `TryParseQuotedString(text)`, `TryParseQuotedStringRange(text, from, to)` → `string`, and `false` where it refuses | `field::try_read_quoted_string(text)` → `Option<Cow<str>>` |
| `quoted-string`: a read that answers whether the text is one | `FieldGrammar.isQuotedString(text)`, `isQuotedString(text, from, to)` | `isQuotedString(text, from?, to?)` | `is_quoted_string(text)`, `is_quoted_string(text, pos, endpos)` | `ValidQuotedString(text)`, `ValidQuotedStringRange(text, from, to)` | `field::is_quoted_string(text)` |
| `token-or-quoted-string`: a value written as a token, or quoted | `FieldGrammar.tokenOrQuotedString(value)` → `String`; it raises `FieldSyntaxException` with `QUOTED_CHARACTER` and the index, in UTF-16 units, of the value's first character no quoted string can hold | `tokenOrQuotedString(value)` → `string`; it throws `FieldSyntaxError` with `QUOTED_CHARACTER` and the index, in UTF-16 units, of the value's first character no quoted string can hold | `token_or_quoted_string(value)` → `str`; it raises `FieldSyntaxError` with `QUOTED_CHARACTER` and the index, in code points, of the value's first character no quoted string can hold | `AppendTokenOrQuotedString(dst, value)` → the `[]byte` and an `error`; it answers a `*FieldSyntaxError` with `FieldReasonQuotedCharacter` and the index, in bytes, of the value's first byte no quoted string can hold | `field::write_token_or_quoted_string(sink, value)` → a `Result`, and `field::is_writable_token_or_quoted_string(value)`; it answers `FieldSyntaxError` with `FieldReason::QuotedCharacter` and the index, in bytes, of the value's first byte no quoted string can hold |
| `field-value`: a read that raises a refusal, answering the text | `FieldGrammar.parseFieldValue(text)`, `parseFieldValue(text, from, to)` → `String` | `parseFieldValue(text, from?, to?)` → `string` | `parse_field_value(text)`, `parse_field_value(text, pos, endpos)` → `str` | `ParseFieldValue(text)`, `ParseFieldValueRange(text, from, to)` → `string`, and an `error` | `field::read_field_value(text)` → a `Result` of a `&str` |
| `field-value`: a read that answers nothing where it refuses | `FieldGrammar.tryParseFieldValue(text)`, `tryParseFieldValue(text, from, to)` → `Optional<String>` | `tryParseFieldValue(text, from?, to?)` → `string` or `undefined` | `try_parse_field_value(text)`, `try_parse_field_value(text, pos, endpos)` → `str` or `None` | `TryParseFieldValue(text)`, `TryParseFieldValueRange(text, from, to)` → `string`, and `false` where it refuses | `field::try_read_field_value(text)` → `Option<&str>` |
| `field-value`: a read that answers whether the text is one | `FieldGrammar.isFieldValue(text)`, `isFieldValue(text, from, to)` | `isFieldValue(text, from?, to?)` | `is_field_value(text)`, `is_field_value(text, pos, endpos)` | `ValidFieldValue(text)`, `ValidFieldValueRange(text, from, to)` | `field::is_field_value(text)` |
| A read of a range of a larger text | each `(text, from, to)` above, or `(text, from, end)`; an index counts from the whole text's start | each `(text, from, to)` above, or `(text, from, end)`, `from` and `to` or `end` each optional; an index counts from the whole text's start | `pos` and `endpos` of each above, as the standard library's `re` takes them, each optional; an index counts from the whole text's start | each `(text, from, to)` above, or `(text, from, end)`; an index counts bytes from the whole text's start | a slice of the text, whose start an index counts from |
| A read of octets | | | | `ValidTokenBytes`, `ValidFieldNameBytes`, `ParseQuotedStringBytes` and `ParseFieldValueBytes`, and their `TryParse` and `Valid`, each of `(text []byte, from, to)` | each above but `is_tchar`, of a `str` or of octets |

The questions that await a ruling:

| Question | Java | TypeScript | Python | Go | Rust |
| --- | --- | --- | --- | --- | --- |
| `ows-char`: whether a code point is a field's whitespace, a space or a tab | `FieldGrammar.isOwsChar(c)`, of an `int` | `isOwsChar(c)`, of a `number` | `is_ows_char(char)`, of a `str` of one character | `IsOWSChar(c)`, of a `rune` | `field::is_ows_char(c)`, of a `char` |
| `ows-end`: where the run of spaces and tabs from an index ends | `FieldGrammar.owsEnd(text, from, to)` | `owsEnd(text, from?, to?)` | `ows_end(text, pos, endpos)` | `OWSEnd(text, from, to)` | `field::ows_end(text)`, of the run that begins the text |
| `ows-start`: where the run of spaces and tabs that ends at an index begins | `FieldGrammar.owsStart(text, from, end)` | `owsStart(text, from?, end?)` | `ows_start(text, pos, endpos)` | `OWSStart(text, from, end)` | `field::ows_start(text)`, of the run that ends the text |

### A refusal of the field grammar

| Question | Java | TypeScript | Python | Go | Rust |
| --- | --- | --- | --- | --- | --- |
| A text that is no quoted string or no field value, or a value no quoted string can write | `FieldSyntaxException`, final, an `IllegalArgumentException`, of no sealed base | `FieldSyntaxError`, a `SyntaxError`, of no union with another refusal | `FieldSyntaxError`, a `ValueError`, of no base of the library's: no `MediaTypeParserError` | `*FieldSyntaxError`, of no interface of the library's: no `MediaTypeParserError` | `FieldSyntaxError`, a struct of no enum of the library's: no `MediaTypeParserError` |
| Why | `reason()` → `FieldSyntaxException.Reason` | `error.reason`, a `FieldSyntaxReason` | `error.reason`, a `FieldReason` | `Reason`, a `FieldReason` | `reason`, a `FieldReason` |
| The ten reasons | `NO_OPENING_QUOTE`, `UNCLOSED_QUOTE`, `QUOTED_PAIR`, `QUOTED_CHARACTER`, `AFTER_CLOSING_QUOTE`, `LEADING_WHITESPACE`, `TRAILING_WHITESPACE`, `CR_LF_OR_NUL`, `CONTROL`, `BEYOND_ASCII` | the same ten, as strings | the same ten, as strings | `FieldReasonNoOpeningQuote` ... `FieldReasonBeyondASCII`, whose text is the suite's | `NoOpeningQuote` ... `BeyondAscii` |
| Where | `index()`, in UTF-16 units; every reason names one, and the writer's too, which the suite does not state | `error.index`, in UTF-16 units; every reason names one, and the writer's too | `error.index`, in code points; every reason names one, and the writer's too | `Index`, in bytes; every reason names one, and the writer's too | `index`, a `usize`, in bytes; every reason names one, and the writer's too |
| What is wrong, in words | `detail()` | `error.detail` | the error's message | the error's message | the error's message |

The reason and the index are the suite's, and the same in every port. The index counts code points
in the suite and the Python, UTF-16 units in the Java and the TypeScript, and bytes in the Go and
the Rust (Differences, What a text is). The
writer's refusal is held to its reason, `QUOTED_CHARACTER`, the README's one writer's reason: the
suite states the reason and no index, and a port's own tests hold the index where its refusal has
one (`conformance/cases/README.md`, `token-or-quoted-string`). By the rule of every ltr8 library a
refusal holds nothing of the text.

## Accept

RFC 9110's `Accept` field (section 12.5.1), read by the list rule of section 5.6.1, as questions
of their own (ltr8-io/ltr8-http#53): where each element of a list begins and ends, a media range and
its weight read alone, a field's ranges in order, its canonical text, and the weight it gives a
media type. Each row names the suite's format first.

The Java's pull request for the issue,
[ltr8-io/ltr8-http-java#27](https://github.com/ltr8-io/ltr8-http-java/pull/27), was merged, and
ltr8-io/ltr8-http-java#29 then put its reads in `AcceptFormat`: the rows below name the Java's
`main`, not released, and the choices quote the pull request as it was written. The TypeScript's
`main`, not released, has them since ltr8-io/ltr8-http-typescript#21, in `acceptFormat`, the
Python's `main`, not released, since ltr8-io/ltr8-http-python#13, in `AcceptFormat`, and the Go's
and the Rust's `main`, not released, since ltr8-io/ltr8-http-go#14 and ltr8-io/ltr8-http-rust#14, in
`AcceptFormat`, and the rows name each.

**The ruling.** The owner said, on 2026-12-22: "agree on making the list rule public." It settles
that RFC 9110 section 5.6.1's list rule is a public question, the suite's `list-elements`. It
settles nothing of its names or its shape, which are the pull request's choice 17, below. The pull
request numbers it as its choice 15.

**Awaiting a ruling.** Every other choice the pull request lists, each its writer's. Each is quoted
from it below, by its number there, its statement without the alternatives it weighs, the reasons it
gives and a caller's view beside it, a cut marked `[...]`. A caller of the library, tson-java-http,
reviewed them; its review is no ruling.

1. "Every public name above, and that `MediaRange` carries its weight."
2. "The weight is an `int` of thousandths, 0 to 1,000. [...] No public read of a `qvalue` alone;
   `QualityValue` is package-private, ready for `Accept-Language`, `Accept-Encoding` and
   `Accept-Charset`."
3. "The caller hands over the combined field value, the lines joined in order with `", "` (sections
   5.2 and 5.3). One line's value is a combined value of one line."
4. "The bound: 1,024 code points by default and 8,192 at most, as the media type has. [...] The
   number of ranges and of empty elements is not bounded apart: the length bounds them, and the read
   is one pass."
5. "The refusals are a sealed base of their own, `AcceptParserException`, beside
   `MediaTypeParserException`. [...] The reasons a media type has keep their names; `WEIGHT` is new;
   `MEDIA_RANGE` has no place. [...] A read of `Accept` throws no `FieldSyntaxException`: a fault of
   a quoted string in a range is `AcceptSyntaxException`'s `UNCLOSED_QUOTE`, `QUOTED_PAIR` or
   `QUOTED_CHARACTER`."
6. "A `q` is the weight wherever it stands among a range's parameters, as section 12.5.1 says a
   recipient SHOULD read it, in any case (`Q=`). A parameter after it is the range's:
   `text/html;q=0.5;level=1` is `text/html;level=1` at 0.5. A second `q` is refused,
   `DUPLICATE_PARAMETER` at its name, as a repeated parameter is. A quoted `q` is refused, `WEIGHT`
   at the quote, since the `weight` rule has no quoted form."
7. "`0.` and `1.` are weights, since `0*3DIGIT` admits no digit. `WEIGHT`'s index is the first
   character the grammar does not admit where it stands: `1e0` at the `e`, `0.1234` at the `4`."
8. "The list: §5.6.1.2's rule exactly. Empty elements and whitespace beside a comma are admitted. A
   field value has no whitespace at either end (§5.5), so `" text/html"` (`TYPE_CHARACTER` at 0)
   and `"text/html "` (`TRAILING_WHITESPACE`) are refused, while `" ,text/html"`, `"text/html, "`
   and `"text/html; "` are read. A `"` opens a quoted-string only after `=`, so a stray one ends no
   element early or late."
9. "An empty value, `""` or `","`, is an `Accept` of no range: `ranges()` is empty and every media
   type's weight is 0. [...] An absent field is no value of the type: a request with no field has no
   preference (§12.4.1), and `*/*` gives every media type weight 1."
10. "Matching and precedence: names compare without case and values as `MediaType` compares them
    (`charset` folded, a quoted value equal to its token, all others exact). A range matches a media
    type that has each of its parameters; the media type may have others. Precedence is the kind
    first (`type/subtype` over `type/*` over `*/*`), then the count of parameters; of two as
    specific, the first in the field. A media type no range matches has the weight 0."
11. "A range's type and subtype are RFC 6838 `restricted-name`s, as the media type's are, not RFC
    9110's `token`. [...] `*/html` is refused (`TYPE_CHARACTER` at 0)."
12. "The order of judging: elements from the left, each wholly before the next. Within one, the
    media type's order (the `/`, the type, the subtype, the parameters from the left), and the
    weight's value last, after every parameter. `NO_SLASH` carries the range's first index, where
    the media type's carries none."
13. "The canonical text: each range as a media type's is written, then `;q=` and the weight in the
    fewest digits where it is not 1, joined by `", "`, as section 5.3 advises."
14. "Table 5 is tested as erratum 7138 (verified) corrects it: `text/html;level=3` has 0.3, not the
    0.7 printed."
16. "A media range read alone: `MediaRange.parse`, `tryParse` and `isValid`, and `AcceptParser`'s
    `parseRange` (whole and over a range), `tryParseRange` and `isValidRange`. It reads exactly what
    one element of a list reads, the range and its weight, by the same code (`MediaRange.read`)
    [...]. Its refusals are `Accept`'s, `AcceptSyntaxException` with the same reasons and
    `AcceptConstraintException` for a length. It is held to the parser's `minLength` and
    `maxLength`, 1,024 code points by `MediaRange.parse`. The empty text is no range (`NO_SLASH` at
    0), and whitespace at either end is refused, as at the ends of a field value."
17. "The list rule's names and shape: two static questions of `FieldGrammar`, beside `tokenEnd` and
    `owsEnd`, in their manner, each answering an index and allocating nothing.
    `listElementStart(text, from, to)` is where the next element begins at or after `from`, past
    commas, whitespace and empty elements, or `to` where none is left; `listElementEnd(text, from,
    to)` is where the element that begins at `from` ends, before the whitespace before the first
    comma outside a quoted string, or `to`. [...] It splits and does not judge, so it has no refusal
    [...]. What it answers for a malformed list:" "a quoted string never closed runs to the end,
    commas and all (`a, "b, c` is `a` and `"b, c`);" "a `\` at the end takes nothing, and the string
    is not closed, so it runs to the end;" "a quoted string the grammar refuses, a control in it for
    one, is still stepped over to its closing `"`, so the next element is found;" "a control, a CR
    or LF and a character beyond US-ASCII (`obs-text` among them) are their element's;" "whitespace
    at either end of the field is not the list's, as a field value has none (section 5.5): leading
    whitespace not followed by a comma begins the first element, and trailing whitespace ends the
    last, for the element's reader to refuse. Whitespace beside a comma is the list's." "A `"` opens
    a quoted string wherever it stands, as section 5.5 delimits a comma by one (its `Example-URIs`
    and `Example-Dates`) [...]."

Choice 8's last sentence is the rule choice 17 replaced, and the pull request has not struck it.
The suite reads choice 17: a `"` opens a quoted string wherever it stands, so that `te"xt, a/b` is
refused for `TYPE_CHARACTER` at 2 and not for `NO_SLASH` at 0.

Where RFC 9110 answers, the suite reads the RFC and marks no case: Table 5 as its verified erratum
corrects it (choice 14), `0.` and `1.` as weights by the `qvalue` grammar (choice 7's first
sentence), and a media type no range matches as of weight 0 (section 12.4.3). A `q` is choice 6
wherever the grammar alone would read it otherwise: one before another parameter, which by the ABNF
is a parameter of the range and is the weight only by section 12.5.1's "Recipients SHOULD process
any parameter named "q" as weight, regardless of parameter ordering", a second `q` and a quoted one.
Each is marked. Choices 1, 2, 3 and 5 are of names and types, and no case rests on them: a reason
keeps its name in every port.

What the suite marks of each choice (`conformance/cases/README.md`, The choices):

| Choice | Where the suite holds it | Cases |
| --- | --- | ---: |
| 4, the bound | the family `choice-accept-length` | 249 |
| 6, a `q` the weight wherever it stands | a row of the choices | 38 |
| 7, `WEIGHT`'s index | a row of the choices: every case refused for `WEIGHT` | 1,965 |
| 8, whitespace at either end of a field | a row of the choices | 276 |
| 9, an empty field | a row of the choices | 12 |
| 10, matching and precedence | a row of the choices | 120 |
| 11, a range's names | a row of the choices | 379 |
| 12, the order of judging | a row of the choices: `NO_SLASH`'s index, the elements from the left, and the weight after every parameter | 844 |
| 13, the canonical text | the family `choice-accept-text`, and every `written` of `media-range` and `accept` | 61 |
| 16, a media range read alone | a row of the choices: every case of `media-range` outside the `choice-` families | 793 |
| 17, the list rule's shape | a row of the choices: what a malformed list answers, and the `Accept` cases a quote opened only after `=` would answer otherwise | 506 |

A case may rest on more than one. The media type's rows of a parameter's name, a name repeated and
folding hold 23, 14 and 346 cases of `Accept` and `media-range` as well, which follow the media
type's rules.

| Question | Java | TypeScript | Python | Go | Rust |
| --- | --- | --- | --- | --- | --- |
| `list-elements`: where the next element of a list begins | `FieldGrammar.listElementStart(text, from, to)` | `listElementStart(text, from?, to?)` | `list_element_start(text, pos, endpos)` | `ListElementStart(text, from, to)` | `field::list_elements(text)`, an iterator of `ListElements`, each element's range of bytes, `Range<usize>`, of a `str` or of octets |
| `list-elements`: where the element that begins at an index ends | `FieldGrammar.listElementEnd(text, from, to)` | `listElementEnd(text, from?, to?)` | `list_element_end(text, pos, endpos)` | `ListElementEnd(text, from, to)` | the end of each range `field::list_elements(text)` yields |
| `media-range`: a read that raises a refusal | `format.readMediaRange(text)`, `readMediaRange(text, from, to)` → `MediaRange`, of an `AcceptFormat` | `format.readMediaRange(text, from?, to?)` → `MediaRange`, of an `AcceptFormat` | `fmt.read_media_range(text)`, `read_media_range(text, pos, endpos)` → `MediaRange`, of an `AcceptFormat` | `f.ParseMediaRange(text)`, `ParseMediaRangeRange(text, from, to)`, `ParseMediaRangeBytes(text, from, to)` → `MediaRange`, and an `error`, of an `AcceptFormat` | `format.read_media_range(text)` → a `Result` of `MediaRange`, of an `AcceptFormat`, and `FromStr` of `MediaRange` |
| `media-range`: a read that answers nothing where it refuses | `format.tryReadMediaRange(text)`, `tryReadMediaRange(text, from, to)` → `Optional<MediaRange>` | `format.tryReadMediaRange(text, from?, to?)` → `MediaRange` or `undefined` | `fmt.try_read_media_range(text)`, `try_read_media_range(text, pos, endpos)` → `MediaRange` or `None` | `f.TryParseMediaRange(text)` and its `Range` and `Bytes` → `MediaRange`, and `false` where it refuses | `format.try_read_media_range(text)` → `Option<MediaRange>` |
| `media-range`: a read that answers whether | `format.isValidMediaRange(text)`, `isValidMediaRange(text, from, to)` | `format.isValidMediaRange(text, from?, to?)` | `fmt.is_valid_media_range(text)`, `is_valid_media_range(text, pos, endpos)` | `f.ValidMediaRange(text)` and its `Range` and `Bytes` | `format.is_valid_media_range(text)` |
| A range's type, subtype and parameters | `type()`, `subtype()`, `parameters()` → `Map<String, String>`, the weight not among them | `range.type`, `range.subtype`, `range.parameters`, a frozen array of `MediaTypeParameter` in name order, the weight not among them | `range.type`, `range.subtype`, `range.parameters`, a read-only mapping in name order, the weight not among them | `r.Type()`, `r.Subtype()`, `r.Parameters()`, an `iter.Seq2[string, string]` in name order, and `r.Parameter(name)`, the weight not among them | `range.type_()`, `range.subtype()`, `range.parameters()`, a `Parameters` in name order, and `range.parameter(name)`, the weight not among them |
| A range's weight, in thousandths | `weight()` → `int`, 0 to 1,000 | `range.weight`, a `number`, an integer from 0 to 1,000 | `range.weight`, an `int`, 0 to 1,000 | `r.Weight()` → `int`, 0 to 1,000 | `range.weight()` → `u16`, 0 to 1,000 |
| `accept`: a read that raises a refusal | `format.readAccept(text)`, `readAccept(text, from, to)` → `Accept` | `format.read(text, from?, to?)` → `Accept` | `fmt.read(text)`, `read(text, pos, endpos)` → `Accept` | `f.Parse(text)`, `ParseRange(text, from, to)`, `ParseBytes(text, from, to)` → `Accept`, and an `error` | `format.read(text)` → a `Result` of `Accept`, and `FromStr` of `Accept` |
| `accept`: a read that answers nothing where it refuses | `format.tryReadAccept(text)`, `tryReadAccept(text, from, to)` → `Optional<Accept>` | `format.tryRead(text, from?, to?)` → `Accept` or `undefined` | `fmt.try_read(text)`, `try_read(text, pos, endpos)` → `Accept` or `None` | `f.TryParse(text)` and its `Range` and `Bytes` → `Accept`, and `false` where it refuses | `format.try_read(text)` → `Option<Accept>` |
| `accept`: a read that answers whether | `format.isValid(text)`, `isValid(text, from, to)` | `format.isValid(text, from?, to?)` | `fmt.is_valid(text)`, `is_valid(text, pos, endpos)` | `f.Valid(text)` and its `Range` and `Bytes` | `format.is_valid(text)` |
| A field's ranges, in order | `ranges()` → `List<MediaRange>` | `accept.ranges`, a frozen array of `MediaRange` | `accept.ranges`, a `tuple` of `MediaRange` | `a.Ranges()` → `iter.Seq[MediaRange]` | `accept.ranges()` → `&[MediaRange]` |
| `accept-text`: the canonical text | `Accept.toString()` | `acceptText(accept)`, and `mediaRangeText(range)` of a range | `str(accept)`, and `str(range)` of a range | `a.String()`, and `r.String()` of a range | `Display` of `Accept`, and of `MediaRange` of a range |
| `media-range` and `accept`: the write of a value, the canonical text, under the lengths | `format.write(sink, range)`, `format.write(sink, accept)`, into a `StringBuilder`; `MediaRange.toString()` | `format.write(accept)`, `format.writeMediaRange(range)` → `string` | `fmt.write(accept)`, `fmt.write_media_range(range)` → `str` | `f.Append(dst, accept)`, `f.AppendMediaRange(dst, range)` → the `[]byte` and an `error` | `format.write(sink, &accept)`, `format.write_media_range(sink, &range)`, into a `String` or a `Vec<u8>` |
| `accept`: a field written as given, where the read admits it | `format.write(sink, text)`, of a `String` | `format.writeString(text)` | `fmt.write_str(text)` | `f.AppendString(dst, text)` | `format.write_str(sink, text)` |
| Whether a write would succeed | `format.isWritable(range)`, `isWritable(accept)`, `isWritable(text)` | `format.isWritable(accept)`, `isWritableMediaRange(range)`, `isWritableString(text)` | `fmt.is_writable(accept)`, `is_writable_media_range(range)`, `is_writable_str(text)` | `f.Writable(accept)`, `WritableMediaRange(range)`, `WritableString(text)` | `format.is_writable(&accept)`, `is_writable_media_range(&range)`, `is_writable_str(text)` |
| `accept-weight`: the weight a field gives a media type | `Accept.weight(mediaType)` → `int`, of a `MediaType` | `acceptWeight(accept, mediaType)` → `number`, of a `MediaType` | `accept.weight(media_type)` → `int`, of a `MediaType` | `a.Weight(mediaType)` → `int`, of a `MediaType` | `accept.weight(&media_type)` → `u16`, of a `MediaType` |
| Whether a range matches a media type | `MediaRange.matches(mediaType)` | `mediaRangeMatches(range, mediaType)` | `range.matches(media_type)` | `r.Matches(mediaType)` | `range.matches(&media_type)` |
| `min_length`, `max_length` | `AcceptFormat.builder().minLength(n).maxLength(n).build()` → `AcceptFormat`, each a `long`; `AcceptFormat.STANDARD` is the format of no option | `acceptFormat({ minLength, maxLength })` → `AcceptFormat`, each a `number`; `STANDARD_ACCEPT_FORMAT` is the format of no option | `AcceptFormat(min_length=n, max_length=n)` → `AcceptFormat`, each an `int`; `AcceptFormat.STANDARD` is the format of no option | `NewAcceptFormat(AcceptOptions{MinLength, MaxLength})` → `*AcceptFormat`, each an `*int64`; `StandardAccept` is the format of no option | `AcceptFormat::builder().min_length(n).max_length(n).build()` → a `Result` of `AcceptFormat`, each a `u64`; `AcceptFormat::STANDARD` is the format of no option |
| A read of a range of a larger text | each `(text, from, to)` above; an index counts from the whole text's start | each `(text, from, to)` above, `from` and `to` each optional; an index counts from the whole text's start | `pos` and `endpos` of each above, each optional; an index counts from the whole text's start | `Range` and `Bytes` of each above, `(text, from, to)`; an index counts bytes from the whole text's start | a slice of the text, whose start an index counts from |

The suite asks no question of `MediaRange.matches`, `equals` or `hashCode`: `accept-weight` holds
matching through the weight.

### A refusal of Accept

| Question | Java | TypeScript | Python | Go | Rust |
| --- | --- | --- | --- | --- | --- |
| A text that is no range or no field, or whose length the options refuse | `AcceptParserException`, sealed, an `IllegalArgumentException`, of two kinds | `AcceptParserError`, the type `AcceptSyntaxError \| AcceptConstraintError`, and `isAcceptParserError(e)`; neither is a `MediaTypeParserError` | `AcceptParserError`, a `ValueError`, an `AcceptSyntaxError` or an `AcceptConstraintError`; neither is a `MediaTypeParserError` | `AcceptParserError`, an interface that `*AcceptSyntaxError` and `*AcceptConstraintError` alone implement; neither is a `MediaTypeParserError` | `AcceptParserError`, the enum of `Syntax` and `Length`, `#[non_exhaustive]`; it is no `MediaTypeParserError` |
| A text that is no range or no field | `AcceptSyntaxException`: `reason()` → `AcceptSyntaxException.Reason`, `index()` in UTF-16 units, `detail()` | `AcceptSyntaxError`, a `SyntaxError`: `error.reason`, an `AcceptSyntaxReason`, `error.index` in UTF-16 units, `error.detail` | `AcceptSyntaxError`: `error.reason`, an `AcceptReason`, `error.index` in code points, and the error's message | `*AcceptSyntaxError`: `Reason`, an `AcceptReason`, `Index` in bytes, and the error's message | `AcceptParserError::Syntax`: `reason`, an `AcceptReason`, `index`, a `usize`, in bytes, and the error's message |
| The fourteen reasons | `NO_SLASH`, `TYPE_LENGTH`, `TYPE_CHARACTER`, `SUBTYPE_LENGTH`, `SUBTYPE_CHARACTER`, `TRAILING_WHITESPACE`, `SEPARATOR`, `PARAMETER_NAME`, `UNCLOSED_QUOTE`, `QUOTED_PAIR`, `QUOTED_CHARACTER`, `NO_VALUE`, `DUPLICATE_PARAMETER`, `WEIGHT` | the same fourteen, as strings | the same fourteen, as strings | `AcceptReasonNoSlash` ... `AcceptReasonWeight`, whose text is the suite's | `NoSlash` ... `Weight` |
| A text, or a write, whose length the options refuse | `AcceptConstraintException`: `constraint()` → `MIN_LENGTH` or `MAX_LENGTH`, `bound()` and `count()`, a `long` each | `AcceptConstraintError`, a `RangeError`: `error.constraint`, `MIN_LENGTH` or `MAX_LENGTH`, `error.bound` and `error.count`, a `number` each | `AcceptConstraintError`: `error.constraint`, `MIN_LENGTH` or `MAX_LENGTH`, `error.bound` and `error.count`, an `int` each | `*AcceptConstraintError`: `Constraint`, `AcceptConstraintMinLength` or `AcceptConstraintMaxLength`, `Count` and `Bound`, an `int64` each | `AcceptParserError::Length`: `constraint`, `MinLength` or `MaxLength`, `count` and `bound`, a `u64` each |
| Options that make no format | `IllegalArgumentException` from `AcceptFormat.Builder.build()` | `RangeError` from `acceptFormat`, or `TypeError` for an option of the wrong type | `ValueError` from `AcceptFormat`, or `TypeError` for an option of the wrong type | the `error` of `NewAcceptFormat`, beside a `nil` format | `BuildError` from `AcceptFormatBuilder::build()` |

The reason and the index are the suite's, and the same in every port; every reason names an index,
`NO_SLASH` among them. By the rule of every ltr8 library a refusal holds nothing of the text.

## What the host answers

A text is each language's own, and a media type is a small type of the library's.

**What the host answers rightly, and what it does not**, is in the table. Each was run over the
2,254 media types and texts that are none of the suite, those with no options and given as text,
with Python 3.11 and 3.15 and Go 1.27.5. Rust's standard library reads none. A text that
`email.headerregistry` reads with a defect noted is counted as one it refuses: it reads a text with
no `/` as `text/plain`, and of a name repeated in one case it keeps the first value, each with a
defect. Of a name repeated in two cases, `a=b;A=c`, it keeps the last and notes none.

| Question | Python, `email.headerregistry` | Go, `mime` |
| --- | --- | --- |
| What it takes that the suite refuses, of 1,215 | 423: any character beyond ASCII in a name, and a name repeated in two cases, among them | 330: `texthtml`, `*/*`, `text /plain`, a name over 127 characters, and a line feed about a `;` |
| What it refuses that the suite takes, of 1,039 | 21: an empty parameter, `text/html;;a=b` | 10: the same |
| What it reads otherwise | 8: `charset` is not in lower case | 97: 87 where `"\b"` is read with its `\`, 8 where `charset` is not in lower case, and 2 where a name with `*` is joined or decoded, by RFC 2231 |
| Writing | none of one spelling | five of 1,039 differ beside its space after `;`: a `{` or a `}` is written with no quotes |
| Why and where | no | no |

So each port reads and writes a media type by itself, and none hands a text to its host.

## Beside the names

**The Python.**

- It is imported as `ltr8.http`, of the package `ltr8-http`. `ltr8` is a namespace package that the
  libraries of the family share. Its names are imported from `ltr8.http`: `from ltr8 import http`
  names a module of the standard library's name.
- A text is a `str`, and an index counts code points. No read takes `bytes`, which is a `TypeError`,
  so the port declares that it lacks `octets`. It asks the cases of a lone surrogate, since a `str`
  holds one.
- A text, and the one argument of `parameter`, `is_media_type_name` and 1.0.0's `violation`, is
  given by place alone, and each option by keyword alone. On its `main`, not released, so is the
  value a write is given, and each argument of a refusal's method.
- A character is judged against ASCII's and never by `str.isalnum`, `\d` or `re.IGNORECASE`, which
  take letters and digits of other scripts. `$` matches before a line feed that ends the text, so no
  pattern ends in it.
- The length of a text is its code points, a lone surrogate one, which ltr8-unicode-units answers
  for a `str` as the length of its range, with no count.
- **The index of a refusal is an `int`, or `None` for `NO_SLASH` alone**, as proposed, since it
  names no position. -1 would be an index in Python, where `text[-1]` is the last character.
- **A refusal by an option holds no media type**, and no refusal holds anything of the text, in a
  field or in its message. A caller who wants the media type reads the text with no option on the
  media type, and asks `parser.violation(media_type)` which option it breaks. That read is given the
  same `max_length`, where the parser raises it. On its `main`, not released, the caller asks
  `fmt.is_writable(media_type)` of a format with the options, or writes the media type and reads
  the refusal's `constraint`, or gives a write refusal of its own, which is handed the constraint
  and the canonical text.
- **A parser holds its options resolved.** Each unset option is at its value, 1,024, 0 and `True`,
  and the names of `types` and `suffixes` are in lower case, without a repeat, in ascending order.
  So two parsers are equal, with one hash, where their options so held are, and two that are equal
  answer every text alike: `types=["B", "a", "a"]` and `types=("a", "b")` make one parser, and so do
  `max_length=1024` and none. On its `main`, not released, a format holds its options so, `types`
  and `suffixes` as a `frozenset`, shown and pickled in ascending order, and two formats are equal
  where their options so held and their refusals are.
- **No class is made of `MediaType` or of `MediaTypeParser`**: either refuses a subclass with a
  `TypeError`, since a subclass could change what `violation` and `==` read. `MediaType(...)` is a
  `TypeError` too, since a media type is made by a read. On its `main`, not released, the same holds
  of `MediaType`, `MediaTypeFormat`, `MediaRange`, `Accept` and `AcceptFormat`, and
  `MediaType(...)`, `MediaRange(...)` and `Accept(...)` are each a `TypeError`.
- An option is unset where it is `None`. An empty list admits nothing, and is refused. `types` and
  `suffixes` take any iterable of `str` but a `str`, which is a `TypeError`: `types="text"` would be
  four names. A `bool` is no length, and a length that is a `float` is no `int`: each is a
  `TypeError`.
- **A format's own type takes the bare names**, on its `main`, not released: `read`, `try_read`,
  `write` and `is_writable` are of a `MediaType` in a `MediaTypeFormat` and of an `Accept` in an
  `AcceptFormat`, and a second type keeps a name for it: `read_str`, `read_value`, `write_str`,
  `write_value`, `read_media_range` and `write_media_range`.
- **A type is told by the object's own type**, on its `main`, not released, and never by
  `isinstance`, which asks an object's `__class__`: an object whose `__class__` says it is a `str`,
  an `int` or a `MediaType` is judged as what it is.
- **A `str` is read and written by the `str` it holds**, on its `main`, not released: no method of
  a subclass handed to a read, a write or a check is run, and a value read from one holds plain
  strings.

One of these parts from the proposal that the port was written from: the proposal had a refusal that
holds the media type, as `error.media_type`. Two settle what the proposal left unsaid, how a parser
holds its options and whether a class is made of the two. The index is `None` for no position, as
proposed.

**The Go.**

- A text is a `string`, which holds any bytes, and an index counts bytes. One read serves a text and
  its octets. On its `main`, not released, each read of a format has a read of a range of a `[]byte`
  beside it, as `ParseBytes`, which judges the octets where they are. The port asks the cases of
  `octets`, and declares that it lacks `lone_surrogates`.
- `MediaType` holds a slice, so `==` does not compile, and `Equal` is the comparison. `String()` is
  a key of a map: two media types are equal where their texts are.
- **The zero `MediaType` is no media type**, since no read gives one. Its type, subtype and text are
  empty, and it is the value beside an error. `MarshalText` refuses it, so a field of JSON that may
  hold none is `omitzero`, or a pointer.
- **`UnmarshalText` reads to the default length, 1,024 code points**, whatever parser made the
  value. So a media type longer than that, which a parser with a raised `MaxLength` reads, is
  written by `MarshalText` and refused when it is read as text. A length past the default is a
  developer's choice, and a decoder of a stranger's text makes none. A field that may hold one is a
  `string`, read by that parser.
- `MaxLength` and `MinLength` are each a `*int`, unset where `nil`, and `AllowParameters` a `*bool`,
  since it is true until it is set. Go 1.26 writes them as `new(64)` and `new(false)`. On its
  `main`, not released, the lengths of `MediaTypeOptions` and `AcceptOptions` are each an `*int64`,
  written `new(int64(64))`, and `RefuseParameters` is a `bool`, false where unset. `Types` and
  `Suffixes` are unset where `nil`; one that is empty and not `nil` admits nothing, and is refused.
  The parser keeps its own copy of the lists.
- **The zero `MediaTypeParser` reads with no option**, to the default length. It is what
  `NewMediaTypeParser` makes of no option, and what stands beside its `error`, so a caller who
  ignores that error reads with no option at all. A parser holds maps, so `==` on two does not
  compile. On its `main`, not released, the format beside an error of `NewMediaTypeFormat` is `nil`,
  and `StandardMediaType` is the format of no option.
- **A refusal holds nothing of the text**, neither in a field nor in its message, so it can be
  logged. So a refusal by an option holds no media type. A caller who wants it reads the text with
  no option on the media type, and asks `parser.Violation(mediaType)` which option it breaks. That
  read is given the same `MaxLength`, where the parser raises it. On its `main`, not released, the
  caller asks `f.Writable(mediaType)` of a format with the options, or writes the media type and
  reads the refusal's `Constraint`, or gives a `WriteRefusal` of its own, which is handed the
  constraint and the canonical text.
- A `MediaTypeReason` and a `MediaTypeConstraint` are each a `string`. A later version may add one,
  so a `switch` over one has a `default`. A new kind of refusal is a change a caller sees.
- The package is `httpfield`, in the module `ltr8.io/http`. Its caller imports
  the standard library's `net/http` too, and of two packages named `http` one has to be renamed at
  each import. Each name of the media type says `MediaType`, since other fields join it: on its
  `main`, not released, `Accept` and the field grammar.

**The Rust.**

- A text is anything that gives its bytes, a `str` or bytes that may be no UTF-8, and an index
  counts bytes. One read serves both. The port asks the cases of `octets`, and declares that it
  lacks `lone_surrogates`.
- The type is `type_()`, since `type` is a word of the language.
- A `MediaType` is made by a read and by nothing else.
- **A refusal holds nothing of the text**, neither in a field nor in its message, so it can be
  logged. So a refusal by an option holds no media type. A caller who wants it reads the text with
  no option on the media type, and asks `parser.violation(&media_type)` which option it breaks. That
  read is given the same `max_length`, where the parser raises it. On its `main`, not released, the
  caller asks `format.is_writable(&media_type)` of a format with the options, or writes the media
  type and reads the refusal's `constraint`.
- A length is a `usize`, unset where the builder is not given it, and on its `main`, not released, a
  `u64`. It cannot be given the six the suite states below zero, two of the media type's and four of
  `Accept`'s; the contract's section The length of a text says what the reader does with them. An
  empty list admits nothing, and is refused. A setter called twice keeps the second.
- **A parser borrows its lists**, so it is a `MediaTypeParser<'a>`, which is `Copy`. A list made
  while the program runs has to outlive the parser. The builder, its setters and `build` are
  `const`, so a parser of constant lists can be a `static`. On its `main`, not released, so is a
  format: a `MediaTypeFormat<'a>`, `Copy`, its builder `const`.
- Two parsers are equal where they were made of the same options, a list being the same names in the
  same order. One given the default as its `max_length` admits what one with none admits, and is not
  equal to it. On its `main`, not released, two formats are equal where the options in force are, so
  one given the default is equal to one with none.
- The names are imported from `ltr8_http`, of the crate `ltr8-http`, which needs `alloc` and not the
  standard library, and has one dependency, `ltr8-unicode-units`, which needs `alloc` too.
