# Foma formalization and publication closeout

Campaign VII starts at Campaign VI `2ea7c989cecb9cfe03f8a6feeb11c65acbcbd5b5`.
It changes the presentation of executable relations, not the historical
model. The segment and tail inventories, admitted input relation, corpus
selection, both Old English models and the scientific decisions in
[Campaign VI](FOMA_SYSTEMATICS.md) remain the reference. Its strict receipts
belong to `e271694ff36d3515b735d4a6b00cbf4d999d974b`; only its engineering
report and evidence changed between that revision and this campaign's base.

## Reader audit and ownership

The standalone reader and combined manuscript both start with the same
127 authoritative listings. Registry-owned Markdown remains the editorial
source for the reader, and the executable Foma source is the authority for
what a listing may print. Both builders use the same definition parser
and reject an unknown, duplicate, incomplete or stale authoritative block.
Each plain `foma` block must show one complete definition. The book
introduction's `ToyFinalZLoss` is deliberately not in the cascade: its
`{.foma .illustrative}` fence retains the same typesetting without making
an executable claim. Apply that marker to intentional examples or
counterfactuals, not to an out-of-date canonical listing. The index audit
classifies tokens in the notation guide as notation rather than lexical
examples; it does not change how forms in the rule chapters are indexed.
The shared PDF filter puts a full-width listing below a run-in heading,
rather than letting the heading consume part of its width.

| Disposition | Listings and rationale |
|---|---|
| Share the existing environment | `PWGmcJGemination`, `OEIUmlautFronting`, `OEIUmlautDiphthong`: explicit correspondences under one `||`. Group vowels by quantity and accent; preserve each geminate's identity. |
| Keep explicit tables and separate stages | `OEContraction` is a table, not a single class replacement. `OEBreakingE` and `OEBreakingI` already name the major contexts; the unstressed branch, stress outcomes and the *s…lk* case are not interchangeable. `PNWGmcULowering` and `OEBackMutation` preserve `.o.` boundaries so distinct environments cannot leak between parallel replacements. |
| Explain, don't rename | `OEHighVowelApocope` and `OEJLossAfterHeavy` benefit from explaining the operational tests for nucleus length and consonant weight. The notation guide explains the `Hv*` families, context wrappers, parallel versus serial operations, and why `{ai}` is a string while `"ai"` is one Foma label. |
| Reflow or move explanation into prose | `OELateOShortening` is a single replacement; its long comment belongs in the discussion. Reflow the seven listings over 90 characters: `PNWGmcAToUBeforeM`, `EnglishIUmlautThroughU`, `OEBackMutation`, `OEMedLongShort`, `OEPreconsonantalDegemination`, `OEMedUnstressedORaising`, `OEJLossAfterHeavy`. No executable edits in these listings. |
| Leave as written | `OEWsPalatalUmlaut` and `OERMetathesis` remain readable as explicit maps despite repeated context. The other listings in the assembled reader were reviewed and need no closeout rewrite. |

## Engineering evidence

The SC010 and SC055 executable edits retain the existing mappings,
conditioning and stage placement. No new historical verdict, analogy or
chronology edge is proposed. Direct comparison covers 191 networks: the
183 foundations plus all three edited rules and five relevant named
consumers. It found 190 normalized serialization identities and an exact
canonical paired-label graph identity for `OEIUmlautFronting`. This is a
comparison of both tapes and their paired paths, not just of lexical
outputs. The existing historical checks still verify the original
literal source after accepting only the three authenticated new bodies.
The new test coverage is in-memory and adds no Foma invocation, fixture
scope, sweep, rebuild or runtime concurrency.

One matched cold build per side in the same arm64 backend measured these
construction intervals (seconds between adjacent compiler reports;
approximate, not throughput estimates):

| Definition | Baseline | Closeout | States / arcs on both sides |
|---|---:|---:|---:|
| `PWGmcJGemination` | 0.145 | 0.031 | 49 / 446 |
| `OEIUmlautFronting` | 0.173 | 0.045 | 6 / 267 |
| `OEIUmlautDiphthong` | 0.078 | 0.022 | 9 / 264 |
| `OEIUmlaut` | 0.002 | 0.002 | 38 / 723 |

The 191-network build went from 51.69 to 49.83 wall seconds
(50.79+0.88 to 48.50+1.32 user+system seconds; 1,012,496 to 1,012,664 KiB
peak RSS). Docker start and cache hits were excluded. These observations
support stating each environment once, not a new whole-program speed
claim. The runtime image was
`sha256:a5e586ac0343df2f113cb3854ec9f0104472b3ec222ca6d29158667f57b05648`,
with Foma executable SHA-256
`b2e1c7d8bc966624367cd03c9ccfad04760eac6f2e64d49403639f865b89e824`.

The freshly compiled unrestricted network matches the authenticated
Campaign VI network by normalized serialization (2,392,335 states and
31,734,200 arcs). Its build overlapped the canonical refresh, so the
unrestricted timing is not a matched performance comparison. The fresh
full selected trace has the same body SHA-256
`3bea92502a5d9d4e38730ab5bb4aee01446751cd32d52c306705814dea37deb8`
across all 404 entries and 122 checkpoints. The two selectable-model
captures changed only in the enclosing FST source hash.
All 131 independently archived canonical exports match by normalized
serialization, including the compatibility path, all named checkpoints,
and both selectable Old English models. The comparison validates the
complete symbol inventories, paired labels and finality, including the
candidate space seen by inverse lookup.
The regenerated interaction matrix is byte-identical.

## Certified candidate and review edition

The integration candidate is `43f15c5536146ce50f2ec91a112758797c619de3`.
Its strict serial run passed 2,167 tests and 10,249 subtests (five historical
replay skips); the following exclusive run passed 26 tests. Both receipts
record the clean source identity
`82fd54b63c72a3df5d17be6fea3683d83ee4da09f229a35e4aa0468a66a0263d`.
The Foma source SHA-256 is
`21d321bb6bc781d188c4f44b0e733fca80d4bbdbe76e19a28baeb7a13bbbd784`.

The strict publication run began from clean revision
`4e1b2cfd8c84ffe99ec308c8584e1ee88d1f98bc`, source identity
`e5394d9ba8e12bf3101c22cb9fe0d6d5fab66ec0d034db22346ea1c1bb082b55`.
Only `Germanic/tests/test_rainbow_stress_domains.py` changed between
publication and strict certification. It now uses the same authenticated
projection as the other historical tests, with no change to rendering or
scientific inputs. The publication run wrote PDFs, TeX and diagnostic
reports in the separate render checkout, not into the integration tree.
The model companions were rendered during canonical refresh; their
publication provenance verifies the exact inputs and PDF files at the
publication revision.

The review edition is in the closeout worktree at
`.ci-results/closeout/review-edition/`. Its `manifest.json` binds each PDF
to its input, revision and SHA-256; `SHA256SUMS` verifies the delivered
files. It contains the 368-page combined book, 150-page sound-change
reader, 198-page lexical volume, both 10-page model companions and the
standalone introduction. The rendered review covered all 29 listings
changed since `update`, the seven previously over-width listings, long
tables and their page continuations, glyphs and indentation, the B2
appendix and companion distinctions, bibliography, and index entries.
The strict build reported no unresolved internal references. Long tables
can still continue across pages; the formerly clipped run-in listings
now start on a full-width line.

| Evidence in `.ci-results/closeout/` | SHA-256 |
|---|---|
| Strict serial receipt | `b92ea916a16a62256bba9d8f844aa08ba46600ccfbde2f09a7f080e786ed5690` |
| Strict exclusive receipt | `eb8847bdb08286fb7a5a7982248cbf0c0f9e2e0a4b99862e6ee21176cd619551` |
| Strict publication receipt | `37313d254c37a10f27c02455610878fbf260794128d6dd5c7e265c6f024f7dec` |
| Review-edition manifest | `fe84238792339a69d4f41d21b7d5fbf67d6735e57642be09d8aeaa238fd0dcec` |
| Foundation, canonical and unrestricted proofs | `85b68f336400be122c56d3f53c27d86346432a6b0f66aae9bc622d77367d10c0`, `f08716aae305099bce6e6639de33277fa6f63263fbc383fea76e8d4d6f971bf2`, `4e0a4573f38cbd3c3b828b1877e85975436a73b319f1ad7d262e164ff8dc772b` |

This evidence-only record is outside the runtime, publication and test
input closures. It records the receipts; it is not itself a fresh
exact-commit certificate.

### Guarded integration (not executed)

The candidate descends from `update` at
`59baee495c5ca07a0b538b49cec0b8623b310dda` through integration-ready,
phonotactic rationalization and Campaign VI. The incremental experiments
at `64e8a835` are not ancestors. After separate approval, a normal
fast-forward push can install the **exact tested candidate**, not the
subsequent evidence-only tip:

```sh
git fetch origin update engineering/formalization-publication-closeout
base=59baee495c5ca07a0b538b49cec0b8623b310dda
candidate=43f15c5536146ce50f2ec91a112758797c619de3
test "$(git rev-parse origin/update)" = "$base" &&
  git merge-base --is-ancestor "$base" "$candidate" &&
  git merge-base --is-ancestor "$candidate" origin/engineering/formalization-publication-closeout &&
  git push origin "$candidate:refs/heads/update"
```

The intermediate engineering commits are not individually deployable
releases. If release policy requires a deployable tree at each new
first-parent position, use a separately authorized integration merge
instead and verify its tree against the certified candidate. Deployment
requires independent authorization in either case.

## Return to historical phonology

The frozen selected population is 404. Model A is the book's main order
(395 matches); B2 keeps the alternative early-unstressed chronology
(396 matches). Neither has ambiguous selected output. Preserve those
distinctions and do not refreeze the baseline for engineering changes.

`python3 Germanic/tools/adjudicate.py --next` routes to **SC050
`SieversLawSyncope`**. Begin only when authorized, with `SC050 --prepare`
and then `SC050 --evidence` via the same tool. Start with the canonical
registry, [reader entry](../Germanic/docs/sound_changes/reader_facing/050-pwgmc-sievers-law-syncope.md),
[chronology card](../Germanic/docs/sound_changes/order_tests/chronology_cards/SC050-sievers-law-syncope.md)
and [SC049–050 dossier](../Germanic/docs/sound_changes/literature_dossiers/049-050-onset-allophony-and-sievers-law-bridge.dossier.md).
The card records a later boundary at SC052 for *streċċan* ‘stretch’;
its early-side limit is the bundled `PWGmcChanges` entry, not a demonstrated
historical boundary. Examine the actual firings and stage traces, classify
the witnesses, and use contained skip/displacement probes and near-neighbour
controls before assigning any historical order. Follow the
[adjudication protocol](../Germanic/docs/RESEARCH_ADJUDICATION_PROTOCOL.md)
for the verdict, scoped propagation, canonical refresh, strict serial /
exclusive validation and publication.

Prefer productive phonological admission over lexical exceptions when
independently supported. Any such change needs its own scientific evidence
and inverse-admission review. Weak nominal paradigms are deferred; carry
A-restoration, root-edge structure, phonological conditioning and prosodic
interpretation to the relevant historical questions. No general morphology
or permanent caching work is proposed for adoption here.
