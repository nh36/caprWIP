# Germanic Foma source engineering

The campaign began at `59baee495c5ca07a0b538b49cec0b8623b310dda` (remote
`update`, 2026-12-04). The final Foma source is `789bff8193937bd6eb1f0419f0f508a51e627471`;
its SHA-256 is `af70cfe2372059fc14ac92301a675442b707b3d6e0a64923028bc0d55626bcf9`.
The original checkout, Hay branches, and production `update` were left alone.

## What changed

The audit scanned all 449 starting definitions for repeated unions, duplicate
bodies, replacement contexts and reusable structures, then ranked candidates by
readability, cost, and equivalence risk. The four source commits are separable:

| Priority | Candidate | Decision and evidence |
|---|---|---|
| A | Expanded consonant unions, exact nasal/liquid sets, and a repeated consonant exclusion | Reuse named sets. High readability benefit; low risk and little expected construction benefit. Do not equate different vowel, stress, dorsal, palatal or daughter-stage inventories. |
| B | Identical guards in `OEMedLongShort`, `OEWsPalatalDiphthongization`, `EAFNasalSpirantLengthening`, `PGmcNasalLossBeforeX` and `PNWGmcFinalHighShort`; identical mappings in `OEVelarFricativePalatalization` | Share one guard across the mappings or list alternative contexts after one mapping. High readability benefit; compiler comparison confirms the original machines. SC052 stop/geminate scoping and SC059 clause sequencing stay intact. |
| C | Repeated boundary/onset patterns and short nuclei | Name the onset and short nucleus; use `MonosyllableRewrite` for the nucleus mapping. Moderate readability benefit; exact relation checks preserve stage-specific onsets, final codas and the separate final-z deletion. |
| D | Duplicated foot-context composition and 28 singleton onset-marker guards | Reuse the segment-run acceptor, factor the common suffix of `FootCtx`, and share the singleton guard without changing the preceding serial cluster rules. Exact comparison; measurable local construction benefit. |
| Deferred | Duplicate surface onset/coda and daughter-specific inventories; alphabet filters; wholesale onset-marker factoring; large cascade compositions | Keep independently meaningful inventories and filters. Combining the serial marker moves into one replacement, including a leftmost-longest trial, failed native comparison (47 states/478 arcs versus 61/981); do not adopt it. The largest composition is valuable to optimize but is also a named dependency of the stage model and experiments. |

For example, `PNWGmcFinalHighShort` formerly repeated its context:

```foma
define PNWGmcFinalHighShort Ctx([
    {*ī} -> {*i} || EnglishStarVocalic EnglishStarConsonant+ _ .#.,
    {*ū} -> {*u} || EnglishStarVocalic EnglishStarConsonant+ _ .#.
]);
```

Now both mappings share the context:

```foma
define PNWGmcFinalHighShort Ctx([
    {*ī} -> {*i},
    {*ū} -> {*u}
        || EnglishStarVocalic EnglishStarConsonant+ _ .#.
]);
```

The old open-monosyllable rule spelled out `.#. [EnglishStarConsonant |
EnglishPalatalConsonant]* _ .#.`. It now reads
`Ctx(MonosyllableRewrite({*ō}:{*ū}, OEOnset, 0))`. The native helper
uses `Mapping -> || .#. Onset _ Coda .#.`; it is a contextual rewrite, not
a substitution of a whole-word acceptor for a replacement context.

The published code excerpts had to match the live definitions exactly. Only
those fenced snippets were synchronized; scholarly prose, citations, comments,
chronology and the lexical catalogue were not rewritten. Regeneration updates
source hashes, index locators and rendered publications, not scientific results.
The history guard verifies the exact approved source spellings before projecting
them back into older source-bound tests. The first strict pass exposed six
historical assertions tied to the old spelling and one live SC097 test extractor
that did not recognize parameterized definitions. The historical guards now
compare to the pinned spelling and the live extractor reuses its one existing
compile with the full definition closure. No tests, compiler invocations,
runtime fixtures, sweeps, or concurrency changes were added to either lane.

## Measurements

Both trees used the same arm64 canonical backend, pinned Foma `0.10.0alpha`
(executable SHA-256 `b2e1c7d8bc966624367cd03c9ccfad04760eac6f2e64d49403639f865b89e824`).
Production timings ran `foma -l fsts/germanic.txt -e quit` in an empty output
directory inside the already-running container. Line-buffered definition
output gives interval timings; Linux child resource usage gives CPU and peak
RSS. Neither side used saved definitions or the compilation cache. Filesystem
page caches were not flushed.

| Measurement | Starting | Engineering |
|---|---:|---:|
| Source lines / definitions / UTF-8 bytes | 4,306 / 449 / 183,704 | 4,317 / 454 / 180,776 |
| Source lines with a context delimiter `\|\|` | 444 | 391 |
| Published Foma blocks over 90 characters | 17 of 127 | 7 of 127 |
| Production wall time, one sample | 185.00 s | 157.03 s |
| Production user + system CPU | 180.65 + 4.27 s | 150.35 + 6.61 s |
| Production peak RSS | 5,447,952 KiB | 5,450,212 KiB |
| Rule-prefix build wall, three-run median | 4.89 s | 3.27 s |
| `MPSyll` construction interval, same runs | 1.67 s | 0.25 s |
| Canonical stage build plus wrapper checks, one observed run | ~223 s | ~260 s |
| Batch full-trace extraction after build | ~4 s | ~3 s |

The prefix ends before `EnglishPreModernChanges`: single measurements for A,
B and C were 6.50, 8.45 and 6.18 s under variable load, so they do not
establish individual speedups. The clear local gain is the singleton block
construction. Its minimized network remains **61 states, 981 arcs**. The
largest intermediate, `EnglishProtoToOE`, remains **2,392,335 states,
31,734,200 arcs (484.2 MB)** and took about 130 of the starting 185 seconds.
The whole-build timings are single observations and the separate stage-build
timings do not confirm an end-to-end speedup. Peak memory is effectively
unchanged.

| Export | States / arcs, unchanged | Compressed bytes, start → engineering |
|---|---:|---:|
| Old English A | 188,946 / 2,066,370 | 4,350,895 → 4,350,893 |
| Old English B2 | 190,054 / 2,071,728 | 4,375,658 → 4,375,658 |
| Modern English | 215,305 / 2,021,411 | 5,118,447 → 5,118,448 |
| Dutch | 41 / 555 | 1,554 → 1,554 |
| German | 446 / 6,161 | 6,568 → 6,570 |

For lookup, one `flookup` subprocess per repetition loaded the prebuilt
network in the running container. Forward batches used 64 passes over 412
distinct corpus inputs and controls. Inverse batches used three passes over a
fixed subset of long forward outputs; initial screening excluded probes that
exceeded one second or 500 KB of output. Empty-stdin timings measure load
and process overhead separately. The inverse sample is not an exhaustive
performance census; some inverse applications enumerate very large sets.

| Export | Forward batch (ms) | Inverse batch (ms; distinct inputs) | Empty stdin (ms, range of direction medians) |
|---|---:|---:|---:|
| Old English A | 251.1 → 250.6 | 482.9 → 478.7; 5 | 183–185 → 182–186 |
| Old English B2 | 250.2 → 253.1 | 481.6 → 483.3; 5 | 184–185 → 184–187 |
| Modern English | 235.8 → 233.2 | 1,336.6 → 1,330.7; 3 | 194–195 → 188–194 |
| Dutch | 10.1 → 10.5 | 1.3 → 1.3; 12 | 1.3 → 1.1–1.3 |
| German | 13.1 → 11.3 | 8.2 → 7.3; 12 | 1.7–2.1 → 1.6–2.0 |

These are three-run medians with no concurrent campaign build. All ten
direction-by-export response digests matched byte for byte. The timings
show no consistent lookup improvement.

## Equivalence and validation

All **131** exported machines (122 cumulative OE checkpoints, four production
daughters and five application binaries) were identical after decompression
and removal of the generated network name. Binary size differences are
serialization noise. Of 114 compared components and wrapper instantiations,
112 serialized identically; the two remaining monosyllable networks passed
native comparison and had identical reachable paired-label graphs and sigma
after renumbering. This proves identity of the compiled machines in the pinned
runtime, not a general decision procedure for arbitrary transducer pairs or
a claim that the inherited Old English model is functional or total.

Fresh baseline and candidate traces agreed on all 404 entries across 122
physical stages, including firing populations and final output multisets.
The generated sandbox and execution manifest did not change.
Both application captures were identical except for Foma source SHA; they
include 404 live entries, 394 historical comparison rows, 124 paradigm
probes and 18 controls per arm. A remained **404 admitted, 395 matches,
9 mismatches**; B2 remained **404 admitted, 396 matches, 8 mismatches**.
Neither had an ambiguous selected output. The B2 protected 380-row
fingerprint and scientific baseline were not refrozen. Additional live
controls preserved parser rejection of `ggai` and `g-géua`, parser admission
and final outputs for `ɣó` and `ɣá`, and the `sáiwalōi`/`sáiwalôi` distinction.
The selected-output SHA-256 fingerprints remained
`68389eb6e1d739263d1b92d40d55c8e725f16026af724c400709aaa3e36aeb66` (A) and
`61497bca835cfcb47d4a660570999ba71e175b54f078e3a7943a3705988074fe` (B2).
The canonical refresh and status both passed. The interaction table was
recomputed and is byte-identical (150 pairs: 107 commute, 43 do not); only
its definition-closure provenance changed. Index emission and form tables
likewise retained their contents apart from shifted code-listing locators.
The strict Docker book build passed with exact executable-order parity,
zero unresolved references, and a clean print index. The combined draft
and standalone reader were rerendered; identical-content introduction and
lexical-volume PDFs were not committed again.

The exact final tested source, tests and publication commit is
`5e0ccc07fa3d369b0f88512c1fd0fbc10745469c`. The strict receipts record the
full validation mode, exact command and an unchanged worktree identity.
From `Germanic/tests`, `python3 -m pytest -q --ignore=test_evidence_interface.py`
passed **2,156 tests and 10,249 subtests** in 10:00. The five skips were
the separately invoked historical-replay lane, not current-runtime tests.
`python3 -m pytest -q test_evidence_interface.py` then passed **26 tests**
in 4:05, including the exclusive canonical rebuild. The report commit adds
no Foma, test, or publication dependency to that tested state.

The most worthwhile follow-up is to prototype associating composition with
the already-admitted prefix without losing the unrestricted named bundle
used by tools. Keep it private until aligned networks, stage traces, all
daughter exports, and cold wall/CPU/RSS runs establish whether the
reassociation is worth the tooling trade-off.
