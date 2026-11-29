# Archived Old English compatibility cascade

The last certified source and executable composition are in CAPR commit
`ab20881f795d3a8687d6a5ec90a448818ea48376`. That tree, not the live Old
English Foma source, is the replay authority. It contains the aligned corpus
and its contextual metadata, the executable specification, the component
and endpoint results, and the original scripts. The accepted capture is
`Germanic/docs/models/sc047/captures/sc047-current.json.gz` in that tree,
preserved byte-for-byte as [sc047-pre-retirement.json.gz](captures/sc047-pre-retirement.json.gz),
SHA-256 `d2d940c32a3486c1b7b53d00505e025831b2d4cd6cffd902fcec1ca3cc148381`.
Its `compatibility_active_corpus` contains the results and changed stages
for every selected row (390/399 matches); `compatibility_queries` preserves
the admission controls. `current-stage-crosswalk.tsv` in the same tree
preserves the flattened composition and the relation between stage labels.
The original immutable reference and earlier experiments remain separate
archives; this snapshot does not replace them.

The active captures retain their existing A/B2 stage labels. For readers
comparing the archived cascade with the active models:

| Archived compatibility stage | Active A/B2 stage | Provenance |
| --- | --- | --- |
| `EnglishProtoInput` | `SC047ProtoInput` | The existing A/B2 admission relation, including the final-dative extension. |
| `OEAwLongDiphthong` | `SC047NarrowAw` | The same SC034 relation; the active label now aliases the shared definition. |
| `PWGmcEndinglessAw` | `FW` | The existing A/B2 endingless treatment wraps the earlier relation. |

To reproduce, create a detached worktree at the exact revision and start
its backend with a separate Compose project and worktree-specific mounts.
From that checkout, run
`docker compose exec -T backend python3 tools/build_germanic_models.py > replay.json`
and compare `replay.json`'s `compatibility_active_corpus` and
`compatibility_queries` with the archived capture. The archived builder
also checks that composed output matches the component traces. Compare
logical output sets and traces, not freshly compiled Foma bytes. For
strict validation requirements and the distinction between current-state
checks and archival replay, consult `docs/CI_VALIDATION.md` in that revision.
Run the archival build without another Foma compile in progress: its
definition-image compilation has a fixed ten-minute timeout.

The exact-source certification identity is
`1dfb8062e2b8d215f8ba53c270c826ad6aac1717819f78017db59b01e841aba2`.
The original local evidence bundle
`.capr-work/evidence/sc047-consolidation/certification.zip` retains the raw
logs, JUnit, receipts and publication hashes (SHA-256
`b10e7aa124ea81f0050696833c22e474fe035b0971618ee4ef6d81b7b2e0b157`).
The bundle is separate from the reproducible source tree.
