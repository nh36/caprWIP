# SC079 quantitative engineering review

## Identity

- **SC ID:** SC079.
- **Executable identifier:** `OEJLossAfterHeavy`.
- **Branch and reference:** engineering semantic-defects review;
  `c2f2733f541ca43a2dded1f360fee560923fb76c`.

## Question

Can an independently motivated weight requirement exclude light
applications without changing final relations? Test a long nucleus plus
any number of intervening consonants, or a short nucleus plus at least
one intervening consonant, in each case followed by a permitted non-r
consonant and `*j`. Test the following-vowel restriction independently.
Any surviving change to a string pair refutes exact endpoint preservation.

## Current state (before any edits)

The registry labels the phenomenon Old English, English-specific,
evidence grade A, unadjudicated; this is not a stage inference from the
identifier. The compiled reference deletes remaining `*j` after the
permitted non-r consonant union, regardless of independent weight or a
following vowel. It is fed by the same earlier gemination, vowel and
syncope operations as the previous engineering review. A and B2 use their
published selected cells, including the separate context where specified;
no cell or protoform was changed. The existing SC079/SC098 audit and the
reader-facing SC079 chapter document why the live rule is a proxy.

## Diagnosis

The two variants preserve the earlier four selected problem cases:
*lǣstan*, *līehtan*, *smierwan*, and *hliehhan*. Their pre-rule
strings end in `*ǣ*s*t*j*a*n`, `*īe*x*t*j*a*n`, `*íe*r*w*j*a*n`,
and `*ie*x*ç*j*a*n`, respectively. The quantified branch matches the
whole consonant sequence, not just a one- or two-consonant window.
Synthetic `aikkjan → ēċċan` is a positive short-nucleus/gemination
control. Bare short nucleus plus one consonant and final `*r` are
negative controls; a long nucleus plus one consonant can pass.

The reference/quantity contrast changes no selected firing at this
checkpoint in either OE model. The following-vowel variant changes
three A rows and four B2 rows at the checkpoint (full row traces in the
observation JSON). In both models `2069` reconverges downstream;
`2075` gives `hind → hindġ` and `2114` gives `lungen → lungennġ`.
B2 also gives `2332`, `hīew → hīewġ`. These are consequences of the
rule's actual cascade position; an ending that existed at an earlier
historical point need not still be present there. They are not new
chronology witnesses.

## Literature

The previous diagnostic audit cites Brunner, *Altenglische Grammatik*,
pp. 145–146, §177.3, on inherited j after gemination following a short
vowel, the corresponding i after a long vowel, loss before vocalic
endings, and the exclusion after r. Ringe and Taylor, pp. 50–51,
distinguish the j-gemination history and its transcription. Neither
source defines a Foma inventory or guarantees that all late `*j` have
that historical origin. The experiments distinguish operational short
and long diphthongs, and count clusters and geminates without a special
lexical or cluster list.

## Historical analysis

Retain the existing Old English scope. The quantity contrast is a
testable implementation hypothesis, not a historical identification of
every `*j`, and does not reproduce the historical distribution of
post-long-vowel i by changing another stage. Its unrestricted constituent
recognizes less than the present proxy. Its on-path consequence depends
also on prior loss of endings and prior gliding and gemination; the
selected corpus alone hides substantial effects. No positive evidence
for analogy was found or sought. No historical edges are added or
promoted by this counterfactual.

## Verdict

**Engineering verdict: retain the live proxy; review either different
relation independently.** No scientific adjudication or registry
verdict change is proposed. Generalized weight preserves the 404
selected endpoint results in A and B2 but fails complete-relation
preservation. The ending-restricted variant fails both selected OE and
complete-relation preservation. Choosing between them would require a
source-backed account of the intervening history, not fitting the
selected forms.

## Propagation

No live rule, registry, frozen baseline or published prediction was
changed. After 86,240 independent raw-input probes:

| Endpoint | Quantity changes | Quantity and following vowel changes |
| --- | ---: | ---: |
| OE A | 3,048 | 5,710 |
| OE B2 | 3,142 | 5,851 |
| Modern English | 2,480 | 9,864 |

For example `anajan` changes from `anan` to `anġan` in OE with the
quantity-only variant; the inverse `anan` contracts from 5,417 to 3,602
distinct inputs in A and from 5,460 to 3,636 in B2. At the Modern
English endpoint, the same variant admits the new output `ænjæn` for
`anajan`; that inverse surface goes from zero to 686,666 distinct
inputs. These are properties of the model, not attestations or
estimates of linguistic frequency. The ending alternative also changes
inverse `ebb` and `ɪbb`. The private drivers retain path multiplicities
separately from distinct inputs and outputs.

## Residue

Review the inherited j/i distinction and the timing of lost vocalic
endings before proposing a live historical rule. The observed endpoint
witnesses do not enumerate the complete difference. See the
[reproduction commands](../../../../docs/FOMA_SEMANTIC_REVIEW.md#reproducing-the-counterfactuals).
