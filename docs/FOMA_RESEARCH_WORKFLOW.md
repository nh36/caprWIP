# Foma research workflow economy

The [integration candidate](FOMA_INTEGRATION_CLOSEOUT.md) is
`a2321b7fe96be8b4f1f54c0f90891d4b2b5b57b7`. This report is on a separate
branch. It changes no model, research result, build command or validation
gate. The [checkpoint and prefix experiments](
https://github.com/nh36/caprWIP/blob/64e8a83569f1005d89b37b4ac345c6903a2bcc39/docs/FOMA_INCREMENTAL_BUILD.md)
remain opt-in, not certification inputs.

## Integration certification

The candidate was tested in a new detached worktree with the pinned
arm64 Foma `0.10.0alpha` backend. No previous runtime artifacts were
restored. The first refresh cold-built the canonical production and
stage exports and rebuilt the application models, then stopped because
a declared local text holding had not been provisioned. Supplying the
existing holdings allowed refresh to reach `CONTROL PLANE CLEAN` and
the read-only check to reach `STATUS OK`, without rebuilding the
same valid binaries or changing tracked sources. Strict serial passed
2,165 tests and 10,249 subtests with five intentional historical-replay
skips, followed by 26 exclusive tests (534 s and 210 s wall, respectively).
Both receipts identify a clean `a2321b7f`. The exclusive lane independently
exercised a fresh canonical evidence rebuild. A separate fresh canonical
trace matched the committed body for all 404 entries across 122 checkpoints.
The hardened comparator matched the independent `59baee49` reference on
all 131 expected archives: 129 normalized serializations and two complete
paired-label graph identities, including the parser and both model exports
in the inventory.

A accepted all 404 selected inputs with 395 matches; B2 accepted all
404 with 396 matches and eight documented mismatches. Neither produced
an ambiguous selected output. The B2 migration fingerprint remains
`61497bca835cfcb47d4a660570999ba71e175b54f078e3a7943a3705988074fe`.
Strict publication passed from the clean candidate in 482 s, including the
index and reference checks. Its only tracked output changes were four
regenerated PDFs, all with extracted text identical to the tracked
versions. No regeneration was committed. The
[certification record](foma-integration-certification.json) records the
runtime identity, command durations, receipts by hash and proof results.
`update` is still at
`59baee49`; see the [guarded fast-forward command](FOMA_INTEGRATION_CLOSEOUT.md#integration-command-not-executed).
No deployment was made.

## What the workflow actually costs

The sample is deliberately small: completed SC083, SC034 and SC127
adoptions with command receipts, with SC006, SC123 and SC124 journals
as a check on how often validation was repeated. These are elapsed
seconds from original command receipts, not deltas between journal
entries. They describe the original runtimes and workload; do not
extrapolate them to a typical adjudication or add overlapping operations.

| Activity | Observed elapsed time |
|---|---:|
| SC083 formal firing census (`--evidence`, forced canonical bins) | 744 s |
| SC083 private isolated compile / separate component census / comparison of three captured alternatives | 599 s / 1 s / 1 s |
| SC083 finalization with stale inputs / repeated warm finalizations | 920 s / 96, 92, 92 s |
| SC034 refresh with stale runtime / warm refresh / status | 894 s / 67 s / 33–35 s |
| SC127 successful finalization / warm refresh / warm status | 954 s / 64 s / 33–34 s |
| Final strict serial + exclusive, SC083 / SC034 / SC127 | 754 + 409 s / 727 + 410 s / 620 + 256 s |
| Successful strict book render, SC083 / SC034 / SC127 | 434 / 570 / 500 s |

Provenance: the SC083 ordinary, isolated-compile and final command receipts;
the SC034 `legacy-refresh`, `ae61f9fc-refresh`, `c6575fdf` validation
and `strict-render` receipts; and the SC127 `finalization`, level B,
`e4a06e2c` validation and `strict-render` receipts. The SC083 private
compile and initial evidence overlapped, so their times are not a serial
budget. The SC034 render belongs to `0aac4f1f`, not the later exact
strict test revision. The SC127 finalization also regenerated stale
downstream outputs; its production-bin, trace and model nodes were fresh
by the time that command ran. It is not a timing for compilation.

On `a2321b7f`, three small isolated host runs (seconds, in order) measured:

| Command | Observations |
|---|---:|
| `python3 Germanic/tools/adjudicate.py SC006 --prepare` | 0.248, 0.163, 0.141 |
| `python3 Germanic/tools/incremental_regression.py --reference 59baee49 --no-refresh` | 1.984, 2.167, 1.985 |
| `python3 -m pytest -q --validation-mode=portable Germanic/tests/test_sc047_adjudication.py Germanic/tests/test_sc047_models.py::test_adoption_capture_is_bound_to_active_source_and_preserves_historical_controls` | 2.658, 2.260, 2.264 |

The committed-state comparison reported zero Foma calls and zero changed
derivations or endpoints across 404 entries and 122 checkpoints. Focused
portable validation passed four tests and skipped one runtime test; it is
not a replacement for live evidence. For component costs on this source,
Campaign II measured a 42.44 s median cold production compile, and
Campaign III measured 122.74 s median diagnostic compiler wall and a
101.94 s independent A/B2 application run. In the matched diagnostic
runs, trace extraction itself took 2.16–3.17 s once the compiled exports
were available. That debug extraction is not the cost of a full
holding-dependent refresh. The earlier bounded lookup benchmark measured
about 0.18–0.21 s for empty-input startup on the large networks; that
includes process startup and archive loading, not just transduction.

## Eliminate invocations before changing the compiler

The strongest avoidable repeat in the sample is SC083: the 96 s and
92 s warm finalizations started from the same complete source identity,
passed the same propagation check, and rebuilt no runtime nodes. The
second cost **92 s**; journal the first valid receipt instead of running
it again for the same state and purpose. The SC006 journal records two
serial attempts and SC123 three, each with a single successful exclusive
run after repairs. SC083 and SC127 each recorded a failed serial attempt
before the final successful lanes. Their strict renders took four and
three attempts respectively, with intervening failures and input repairs.
These are not evidence that the final strict or render lanes are
redundant. SC124 recorded one successful validation cycle; SC034 and
SC127 already reused some exact prior receipts. The journals do not count
every exploratory attempt, and there is no measured across-project
savings or production latency claim from changing these practices.

1. **Inspect first.** Use `--prepare`, the registry, rule definitions and
   `--preflight` before reserving the backend. Formal `--evidence` is a
   fresh canonical firing census, not a cheap probe: it intentionally
   forces the stage build even on unchanged source. Collect it for the
   adjudication as required; revisit the existing valid evidence while
   discussing the same revision instead of repeating it per alternative.
2. **Explore privately.** Use the protocol's immutable snapshot and
   `Snapshot.compile_isolated` with only the components, probes or
   remainder that the question requires. A bounded counterfactual is
   not a proof over the formal input domain. Batch related probes using
   existing lookup interfaces; compare captured alternatives without
   recompiling them. A disposable common-definition image pays off only
   across variants with the same common source and runtime. Existing
   validation already shares one per session; the earlier five-assay
   matched selection went from 719.05 s to 577.72 s including preparation
   ([profile](CI_VALIDATION.md#isolated-common-definition-reuse)).
   `compile_cache.py` is checksummed, image/source/tool-keyed whole-build
   reuse for explicit SC035 historical replay, not an ordinary cache or
   a fresh certificate. There is no measured basis for another cache or
   for persistent lookup workers.
3. **Regress the candidate.** Choose focused Level A owners and use
   portable only when the question is static or capture-bound; run the
   actual live owners for behavioural questions. For example, the
   SC083 historically labelled “focused” suite took 622 s and overlapped
   the full serial selection on the same revision. Do not select heavy
   whole modules merely to rerun their coverage immediately in Level C.
   `incremental_regression.py --no-refresh` compares provenance-valid
   captured reports and fails on stale evidence; it does not compile
   a candidate or certify equivalence. After the approved coherent
   SOURCE change, `--finalize` owns propagation, and the documented
   refresh/status pair supplies Level B. Use existing valid receipts
   rather than adding ad hoc finalization rounds.
4. **Certify and publish once the inputs settle.** Keep the independent
   cold canonical build, the complete strict serial lane and the
   exclusive evidence lane in their prescribed order. Keep the final
   strict publication render. For editorial iteration, run the owning
   reader, citation, predicted-form or index checks rather than the
   whole book by default. The strict combined launcher refreshes before
   and after strict indexing; its two companion renderers each check the
   graph again. Those are real repeated checks, but they serve standalone
   entry points and bracket possible output changes. No change or
   savings claim without timing those boundaries and proving equivalent
   strictness. `--check-fresh` on a companion still renders it.

The route above applies [existing validation modes](CI_VALIDATION.md) and
the [adjudication protocol](../Germanic/docs/RESEARCH_ADJUDICATION_PROTOCOL.md);
it is not a substitute for either. No permanent workflow implementation
is warranted by this sample. The measurable savings are in not scheduling
the wrong expensive operation, not a new speedup of an individual gate.

## Application and historical guards

`artifact_graph` already avoids rebuilding A/B2 on an unchanged coherent
state. The SC083 and SC034/SC127 warm receipts show `active_models: fresh`;
the rebuilds followed stale capture dependencies or missing outputs.
`sc047_models.run` prepares one disposable definition image, restores
macros when loading it, then exports shared components and the composed
B2 network. A is the production OE machine exported by the common source;
B2 composes its different order explicitly. Each model's independently
traced endpoints are checked against its composed export, including
frozen and active inputs, paradigm cells and controls. The capture checks
the FST, runner, compiler, pipeline, probe and corpus inputs;
application binary sidecars bind the network to the FST, runner and archive
digest. The lighter application sidecar alone is not proof of fresh full
research provenance or a portable runtime attestation. Use the existing
graph decision for ordinary reuse in the provisioned environment;
do not manually run the unconditional model builder after a successful
refresh just to reprovision the same files, and do not restore these
artifacts into a fresh certification lane.

`before_foma_composition()` projects two approved wrapper changes back to
source elegance; `before_foma_elegance()` checks touched definitions
against the pinned approved spellings before projecting to production.
Older guards then verify their own changes in sequence, e.g.
`before_compatibility_retirement()` and `before_sc047_adoption()`. Several
tests call the elegance projection directly; a replacement must preserve
those narrower uses as well as the full chain. Older adapters may check
the whole definition set or approved additions/deletions: a later change
even far from a guarded rule can require another adapter. Caching or
normalizing the source cannot remove that scientific obligation.

The two-wrapper transition from `60f0681c` to `6b68b3b9` is a suitable
first *documented* versioned record: `EnglishProtoToOE` inserts the input
operand ahead of the same executable law order, and `OldEnglishCore`
passes the unchanged parser and prelude. Preserve both exact Git blobs,
the affected definition spans and moved annotations, the dependency
closure (including input, prelude and stage order), and any global Foma
settings. Attach the independent full-inventory and unrestricted graph
evidence and exact successor receipts in
[foma-composition-results.json](foma-composition-results.json). Keep
these separate from a checksum that establishes only unchanged inputs.
In particular, `DefineFact.definition_raw` actually collapses whitespace
and the parser blanks comments; `artifact_graph.definition_closure()`
uses that representation for current interaction provenance, not raw
compiler input. The first native macro experiment demonstrated why moved
comments and layout can matter. No generic projection interpreter or
guard was changed: a two-definition adapter is presently clearer than
an additional schema and migration.
