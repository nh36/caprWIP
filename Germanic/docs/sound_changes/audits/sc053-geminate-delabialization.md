# SC053 follow-up — medial geminate fricatives

## Identity

SC053 `OEPostVelarWLoss`; branch `integration/medial-labiovelars`,
before-reference `9ac2b54f5367e34db05d765fa51abd45508f64ca`.
The change is shared by A and B2. Retain the identity of the earlier
[singleton adjudication](sc053-adjudication.md).

## Question

Does independently reconstructed PWGmc *sihhwā* require English loss
of the labial after a geminate dorsal, and does the established
West Saxon merger give *seohhe* without a new vowel rule? This would
fail if the direct gloss lacked the geminate, if full later-stage
traces required an additional dorsal or vowel operation, or if the
extension destroyed any independently supported retention.

## Current state (before any edits)

The canonical registry classifies SC053 as an English-specific Old
English sound change. The rule has a postpalatalization *ngw* branch
and an intervocalic singleton `[x|ç]w` branch, with no geminate branch.
The selected ‘see’ infinitive provides feeding into SC085; the ‘filter’
imperative is a dorsal-retention comparison. ‘Strainer’ is not
selected. The earlier SC053, SC086 and SC118 adjudications and the
uncurtailed hay evidence at `8e801227698ddd19bfc63addacd13185451e1c90`
are the starting point. The archived `medial-hw-traces.json.gz`
has SHA-256 `ded112bd5f5aed73d79debb98d1b4e5e031443d7f39d268da70b8307cc0b333d`.

## Diagnosis

Independent isolated A/B2 compositions agree with the corresponding
component walks for 489 distinct captured inputs per model, with no
endpoint or trace differences (all 399 selected rows, the archived
comparison population, paradigms and registered queries). ‘Sing’ and
‘see’ remain the only selected firings. None enters the new environment.
The isolated experiment uses the current common suffix, entering the
published later comparator immediately before unstressed brightening,
after earlier inflectional changes and the hypothesized gemination.
It does not pass a West Germanic form through the ancestral parser.

| Comparison | Before SC053 | After SC053 | At SC085 | After SC118 / surface |
|---|---|---|---|---|
| direct *sihhwā*, `*s*í*x*x*w*ā` | `*s*ío*x*x*w*ǣ` | `*s*ío*x*x*ǣ` | `*s*ío*x*x*e` retained | `*s*éo*x*x*e` → *seohhe* |
| modelled oblique comparison, `*s*í*x*x*w*ā*n` | `*s*ío*x*x*w*ā*n` | `*s*ío*x*x*ā*n` | `*s*ío*x*x*a*n` retained | `*s*éo*x*x*a*n` → *seohhan* |
| singleton boundary control, `*s*ío*x*w*æ` | same | `*s*ío*x*æ` | `*s*ío*e` after loss | *seoe* |

Omitting SC053 in the independently composed local suffix gives
*seohhwe* and *seohhwan*, not the attested strings. At the adopted
boundary the source-based direct comparison has **`xx`**, not `xç`:
breaking has already replaced front *i* and the surviving *w*
intervenes before the following front vowel. The older `xç` receipt
removed *w* **before** the fricative palatalization environment was
evaluated. Boundary probes with `xx`, `çx`, `xç`, and `çç` retain both
voiceless positions after delabializing; the latter three are
implementation checks, not independent historical reconstructions.
Existing *ngw*, singleton, initial, final, voiced and preconsonantal
controls are retained. The candidate also leaves an already labial-less
geminate and a constructed three-dorsal sequence unchanged.

The full early `síxwōn` and `síxwǭ` both reach `*s*ío*x*w*ǣ`;
incumbent SC053 drops the labial, SC085 deletes the singleton, and
SC118 gives *seoe*. This is not a vowel-rule failure. The later
`síxxwā` is rejected at SC001, as expected for this unimplemented
entry route. Its rejection is not a negative historical control.
The isolated observation log has SHA-256
`13d3406a548b8fd7f2cd4977727b332222e2f3de2ef5d389852f2bfc0254580c`.

## Literature

Ringe and Taylor (2014, pp. 48–50, 178–179, 214–215) separately
reconstruct resolution of the original unit labiovelar, gemination
by the newly independent glide in a limited group, and later
daughter-specific loss. Their direct *sihhwā* is zero grade; the
verb *sīhwan* is not. Seebold (1970, pp. 389–390) separates the
Old English short-grade feminine *sihw-ōn-* from the full-grade
ON *sía* and OHG *sīha*; neither full-grade cognate supplies a
second direct fricative-gemination witness. His OHG *seihhen*
belongs to a separately formed *saihw-eja-* derivative; its
spelling cannot isolate gemination by *w* from the different
glide environment. ‘Thick’, OHG *quek*, and the variable ‘naked’
and ‘ax’ comparisons support the broader stop phenomenon, not a
regular universal fricative rule. ‘Laugh’ and ‘tear’ illustrate
geminate dorsals from different triggers (Ringe and Taylor, p. 177).

The [lexical dossier](../../lexeme_reports/pgmc_integration/provisional/strainer-seohhe.md)
records the primary-source checks and separates the two cells.
Wright 1857, p. 24, l. 52, is the source of the dictionary locator:
Wright–Wülcker's 1884 re-edition puts the entry at vol. I p. 123.
Liebermann 1886, p. 264, l. 18 is *Gerefa*, not a remedy. The
printed list gives accusative function, but does not force singular
number; `*s*í*x*x*w*ā*n` is a modelled weak-cell comparison, not
an additional secure direct reconstruction.

## Historical analysis

Stage and scope: the cluster and the modelled gemination are West
Germanic; the supported delabialized geminate belongs to the English
trajectory and short-*io* lowering to the West Saxon model. The English
loss is grammatically neutral: labial glide after a medial voiceless
fricative between vowels, with dorsal quantity retained by SC053.
Merging the implementation with singleton loss does not prove that the
two losses were simultaneous. The hard stop of ‘thick’ furnishes the
independent palatalization-before-loss argument for the broader process,
not independent dating of loss after a fricative geminate. Resolution
precedes glide-induced formation of the geminate, which precedes loss
of that glide; this is a dependency of the source reconstruction.
No new displacement edge is promoted. SC085's singleton environment
already protects both dorsal positions; neither SC085 nor SC118 changes.

No positive evidence for analogy was found in the geminate descendant.
Ringe and Taylor call the gemination minor and inconsistent across the
daughters; stop parallels do not isolate a productive conditioning
environment for fricatives. Neither a blanket *xw* gemination nor an
ad hoc short-*i* restriction is warranted. Ringe 2017, pp. 306–307,
also distinguishes reconstructable Northwest Germanic feminine
nominative *-ǭ* from the unrecoverable Proto-Germanic ending.
Seebold's derivative stem cannot be converted into a Proto-Germanic
word by appending an assumed complete nominative. No earlier changes
are imputed to the West Germanic comparator.

## Verdict

Registry-verdict: SC053=REFORMULATE

**REFORMULATE SC053:** add exactly
`EnglishStarVocalic [{*x}|{*ç}] [{*x}|{*ç}] _ EnglishStarVocalic`
as another environment for deleting *w*, with the incumbent
environments and placement intact. No separate historical identity
or new vowel treatment is warranted. **DEFER** productive upstream
fricative gemination and full lexical admission. The direct gloss is
the best source-local witness, but the earlier complete formation and
its regular derivation are not established. Do not solve that gap by
changing the ancestral gate or disguising a later input as Proto-Germanic.

## Propagation (only after verdict)

Update the canonical SC053 registry and reader treatment, distinguish
SC118's short merger from the retention of the dorsal, and preserve
the original experiments and certification. Regression: the existing
`test_glossary_h_loss.py` fixture reuses its emitted stage networks,
with batched queries for the source-local path and near controls. No
compiler call, emitted network, corpus sweep, fixture scope or
concurrency is added. Pin the earlier 399-row observation to its
certified commit and require exact equality of both live model payloads
to that reference. No refreeze, lexical change or baseline effect.

## Residue

The exact historical conditioning and spread of the old dorsal
gemination, the inherited complete nominative and earlier oblique
paradigm, and the relative dating of singleton and geminate
delabialization remain unresolved. SC050 remains next in the ordinary
programme; SC002, SC088, early *w* loss and early nucleus formation
are not part of this intervention.
