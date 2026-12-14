# The questions, and what each port calls them

A port is the same questions in its language's idiom. This is the map: a question in the first
column is asked of every port, under the name its row gives. A name a port adds or changes is
added or changed here in the same change. An empty cell says the port has no such entry point.

The names are those of each port's first implementation, but for the length of a text, whose rows no
port has yet. Before a port's first version its names are free; after it, a rename is a major
version.

## The value

| Question | Java | TypeScript |
| --- | --- | --- |
| A media type | `MediaType`, a final class | `MediaType`, frozen plain data under a branded type |
| Its type and its subtype, in lower case | `type()`, `subtype()` | `mediaType.type`, `mediaType.subtype` |
| Its parameters, by name, no name twice | `parameters()`, a sorted `Map<String, String>` | `mediaType.parameters`, a frozen array of `MediaTypeParameter`, `{ name, value }`, in name order |
| One parameter's value, by its name in any case | `parameters().get(name)`, the name in lower case | `mediaTypeParameter(mediaType, name)` |
| Its structured syntax suffix, or none | `suffix()` → `Optional<String>` | `mediaTypeSuffix(mediaType)` → `string` or `undefined` |
| Equality | `equals`, `hashCode` | `mediaTypesEqual(a, b)` |
| A media type made from where its parts stand in a text | `MediaType.of(text, from, to, slash, subtypeEnd)` | |

## The media type format

| Question | Java | TypeScript |
| --- | --- | --- |
| A read that raises a refusal | `MediaType.parse(text)`, `parser.parse(text)` | `parseMediaType(text)`, `parser.parse(text)` |
| A read that answers nothing where it refuses | `MediaType.tryParse(text)`, `parser.tryParse(text)` → `Optional` | `tryParseMediaType(text)`, `parser.tryParse(text)` → `undefined` |
| A read that answers whether the text is one | `MediaType.isValid(text)`, `parser.isValid(text)` | `isValidMediaType(text)`, `parser.isValid(text)` |
| A read of octets | | |
| A read of a range of a larger text | `parser.parse(text, from, to, value, refusal)`, `reader.read(text, from, to)` | |
| Why and where a text is refused, answered without raising | `parser.parse(text, value, refusal)`, a `MediaTypeRefusal` | `mediaTypeRefusal(text)`, `parser.refusal(text)`, frozen data or `undefined` |
| The refusal that raises as `parse` does | `MediaTypeRefusal.throwing()` | |
| The value a read makes, the caller's own | `MediaTypeValue`, given the text and where its parts stand | |
| A value that is one of a fixed set of media types where it equals one | `HeldMediaTypes.holding(...)`, `HeldMediaTypes.COMMON`; `mediaTypes()`, `parse(text)`, `parse(text, from, to)`, `of` | |
| A read bound once to what it answers | `parser.reader(value, refusal)` → `MediaTypeReader` | |
| The write: the canonical text | `toString()` | `mediaTypeText(mediaType)` |

## The restricted-name format

| Question | Java | TypeScript |
| --- | --- | --- |
| Whether a text is a `restricted-name` | `MediaType.isRestrictedName(name)` | `isMediaTypeName(name)` |

## Options

| Question | Java | TypeScript |
| --- | --- | --- |
| The making of a parser from options | `MediaType.parser()` … `build()` | `mediaTypeParser(options)` |
| The greatest length of a text, in octets of its UTF-8, 1,024 unless it is set and 8,192 at most | `Builder.maxLength` | `maxLength` of `MediaTypeParserOptions` |
| The least length of a text, in the same octets | `Builder.minLength` | `minLength` |
| The options on the media type | `Builder.allowParameters`, `types`, `suffixes` | `allowParameters`, `types`, `suffixes` |
| The options as the parser holds them | `minLength()`, `maxLength()`, `allowParameters()`, `types()`, `suffixes()` | `parser.options`, a `ResolvedMediaTypeParserOptions` |
| The parser with no option set | `MediaTypeParser.ANY` | |
| The judgement of a value by the options | `parser.violation(mediaType)` → `Optional<Constraint>` | `parser.violation(mediaType)` → the constraint or `undefined` |
| Options no parser is made with | `build()` throws `IllegalArgumentException` | `mediaTypeParser` throws `RangeError` |
| Every way options admit nothing, as data | | `mediaTypeOptionViolations(options)`, each a `MediaTypeOptionViolation`: `rule`, a `MediaTypeOptionRule`, `option`, a `MediaTypeOption`, and `message` |

## A refusal

| Question | Java | TypeScript |
| --- | --- | --- |
| A text that is no media type | `MediaTypeSyntaxException` | `MediaTypeSyntaxError`, a `SyntaxError` |
| Why | `reason()` → `MediaTypeSyntaxException.Reason` | `error.reason`, a `MediaTypeSyntaxReason` |
| The fourteen reasons | `NO_SLASH` … `DUPLICATE_PARAMETER` | the same fourteen, as strings |
| Where, or no position | `index()`, -1 for none | `error.index`, absent for none |
| What is wrong, in words | `detail()`; `MediaTypeSyntaxException.detail(text, from, to, reason, index)` of a refusal's arguments | `error.detail`, and `detail` of a refusal |
| The text refused | `text()` | |
| A media type the options refuse, or a text of a length they refuse | `MediaTypeConstraintException` | `MediaTypeConstraintError`, a `RangeError` |
| Which option or rule | `constraint()` → `Constraint`: `MIN_LENGTH`, `MAX_LENGTH`, `ALLOW_PARAMETERS`, `TYPES`, `SUFFIXES` | `error.constraint`, a `MediaTypeConstraint`, the same names |
| The media type the options refused, or none where its length was refused | `mediaType()` → `Optional<MediaType>` | `error.mediaType`, absent for none |
| A refusal answered without raising, as data | the arguments of `MediaTypeRefusal`'s `syntax`, `constraint` and `length` | `MediaTypeSyntaxRefusal`, `MediaTypeConstraintRefusal` |

The reason, the index and the constraint are the same in every port, and the constraint is named
as its option is, in the port's own casing. The message, the text quoted, the media type refused
and any cause are each port's own.
