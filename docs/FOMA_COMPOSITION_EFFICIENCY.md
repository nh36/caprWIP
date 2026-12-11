# Foma composition efficiency

The comparison points are production `59baee495c5ca07a0b538b49cec0b8623b310dda`,
source elegance `60f0681c51a4f410c2355de1cb04a542ab9bb768`, and the
admission-first candidate `6b68b3b9781affddacc93129f2bf9bfacb2a93d5`.
The original branch, corpus, scientific baseline, and historical order remain
unchanged. This is a compilation change, not a sound-law change.

## Architecture

Previously Foma eagerly built the unrestricted `EnglishProtoToOE` rule
composition before `OldEnglishCore` composed it with `SC047ProtoInput` and
`EarlyGermanicConsonantPipeline`. The same rule sequence now lives in a native
Foma function:

```foma
# capr:bundle
define EnglishProtoToOE(Input) [
    Input
    .o. PGmcNasalLossBeforeX
    ...
];
# capr:bundle
define OldEnglishCore EnglishProtoToOE([
    SC047ProtoInput .o. EarlyGermanicConsonantPipeline
]);
```

The argument is the full existing input relation and prelude, not a corpus
filter or a new phonotactic restriction. `oe_pipeline` projects the call to
the same logical prelude and historical bundle, so stage owners, identifiers,
scientific positions, and publication order are unchanged. The generated
sandbox remains byte-identical. Associativity is what allows
`Prelude .o. [Law1 .o. Law2 ...]` to become
`[Prelude .o. Law1 .o. Law2 ...]`; none of the operands changes position.
Bundle annotations precede the native definitions: the pinned Foma version
can interpret an inline `#` in function text as an executable token.

| Consumer | Actual dependency |
|---|---|
| Old English export, editor A, generated sandbox | Admitted input. The sandbox still sources production and then builds cumulative checkpoints. |
| Model B2 and active A/B2 capture | The same physical order read from `oe_pipeline`; B2 swaps its existing adjacent block. Definition-image loading already restores native Foma functions. |
| Modern English, Dutch, German | No dependency on `EnglishProtoToOE`; Modern English shares earlier component definitions, not this OE composition. |
| Order sensitivity and interaction assays | The logical order, selected components, or an explicitly constructed variant; none needs the eager unrestricted production object. |
| Explicit unrestricted research | `EnglishProtoToOE(?*)` on demand. A caller that needs a different parser can supply it instead; the SC004 comparison uses `EnglishProtoInput` without the production prelude, as before. |
| Historical and publication guards | The exact source is still inspected. The new historical projection checks both wrapper bodies against the pinned previous spelling before handing control to the unchanged first-campaign guard. No study data or archived experiment was rewritten. |

On the first cold campaign-I run, the eager bundle appeared at 154.82 s
(484.2 MB, 2,392,335 states, 31,734,200 arcs) and the admitted core at
164.49 s. On the first admission-first run, the same core appeared at
24.97 s (25.2 MB, 218,161 states, 1,652,946 arcs). The candidate's largest
ordinary named definition by states was the unaffected Modern English
`EnglishReflexes` (31.1 MB, 266,074 states, 2,039,169 arcs); the final OE
reflex network was slightly larger by arcs (31.5 MB, 188,946 states,
2,066,370 arcs). These are completed networks reported by Foma, not a
measurement of every transient automaton or of process memory.

Source size barely changes: 4,306 lines / 449 definitions at production,
4,317 / 454 after source elegance, and 4,322 / 454 with admission-first
composition. No law list is duplicated. The checkpoints themselves are
also unchanged in size: the largest by states is `OEWsIoMerger` (237,813
states, 1,863,862 arcs), and by arcs it is `OldEnglishSurface` (188,946
states, 2,066,370 arcs).

The explicit unrestricted call still costs about as much as the reference:
134.54 s versus 138.14 s, both peaking at about 5.45 million KiB RSS in
one cold observation each (common definitions and archive writing included).
The 2,392,335-state, 31,734,200-arc networks use different binary encodings
but have identical reachable paired-label graphs and sigmas. The unrestricted
relation is neither removed nor built during ordinary production.

## Cold builds

Medians of three runs in each lane. CPU is user plus system time; RSS is
the compiler's peak, not the size of the exported archive.

| Revision | Production wall / CPU (s) | Production RSS (KiB) | Production + 122 stages wall / CPU (s) | Stage RSS (KiB) |
|---|---:|---:|---:|---:|
| `59baee49` | 150.32 / 150.27 | 5,448,152 | 197.28 / 197.14 | 5,450,032 |
| `60f0681c` | 134.78 / 134.74 | 5,450,208 | 195.58 / 195.53 | 5,449,928 |
| Admission-first | 42.44 / 42.43 | 1,012,492 | 104.13 / 104.10 | 1,906,760 |

Relative to source elegance, production took **69% less wall time and 81%
less peak RSS**; the stage build took **47% less time and 65% less peak
RSS**. Host load varied: the slowest candidate was still faster than the
fastest reference in each lane. The stage lane still builds all checkpoints;
the production lane does not build them. Neither lane includes trace
extraction or Model B2 application-bin compilation.

An extra cold run of the actual checked-in source, not a generated prototype,
took 41.93 s and 1,012,512 KiB RSS. Its four normalized production exports
match the matched admission-first lane.

The direct flat expression and eight-law grouping were screened with one
production build each (63.57 s and 63.02 s, respectively, versus 86.90 s
for the first native-function pilot). Flat and native produced the same
normalized output. Grouping used slightly more RSS and produced a different
OE serialization. The pilots were not matched and do not establish an
advantage or a graph proof for grouping. The flat version also removes the
named research entry point. Neither is preferred to the native function.

## Follow-up experiments

The stage-only reuse pilot exports the final cumulative checkpoint instead
of separately building and exporting the production OE cascade. It took
81.83 s wall, 81.81 s CPU and 1,754,536 KiB RSS in one unpaired run. All
126 exports were graph-identical to the ordinary admission-first stage
build. This is worth pursuing as a diagnostic-lane optimization, not as a
production dependency on the sandbox. The prototype rewrites the export
script and moves compilation across the production/diagnostic boundary;
its end-to-end benefit is not established by one run.

For `MPSyll`, an epsilon-paired rewrite of the 28 singleton mappings kept
the consonant on both tapes instead of using a class-to-class mapping.
It changed the paired graph (61 states in both, 981 to 969 arcs), although
1,305 synthetic forward probes agreed. This is insufficient to adopt it:
the smaller graph is not proof of preservation, and the total probe builds
were just 1.67 s versus 1.48 s. The serial cluster moves are unchanged; the
first campaign's failed attempt to combine them was not repeated.

`MPShort` and `HvS` already reuse `EnglishStarShortNucleus`. The heavier
patterns differ in their treatment of trimoric nuclei, and nearby vowel
shortenings differ in output and shielding conditions. None warranted
another abstraction or an identifier rename. Future source simplification
should start with a demonstrated shared relation, not similar spelling.

## Semantic evidence

The fresh candidate was compared against **each** reference across 131
exports: four production networks, 122 cumulative checkpoints, and five
application networks (A, B2, Modern English, Dutch and German). All 129
other networks match after removing generated Foma names. Production OE
and application A have different serializations but the same paired-label
graph and sigma in every revision. The production OE archive remains
about 4.35 MB; the savings are in construction, not the finished network.
This compares the whole compiled
relation, not just forms attested in the corpus. It does not claim that a
pair of different graphs necessarily defines different relations.

The incremental comparison of newly generated canonical traces found no
change in any of the 404 selected derivations across 122 stages, including
raw stage fidelity. Both active captures match source elegance after
excluding only `fst_sha256` and `pipeline_sha256`. This includes the
physical order, 404 active corpus rows, 124 paradigms and 18 targeted
queries in each model. The selected results are still 395 matches and nine
mismatches in A, and 396 matches and eight mismatches in B2; neither has
ambiguous or rejected selected rows. Order, sandbox, interaction matrix,
frozen baseline and lexical inputs are unchanged.

Canonical refresh updated source and bin provenance in the full trace and
equivalence report, pipeline provenance in the survey and A/B2 capture,
and downstream lexical and A/B2 publication receipts. Companion PDFs
were regenerated for those receipts; their extracted text is unchanged.
No historical assertions were relaxed. The source projection checks both
wrapper definitions before using the older exact-source adapter. Consolidating
archived projections would not affect runtime cost and was deferred.
The consecutive-version guard rejected a draft history with a stale
predecessor report; the review history commits the source and its canonical
provenance together.

## Lookup and trace extraction

The fixed forward and inverse payloads gave byte-identical responses across
the three revisions, including duplicate outputs. Median batch wall times
(original / source elegance / admission-first, seconds) were:

| Network | Forward, 412 inputs × 64 | Inverse, 3–12 inputs × 3 |
|---|---:|---:|
| Old English (A) | 0.252 / 0.253 / 0.250 | 0.493 / 0.484 / 0.474 |
| Old English (B2) | 0.276 / 0.262 / 0.276 | 0.484 / 0.480 / 0.477 |
| Modern English | 0.236 / 0.233 / 0.234 | 1.327 / 1.324 / 1.339 |
| Dutch | 0.010 / 0.011 / 0.010 | 0.001 / 0.001 / 0.001 |
| German | 0.013 / 0.013 / 0.013 | 0.007 / 0.007 / 0.007 |

Empty-input startup took about 0.18–0.21 s for the large networks and
1–2 ms for Dutch and German. The standalone all-row trace extraction from
canonical bins took 2.35 / 2.45 / 2.07 s wall in one run each. Neither
measurement establishes an application-time speedup; the gains are in
construction.

## Reproduction

Use the canonical arm64 backend image
`sha256:a5e586ac0343df2f113cb3854ec9f0104472b3ec222ca6d29158667f57b05648`,
Foma `0.10.0alpha`, executable SHA-256
`b2e1c7d8bc966624367cd03c9ccfad04760eac6f2e64d49403639f865b89e824`.
Work in an isolated Compose project. From the campaign-I worktree, put
the original input in the same container and run the experimental driver
(replace `$driver` with its path in this branch):

```sh
git show 59baee49:Germanic/fsts/germanic.txt |
  docker compose exec -T backend sh -c 'cat > /tmp/capr-composition-update-59baee49.foma'
docker compose exec -T backend python3 - reference --source /tmp/capr-composition-update-59baee49.foma < "$driver"
docker compose exec -T backend python3 - reference < "$driver"
docker compose exec -T backend python3 - lazy < "$driver"
```

For a cold build of the checked-in candidate rather than the prototype, run
`reference` from the candidate worktree. The prototype was made from the
campaign-I file and instantiates the same rules and call; it does not switch
the mounted data, stage artifact, or runtime between comparisons.

For each full-stage measurement add `--stages`; for the explicit unrestricted
reference and lazy cost add `--research` instead. `left`, `group8`, `reuse
--stages`, `marker-reference`, and `marker-paired` reproduce the exploratory
variants. Use `--out /usr/app/<private-directory>` to retain binaries
outside the tracked tree. The driver reports Foma-child wall/CPU/peak RSS
and completed network sizes, not Docker startup, export hashing, or Python
overhead. Each compiler invocation starts empty and uses no definition image
or compilation cache. Filesystem caches are not flushed.
The first candidate stage run preceded the rotating queue; the individual
observations and exact execution order are in
[`foma-composition-results.json`](foma-composition-results.json).

For a proof from canonical bins, use
`python3 "$driver" --compare <reference-backend> <candidate-backend>`.
It removes the generated network names before hashing the serialization.
Where serialization differs, it hashes the sorted sigma and a breadth-first
numbering of the reachable deterministic graph over input/output label pairs,
including epsilon and finality. Equality of those graphs is stronger than
agreement on a wordlist; the procedure refuses nondeterministic paired-label
graphs rather than guessing at their equivalence.

Lookup uses `--lookup /usr/app/<inverse-queries.json> --out /usr/app/<bin-dir>`
with the checked-in query file copied into the container. This reuses the
first campaign's bounded inverse sample; it is not an exhaustive inverse
census. The fixed forward set has 412 inputs. The driver records all three
batch and empty-input timings per direction plus response digests.
Time `python3 tools/oe_full_trace_report.py --all --output <private-output>`
inside each revision's backend against its canonical manifest and bins,
separately from compilation.

## Validation and recommendation

`adjudicate.py --refresh` and `--status` reported `CONTROL PLANE CLEAN`
and `STATUS OK`. The strict publication command below passed, including
index checks, negative fixtures and internal references. Rerendered book
PDFs had identical extracted text; validation-only PDF and log churn was
not retained.

```sh
INDEX_VERBORUM_STRICT=1 ASSEMBLY_KEEP_DEBUG_TEX=1 \
  bash Germanic/docs/assembly/build_capr_book_draft_docker.sh
```

On clean commit `6b68b3b9781affddacc93129f2bf9bfacb2a93d5`, the full
serial lane passed 2,156 tests and 10,249 subtests with five skips;
the exclusive evidence lane passed 26 tests. Both were recorded with
`adjudication_control.run_logged` at Level C, using `--validation-mode=full`:
`python3 -m pytest -q --ignore=test_evidence_interface.py`, then
`python3 -m pytest -q test_evidence_interface.py` from `Germanic/tests`.
This report and the results data are the only changes after that commit;
they are not a new exact-commit execution receipt.

**Recommend the admission-first native function for production review.**
It removes the costly unrestricted construction from normal builds without
changing the admitted relation, order, checkpoint exports or explicit
research path. Keep checkpoint reuse as a diagnostic experiment and keep
the current marker rules. Nothing was merged or redeployed.
