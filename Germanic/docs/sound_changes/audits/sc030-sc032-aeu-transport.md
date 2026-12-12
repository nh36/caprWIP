# SC030–SC032: unaccented fronted-au transport

## Identity and question

SC030 `OEAuBrightening`, intermediate `OEEwLongDiphthong`, SC032
`OEDiphthongLeveling`, relative to `ac82c45a0ba579705f9f13b622f39b17b134a67f`.
Can the unaccented output that SC030 is already licensed to produce
reach its existing SC032 consumer without changing any prior endpoint?

## Current state and diagnosis

SC030 produces atomic `*aeu` from `*au` and atomic `*áeu` from `*áu`.
SC032 maps both to `*ēa`. The operational alphabet used by the
intervening context wrappers admitted only the accented product.
The synthetic `àa-mawą` had no endpoint in citation, weak-final, or
weak-nonfinal context. Its citation and weak-nonfinal traces first fail
at `OEEwLongDiphthong`, even though that rule has no reason to rewrite
the token. At the nonfinal failure the external annotation was already
absent.

The candidate adds only `*aeu` beside `*áeu` in `ContextSegments`.
There is no change to the input gate, the replacement rules, the
chronologies, or the final surface alphabet.

## Literature and historical analysis

The [SC030 adjudication](sc029-sc030-awj-resolution-and-au-fronting-adjudication.md)
discusses fronting and leveling, including Fulk 2018, p. 73 §4.12.
The [SC032 adjudication](sc032-adjudication.md) explicitly licenses
both atomic encodings and explains that they are intermediate symbols
for the fronted diphthong, not reconstructed phonetic triphthongs.
Neither stage's historical analysis or ordering is revised here.

## Exact consequences

For each lane, `Reference.u − Candidate.u` is empty, and the
candidate restricted to `Reference.u` has the same complete validated
paired-label graph as the reference. The difference
`Candidate.u − Reference.u` is nonempty in all four lanes:

| Endpoint lane | Added upper-domain states | Added upper-domain arcs |
| --- | ---: | ---: |
| A ordinary | 12,707 | 167,503 |
| B2 ordinary | 12,712 | 167,574 |
| A nonfinal | 1,224 | 16,102 |
| B2 nonfinal | 1,228 | 16,151 |

These are finite-state graph sizes, not counts of added wordforms.
In both models the previously unserved `àa-mawą` and `ᵘàa-mawą`
now map to `āmēa` in the ordinary artifact; `ᶜàa-mawą` maps to
the same output in the independent nonfinal artifact. The marked
and ordinary lanes still do not take each other's prefixes. The
four complete paired-graph proofs also preserve the inverse over
previously accepted inputs; `āmēa` gains the stated additional
inverse pairs. These outputs are probes, not attestations.

The active 404-entry panels (run in ordinary context and with the
nonfinal annotation in each model) show no changed output multiset.
Accented transport still gives *ġelīefan* from `galáubijaną` in the
ordinary lane. `òga-zàrði` (atomic `*ee`) and `ǭ` (surface nasal
vowel) still fail; this change does not paper over those rejections.

## Verdict and propagation

**Reviewable endpoint extension, not an exact refactor.** It repairs
one demonstrable representation handoff with complete preservation
of the old application relations. Keep it separate from the exact
engineering integration. No baseline, registry or canonical outputs
were regenerated on this candidate branch. Integrating it later
requires canonical refresh and validation of the resulting revision.

## Reproduction

Within the pinned backend, provision A/B2 from the original and
candidate source using `tools/build_germanic_models.py`. For nonfinal
networks, generate both sources using `tools/foma_semantic_experiment.py
SOURCE OUT nonfinal` and export `NonfinalEndpoint` with the existing
foundations exporter. For each pair, load the reference and candidate
with `@"path"` and use Foma `test null` on each projected domain
subtraction. Export `[Reference.u .o. Candidate]` and compare it with
`Reference` using `foma_semantic_observations.relation`. Read the active
inputs from the A/B2 capture and use the same `flookup` direction and
annotation on the two versions. The complete Old English application
lanes are checked here; the independent unrestricted research relation
is not certified for this extension.
