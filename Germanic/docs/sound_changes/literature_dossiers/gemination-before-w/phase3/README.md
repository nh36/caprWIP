# Pre-*w* gemination: integration candidates

[Historical verdicts](../../../audits/gemination-before-w-phase-three.md) ·
[Phase two](../phase2/README.md) ·
[Complete A/B2 capture](a-b2-traces.json.gz)

`gw-phase3-v3` comprises **76 probes × 14 configurations × 2 models**.
Every configuration also compares **399 selected endpoints and
changed-stage paths per model** against the accepted production
capture. All comparisons are exact. This certifies the finite assay,
not any future production change.

| Candidate | Probe endpoint changes / path-only changes, each model | Historically diagnostic predictions |
|---|---:|---|
| Native parser | 11 / 2 | Some reconstructed forms are not admitted; the comparison is not of their historical derivations. |
| Expanded baseline | 0 / 0 | *þice*, *næcwod*; full *nikwiza-* fails downstream, not at parsing. |
| Pre-*u* loss alone | 5 / 2 | Regular *nacod*; *cwicum* and *wlacum* survive with earlier loss of *w*. Edge-vocalized forms can retain their outcomes without internal loss. |
| Stop doubling; incumbent delabialization | 16 / 3 | Hard *þicce* with existing before-*ī* loss. Projected later weak oblique retains *w* (*þiccwan*); exposed *naked* produces *næccwod*. |
| Stop doubling; late postgeminate loss | 17 / 4 | *þicce* and projected *þiccan*, but also *næccod*, *cwiccum*, *wlæccum*. |
| Stop doubling after pre-*u* loss | 17 / 6 | Retains *þicce*; restores *nacod*, *cwicum*, *wlacum*; does not protect short-*wi* *axe* or *nicor*. |
| Pre-*u* loss and *wi* fusion before doubling | 17 / 6 | Local *akwisi* → *æces*; full *akwisī* → *æcese*. EWA *nikwiza-* retains singleton but fails later as *nicoz*; Kroonen's *nikwaza-* still doubles. |
| Pre-*u* loss but *wi* fusion after doubling | 17 / 6 | Local *æccese*, full *æccse*. Already doubled EWA *nicor* fails with the geminate path intact. |
| Fusion before early final-*i* loss | 17 / 6 | Retains *þicce* under the base model's chronology. The full short-final-*i* *axe* still gives *acos*, not the Mercian citation. Local cases enter after the intervention. |
| Shortening before fusion | 18 / 6 | Fusion protects the *nicor* dorsal but consumes newly shortened *wi* in ‘thick’, giving *þicu*. Early shortening also changes full *akwisī* to an *acos* path. |
| Fusion before shortening | 18 / 6 | Protects *nicor* and allows ‘thick’ to double. High-vowel apocope now produces *þicc*, not *þicce*; the old stem quantity and the later inflection must be investigated separately. |
| Shortening without fusion | 18 / 6 | Double in ‘thick’ (*þicc*), exposed *axe* (*ecces*) and *nicor* (rejected *niccez*). |
| Combined stop and following-long-vowel fricative | 28 / 6 | Preserves *sēon*, yields *teohhian* and nominal *teohhe*, and conditional *seohhe*. Also doubles projected *ahwā* and the long-front-vowel dative sensitivity probe. The short *i* root oblique retains the singleton. |
| Combined stop operations before `PWGmcSyllabicJ` | 17 / 6 | Places the stop sequence after the entire swappable `FNG`/ordinary gemination block in both models. Same discriminator endpoints as the earlier combined stop candidate; executable compatibility is not historical dating. |

The denominator includes reconstructed and sensitivity probes, not 76
independently attested words. Changes are relative to the expanded
baseline. A path-only change can include different rejected
intermediate forms; identical empty outputs do not establish
historical equivalence. The capture records each changed and unchanged
output and trace, with genuine reconstructions distinguished from
stage-local comparisons in the three probe inventories. The
[adjudication](../../../audits/gemination-before-w-phase-three.md)
gives the attested cells, the possible directions of stem transfer
and the independent limits on those histories.

To replay from the accepted base with an isolated backend:

```sh
python3 Germanic/docs/sound_changes/literature_dossiers/gemination-before-w/phase3/run.py \
  gw-phase3-replay /path/to/experiment-logs
```

The runner pins both preceding phases' inputs, the production source
and the selected capture to the accepted base. The parser difference
adds the *-izaz* labial cluster shape for EWA's full *níkwizaz*; it
does not add an isolated word or an alternative parse of an already
accepted string. Earlier captures were not replaced.

- Uncompressed SHA-256: `1556a5d9acb49b4fd1f0eecf7520a36a796a408c43ea76ef12868c0995c23ec6`
- Compressed SHA-256: `9c7fb1528bf685ddc6fad24559b4b59724455e90b2cea9795bc1239ba91bf313`
