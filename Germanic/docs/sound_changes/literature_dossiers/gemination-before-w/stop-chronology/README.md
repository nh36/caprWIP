# Earlier stop doubling and final-vowel chronology

This assay supplements rather than repeats the three frozen matrices.
The `b97407eb` source and committed A/B2 capture are pinned. The
23 probes include distinct full and independently stage-local inputs.
Each of the nine orders compares all 400 selected endpoints and
changed-stage traces in each model. The probe results are identical
between A and B2. The complete result is `a-b2-traces.json.gz`.
Its SHA-256 is `3161899fa2c71717ff90de225283ab3f2f41bf1e8c444b31ab81c802f1f96887`.

| Comparison | Diagnostic result |
| :--- | :--- |
| Early shortening alone | *bándī* → *bend*, not *bende*. *ándijaz* and *gástīz* do not shorten at this stage. No selected changes. |
| Early general doubling, with or without prior short-*wi* fusion | *þicc* but wrong *cwicc* from ancestral *kwíkwaz*. Already vocalized *kwiku* and *ehu* remain unchanged. |
| Early doubling before a long vowel | *þicc* and *cwicu*; does not establish a general following-weight restriction. |
| Early fusion, then shortening, then doubling after edge vocalization | *þicc* and *cwicu*. Fusion shields *nikwiza-* but not *nikwaza-*; the surviving medial *z* still fails at the surface. |
| Shortening with protected *-iCi/-uCi* apocope diagnostic | Rounded *ákusī* gives *æces* instead of *acos*. One selected endpoint (2183) and ten other selected paths change; the interaction needs independent SC006 adjudication. |

Moving SC123 earlier in four arms changes only the path of selected
‘naked’ (2346), not its endpoint. This is not a chronology claim.
In both models, the protected-apocope diagnostic changes ‘shoulder’
(2183) from *sċuldrum* to *sċyldreme*. Its path-only changes are
‘flask’ (2016), ‘have’ (2058), ‘live’ (2107), ‘thousand’ (2252),
‘world’ (2302), and the third-person singular cells of ‘make’ (2310),
‘bore’ (2312), ‘learn’ (2314), ‘lick’ (2316), and ‘show’ (2318).
None of these trial differences enters production.
The unscored Foma diagnostic for ‘strainer’ and all earlier captures
remain untouched. See the [stop adjudication](../../../audits/gemination-before-w-stop-chronology.md)
for the historical verdict, analogy directions, and adverse evidence.

Replay in an isolated backend:

```sh
python3 Germanic/docs/sound_changes/literature_dossiers/gemination-before-w/stop-chronology/run.py \
  gw-stop-chronology-replay /path/to/experiment-logs
```
