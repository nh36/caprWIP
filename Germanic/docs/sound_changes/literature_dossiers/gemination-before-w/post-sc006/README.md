# Bounded stop replay after SC006

See the [adjudication](../../../audits/gemination-before-w-post-sc006.md)
for the historical argument. This run pins the certified SC006
baseline `2d573d81a0275c82c137654357b9ebe4c3d6ea2e`, the committed
A/B2 capture and the worker and rules from the earlier stop dossier.
Only the native and expanded parsers, late `GwStop` immediately
before `PWGmcSyllabicJ`, and that same late rule with `GwbFuseWI`
immediately before `PNWGmcFinalHighShort` are compared. Earlier
matrices are neither replaced nor rerun.

All four arms agree with the baseline for all 401 selected endpoints
and changed-stage traces in each model. All 13 probe observations
agree between A and B2. The complete result, including pre-surface
traces of rejected outputs, is `a-b2-traces.json.gz`. Its uncompressed
SHA-256 is `556c41395fbfe54b0d0953103a95392a408ca19ea1f5fd64f2193cccbf8fdbf3`.

Replay from the repository root with an isolated CAPR backend and
the pinned source, capture and supporting files:

```sh
python3 Germanic/docs/sound_changes/literature_dossiers/gemination-before-w/post-sc006/run.py \
  sc006-stop-followup-replay /path/to/experiment-logs
```
