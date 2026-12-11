# Where the ports differ on purpose

A difference between two ports is a defect in one of them unless it is listed here. An entry says
what differs, why, and whether it changes an answer: one that does has a rule in the conformance
suite, named in the entry, so that the suite expects it and nothing else.

## Capability declarations

A port declares each capability of the suite it lacks, and its reader skips exactly the cases a
declaration marks ([`conformance/cases/README.md`](../conformance/cases/README.md),
Capabilities). No case of this suite marks a capability.

| Port | Declares it lacks |
| --- | --- |
| Java | nothing |
| TypeScript | nothing |

## Ones that change an answer

None.

## Ones that change no answer

None.
