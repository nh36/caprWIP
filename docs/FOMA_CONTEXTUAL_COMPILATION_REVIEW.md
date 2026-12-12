# Foma contextual compilation review

Reference: `ac82c45a0ba579705f9f13b622f39b17b134a67f`.
The [earlier semantic review](FOMA_SEMANTIC_REVIEW.md) remains the
reference for the individual experiments, archived replay and rejected
alternatives. This revision does not change the scientific baseline.

## Consolidated internal corrections

| Definition | Deliberate constituent change |
| --- | --- |
| `EnglishGhDeletion` | Delete the gh marker only before `t`, `d` or the word edge. The old epsilon right flank also permitted deletion before `k`; that isolated negative control now survives. The maintained prefix does not produce the marker. |
| `EnglishRhoticBreaking` | Rewrite the vowel while retaining the weak tail by conditioning on it. Optional high tails cannot independently disappear, appear, or change. The separate `r g` clause still consumes its weak tail. |
| `EnglishRhoticColoring` | Retain the five directed vowel pairs and make the unchanged consonant plus `r` a right flank. The old rule admitted independent consonant choice, including `*a*k*r → *æ*b*r`. |

All 126 canonical production and checkpoint graphs have identical
validated normalized serialization. This includes Modern English
(215,305 states and 2,021,411 arcs), the production Old English
endpoint, German, Dutch and every exported checkpoint. This establishes
complete relation equality, not just a match on selected outputs or
size. The constituent differences were intentional; they are not
registered as spelling transformations in historical replay.

Matched builds of the actual original and consolidated English
prefixes also compare equal at all three changed checkpoints:
218,220 states after breaking, 258,061 after coloring and 274,098
after gh deletion. The constituent sizes changed from 57 to 52
states for breaking, 15 to 11 for coloring, and 14 to 18 for
deletion. These costs reflect the actual Foma representations, not
the number of possible spellings on each side of a rule.

The five selectable application exports also match their reference
serializations. The 404-entry full selected trace body and the complete
A/B2 capture bodies across 122 stages are byte/content identical,
respectively; only the relevant source provenance changed. The frozen
acceptance result remains 396 matches, eight documented mismatches and
zero selected ambiguities.

The two cold prefix export runs took 238.5 and 210.0 seconds wall
time, 232.6 and 207.7 CPU seconds, and 251 and 265 MiB peak RSS,
respectively. These timings cover all three prefix exports, not a
full production baseline or an isolated rule benchmark. The
independently rebuilt unrestricted Old English relation also
matches its reference serialization (2,392,335 states, 31,734,200
arcs).

The German coda-helper alternative is left alone: independently
nullable suffix conditioning means removing the helper's epsilon
does not repair its owner. Tightening that suffix changes German
predictions. Removing the nullable arm in `EnglishShortVowelContextual`
has already been shown inert at its owner. It does not justify changing
another guarded spelling in this revision. `EnglishStrutRescue` remains
unresolved: an unequal paired graph does not establish an unequal
string-pair relation. The historical Dutch initial/final alternatives
and other behavior-changing daughter candidates remain outside this
integration. No new general daughter-language audit is necessary.

## SC079 and the residual Old English rejections

See [the SC079 formulation history](../Germanic/docs/sound_changes/audits/sc079-formulation-history.md).
An optional nucleus in the initial implementation made the intended
weight test ineffective; later engineering exposed, rather than
introduced, the mistake. The more general quantitative alternative
preserves the selected A/B2 results but changes the complete relations.
Requiring a following vowel misses real dependencies of the current
proxy: apocope has already removed the ending in several derivations,
and there is more than one such apocope. Distinguishing inherited
consonantal `j` from the corresponding syllabic `i` is a specific
research question, not grounds for sanctioning an arbitrary chronology
move or permitting lexical exceptions.

The three residual first-loss witnesses also fail without the
nonfinal annotation. They stem from different causes:

| Witness | First rejection and assessment |
| --- | --- |
| `àa-mawą` | SC030 produces atomic unaccented `*aeu`, which `OEEwLongDiphthong` rejects before SC032 can consume it. The same wrapper carries the accented `*áeu` and SC032 explicitly consumes both. This is a missing operational handoff, not a new sound law. |
| `òga-zàrði` | The medial `i` lowering maps atomic `*ie` to atomic `*ee`. The next wrapper rejects that token, which is not a sequence of two `*e` segments. Whether to keep or decompose the nucleus belongs with the lowering rule; treating `*ee` as a new phoneme would not resolve it. |
| `ǭ` | The unresolved nasal singleton reaches `OldEnglishSurface` and fails its surface inventory. Mere early admission does not justify assigning it a surface reflex. |

The unaccented `*aeu` transport is separately reviewable as an endpoint
extension, not folded into this exact endpoint consolidation. The
other two cases do not justify adding symbols to the alphabet.

## SC098 application decision

Keep the ordinary citation/weak-final artifacts and the stricter
scientific workflow unchanged. Provision and select a separate
nonfinal artifact only at the application boundary. Both separate
exports have identical validated normalized graphs to the independently
tested marked-only extension. Its admitted input domain is disjoint
from the old domain. Neither the shared-suffix nor the direct-union
artifact needs to be built during ordinary research. A separate review
branch records the deployment-independent application changes, API
semantics, benchmarks and reproducible verification.

## Reproduction

Run inside the pinned backend. From the two sources, independently
generate `english-consolidation.foma` and its inventory using
`tools/foma_semantic_experiment.py SOURCE OUT english-consolidation`.
Export each with `tools/foma_foundations_experiment.py --inventory
OUT/english-consolidation.json --source OUT/english-consolidation.foma
--out OUT/bins`. Use `foma_semantic_observations.relation` on matching
files: the three `Component` graphs are expected to differ, the three
`Reached` graphs must match. Compare the independently built canonical
production, model and unrestricted exports with
`tools/foma_composition_experiment.py --compare`, keeping the explicit
inventories. A graph difference alone is not a string-pair
counterexample; the isolated forward witnesses above show the
intentional differences.
