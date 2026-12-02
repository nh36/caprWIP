# Experimental results

The [complete A/B2 capture](a-b2-traces.json.gz) preserves rule order,
outputs, every changed stage for every probe, and old/new traces for
every affected selected row. The [runner](run_experiment.py) defines the
exact insertion anchors. Each model independently reproduced all
399 selected baseline outputs and changed-stage traces, both with the
native input grammar and with the additive experimental grammar.
The latter changes no accepted selected parse; it admits the full
experimental ‘alive’, ‘naked’, ‘axe’, ‘thick’ and ‘wheel’ forms
that the native grammar rejects. It does **not** admit the
reconstructed West Germanic geminate ‘strainer’ as Proto-Germanic.
Entry/acceptance is distinct from downstream derivational adequacy:
e.g. the *akuz-jō* probe is admitted but ends in *æcerġ*; neither this
nor *hweohwl* is scored as a historical target.

Capture `gw-formation-v5`; uncompressed SHA-256
`c9c4d661e296d13ac04d8f82de7965416dfda59bea53002a0602e82b083e92a1`.
Compressed SHA-256
`4ca2a23d9dd84d3d1e292424179e7330a2178ab1e370623dbb2e6850ad503a98`.
This is a research capture, not a production certificate.

| Candidate | Selected output/trace changes in each model | Diagnostic result |
|---|---:|---|
| All targets after short stressed vowels before prevocalic *w* (`GwAny`) | 4 / 4 | ‘Smear’ `smierwan → smierrwan` (2198), ‘swallow’ `swealwe → sweallwe` (2234), ‘see’ `sēon → seohhan` (2343) and ‘prepare’ `ġierede → ġierrde` (2345). The three nonvelar cases are genuine adverse predictions against this particular timing and breadth. |
| *k* and *x* together (`GwVelar`) | 1 / 1 | Selected ‘see’ doubles just like ‘arrange’ and the proposed singleton ‘strainer’. The long-root ‘filter’ and ‘lend’ infinitives, initial ‘white’ and postnasal ‘sing’ do not fire. |
| Stop-only (`GwStop`) | 0 / 0 | Does not derive either fricative positive. It doubles the independently reconstructed ‘thick’ feminine, w-bearing ‘axe’ and both ‘naked’ suffixes without bleeding. The lexical probes are not selected; zero changes does not mean they are negatives. |
| Stop-only plus fricative doubling before *w* + long vowel (`GwLongTail`) | 0 / 0 | The exploratory following-weight split preserves ‘see’ and still derives ‘arrange’ and the assumed ‘strainer’ antecedent. It also doubles the structurally matching ‘river’ accusative, `*á*x*w*ā → *á*x*x*w*ā` (*eahhe*). No independent source establishes this particular weight split or singleton levelling as its repair. |
| Loss before *u/ū*, then stop or velar doubling | 0 / 0 with stop; 1 / 1 with velar | Both orders of target class yield *nacod* in the independently supported u-formation when loss comes first. The a-formation still doubles. The velar version keeps the adverse ‘see’ output. |
| Velar doubling, then loss before *u/ū* | 1 / 1 | The same u-formation reaches `*n*á*k*k*u*d` and ends *naccod*. Late loss cannot undo the doubling. The ‘river’ u-form likewise retains the doubled consonant. |
| Earlier, before the final short-*a* loss | 1 / 1 | Now ‘horse’ and direct ‘alive’ double (`*é*x*x*w*a`, `*k*w*í*k*k*w*a`); after edge vocalization/later rules they end *eohh/cwicc* rather than *eou/cwicu*. An early unrestricted history thus predicts extra direct-cell doubling. |
| Edge vocalization at or before the gemination slot | 1 / 1 | Earlier edge vocalization runs on rebuilt direct ‘alive’ and ‘horse’, with no change to the incumbent output. After FON it is redundant for those full inputs. The bare local `*á*x*w` shows a real structural effect; retained `*á*x*w*ā` still doubles. This is not a claim that the bare diagnostic reconstructs ‘river’. |
| Velar doubling after *j* treatment | 1 / 1 | Same endpoints as before *j* throughout the qualified comparison. Neither A nor B2 distinguishes the chronology on these cases. No timing edge is inferred. |
| Stop doubling; loss of *w* before vs. after palatalization | 0 / 0 | In the full inherited ‘thick’ route, `*θ*í*k*k*w*ī` becomes `*θ*í*k*k*ī`; early deletion produces palatal `þicċe`, late deletion hard `þicce`. Retaining *w* through the relevant stage is compatible with the hard stop. In the ‘axe’ i-form, early deletion gives `ecċes`, late deletion `ecces`; neither doubled spelling is the singleton Mercian *æces*. |

### Critical contrasts

- **‘See’ and ‘strainer’.** At the inserted *w*-gemination stage in
  A, ‘see’ changes `*s*é*x*w*a*n → *s*é*x*x*w*a*n`. B2 still
  has final `*ą` there; the endpoint is the same. In the same two
  models the assumed local ‘strainer’ precursor changes
  `*s*í*x*w*ā → *s*í*x*x*w*ā` and reaches *seohhe*. The
  previous singleton full-input approximations also reach *seohhe*
  when doubled, but their endings are not independently secure
  complete ancestral cells. With a geminate already in the local
  input, the baseline reaches *seohhe* without any formation rule.
  The fricative contrast is not between long and short root vowels.
- **‘Arrange’.** The plausible grammatical projection `téxwōjaną`
  yields *teoian* without doubling and *teohhian* with doubling in
  either model. The recorded derivation passes through
  `*t*é*x*x*w*ō*j*a*n` in A. The named *j* in that cell is not
  adjacent to *x*, and “double short *i* before *w*” is no general
  explanation of the OE fricative positives. The ‘arrange’
  comparison needs a formation-specific attestation/quantity audit
  and a historical restriction that still excludes ‘see’ and
  accounts for the OHG comparison. Endpoint success is not enough.
  Following long *ō/ā* versus short *a* is a real prosodic
  difference, but the long-tail experiment shows what would also
  have to happen in heavier ‘river’ obliques. It is not a
  source-established conditioning rule.
- **‘Naked’ and ‘river’.** The before-*u* experiment motivates an
  asymmetry, not a fully explainable set of outcomes. Both
  *-ađa-* and *-uđa-* submit the same dorsal-plus-labial stem,
  yielding `*n*á*k*k*w*a*d` versus `*n*á*k*u*d` under early
  loss and doubling. The result *næccwed* for the a-formation
  is a cascade prediction, **not an attested OE doublet**.
  The ‘river’ u-form is protected by early loss (`*á*x*w*u →
  *á*x*u`, *eau*), but the retained oblique still gives
  *eahhe* rather than singleton *eae*. Neither displayed endpoint
  substitutes for an independently attested early paradigm.
- **‘Thick’ and *j*.** The ungeminated ancestral feminine tested
  without *w* gemination ends *þice*; the stop candidate ends
  *þicce*. A different local coda/onset structure with immediate
  `*k*j` rather than `*k*w*ī` is independently doubled by the
  existing *j* rule, but gives *þiċċe*. This makes a **simple**
  replacement by an early adjacency-based *j*-only account worse.
  It does not derive the documented remodeled paradigm from the
  historical feminine or exclude a later redistribution of the hard
  stop. Witnesses with independently established morphology and
  quantity before remodeling would discriminate candidate histories.
- **Scope.** The same “stop-only with early bleeding” can be run
  as an English candidate and compared against OHG quantity/shift
  predictions, but the English cascade does not generate OHG,
  Old Saxon or Norse. Whether their structurally matched forms
  shared the change is a comparative inference, not an outcome
  of these executable probes. Neither model includes a rule
  explicitly common to pre-*w* and pre-*j* environments.

The only A/B2 probe endpoint difference in these comparisons is the bare
stage-local `*á*x*w` control at a non-equivalent entry point. The A
local entry comes after FNG (which could already have vocalized it);
B2's local entry is before FNG. Both end *eau* with explicit
vocalization at entry. Neither the bare control nor that discrepancy
is evidence for the history of the ancestral ‘river’ nominative.
