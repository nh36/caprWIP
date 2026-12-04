# Full-cell integration of the early labial-stem histories

The original hay investigation at `418ff25f` distinguishes open
short-vowel loss, long-vowel sensitivity, nuclear incorporation and
an artificially imposed merger. This assay tests a different question:
which changes are necessary in the **current** A/B2 cascades when fed
complete independently reconstructed forms, and whether the changes
alter the already selected population.

The current arm reproduces all 401 selected traces per model at
`bc1f81b83513805dc021af43e988f44048488f58`. The integration arm
adds exposed short *ew* to the existing edge path, and short open
loss and nuclear incorporation. No earlier selected trace changes.
The independently attested ‘tree’ plural and ‘servant’ singular
produce the same type of nucleus by distinct triggers. The full
long ‘claw’ probe remains independent and unmatched; *fáwum*
is a closed, stage-local sensitivity test, not a reconstruction of
the inherited adjective ending.

| Comparison | Current arm | Integration arm (both orders) |
| --- | --- | --- |
| Short ‘claw’ regular direct singular | clēaw | clēa |
| Long ‘claw’ regular direct singular | clāw | clāw |
| ‘Threat’ regular direct singular | þrēaw | þrēa |
| ‘Few’ direct neuter plural; closed probe | fēaw; fēawum | fēa; fēawum |
| ‘Knee’ direct singular; plural; selected dative | cneow; cneowu; cneowe | cnēo; cnēo; cneowe |
| ‘Tree’ direct singular; plural; dative | treow; treowu; treowum | trēo; trēo; treowum |
| ‘Servant’ strong nominative; dative | þeow; þeowe | þēo; þeowe |
| ‘Straw’ selected regular prediction; protected probe | strēa; strēawe | strēa; strēawe |

These are model predictions; the complete input table identifies
the grammatical and attestation status of each comparison. In
particular, the straw target is still **strēaw**, measured dative
retention in ‘tree’ is not a match to Northumbrian **trewum**,
and the short ‘claw’ singular is not the Vespasian token.

Uncompressed SHA-256 of `a-b2-traces.json.gz`:
`722e57e406ca34dc4c020c53f0c80c7bbab4a152c341a21a7c106a9385bfd7eb`.
Replay from the accepted base in an isolated CAPR backend:

```sh
python3 Germanic/docs/sound_changes/literature_dossiers/early-labial-stems/run.py \
  early-labial-complete-integration /path/to/experiment-logs
```

See the [adjudication](../../audits/sc125-adjudication.md)
for historical verdicts and protected comparisons.
