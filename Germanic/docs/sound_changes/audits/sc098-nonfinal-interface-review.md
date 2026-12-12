# SC098 nonfinal interface review

## Identity

- **SC ID:** SC098; `PWGmcUnstressedWordFinalIApocope`.
- **Branch:** `engineering/sc098-nonfinal-interface`, based on the
  exact engineering source at `23ad59d8e26891cf70bc0dacbfe8f5bae718453a`.

## Question

Can the selectable A and B2 models carry the independently supplied
sentence-unstressed/nonfinal context past lexical foot annotation,
without changing any previously supported string pair?

## Current state (before any edits)

The historical registry and the SC098 adjudication classify short
`i/u` loss after a heavy syllable in explicit sentence-unstressed,
phonologically final context. The ordinary citation and weak-final
contexts are already supported. Nonfinal input can pass admission;
SC098 relocates its context marker, and the lexical foot stage rejects
the relocated marker. The selected lexical metadata and all lexical
accent notation are unchanged.

## Diagnosis

Carry nonfinal status by branch membership between the foot stage
and SC063. Admit exactly one leading raw nonfinal mark, run the
original early stages, and release exactly one relocated trailing
mark immediately before `OEStressFootContext`. The branch omits only
SC063's outer final right-flank alternative, retaining the additional
edge checks inside its medial condition. Unite it with the original
branch immediately after SC063 and run the shared tail once. The
scientific capture and canonical citation networks still run the
original cascade. The selectable binary and FST editor use the same
application composition.

The separately generated endpoint domain is disjoint from the
old one. A mark is context metadata, not part of a protoform or
surface. Inverse lookup in the editor/native path projects one
context at a time. The published board path tests its selected
protoform in that same context rather than enumerating the open
inverse relation. Invalid or mixed raw annotation combinations do
not activate this branch. The actual A and B2 application bins
match the direct disjoint unions by complete paired-label graph
comparison. For example, the newly supported nonfinal inverse of
`īei` has 25,647 distinct inputs (41,354 paths) in A and 22,983
distinct inputs (37,182 paths) in B2. The previous raw inverse
paths in the other contexts are unchanged.

Both complete first-loss scans have just three rejecting stages after
marker release: `OEEwLongDiphthong` (e.g. pre-stage `*aeu`),
`OEMedUnstressedILowering` (e.g. pre-stage `*ee`), and
`OldEnglishSurface` (e.g. standalone `*ǭ`). These independently
existing alphabet or surface restrictions do not retain the explicit
nonfinal mark. Neither the release operation nor the altered SC063
branch removes any admitted input from the domain at its seam.

## Literature

The existing SC098 adjudication and Ringe and Taylor, pp. 41–42, 55,
57–58, distinguish weak sentence context and phonological finality
from lexical accent. Persisting the context by branch membership is
an engineering operation. Outputs such as nonfinal `ízwiz → īei`
are predictions of the candidate, not attestations.

## Historical analysis

The stage and scope in the existing Proto-West Germanic adjudication
are unchanged. The explicit branch does not infer context from
spelling, extend apocope to lexical stress classes, or alter ordering.
It implements the already stated exclusion of nonfinal forms, not a
new historical restriction. There is no analogy claim and no new
chronology edge.

## Verdict

**Retain the SC098 historical adjudication; review independently as
an application-interface extension.**

`Registry-verdict: SC098=REFORMULATE`

## Propagation

The new export changes the selectable Old English A/B2 application
paths only. It does not replace production `old_english.bin`, the
unrestricted relation, or the frozen scientific baseline. The tests
use existing provisioned-model runs and add forward, inverse, and
invalid-annotation controls, reusing the same context projections
for both native and board checks. No additional model build or
broader fixture is introduced by the test. The provisioner itself
does more Foma work because it assembles two context-aware
application endpoints; the canonical capture path without
application binaries does not.

The independent direct union and the candidate's shared suffix
have identical paired-label graphs in both models. Model A has
258,613 states and 2,761,161 arcs; B2 has 260,577 states and
2,770,350 arcs. The old/new upper-domain intersection is empty, so
the extension preserves every old pair, not just selected outputs.
The complete selected scientific trace and both model capture bodies
were unchanged by canonical refresh.

In single cold Model A builds with other review work running, the
baseline, shared suffix and independent direct union took respectively
77.0, 194.0 and 202.8 CPU seconds; peak resident memory was 818,
1,119 and 818 MiB. The shared suffix is cheaper in CPU than the
direct union but has higher peak memory. Median forward lookup batch
times were 0.753, 1.222 and 2.298 seconds, respectively; median
inverse batches took 14.177, 25.911 and 23.609 seconds. These timings
include lookup and output handling; the inverse output populations
are not matched. These are not an isolated throughput benchmark.

For example, nonfinal `ízwiz` predicts `īei` (citation `īe`,
weak-final `ēow`). The context-specific native inverse for `īei`
contains 25,647 distinct inputs in A and 22,983 in B2; the
selected-board inverse is intentionally limited to verified
published candidates. The native inverse sets contain predictions,
not attestations.

## Residue

An explicit nonfinal input is not a promise that it survives the
existing segmental, stress or surface gates. The model is not a
connected-speech or phrasal transducer and provides no contextual
attestation. See the independent semantic-review evidence for the
rejection partitions and the cold construction comparison.
