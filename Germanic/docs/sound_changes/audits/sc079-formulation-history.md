# SC079 formulation history and remaining decision

## Identity

SC079 `OEJLossAfterHeavy`; contextual compilation review, based on
`ac82c45a0ba579705f9f13b622f39b17b134a67f`.

## Question

Did the apparent weight requirement ever constrain the compiled rule?
If the preceding cascade supplies weight and the historical following
vowel remains visible, an explicit weight-and-vowel version should
preserve the relevant derivations at the current position.

## Current state (before any edits)

The registry identifies an active Old English, English-specific change
(`hist_stage=oe`, `hist_scope=english_specific`), **unadjudicated**, with
mixed chronology and no previous verdict. The contemporary book and
literature dossiers and the chronology card discuss a selected
displacement experiment, not a full adjudication.

`057840fa` (1 January 2026, “Fix j-gemination ordering and rebuild OE
bins”) introduced the optional long nucleus in
`OldEnglishJLossAfterHeavy` while describing the law as loss after heavy
syllables excluding immediate `r`. It placed the rule after high-vowel
apocope. `42286ca1` renamed it; `a66ad520` expanded its consonant classes
to include palatal symbols, leaving the parentheses intact. The original
reader discussion (`394bdeb2`), and the version on production `59baee49`,
both described heavy conditioning. Neither the source comments nor the
prose suggest an intentional light-syllable branch. The best documentary
reading is ordinary grouping intended, native optionality supplied.
`679a3fc3` exposed that discrepancy and preserved the existing relation;
it did not introduce it.

The operation is step 104 of 122 in both current models, immediately
after weak-tail reduction and before final geminate simplification.
Early final-i apocope is at 11; j-gemination at 25 in A and 23 in B2;
early unstressed-word final-i apocope at 36; the Sievers proxy at 67;
i-mutation at 73; high-vowel apocope at 85, followed by the medial/high
link/l-adjacent syncope operations. The later intervocalic vocalization
is at 107. The pre-apocope weight checkpoint filters its domain but does
not leave a weight marker; late nuclear length is the result of the
earlier vowel changes, not a stored record of pre-gemination quantity.
These are executable indices, not historical dates.
The selected corpus uses its registered model-specific paradigm cells,
not an automatic derivation of the whole historical paradigm.

## Diagnosis

The first branch could skip the entire nucleus. The short-nucleus
branch therefore added no pairs: all of its applications already met
the immediately preceding non-r consonant test. The pinned compiled
comparison established complete constituent equivalence with that test.
The selected displacement trials tested this already broad relation;
the quantitative variant's unchanged selected firings explain why
ordinary regression did not expose the missing weight requirement.

The authenticated 404-entry active captures record 31 firings on the
same rows in each model, using the common active inputs. The separate
394-row comparison with model-specific selected cells records 29
firings in A and 28 in B2. All 28 B2 firing rows also fire in A, though
`hue` uses `xíwjas` in A and `xíwją` in B2. The additional A firing is
`net` (`nátjai`); B2's selected net is `nátją`, handled by a different
derivation.

`xágjō`, `xéndjō`, and `lúnganjō` have final `*ō → *u` at
`PNWGmcFinalLongORaising` and lose `*u` at `OEHighVowelApocope`.
They reach SC079 with `*ʤ*ʤ*j`, `*n*d*j`, and `*n*n*j`,
respectively. `lungen` is a feeding witness for final-nasal
degemination. The vowel-required counterfactual yields *hindġ* and
*lungennġ*; `hedge` diverges at SC079 but converges after
`OECjCleanup`. B2 `xíwją` loses `*ą` at nasal apocope just after
gemination, well before umlaut. Its `*j` is still available for the
palatal-glide development and mutation, and the counterfactual gives
*hīewġ*. A's oblique `xíwjas` still has the vowel at SC079.
Moving SC079 merely ahead of high-vowel
apocope cannot fix all four. The archived pre-umlaut trials disrupt
mutation (26 selected failures in that archived experiment).

Use `active_corpus[].trace` in the canonical model capture to reproduce
the current census. For the model-specific comparison, read
`corpus[].selected_trace` when present, otherwise `diagnostic_trace`.
Collect transitions named `OEJLossAfterHeavy`.
`foma_semantic_experiment.py` and `foma_semantic_observations.py`
reproduce the quantitative and following-vowel counterfactuals.
See also [the earlier quantitative audit](sc079-quantitative-engineering-review.md).

## Literature

- Brunner 1965, pp. 145–146 §177.3 and notes: inherited consonantal
  `j` after gemination and corresponding `i` after a long vowel are
  distinguished. Medial loss is before a vocalic ending, except
  after `r`; if the ending has already fallen, now-final `i` is
  treated separately. His note distinguishes loss before following
  `i` already before gemination.
- Campbell 1959, p. 164 §398.4: after gemination the glide apparently
  remained consonantal and was subsequently lost (e.g. *fremman*).
  Where the following vowel survived, corresponding syllabic `i`
  syncopated (e.g. *sēċan*); final-vowel loss is distinct. Inherited
  vocalic `i` did not trigger gemination merely by preceding a vowel.
- Hogg 1992, “Phonology and morphology” (`HoggPhonology1992`),
  pp. 158–159, 161: describes the
  different distributions of `j` and `i` in the strong- and weak-root
  environments of class I verbs, including the absence of doubling
  after `r`. Long-root *dēman* and short-root *trymman* do not have
  the same gemination history. This supports conditioning, not a
  single late replacement over everything encoded as `*j`.
- Ringe and Taylor 2014, pp. 50–51 (§3.1.3), 69–70: pre-`j`
  doubling and Sievers-conditioned alternations distinguish earlier
  glide-bearing and vowel-bearing forms. Their discussion of heavy-root
  leveling does not establish CAPR's late deletion at its current seam.

## Historical analysis

The registry's Old English/English-specific classification is unchanged.
Both nuclear length and the structure closing the preceding syllable
matter in the sources. Separate short and long diphthongs are better
motivated than treating every diphthong as long: short *ie* can be the
output of diphthongization of short *e*, while *īe* can continue long
*ē*; acute back-mutation output likewise need not imply length.
Counting arbitrary consonants rather than a particular cluster list
fits the quantitative hypothesis, but a regex counting
intervening segments on the late tape neither establishes syllable
division nor tells inherited glide from the output of the earlier
`C i j → C j` proxy. The quantitative candidate excludes the synthetic
light control `anajan` and preserves *lǣstan*, *līehtan*, *smierwan*,
and *hliehhan* without lexical exceptions. It changes 3,054
observed unrestricted forward sets on the 35,741-input starred sweep,
and differs on the complete A/B2/Modern endpoints. The vowel-required
candidate changes 6,707 unrestricted sets in that panel. These counts
are not a characterization of the complete difference.

The existing SC055 and SC080 chronology evidence bounds the executable
proxy (mutation witness and final-nasal feeding, respectively); do not
promote SC063 or nasal apocope to a new historical chronology edge
from the fact that their outputs lack a vowel. No new independent
positive evidence for analogy is proposed. The present evidence poses a
representation and ordering question, but does not establish that a
single displaced late `*j` rule can be the scientific correction.

## Verdict

**DEFER a scientific replacement; retain the reference operation.**
The original implementation defect is demonstrated, but both candidate
repairs change historical predictions, and a following-vowel spelling
at the existing seam conflates inherited and newly final contexts.
The canonical registry remains unadjudicated; this engineering
diagnostic does not supply or change a registry verdict.

## Propagation

Qualify the reader chapter to distinguish historical conditioning from
the executable test and its displacement evidence. No change to the
SC079 definition, licensed chronology, selected cells, or baseline.
The existing candidate remains separately reviewable.

## Residue

A subsequent adjudication should trace actual `i` and `j` provenance in
the affected paradigms, then test a narrowly justified ordering or
distinction across the currently competing loss environments. Do not
paper over the missing distinction with a list of lexical exceptions.
