# SC005: full plural obliques

The [adjudication](../../audits/sc005-adjudication.md) distinguishes the
live dative witness from the inherited instrumental and from the later
syncretism. Four private arms (old rule, dative extension, unrestricted
pre-*m* proxy, and omission) check all 401 selected traces and the
full-word probes in A and B2, against `244c1c5f93af09899afbe830e8dc71c0a4b3bcad`.
Both extensions preserve every selected trace before migration. Omission
changes only the then-selected instrumental ‘shoulder’. A and B2 give
identical probe traces.

The uncompressed SHA-256 of `a-b2-traces.json.gz` is
`a2d6bbebf22e8e886334f52a59f2d23513525f9ddac4223525bd5568b36a9030`.
Replay in an isolated CAPR backend with the pinned inputs:

```sh
python3 Germanic/docs/sound_changes/literature_dossiers/sc005-plural-case/run.py \
  sc005-plural-case-replay /path/to/experiment-logs
```
