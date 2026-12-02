# Phase two: stop and fricative histories

[Adjudication](../../../audits/gemination-before-w-phase-two.md) ·
[Stop dossier](stops.md) · [Fricative dossier](fricatives.md) ·
[Complete A/B2 capture](a-b2-traces.json.gz)

The [phase-one files](../README.md) are preserved; the new matrix
reuses their parser, hypotheses and probes. It is not a new selected
catalogue or a candidate patch to production. Run `run.py` from a
checkout of the accepted production source and with an isolated CAPR
backend started, passing a fresh experiment ID and a log directory:

```sh
python3 Germanic/docs/sound_changes/literature_dossiers/gemination-before-w/phase2/run.py \
  gw-phase2-replay /path/to/experiment-logs
```

The runner asserts accepted source, baseline capture, and phase-one
rule/probe identities; copies all experiment inputs into the immutable
snapshot; and compiles stage definitions in the backend once. Only a
finite input set is traced. Native and experimental baselines each
reproduce all **399** selected inputs' outputs and changed-stage traces
in **both** models. `GwbProto` adds structural ⟨kwisī/kusī⟩ and
⟨kwasun/kwazaz/kuzaz⟩ suffix shapes without lexical filters or competing
parses; [probes.tsv](probes.tsv) distinguishes full reconstructed cells
from stage-local projections. Local inputs begin at `FON` in both
models, before *j*-doubling in each, so all candidate interventions are
visible. This does not turn a token's entry stage into a historical date.

Capture `gw-phase2-v6`: **67 probes, 15 configurations per model**.
Uncompressed SHA-256
`7c40ad64098559c3da37ea2159560e156af8d59141ca79607b954b046064970c`;
compressed SHA-256
`8094ea6fb3c5338ded8f6584338240c57a189ab61ef344cb4fdd880e14335517`.

## What survives the experiments

| Candidate | Discriminating result, A and B2 |
|---|---|
| Ordinary *j*-doubling, front and e-grade remodeled prototypes | Adjacent *kj* yields *þiċċe*. Retained *kwj* does not double *k* and gives *þicwe*; an early *w* deletion makes that path palatal too. |
| *j*-doubling followed by early deletion of *j* | Gives hard *þicce* in the front-grade probe, but breaks selected ‘stretch’ (2226), *streċċan* → *stræccan*. |
| Stop-only doubling, delabialization after palatalization; with and without early pre-*u* loss | Full inherited *þikwī* gives *þicce* instead of *þice*. The projected w-bearing weak oblique gives *þiccan* rather than *þicwan*; this tests the sound path, not when the English stem spread into the weak paradigm. The pre-*u* operation protects *nacod*, *wlacum* and *cwicum* where the inputs actually have *u*. The latter two yield *wlæccum/cwiccum* if doubling sees the w-bearing projections. |
| Stop doubling restricted to a high front following vowel | Preserves the ‘thick’ feminine result but leaves the w-bearing weak oblique undoubled and cannot protect exposed *akwis-*. No independent evidence establishes this restriction. |
| Stop doubling before versus after fusion of *wi* | Local *akwisi* → *akusi* before doubling yields singleton *æces*; fusion after doubles first and yields *æccese*. The full long-ending inputs independently show the contrast at the dorsal; their final vowels are not a Mercian inflectional analysis. Earlier/later fusion fits the *axe* quantity difference but requires independent historical dating. Both orders preserve the inherited ‘thick’ result. |
| Water-monster a- versus u-formation | Kroonen's independently proposed *nikwaza-* doubles in both models even after early *u*-loss and *wi* fusion. The *niku-* alternative is not exposed. Both thematic projections fail later at surface filtering, but the disputed dorsal quantity is explicit in their traces. The separate historical accusative *nikwasun* also doubles; its sandbox endpoint is not OE *nicor*. |
| Heavy following vowel, with or without early pre-*u* loss | Preserves ‘see’ *sēon*; projects ‘arrange’ *teohhian*, prefixed *ġeteohhian*, nominal dative *teohhe*, and the conditional ‘strainer’ result *seohhe*. Still doubles retained ‘river’ *ahwā* (*eahhe*). Independent donor-stem and short-front oblique projections distinguish ways of not acquiring the geminate; neither demonstrates actual levelling. |
| Early short-tail simplification after broad doubling | Restores *sēon*, but changes row 2343's **trace** and retains the adverse *ahwā* prediction. This is equivalent to heavy-tail conditioning on the four critical comparisons' endpoint quantity, not proof of two changes. |
| Simplification of all retained prevocalic *xxw* just before delabialization | Restores *sēon* (changed trace) but also removes both ‘arrange’ and conditional ‘strainer’ positives; not a viable selective repair. |
| Late simplification before short syllable nuclei, after ordinary loss of *w* | Broad doubling plus simplification restores *sēon* (changed trace), but loses the ‘arrange’ and ‘strainer’ positives and destroys the independent selected ‘laugh’ geminate (2092), *hliehhan* → *hliean*. Heavy-tail plus the same late rule also destroys ‘laugh’, and no longer retains the heavy-tail positives. |

These settings are terminal-nucleus **quantity** proxies. They do not
encode foot boundaries, syllable affiliations of the glide, or underlying
features identifying which `kw/xw` strings descend from unit labiovelars.
E.g. B2 retains the residual final nasal vowel in ‘see’ later than A
does, but both see the same local short vowel. That result cannot settle a
foot-based account. To test a different foot hypothesis, first establish
two short-root *xw* forms with the same following nucleus but independently
different footing and reconstruct whether that contrast antedated
phonemic length. Compare them with ‘see’, *tehwōjan-* and the thematic
‘river’ oblique; an actual foot-boundary condition would predict a split
where the current nucleus-quantity rule predicts identical application.

No experiment added a CI lane or compiled selectable production
networks. The full finite capture includes nonadmissions, later surface
rejections, changed stages, case orders and selected deltas against the
accepted baseline.
