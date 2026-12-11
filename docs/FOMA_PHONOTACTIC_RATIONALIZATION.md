# Germanic Foma foundations: Campaign V

The comparison base is `a2321b7fe96be8b4f1f54c0f90891d4b2b5b57b7`, not
`update`. This is a source refactor of the existing two-tape grammar, not a
change to historical analyses or a migration of Dutch. See the [separate
scientific assessment](FOMA_PHONOTACTIC_ASSESSMENT.md) for deferred questions.

## Baseline inventory and dependencies

The [baseline inventory](foma-foundations-baseline.json) contains the
comment-stripped definitions, direct in-source dependencies (`uses`), and
reverse consumers (`used_by`) at the comparison revision. These are definition
references, not historical chronology edges. They do not include top-level
export commands or calls made by Python tools.

| Layer | Exact membership and interpretation |
|---|---|
| Lexical consonants | 20 one-to-one mappings: stops `p b t d k g`; fricatives `f s z θ ð x ɣ`; nasals `m n ŋ`; liquids `l r`; glides `j w`. Each maps to its atomic starred counterpart. `ɣ` is onset-only in the singleton edge sets; `n g` and single `ŋ` are different input labels. |
| Plain lexical nuclei | `a e i o u y` and the written acute/grave variants of `a e i o u`; acute and grave mark primary and secondary stress, respectively. Long oral `ā ē ī ō ū`, trimoric `ô`, and the separately spelled primary-stress forms `ḯ ḗ` are in `pgrmLongVowel`, along with long nasal `ǭ`. `pgrmNasalVowel` has short `ą ę ų`; it is not the set of all nasal vowels. |
| Lexical diphthongs | Atomic `ai au eu iu` and `ái áu éu íu`, mapped to the corresponding atomic starred labels. A lexical shape built from `a i` would instead map to two labels; surface serialization of unstarred forms can conceal the distinction. |
| Operational vowels | The broad `PGmcStarVowel` is a cascade alphabet, not an inventory of reconstructed Proto-Germanic. It includes front unrounded (`e ĕ i æ ɛ`), front rounded (`y ø œ`), low/back (`a ɑ o ɔ u ʊ`), central (`ə ɜ ʉ`), and quantity/stress variants. The executable front class includes `ʉ`, so it is not identical to the phonetic grouping. `ã` is precomposed long nasal low *ą̄*, `ǭ` long nasal rounded, and `ǽ` secondary-stressed fronted *à*, not stressed long *ǣ*. The English short, long, and mutation classes are separate operational subsets; `ô` is supplied explicitly to `EnglishStarAlphabet` and selected rules. |
| Operational consonants | `PGmcStarConsonant` is the lexical consonant alphabet plus *β. The English palatal class also admits later *ʧ/*ʤ/*ʝ/*ʃ/*ç/*ʒ and lexical *j; the labial class admits later *v. Velars include *k/*g/*ŋ/*x/*ɣ, not only the two velar stops. The coronal class is defined by exclusions; neither it nor the operational *m/*n set should be repaired by linguistic intuition. |
| Product and transient labels | The starred diphthong alphabet additionally holds breaking, back-mutation, palatal-diphthongization and contraction products. Short vs. long are operational distinctions used by weight-sensitive rules. `{*Kn}`, `{*Gn}`, `{*áeu}`, `{XS}`, `*GH` and `ᵇ` are intermediate symbols; `{*ᵘ}`, `{*ᶜ}` and `{*ᶠ}` represent contextual/prosodic information. Such labels do not imply reconstructed phonemes. |
| Daughter surface tokens | Dutch, German, English and Old English have distinct `*SurfaceVowel` and `*SurfaceConsonant` sets. E.g. German uses atomic `pf` and `ts`; Dutch uses atomic `ɛɪ` and `œy`; English uses atomic `aɪ` and `ɪə`; Old English allows atomic `sc`, `sċ`, and a separate `ˈ` token. Each word filter is a positive repetition of a vowel-bearing shape, with up to three consonant tokens on each side per shape; the boundary between two shapes can thus allow more than three consonant tokens. |

The older unstarred `ProtoWord` used by `DutchReflexes` has a strong nucleus,
optional clusters, up to two coda cores, and up to two weak templates. Its
consonants, nuclei and quantity conventions are not the two-level inventories.
The two-level `pgrmWord`, used directly by German, has distinct light, heavy
and nasal-root templates, optional `bi`/`ga` prefixes, and a compound branch
with a deleted hyphen, bounded linking vowels, and a heavy tailed second root.
The heavy-root relation is a lexical template, not a universal historical
definition of syllable weight: compare the independent `Hv*` domains in the
Old English cascade.

`EnglishProtoNative` adds sentence markers and nine additional `PGWeakTails`
for specified prefixed/unprefixed strong or nasal roots. `PGCellRaw` adds heavy
roots followed by zero or more restricted vowel-plus-singleton-coda stem
increments and one explicitly enumerated ending. `EnglishProtoInput` prefers
the native upper domain before trying the productive parser; `SC047ProtoInput`
prefers the result of that union before adding its extra branch. Both preserve
the `_unambpart` constructions. `PGCellInput` is not that production parser:
the source documents that its factored tokenization re-exposes a pinned
delayed-alignment defect if composed back into admission.

`pgrmWeakTailVowel` originally has 80 arms and 78 distinct pairs. The duplicates
are `as` and `ōr`. Its lexical shapes include stem-forming `-il-`, `-īn-`,
weak-verbal sequences such as `-ijaną`/`-ōdē`, the numeral tail `-wōr`, and
purpose-built diagnostic forms at different points in the cascade.
`pgrmInputTailVowel` adds exactly `aizōz` and `izōz`; they must not propagate
to conditioning. `EnglishWeakTailVowel` adds `{*ɔ̆}` to the full paired
`pgrmWeakTailVowel` relation, not merely its starred range. A-restoration
subtracts its own strong-O tail exceptions, and the Modern English uses
retain their own narrower surroundings. The older `EnglishWeakTailVowelStar`
has no in-source consumer but is exported and probed by
`verify_sc017_nasal_vowel.py`, so it is not dead code.

### External and documentary consumers

`oe_pipeline.py`, `generate_oe_sandbox.py`, and `rebuild_oe_bins.sh` build
the production and stage paths. `sc047_models.py` and
`build_germanic_models.py` use the SC047 admission gate for Model A/B2.
`artifact_graph.py` uses `EnglishProtoInput` for interaction claims;
`cascade_interaction_harness.py` and the SC004 and Anglo-Frisian experiment
tools also instantiate named input relations. The trace tools label and
report the gate but are not its definition owners. Publication reads
generated provenance and traces, so a change of spelling can require
regeneration even if all pairs and derivation bodies remain unchanged.

The base `pgrmWeakTailVowel` body has **no named executable dependency**.
`EAFFinalZDeletion`, `PWGmcFinalBareALoss` and `PWGmcEarlyIApocope` occur
in the explanatory īn-stem comment, not in the grammar. The old prefix
experiment's raw-text scan therefore overapproximated cache invalidation;
its transitive route through that comment is not an executable dependency.

`PGmcStarGraveVowel` is used by the SC037 historical controls even though
production does not instantiate it by name. `EnglishStarFricative`,
`EnglishStarConsonantNoLabial`, and `EnglishStarCoronal` have no executable
consumers found in the tracked Foma, tools or tests; they were retained
rather than treating a reference audit as authority to retire an identifier.

## Candidate selection

| Candidate | Readability / expected construction gain | Main proof risk |
|---|---|---|
| Reuse singleton consonant pairs; factor residual onset and coda shapes | High / uncertain | The 19 singleton codas and the four medials are reused directly. Explicit paired-label factoring preserves the same 22 residual onsets and 112 complex codas with no additions or losses. The 12 redundant onset alternatives are `bl br dr fl fr gl gr kl kr mr nr pr`. |
| Factor fixed tail shapes | High / uncertain | Keep two tapes and atomic `ai`. Explicit paired factoring preserves 78 distinct paths and their sigma. The īn stem has bare and four explicitly bounded suffixed forms. |
| Reuse the heavy-root relation, the full starred diphthong set and the bounded surface edge | Medium / small | Check independent exports, helper substitution, both inventories and inherited tokenization. |
| Generalize stem classes, rewrite productive admission, or migrate Dutch | Not an equivalent cleanup | Defer; no Cartesian broadening, parser replacement or dialect migration. |

**Rejected experiment:** composing bare lexical cluster/tail acceptors with
a general segment-mapping closure is not interchangeable with direct
paired factoring in the pinned compiler. It retained unused upper labels
in the medial, coda and tail sigmas. More importantly, the tail retained
its 78 original paths **and** gained an `a i` upper path with split lower
`* a * i` rather than the original atomic `{ai}:{*ai}`. A static list of
listed shapes missed that compiled path. The adopted source uses direct
paired alternatives; no wildcard or delayed-alignment assumption is needed.

## Reproduction

Use the isolated backend and the repository's pinned Foma. Copy the complete
base and candidate sources to distinct paths in the container; copy the
baseline inventory to a writable mounted directory. All build output paths
must be new. For each source run:

```sh
python3 tools/foma_foundations_experiment.py --source "$source" \
  --inventory "$inventory" --out "$foundations"
python3 tools/foma_composition_experiment.py reference --source "$source" \
  --out "$production"
python3 tools/foma_composition_experiment.py reference --stages \
  --source "$source" --out "$stages"
python3 tools/foma_composition_experiment.py reference --research \
  --source "$source" --out "$research"
```

Invoke the first driver with `--compare BEFORE AFTER --inventory "$inventory"`
for the named relations and the existing composition driver with
`--compare BEFORE AFTER --inventory canonical` (or `stages`, `production`,
`research`, as appropriate). The exact inventory rejects missing, additional,
non-regular and reused files. The proof compares normalized serialization or
an isomorphism of the reachable input/output-labeled graph, including epsilon,
finality and the complete sigma. Domain/range equality or corpus agreement
alone is insufficient. Independent graphs need not be isomorphic to encode
the same relation, so an unmatched graph is not in itself a counterexample.

The matched benchmark lanes use Foma wall time, child user/system CPU and
peak RSS from the existing cold driver, not Docker startup, archive hashing
or cache lookup. Compiler completion timestamps are cumulative and include
diagnostic reporting; do not infer sub-millisecond definition savings from
them. Lookup uses the existing `--lookup` mode with
`foma-composition-inverse-queries.json`, which separates empty-process launch
from batches. The opt-in experiment does not add a compilation, subprocess
sweep, fixture or concurrency change to normal pytest. The two adapted
historical source guards still assert their original exact conditions after
checking the precisely pinned grammar delta.

## Exact equivalence observed

| Independent networks | Normalized serialization | Identical paired-label graph |
|---|---:|---:|
| 176 foundational relations | 146 | 30 |
| 131 canonical exports (including application A/B2) | 129 | 2 |
| Unrestricted `EnglishProtoToOE(?*)` | 1 | 0 |

No named relation changed state or arc count. Examples: residual-plus-general
onset `44/98`, complex coda `83/178`, weak tail `114/172`, native English
`694/4182`, productive `PGCellRaw` `252/1922`, English gate `1313/8612`,
and SC047 gate `1353/8884` (states/arcs). The canonical trace body hash is
`3bea92502a5d9d4e38730ab5bb4aee01446751cd32d52c306705814dea37deb8`
in both revisions (404 entries, 122 checkpoints). The new A/B2 capture
differs only in `fst_sha256`; both application graphs and all recorded
corpus, paradigm and control results are unchanged: A matches 395 and B2
matches 396, each with 404 accepted and no ambiguity. The frozen production
baseline is still 404 accepted, 396 matched, eight mismatched and zero
ambiguous. The unrestricted research network is unchanged at 2,392,335
states and 31,734,200 arcs.

72 paired forward/inverse probes cover tokenization, stress, both admission
gates and daughter filters. Native `gai` has both `*g*a*i` and `*g*ai`;
the final English gate rejects it instead of using the singleton productive
analysis. The weak tail accepts atomic `ai` and rejects inverse `*a*i`;
`aizōz` is accepted only by the input-tail extension. `nxwst` and `ngj`
round-trip; their excluded neighbors do not. `gód-anaz` is admitted,
`gód--anaz` is not, and Old English `ˈsċea` is admitted without admitting
a second stress marker.

Canonical regeneration changed provenance, not the frozen baselines or
interaction matrix outcomes. The first strict serial run on `da9cf7a3`
reported one failure: its immediate parent was intentionally an intermediate
source-review commit with an outdated generated trace. The automatic
historical guard stays unchanged. Running
`incremental_regression.py --reference a2321b7fe96be8b4f1f54c0f90891d4b2b5b57b7 --fail-on-change --no-refresh`
on `da9cf7a3` compared the two authenticated source-and-trace states with no
Foma invocations and found no changes across the 404 entries or 122
checkpoints. The final strict run had a valid immediate predecessor and
used the unmodified automatic guard.

## Computational results and recommendation

The [machine-readable evidence](foma-phonotactic-results.json) records
individual timings, archive sizes, normalized and paired-graph proof
digests, probe outputs, and exact tested revisions. Raw logs and independent
archives were retained locally, not committed. All measurements used the
same arm64 backend image and Foma 0.10.0alpha; the production and stage rows
each use three cold trials per source, with no competing full builds or
validation lanes. The trials were collected in separate baseline and candidate
blocks, not randomized.

| Cold lane | Base wall median (range), s | Candidate wall median (range), s | CPU median, base → candidate, s | Peak RSS median, base → candidate, KiB |
|---|---:|---:|---:|---:|
| Production | 49.54 (41.81–58.89) | 41.95 (41.95–42.63) | 49.53 → 41.95 | 1,012,512 → 1,012,592 |
| Production plus checkpoints | 125.05 (110.17–132.49) | 107.69 (107.10–112.44) | 125.00 → 107.67 | 1,902,696 → 1,902,688 |

The lower observed wall medians do **not** establish a construction speedup:
the fastest base production run was at least as fast as the candidate, the
checkpoint ranges overlap, the minimized sizes and memory are unchanged
for practical purposes, and the early grammar definitions together finished
within approximately 30 ms in the named-export runs. The single cold
unrestricted build was 130.82 s versus 132.37 s. The bounded lookup workloads
gave byte-identical responses in both directions for Dutch, German, English,
Old English, and B2; representative Old English median batch times were
0.275 → 0.270 s forward and 0.516 → 0.508 s inverse, including process launch.
These small differences do not warrant a performance claim.

**Validation:** canonical refresh and read-only status completed cleanly.
Strict serial and exclusive passed at `658c2b36161ca89ce143830a79a7d1846cdb19d1`
(2,165 tests and 10,249 subtests, five intentional historical-replay skips;
then 26 exclusive tests). Strict publication completed separately on
`da9cf7a35c28bbcaace7f1373de918817d2b96e0`: all four PDF layout-text digests
match the certified render, and the two regenerated model companion texts
also match. The difference between the two tested revisions is only this
engineering report, not a publication input. No frozen baseline was rebuilt.

Recommend adopting the source refactor for readability and maintenance:
it reduces the FST from 4,322 to 4,135 lines without changing admission,
conditioning or outputs. No scientific proposal in the separate assessment
is part of this recommendation.
