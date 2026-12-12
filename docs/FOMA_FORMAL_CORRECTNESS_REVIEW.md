# Foma formal correctness and simplification

## Identity, question and current state

Engineering reference: `cd2821f41be4c9a8720375f68ed1c51b573e3bf9`.
Production `update` started at `59baee495c5ca07a0b538b49cec0b8623b310dda`.
The adopted changes in this review are **A: exact refactors**, not
revisions of historical stage, scope, chronology, word admission or
selected derivations. The checks use paired-label graphs, not just
counts or endpoint lookup on the selected wordlist. An output-preserving
internal correction (B), an interface extension (C), and a change to
historical predictions (D) require distinct evidence.

The [SC079 and SC098 diagnostic audit](../Germanic/docs/sound_changes/audits/sc079-sc098-formal-correctness-review.md)
records the positive and negative controls, reachable stage witnesses,
inverse changes and interface limits. The SC079 stricter weight
candidate is Category D. Both models reproduce a private Category C
nonfinal extension; neither production relation nor the public API is
changed here. No Category B promotion is justified by the experiments.

## Source-wide operator diagnosis

The lexical scan found **47** regular-expression opening parentheses in
30 baseline definitions, excluding native adjacent function tokens
(including signatures), comments, escapes and literals. The adopted
source has none. The first experiment converted the context occurrences
to explicit epsilon alternatives and tested square brackets for the
whole replacement relations. All 30 owner relations agreed: 28 by
normalized serialization and two by exact paired-label graph
(`EnglishRhoticBreaking` and `OELateUnstressedAgSuffix`). The table
accounts for each baseline occurrence, with counts per owner where a
row combines owners. A required Foma call or signature is not optional.
The excluded native forms are `Ctx` (85 occurrences including its
definition), `FootCtx` (19), `SentenceCtx` (8), `SurfaceEdge` (5),
`MonosyllableRewrite` (4), `_unambpart` (4) and `EnglishProtoToOE` (2).
The guard recognizes this source's adjacent call/signature notation;
it is not a general Foma grammar or a semantic detector for all
possible uses of epsilon.

| Baseline owner | Count | What the epsilon path did and disposition |
|---|---:|---|
| `ProtoCoda`, `OldEnglishSurfaceSyllable` | 1 each | Already contained `0`; retain optional coda and surface stress without duplicating epsilon. |
| `OEJClusterCoalescence`, `OEARestoration` | 1, 2 | Enclosed whole replacements or serial compositions that already pass the empty string. Square grouping is exact; the inner contexts remain required. |
| `EnglishGhMarker`, `EnglishGhDeletion` | 1 each | Before `t`, `d`, edge **or nothing**. The right comparison is not a guard. Retain the explicit optional path rather than silently require an environment. |
| `EnglishRhoticBreaking` | 3 | One whole composition admits epsilon already. The other two independently allow absent, short or long i on each tape. Bare `*ɔː*r*d` can acquire either i; an existing i can also be substituted or deleted. The earlier weak-tail mapping also repeats one class independently on both tapes. This is not a faithful context or identity mapping. Retain the proven relation, and keep an identity-preserving redesign out of the exact lane. |
| `EnglishORaisedFront`, `EnglishURaisedTargets` | 1 each | Nasal or l may be absent, leaving just the following nucleus; the latter's sole environment can be empty, so this component does not actually require s/n/l or the edge. |
| `EnglishShortVowelContextual` | 4 | In the two u clauses the f/s/θ category may be absent; in the w–u–l clause the right flank may be empty; in the e clause any following consonant suffices without the nasal/liquid. Preserve all epsilon paths and their original clause boundaries. |
| `EnglishStrutRescue` | 1 | Its flank after the required nasal may be empty. |
| `EnglishWeakTailReductions`, `EnglishWeakTailCleanup` | 4, 3 | Each whole replacement already admits the empty string. Preserve the four and three respective serial phases. |
| `EnglishNoFinalWeakTail` | 1 | Epsilon is inside the language being complemented. With the boundary symbol in an ordinary regular expression this is not a safe assertion about the end of a word. The compiled relation passes `*a`, `*a*t`, and `*a*ə`; there is no production consumer. No semantic change. |
| `EnglishPostVocalicRLoss`, `EnglishOoLowering` | 1, 2 | The post-r flank can be absent, leaving only the vocalic requirement; both flanks of the l+vowel configuration can be absent independently, but l remains required. |
| `MPFirst`, `MPRest` | 1 each | Intentional optional light marked unit after a heavy configuration. Now `MedialInitialFoot` and `MedialFollowingFoot`; neither is an input syllabifier. |
| `OEEpentheticInsertion` | 1 | A vowel preceding the consonant run was optional, so bare `*k*r` already admits epenthesis. State the actual consonant-run condition; requiring a nucleus would be a different relation. |
| `OELateUnstressedAgSuffix` | 1 | Epsilon redundant around the serial composition. Keep all three phases. |
| `OEJLossAfterHeavy` | 1 | Optional long nucleus makes the first clause subsume the short-vowel clause. The exact simplified implementation uses the existing permitted non-r consonant class without an independent weight test. |
| `OESkPalatalization` | 2 | The opposite flank in each of two serial front-vowel rules is vacuous. Preserve each adjacent front-vowel trigger and keep the serial operations, including the independent j conditions. |
| `EnglishPreModernChanges` | 1 | The full composition already passes epsilon. The independently built whole relation agrees after square grouping. |
| `GermanStopShiftSuffix` | 4 | Optional low/high vowel in the first branch and three already epsilon-bearing follower groups. Keep the two optional positions of the first branch independent. |
| `GermanStopShiftCodaRight` | 1 | The consonantal branch admits epsilon, so the component cannot be read as exclusively coda-or-edge. Preserve. |
| `GermanXPalatalization`, `GermanIuToIi`, `GermanLongVowelRules` | 1 each | Optional right flanks: palatalization keeps its left front trigger, but the other two components do not require the printed right-hand segments. Correcting historical scope would require separate evidence. |
| `GermanThemeApocope` | 2 | The velar is optional in both mappings, so the actual condition is not 'after x/ç'. The right edge remains required. |
| `GermanVowelAdjustments` | 1 | Optional k lets this clause apply without an adjacent k. Preserve the original mapping order and context scoping. |

Two other punctuation probes distinguish executable behavior from
typography. For SC052 the native `,,` separates replacement groups:
on `*g*g*j` it returns only `*ʤ*ʤ*j`; a single comma also returns
`*g*ʤ*j`. Leave the double separator unchanged. The pinned compiler
interprets `GermanFinalNasalLoss` with `.#` as unconditional deletion,
not the edge `.#.` and not a literal period: `*ą*k*ą` yields `*k`, while
the proper edge candidate gives `*ą*k`. Removing the ineffective
context spells the old behavior directly. The historical identifier
is retained for compatibility; it cannot establish that the deletion
was restricted to the final segment.

The candidate with the true edge was also compiled through the entire
German admission, trimoric merge and downstream chain. The endpoint
is different: `bąō` changes from `buː` to `bąuː`, and `bąaz`,
previously rejected at the surface, yields `bą`. The targeted nasal
sweep found 36 changed output sets. Real edge conditioning is a
Category D candidate, not an output-preserving Category B correction.
No new daughter-language behavior is adopted.

The audit retains serial order where a rewrite can feed another one
or where different environments must not leak into each other.
It distinguishes braces (a string of labels) from a quoted
single label; in particular a long marked monophthong can be a prefix
of a written marked diphthong. The negative offglide tests in SC072
still compare the actual following labels. `?`, subtraction,
complement and the boundary token operate over the Foma alphabet;
they were not replaced by phonetic equivalences. The already rejected
MPSyll broad combination and epsilon-paired singleton proposal
were not retried. They do not have an exact relation proof.

## Adopted formulation and deliberately rejected alternatives

- **SC044:** 38 to 13 mapping expressions. The e- and i-series share
  their exact r/h/w contexts, not their distinct l environments.
  Keep the s–vowel–lk flank pair in the same context alternative, and
  keep the three e phases, initial versus explicitly marked stress,
  long-vowel correspondences and outer foot wrapper.
- **SC086:** 37 to 12 mapping expressions; all 37 finite input–output
  pairs retained. Coalescence of identical short vowels and absorption
  by the corresponding long monophthong share the same output line.
  Broken and acute nuclei retain their literal pairings. Compiled
  paired-graph equality covers overlapping and adjacent targets too.
- **SC072:** keep the initial long-a rule, the two distinct
  offglide-guarded front-vowel rules, then the four shared unguarded
  correspondences. The proposed three-operation grouping of all five
  unguarded mappings is not graph-equivalent. It is not adopted.
  For `*a*k*ô*k*ē`, the original and adopted rules leave final `*ē`;
  the rejected order shortens it to `*e` because earlier `*ô → *a`
  creates a preceding nucleus that the front-vowel phase can see.
  Final `*ī` behaves analogously, while `*ēo` and `*īe` keep their
  offglide protections.
  There is no restored component 4, and plain long o and SC117
  retain their separate operations.
- **SC060, SC087, SC126:** share only exact environments. A single
  SC060 input union maps to one short vowel; metathesis and labial
  joining retain each directed correspondence, not a Cartesian product.
- **SC059:** four wrapped operations instead of five. Only the adjacent
  acute/grave e operations sharing the u trigger coalesce. Keep the two
  foot-relative operations, the separate æ-series trigger, and the final
  segmental operation.
- **SC114:** `[V C+]+` replaces `V [C+ V]* C+`; the required right
  nucleus, trimoric tail, two edges, foot scope and serial decode
  remain visible.
- **SC008, SC009, SC011, SC015, SC033, SC040:** factor identical
  scopes or consolidate inputs mapping to the same output. SC040's
  long onset-moving composition is unchanged; the five prominence
  mappings now share the conditioning once.
- **SC063, SC072, SC074–075, SC078:** meaningful quantity-group,
  shortening, e-raising, i-lowering and weak-tail names distinguish
  mappings and domains. The trace names of SC074 and SC075 remain as
  compatibility entries, with the real operations next to them in
  the book. A group can contain more than one nucleus. Nothing in
  these names changes the registry's chronology or interprets a
  temporary foot marker as inherited stress.

The baseline had 132 authoritative listings, 329 replacement arrows
and 194 contexts. The revised authored set has 160 listings, 287
arrows and 144 contexts, including operative helpers now visible to
the reader. These are source counts, not timing or memory evidence.

**Regression cost.** The added
`test_adjudication_protocol_guardrails.py::test_foma_optional_regex_material_is_explicit`
reads the executable source once and distinguishes an optional expression
from an adjacent function call, literal, percent escape or comment.
It adds no Foma process, fixture scope, corpus sweep, rebuild or
concurrency. The existing historical tests authenticate the normalized
98-definition delta before replaying their exact archived assertions.

## Matched compilation measurements

Cold native Foma runs in the isolated backend used image
`sha256:a5e586ac0343df2f113cb3854ec9f0104472b3ec222ca6d29158667f57b05648`,
Foma 0.10.0alpha binary SHA-256
`b2e1c7d8bc966624367cd03c9ccfad04760eac6f2e64d49403639f865b89e824`,
and the existing composition driver's reference mode. Source SHA-256 was
`0004b1ab930fa3a6611b2f985d07a40462d6bc4c62a562e07213ef7a8d7e411d`
before and
`7269e0e42d83d929060604b23705fd90eaf2f9ca770c021b8374de2256f0ba5c`
after. The driver timed the Foma child and reported Linux child RSS;
no Docker startup, Python generation, cache hit or lookup batch is
counted. Production order was before, after, after, before.

| Production run | Wall (s) | User (s) | System (s) | Peak RSS (KiB) |
|---|---:|---:|---:|---:|
| Before 1 | 41.602 | 40.660 | 0.937 | 1,012,624 |
| After 1 | 40.322 | 39.542 | 0.768 | 1,012,492 |
| After 2 | 40.494 | 39.819 | 0.667 | 1,012,636 |
| Before 2 | 41.068 | 40.358 | 0.695 | 1,012,668 |
| Before, production plus 122 checkpoints | 108.188 | 106.495 | 1.661 | 1,902,588 |
| After, production plus 122 checkpoints | 107.912 | 105.900 | 1.984 | 1,902,644 |

Two paired observations put the median wall time at 41.335 versus
40.408 seconds (about 2% lower in this environment). Peak RSS was
effectively unchanged. The single cold matched checkpoint run shows
no meaningful overall change. Do not extrapolate the component savings
to a general end-to-end speedup.

| Compiler log interval | Before (ms, range) | After (ms, range) | Result states / arcs |
|---|---:|---:|---:|
| SC044 a/e/i/long components, sum | 338–340 | 73–75 | 90 / 1,533 (composite) |
| SC040 `MPAccent` | 204–206 | 82–92 | 44 / 3,109 |
| SC060 palatal umlaut | 111–113 | 2–4 | 31 / 512 |
| SC072 all shortening phases and composition | 45–46 | 41–42 | 31 / 505 |
| SC086 contraction | 29–30 | 7 | 38 / 438 |
| SC087 metathesis | 50–51 | 17–18 | 30 / 353 |
| SC059 back-mutation owner | 14 | 13–14 | 58 / 1,089 |
| SC114 ordinary nonhigh syncope | 19 | 18 | 85 / 1,305 |

Intervals are the difference between adjacent timestamped compiler
log lines, not exclusive CPU profiles. In particular SC059's final
composition interval does not include work spent in the preceding
operation definitions.

The exact named comparison checks 80 relations, of which 74 match
in normalized serialization and six by deterministic paired-label
graph plus symbol inventory. This includes the inspected changed
rules, exact guard helpers, renamed quantity and weak-tail definitions,
and their direct owners. The optionality-only and adopted combined
comparisons are separate experiments. Raw observations are in
`backend/.ci-results/formal-correctness/`: `timing-prod-*.{json,log}`,
`optional-proof.json` (SHA-256
`2973bc62ebda7aeb7cb257411e79430a56d6b0e5b9a723964fe8920923c66eed`)
and `final-named-proof.json` (SHA-256
`95a30306202617b56ba75ba4ad6921a40b3f82d6aee960daddd77d0c41580077`).
All 126 direct exports (four production binaries and 122 cumulative
checkpoints) match in normalized serialization and have validated
paired-label graphs. The direct export proof is
`canonical-stage-proof.json`, SHA-256
`40aeffc13d3bf0d9691c962672d0bd68781807be3576fe596428b18dcfee79f1`.
The regenerated selected-corpus trace body matches byte for byte
across all 404 entries and 122 ordered checkpoints, including the
firing census (SHA-256
`3bea92502a5d9d4e38730ab5bb4aee01446751cd32d52c306705814dea37deb8`).
The active captures agree in all model results, orders and derivations;
only the FST and executable-facts source identities change. A and B2
retain 395/404 and 396/404 matches respectively, with no rejected
or ambiguous selected input. The refreshed interaction matrix is
byte-identical. The printed index retains its exact form inventory
and multiplicity; affected occurrence locators move with the text.
The private reachability and context-interface results are
`semantics-results.json` and `nonfinal-domain-proof.json` (SHA-256
`ec0e990261843720e28fc983bfc8ed637763999a2f1d1611a9a16eb3ffb614fe`
and `1ddf4cb6fc9e4266d5bc6ce24351c282a7b1721ae7863114b452e217b900e6ad`).

The canonical refresh ended with `CONTROL PLANE CLEAN`, and
`--status` returned `STATUS OK`. Their receipt SHA-256s are
`c324bda40373daaa74912426c1a12cc1f0f87be5026e5bb5f3210a3ac75c1f6e`
and `e5fe8ea4495efdf5784df103e4193e66a3aefb174734545775716a9f9afb2c5a`.
These receipts do not substitute for strict runtime or publication.

### Style for subsequent changes

Use brackets to group regular expressions; allow absence with
`[0 | expression]`. Keep native function signatures and calls intact.
Use `.#.` for the rewrite boundary, and distinguish that boundary
from the edge seen behind a wrapper. Share a context only if it binds
the same mapping or mappings and the exact same flank pair. Compose
explicitly when operations read one another's outputs. A repeated
class on both sides is not variable binding: spell out matching pairs
when identity matters. Describe the actual nucleus, quantitative
group, mapping or annotation operation; publish its canonical
definition rather than expecting the reader to infer it from an
abbreviation. Preserve exact starred, accented, transitional and
unstarred inventories.

## Certification and review edition

The five application binaries match in normalized serialization
(`canonical-application-proof.json`, SHA-256
`f3a220190375d13d6f38c18b0b26214dbb5b1dfa0f2db9e91a99645704c40ad2`),
bringing the total to 131 canonical exports. A fresh reference build
also matches the unrestricted research relation: 2,392,335 states and
31,734,200 arcs (`research-proof.json`, SHA-256
`5d78c738593987eecccfd588ca51f7af243b462db0d2e675ffaa2b83f64c071a`).
These comparisons preserve paired-label forward and inverse behavior,
including outside the selected corpus. No scientific baseline was refrozen.

The matched checkpoint logs record elapsed times to completion of
individual prefixes, not standalone prefix CPU times. SC044 completed
at 42.897 → 42.371 s (13,228 states, 100,495 arcs); SC072 at
47.957 → 47.552 s (102,438 states, 736,013 arcs); SC086 at
56.746 → 55.922 s (205,399 states, 1,519,551 arcs); and the surface
stage at 75.525 → 75.276 s (188,946 states, 2,066,370 arcs).

**Remaining boundary issue.** The source-wide scan also found `.#`
in `DutchConsonantRules`. The pinned compiler gives this component
the same relation as removing the ineffective guard. Substituting
`.#.` in place also restricts other mappings: the component stops
changing `awa`, `ag` and `adja`. A separately scoped initial-v rule
preserves those mappings but still changes the complete Dutch endpoint
for `ava` from `ɑfɑ` to `ɑvɑ`. Both variants are rejected for this
exact revision. The compiled probes are in `dutch-short-edge-*`.
The separate SC098 interface candidate also admits marked prefix and
compound controls in both models without altering the existing
citation or weak-final outputs (`nonfinal-prefix-compound-probes.txt`).
That extension and SC079's stricter weight hypothesis remain private.

**Strict runtime.** The first full run exposed historical guards
that still read the old spelling and an existing SC037 counterfactual
whose text edit no longer hit its target. The test-only repair uses
the authenticated historical projection, checks the exact factored
mapping tables, and restores the original onset-removal
intervention. It adds no compile, rebuild, fixture scope or sweep.
Both lanes started and ended clean at
`de2fbff81307dce48760e7463ef6ab08b9f66ca1`, source identity
`9432b48d7cd8de6abfce6d9923cd8e1ac2936018c024e48442e11ee282e22732`.
Serial passed 2,168 tests and 10,249 subtests with five intentional
historical skips; exclusive passed 26 tests. The receipt SHA-256s
are `bddc41384ca3bed6bde88d16026a22cda0b76a22a3d5b9592b5063dd9396b0ae`
and `f4902e18a70eb80987eb8794d92e070cb7f515f2d82454c44cd6a4daf3ce3616`.

**Strict publication.** The clean render started at
`679a3fc33e0bf3f729ade5bca908e906e3d15f4e`, source identity
`558e3fa146a2c2abdcc5d60fba6775586af26cb5def296e4871c6cb66cbc8f0e`.
The receipt (SHA-256
`36b8c5a5f1aee051c1ffb7ef05155666a5f998be866b7e56b375c886c2345c9f`)
records only generated output changes. The five files between the
publication and runtime revisions are test files; no manuscript,
executable or publication inputs changed. No receipt is transferred
to another commit. Publication checked 160 canonical fences, the
108 published identities in order and 18 negative index cases.
Visual review covered notation, breaking, the SC063 quantity groups,
SC072 across its page break, the named i-lowering and e-raising
operations, contraction, the SC098 annotation and the printed index.
The [review edition](https://github.com/nh36/caprWIP/releases/tag/capr-formal-correctness-review)
contains the 371-page combined book, 153-page sound-change reader,
198-page lexical volume, five-page introduction, distinct ten-page
companions for Models A and B2, a manifest, checksums and evidence.
