# Germanic control plane — SOURCE / GENERATED / ARCHIVE map

Classification of every file that encodes machine-relevant sound-change
state. Rule: for each fact there is exactly one editable SOURCE; everything
else is GENERATED from it or ARCHIVE. Never hand-edit a GENERATED file;
never treat an ARCHIVE file as current authority.

Presentation principle: the published book is an editorial projection of the
scientific database, not a transcription of its storage organization.
Stable identifiers (SC IDs, row IDs, filenames) and corpus order do not decide
presentation order. The sound-change reader deliberately follows the complete
individual executable sequence from `oe_pipeline`; chapter boundaries in
`reader_chapters.tsv` divide that sequence without reordering it.
`reader_manifest.tsv` is its generated observation, never a second authority;
lexical entries follow derivation class, then alphabetical headword, with
explicit exceptions only in `lexical_editorial_order.tsv`; the index has its
own sort keys. Reordering a projection never changes reconstructions,
selections, rules, derivations, baselines or identifiers.

## SOURCE (hand-edited, authoritative)

Three kinds: **machine-state** (structured facts), **scientific-reasoning**
(adjudication memos), **publication-prose** (reader-facing text). All others
are GENERATED or ARCHIVE.

| File | Kind | Owns |
|---|---|---|
| `registry/CONTROL_PLANE.md` | governance source | Explicit SOURCE ownership declarations; changing this map requires an explicit governance decision, not a journal granting itself authority |
| `registry/sc_registry.tsv` | machine-state | SC identity, lifecycle status, executable identifier, display names, historical stage/scope, confidence, adjudication status/verdict, memo path, document pointers (evidence dossiers, chronology card, reader-facing chapter). It carries NO order-valued columns: executable positions are derived at read time from the executable model (`tools/oe_pipeline.py`) and published in the generated `registry/current_sc_state.tsv`; the legacy inventory/staging order spaces are frozen in `registry/archival_orders.tsv` (ARCHIVE) |
| `registry/chronology_edges.tsv` | machine-state | Chronology relations, evidence basis, witnesses and roles; distinguishes historical constraints, technical dependencies, nonordering observations and explicitly superseded experiments |
| `registry/adjudication_programme.json` | machine-state | Explicit administrative programme start (`start_sc`). `adjudicate.py --next` selects the first active, unadjudicated non-support entry at or above it in SC-ID order. Scoped verdicts never skip pending earlier work. This is neither historical chronology nor executable order; earlier cases and support stages remain explicitly addressable |
| `registry/reader_chapters.tsv` | publication-prose | Five editorial chapter boundaries: chapter id, title, intro file and `starts_at_sc`. Resolve anchors only after deriving global executable order. Boundaries cannot move individual entries |
| `registry/sc_inventory_notes.tsv` | source | HUMAN JUDGEMENTS ONLY: plain-language draft descriptions, order-sensitivity classification, editorial `illustrative_lexemes`, notes, review flags |
| `registry/sc_inventory_annotations.tsv` | GENERATED | Projection joining the two human sources with `germanic.txt` (definition text, stable anchor) and the coverage census (`firing_count`, `firing_lexemes`). Never hand-edit |
| `Germanic/fsts/germanic.txt` | machine-state | Shared executable definitions and Model A composition; the Modern English export retains its inherited preprocessing sequence |
| `Germanic/tools/sc047_models.py` | machine-state | B2's single block exchange against the parsed A composition; common trace and application-bin verification |
| `audits/*.md` adjudication memos | scientific-reasoning | Per-SC scientific reasoning; each carries a machine-readable `Registry-verdict:` line that must agree with the registry |
| `literature_dossiers/*.md`, `literature_dossiers/*/*.md` | scientific-reasoning | Source-backed literature dossiers, including thematic subdirectories; existing and newly authored documents remain SOURCE, not graph projections |
| `literature_dossiers/barrack_1975/rule_census.tsv`, `literature_dossiers/barrack_1975/capr_crosswalk.tsv`, `literature_dossiers/barrack_1975/barrack_to_capr.tsv`, `literature_dossiers/barrack_1975/citation_ledger.tsv` | scientific-reasoning | Existing hand-maintained Barrack print readings, SC-centric comparisons, Barrack-centric dispositions and citation placements, respectively. They are not graph outputs. Preserve historical versions; corrections and reconciliations cite completed adjudications. Neither a citation nor a crosswalk disposition adopts a sound change: SC verdicts remain owned by the registry and adjudication memo |
| `order_tests/chronology_cards/*.md` | scientific-reasoning | Current source-critical interpretation of preserved chronology experiments. Frozen measurements and original experiment results are not editable through this declaration; historical relations remain owned by `registry/chronology_edges.tsv`, not card placement or an unclassified output difference |
| `Germanic/docs/lexeme_reports/model_entries/*.model.md` | scientific-reasoning | Mature lexical histories consumed by the publication graph; generated lexical reports are not editable SOURCE |
| `Germanic/docs/lexeme_reports/model_entries/*.source_ledger.md` | scientific-reasoning | Source verification and attestation ledgers accompanying the mature lexical histories; never substitutes for the generated reconstruction survey |
| `Germanic/docs/assembly/book_prose/regular_all_01/*.book.md` | publication-prose | Existing compact prose inputs for regular lexical entries; shared model metadata and canonical traces still own selected identities and derivations. User-authorized ownership correction, 13 November 2026: this declares existing authored inputs, not generated volumes or new generator authority |
| `Germanic/docs/lexeme_reports/report_schema.md`, `Germanic/docs/lexeme_reports/pgmc_integration/README.md`, `Germanic/docs/lexeme_reports/pgmc_integration/editorial_cases.tsv` | scientific-reasoning | Derivation-class definitions and explicit editorial selection/publication pointers; generated manifests and survey judgements remain owned by their existing builders |
| `Germanic/docs/lexeme_reports/pgmc_reconstructions/analyses.tsv` | scientific-reasoning | Current analytical relationship between each source quotation and the selected cell. Changing a selected cell does not rewrite diplomatic quotations, source-stage judgements, verification levels or historical reading receipts |
| `Germanic/docs/lexeme_reports/pgmc_reconstructions/forms.tsv`, `Germanic/docs/lexeme_reports/pgmc_reconstructions/coverage.tsv`, `Germanic/docs/lexeme_reports/pgmc_reconstructions/comparisons.tsv`, `Germanic/docs/lexeme_reports/pgmc_reconstructions/rationales.tsv`, `Germanic/docs/lexeme_reports/pgmc_reconstructions/sources.tsv` | scientific-reasoning | Existing diplomatic source extractions, bounded consultation coverage, scoped analytical comparisons/warrants and source-holding descriptions. The reconstruction README already declares these inputs SOURCE; generated comparison maps, survey outputs and provenance are distinct projections |
| `Germanic/data/entry_stage_metadata.tsv` | machine-state | Explicit PROTOFORM stage/variety and same-stage cell exceptions; `tools/entry_stages.py` alone resolves these alongside the fixed Proto-Germanic PROTO axis |
| `Germanic/data/protoform_stage_audit.tsv` | scientific-reasoning | Existing hand-maintained stage-decision ledger; must agree with the canonical sidecar on labels and varieties while preserving independent confidence and historical evidence. Not a generated projection |
| `Germanic/data/oe_known_problems.tsv` | scientific-reasoning | Existing hand-maintained explanations of selected Old English mismatches. The artifact graph combines this ledger with the current A/B2 capture to generate the known-problems report; changing the ledger does not adopt a target or refreeze the baseline |
| `Germanic/tests/*.py` | executable source | Scientific and operational regression controls. Declared test changes remain subject to the same explicit decision and target hashes; this grants no authority to rewrite protected baselines or historical evidence |
| `Germanic/tools/pgmc_reconstruction_survey.py` | executable source | Existing reconstruction-survey validator and provenance owner. Portable metadata validation may distinguish unavailable declared private holdings; full verification and all available-holding provenance checks remain mandatory. This does not authorize editing its generated outputs |
| `docs/CI_VALIDATION.md` | validation-contract | Existing portable-versus-strict validation contract; documents holding availability without promoting public metadata checks to original-source verification |
| `docs/refs.bib` | publication-prose | Shared bibliographic identities for cited research and primary-source editions |
| `Germanic/docs/book/index_verborum_overrides.tsv` | publication-prose | Scoped editorial index inclusions and exclusions, including exact source locators. Existing input to the index builder, never a generated output; scanner repairs preserve scholarly prose |
| `Germanic/docs/book/index_semantic_fingerprint_allowlist.tsv` | publication-prose | Exact approved semantic additions/removals relative to the unchanged fingerprint snapshot. This editorial decision ledger is input to the semantic checker, never an index-builder output; scientific changes remain justified in their adjudications and lexical source ledgers |
| `reader_facing/[0-9]*.md`, `reader_facing/chap*-intro.md`, `book_dossiers/*.md` | publication-prose | Exactly one authoritative reader file per published SC, owned only by `sc_registry.tsv.source_reader_facing_file`; shared historical context belongs in chapter introductions. Composite networks of the same SC stay together. Book dossiers may remain grouped. `adjudicate.py SCNNN --prepare` follows registry pointers |
| `cascade_baseline/cascade_baseline_summary.json` | machine-state | Frozen fingerprints (change only via the explicit adjudication/refreeze procedure) |
| `cascade_baseline/approved_input_migrations.tsv` | machine-state | Exact approved old/new selected input, counterpart and output by stable OE row ID and concept, with adjudication pointer. Gift changes input only; knee changes its selected paradigm cell; SC034 straw changes regular output only, retaining the attested target as a known mismatch. Every undeclared field/multiplicity change and archival rewrite remains forbidden |
| `Germanic/data/entry_context_metadata.tsv` | machine-state | Separately sourced selected sentence stress/finality at SC098; never changes PROTO/PROTOFORM or infers stress from accent |
| `backend/oe_input_context.py` | executable source | Shared context validation/assembly and annotation-free, selected-context API projections |
| `Germanic/tools/cascade_baseline.py` | executable source | Existing baseline evaluator and controlled-cell and lexical-expansion validators/adopters. Explicit lexical admissions preserve every prior record and both legacy protections; cell changes still require the separate exact before/after migration. Neither route permits routine refreezing or historical-archive rewrites |
| `Germanic/tools/adjudicate.py`, `Germanic/tools/adjudication_control.py`, `Germanic/tools/adjudication_run.py` | executable source | Existing command interface, preflight guards and source-bound adjudication journal. Lexical expansion uses the same fresh-runtime evaluation, rehearsed protected effects and mandatory direct-adopter receipt as cell adoption; this extends no scientific or generated-output authority |
| `Germanic/tools/paragraph_gloss_validator.lua` | executable source | Existing publication gloss checker; bounded contextual allowances preserve mature prose and require positive/negative regression controls. This declares existing checker ownership, not a new scientific or validation authority |
| `Germanic/tools/artifact_graph.py` | executable source | Existing generated-output ownership and freshness orchestration. Enumerating fixed reader output paths must not require an already refreshed manifest; actual rendering still validates freshness. This changes no generator ownership, protected-baseline authority or certification architecture |
| `Germanic/tools/sc047_models.py`, `Germanic/tools/build_germanic_models.py`, `Germanic/docs/assembly/build_capr_book_draft.py`, `Germanic/docs/models/sc047/publish.py`, `Germanic/tests/test_sc047_models.py` | executable source | Selectable-model compiler, installation, publication and regression consumers. The live model receipt and companions are graph outputs; pinned SC047 comparison archives are not generated targets |
| `Germanic/docs/models/sc047/integration-record.md`, `Germanic/docs/models/sc047/README.md` | scientific-reasoning | Records the exact SC047 integration, certification, bounded lexical metadata corrections and procedure for current companions; does not authorize edits to the historical adoption record |
| `Germanic/tools/sc047_comparison.py`, `Germanic/docs/models/sc047/diagnostic-panel.tsv`, `Germanic/docs/models/sc047/consolidation-audit.md` | scientific-reasoning | Read-only live comparison, evidence roles for unscored same-input diagnostics, and scholastic interpretation. These do not change a selected cell or an executable rule |
| `cascade_baseline/approved_context_migration.json` | machine-state | Exact approved evaluator-input delta and independent evaluator/lexical/legacy fingerprints. Applied only by `adjudicate.py SC098 --adopt-context-baseline`, never routine refresh |
| `cascade_baseline/approved_cell_migration.json` | machine-state | Exact approved before/after fields for a selected paradigm-cell transition. `adjudicate.py SC033 --adopt-cell-baseline` preserves the pre-transition baseline and verifies every record, summary projection and legacy archive; routine refresh never adopts it |
| `cascade_baseline/approved_flask_nompl_migration.json` | machine-state | Exact user-authorized Flask2016 nominative-plural input/target/output/match transition, owned by SC069's coordinated adoption. Apply only with `adjudicate.py SC069 --adopt-cell-baseline --approval approved_flask_nompl_migration.json`; preserve `*_pre_sc069_flask_nompl.*`, every older approval/archive and the immutable original380 archive |
| `cascade_baseline/approved_sc034_output_migration.json` | machine-state | Exact approved straw output and match-flag transition, unchanged input/attested target. Apply with `adjudicate.py SC034 --adopt-cell-baseline --approval approved_sc034_output_migration.json`; preserves separate pre-SC034 snapshots and every earlier approval/archive |
| `cascade_baseline/approved_sc006_output_migration.json` | machine-state | Exact shoulder output and match-flag transition, unchanged instrumental input and attested dative target. Apply with `adjudicate.py SC006 --adopt-cell-baseline --approval approved_sc006_output_migration.json`; preserves the pre-SC006 baseline and all earlier approvals and archives |
| `cascade_baseline/approved_sc005_shoulder_dative_migration.json` | machine-state | Exact shoulder input, output and match transition from the inherited instrumental diagnostic to the inherited dative. Apply with `adjudicate.py SC005 --adopt-cell-baseline --approval approved_sc005_shoulder_dative_migration.json`; preserves the pre-SC005 baseline and chains from, rather than replaces, the SC006 approval |
| `cascade_baseline/approved_sc015_targets_migration.json` | machine-state | Exact authorized three-learn target/output transition accompanying SC015's reformulation, with unchanged inherited inputs and match flags. Apply with `adjudicate.py SC015 --adopt-cell-baseline --approval approved_sc015_targets_migration.json`; preserves separate pre-SC015 snapshots and every older approval/archive |
| `cascade_baseline/approved_world_input_migration.json` | machine-state | Exact world2302 input-only transition to inherited compact i-stem; unchanged target, output, context and match flag. Apply with `adjudicate.py SC036 --adopt-cell-baseline --approval approved_world_input_migration.json`; preserves `*_pre_sc036_world.*` and all older archives |
| `cascade_baseline/approved_nonhigh_cells_migration.json` | machine-state | Declared interface for the measured SC114 find/hammer/soul/west transition after the SC001 native and independent global parser gates pass. Apply only with `adjudicate.py SC114 --adopt-cell-baseline --approval approved_nonhigh_cells_migration.json`; preserve `*_pre_sc114_nonhigh_cells.*`, the literal original380 archive and every earlier approval |
| `cascade_baseline/approved_syncope_cells_migration.json` | machine-state | Exact two-cell spindle/filth accusative migration owned by the consolidated SC065 adjudication. Apply only through `adjudicate.py SC065 --adopt-cell-baseline --approval approved_syncope_cells_migration.json`; preserve `*_pre_sc065_syncope_cells.*`, all earlier approvals and the immutable original380 archive. This uses the existing selected-cell adopter, not a new validation framework |
| `cascade_baseline/approved_fee_input_migration.json` | machine-state | Exact source-supported fee2006 input-only transition from inherited *féxu to preoe/transponent *féx, owned by SC064's coordinated correction. Apply only through `adjudicate.py SC064 --adopt-cell-baseline --approval approved_fee_input_migration.json`; preserve `*_pre_sc064_fee_input.*`, all prior selections/approvals and the immutable original380 archive. The user-authorized blocker assignment approves this existing-adopter interface, not a new architecture |
| `cascade_baseline/approved_hvd_lexical_expansion.json` | machine-state | Exact little2337 admission supporting SC063 HLL retention. Apply only through `adjudicate.py SC063 --adopt-expansion-baseline --approval approved_hvd_lexical_expansion.json` from a fresh canonical evaluation. Preserve all391 certified99b1d2e9 records byte-for-byte in `*_pre_sc063_lexical_coverage.*`, every earlier approval and the original380 archive; no old selected cell changes |
| `cascade_baseline/approved_hvd_coverage_finish_expansion.json` | machine-state | Exact further livestock2338 and dart2339 admissions: full inherited long-medial plural and closed-final pre-l nonapplication. Apply only through `adjudicate.py SC063 --adopt-expansion-baseline --approval approved_hvd_coverage_finish_expansion.json` from fresh runtime evaluation. Preserve all392 research records in `*_pre_sc063_coverage_finish.*`, the original little approval and its391-record archive, every earlier approval and both380 protections. Together with little this exhausts the three-admission ceiling, not a new baseline policy |
| `cascade_baseline/approved_sc083_call_expansion.json`, `cascade_baseline/approved_sc053_medial_expansion.json` | machine-state | Exact three admissions in two transitions: ‘call’ (2342), then ‘see’ (2343) and ‘filter’ (2344). The existing `--adopt-expansion-baseline --approval` interface preserves the 396- and 397-entry before references (`*_pre_sc083_call_admission.*`, `*_pre_sc053_medial_labiovelars.*`) and both legacy-380 protections. The selected cells are source-backed; their unique outputs are recorded mismatches, not target corrections. |
| `cascade_baseline/approved_sc083_call_retirement.json` | machine-state, then frozen record | The exact one-row, non-legacy retirement. `adjudicate.py SC083 --adopt-retirement-baseline --approval approved_sc083_call_retirement.json` verifies the previous source row and both active populations. It preserves the exact 399-row B2 predecessor, the existing migration ledger and the legacy380 archive. The inherited row and its dossier remain research evidence. The approval and predecessor are frozen after adoption; refresh never retires a row. |
| `cascade_baseline/approved_sc123_naked_expansion.json` | machine-state, then frozen record | Exact addition of the regular nominative *nacod*. Apply via `adjudicate.py SC123 --adopt-expansion-baseline --approval approved_sc123_naked_expansion.json`; preserve `*_pre_sc123_early_labial_loss.*` and all earlier baselines. |
| `cascade_baseline/approved_sc124_fetter_expansion.json` | machine-state, then frozen record | Exact addition of *bend* as the early shortening witness. Apply via `adjudicate.py SC124 --adopt-expansion-baseline --approval approved_sc124_fetter_expansion.json`; preserve `*_pre_sc124_final_high_shortening.*` and all earlier baselines. |
| `cascade_baseline/approved_sc125_labial_witnesses_expansion.json` | machine-state, then frozen record | Exact additions of the regular direct plural *trēo* and strong nominative *þēo*. Apply via `adjudicate.py SC125 --adopt-expansion-baseline --approval approved_sc125_labial_witnesses_expansion.json`; preserve `*_pre_sc125_labial_witnesses.*` and all earlier baselines. |
| `Germanic/docs/CURRENT_STATE.md` | publication-prose | Current phase and standard commands (the next SC is derived: `adjudicate.py --next`) |
| `Germanic/docs/assembly/lexical_editorial_order.tsv` | publication-prose | Explicit exceptions to the default lexical presentation order (derivation class, then alphabetical Modern English headword; a revisable editorial policy): `row_id`, `sort_as` headword, `reason`. Empty unless a scholarly decision requires an exception. Consumed only by `build_class_manifests.py`; it never alters an entry's data or identity |
| `Germanic/docs/README.md`, `README.md`, `Germanic/docs/assembly/README.md`, `Germanic/docs/lexeme_reports/pgmc_reconstructions/README.md` | publication-prose | Navigation and current publication/research-scope descriptions; dated historical receipts retain their original populations |
| `Germanic/docs/RESEARCH_ADJUDICATION_PROTOCOL.md`, `audits/ADJUDICATION_TEMPLATE.md` | publication-prose | Method |

Registry document pointers (`capr_evidence`, `chronology_card`,
`source_reader_facing_file`, `adjudication_memo`) are either repo-relative
paths or bare filenames resolved against the canonical document directories;
`--prepare` builds the reading list exclusively from these fields (no
filename guessing), and a test requires every pointer to resolve.

### Individual reader ownership and executable order

A reader entry is eligible exactly when the registry says `lifecycle_status=active`,
`include_in_volume=yes` and `is_reader_facing=yes`. These publication flags do not
create historical staging: deliberately printed support explanations retain
`entry_type=support_stage`, their existing empty historical judgements and
`staging_row=no`. SC113 remains unpublished context machinery. A retired entry
is not made publishable by retaining an identifier or an archived explanation.

Each eligible SC must resolve to exactly one named `oe_pipeline` stage and
exactly one existing Markdown file. Independent published SCs cannot share a
file. Each source has one entry title and one primary heading/anchor for its
registered executable identifier; component headings may repeat only that
same SC identity, with distinct anchors. Missing or ambiguous stage mappings,
duplicate identities, anchors or ownership, missing primary headings and
unregistered numbered reader sources fail closed. Each primary network must
be printed exactly once; duplicate definitions and definitions belonging to
another independently published SC are rejected. Printed definition bodies
must match their canonical executable definitions under the shared parser's
whitespace/comment normalization; the reader cannot publish stale rule code.

The generator first sorts individual entries solely by `Stage.exec_index`,
then inserts chapter boundaries at `starts_at_sc`. Intervening entries belong
to the preceding boundary's chapter. The first boundary must start the global
sequence; duplicate, crossed or missing boundaries fail with a diagnostic.
An ordinary SC crossing a boundary automatically changes chapter without any
file relocation or membership edit. Review potentially misleading chapter
titles after a scientific reorder; never accommodate a title by reordering SCs.

There is no live `reader_files.tsv`, per-SC editorial position table, filename
sort or SC-number fallback. Changing executable order changes the next generated
reader and combined book through the standard refresh. Never reorder generated
manifests or manuscripts manually. Source-file boundaries introduce no page
breaks; chapters and explicitly authored layout remain responsible for pagination.

The book follows the executable reconstruction's adopted serialization, not a
claim that every pairwise historical chronology is independently established.
Adjudication records, not chapter placement or executable names, establish the
evidential strength of historical claims. Lexical alphabetical ordering and
index sorting retain their separate existing authorities.

### Current chronology and historical observations

Normal registry validation compares active historical constraints and
`technical_computational` relations with `evidence_basis=technical` against
the complete canonical `exec_index`. `later_boundary` means source before
target; `earlier_boundary` means target before source. Contradictory directions,
ambiguous stage endpoints and invalid directions fail with edge, positions
and evidence. Named prelude stages need no legacy numbered cascade position.
Unavailable endpoints remain explicit observations, not invented precedence.

Boundary-only technical observations are not constraints.
`superseded_experiment` requires `evidence_basis=archived_experiment` and an
explanation; it retains the old result without presenting it as current
historical chronology. The generated `current_chronology.tsv` exposes both
physical indices and `order_check`. This is not a scientific adjudicator:
source-backed reasoning must explain any correction, and frozen cards and
receipts remain unchanged. See
`audits/post-migration-chronology-reconciliation.md`.

Publication coverage uses the canonical registry population. Retired,
deliberately unpublished and published support entries are explicitly
classified; the old change-report manifest is only a secondary historical
comparison. Missing or duplicate current identities fail publication.
The reader chronology-keyword report is a non-normative textual-cue inventory,
not an evidence verdict or a requirement to rewrite scholarly prose.

## GENERATED (never hand-edit; rebuilt by `adjudicate.py --refresh`)

ONE unified artifact graph (`tools/artifact_graph.py`) owns every generated
artifact: its authority, a non-mutating freshness check, and its builder.
`adjudicate.py --refresh` (also run by `--finalize`) drives the graph to a
clean state and prints `CONTROL PLANE CLEAN`; `--check` verifies every node
without mutating anything. No other builder list exists, and no workflow
step ever hand-picks generators. Any stale-artifact error says to run the
control-plane refresh.

The reader and lexical sources precede the combined draft. Draft/index
projections converge together because the draft injects the generated index
commands; newly assembled lexical material must not leave a stale draft after
the index is rebuilt. Order-sensitivity crossings identify newly registered
stages from the live registry even when those stages have no frozen archival
inventory ordinal; no archival positions are invented for them.

| File | Source |
|---|---|
| `registry/current_sc_state.tsv` | sc_registry + oe_pipeline (the ONLY current-position table) |
| `registry/reader_manifest.tsv` | sc_registry publication flags/source ownership + individual oe_pipeline stages + reader_chapters boundary anchors. One row per published identity, exposing executable identifier, `exec_index`, `cascade_position`, source, generated chapter and reader position. Complete sequence parity is required |
| `registry/current_chronology.tsv` | chronology_edges + sc_registry + oe_pipeline (edges projected onto current cascade positions) |
| `sound_change_historical_staging_map.tsv` | sc_registry + oe_pipeline (row order and `cascade_position`) |
| `sound_change_inventory.tsv` | sc_registry + annotations |
| `order_tests/chronology_graph/first_break_edges.{tsv,json,dot}` | chronology_edges (+ registry for node metadata) |
| `order_tests/chronology_graph/first_break_nodes.tsv` | sc_registry |
| `order_tests/chronology_graph/first_break_graph_summary.md` | both registries |
| `registry/settled_verdicts.md` | sc_registry |
| `reader_facing/reader_facing_local_section_20.md`, `reader_facing/reader_facing_manifest_coverage_08.md` | `tools/build_reader_book.py` (reader_manifest + reader_chapters + chapter files) |
| `cascade_baseline/cascade_order_manifest.tsv`, `cascade_baseline/executable_model.tsv` | `tools/cascade_order_manifest.py` (oe_pipeline projection) |
| `Germanic/fsts/old_english_sandbox.txt` | `tools/generate_oe_sandbox.py` (oe_pipeline projection) |
| `cascade_baseline/rule_coverage_census.tsv` | `tools/rule_coverage_census.py` (fails closed if the canonical trace evidence is stale — the refresh rebuilds the trace first) |
| `docs/assembly/capr_book_draft_alpha_01.md` | `docs/assembly/build_capr_book_draft.py` |
| `docs/models/sc047/captures/sc047-current.json.gz` | `active_models` node: source-bound shared-corpus traces and app binaries from the selectable-model compiler; earlier captures remain immutable |
| `docs/models/sc047/current-*.tsv` | `active_model_comparison` node: complete stage/reader crosswalk and selected, experimental and paradigm comparisons from the verified live capture and registry |
| `docs/models/sc047/{A,B2}-volume.pdf`, `docs/models/sc047/publication-provenance.json` | `model_companions` node: actual companion PDFs rendered from current capture, shared lexical and bibliographic inputs via `docs/models/sc047/publish.py` |
| `debug_snapshots/oe_derivation_class_trace_report.{txt,compact.md}`, `docs/assembly/manifest_*.tsv`, `manifest_summary.md`, `lexical_volume_alpha_01.md`, `lexical_source_provenance.json` | `lexical_sources` node: pure projection of the fresh canonical full trace + corpus + model entries + entry-stage sidecar + `lexical_editorial_order.tsv`, via existing compact/manifest/assembly builders. `build_class_manifests.py` alone fixes lexical presentation order (derivation class, then alphabetical headword, then the exceptions SOURCE); every other consumer reads the manifest order. Input and output digests prevent stale lexical histories from silently entering the book |
| `docs/book/index_verborum_*` + `docs/assembly/book_draft_index_registry.tex` | `tools/build_index_verborum.py` |
| `lexeme_reports/pgmc_reconstructions/` survey projections and `survey_provenance.json` | `tools/pgmc_reconstruction_survey.py` (graph node `pgmc_reconstruction_survey`). Its provenance hashes scientific code only: stage resolution lives in `tools/entry_stages.py`, shared with the lexical assembler, and no `docs/assembly/` presentation file is a survey input |

Runtime evidence (container-built; the graph rebuilds these ONLY when their
recorded input provenance shows them stale, so a no-op refresh never touches
Docker):

| Artifact | Provenance record |
|---|---|
| stage bins (`backend/*.bin`) + `backend/oe_build_manifest.json` | source hashes in the build manifest (`tools/capr_runtime.py`) |
| `debug_snapshots/oe_full_trace_report.txt` | PROVENANCE block checked by `oe_full_trace_report.trace_provenance_problems` |
| `cascade_baseline/cascade_interaction_matrix.tsv` | `cascade_baseline/cascade_interaction_provenance.json` — hash over harness source, the stage-derived pair list, and the executable_facts definition closure of every participating network. Pure cascade reorders do not invalidate the matrix; editing a participating rule does. The matrix is CURRENT-STATE analysis, not a frozen snapshot |

The standard reader, full lexical-volume and combined-book shell entry
points run the canonical `adjudicate.py --refresh` before their checks or
rendering. Thus direct publication also validates runtime/trace provenance
and regenerates lexical manifests, compact traces and the joint draft/index
projection. A failed refresh stops publication; a no-op refresh does not
recompile the FST. The graph's builders do not invoke these render wrappers.

## ARCHIVE / RECORD (historical; never current authority)

- `cascade_baseline/cascade_baseline_{outputs,summary}_pre_sc063_lexical_coverage.*`
  preserves the certified99b1d2e9 population before little's admission.
  The lexical adopter creates this exact before-change record; it is not
  subsequently regenerated or reinterpreted as the expanded population.
- `cascade_baseline/cascade_baseline_{outputs,summary}_pre_sc063_coverage_finish.*`
  preserves the published392-record candidate before livestock and dart.
  The existing expansion adopter alone creates it; the preceding391
  archive and little approval remain unchanged.
- `audits/sc065-adjudication-before-syncope-consolidation.md` preserves
  the exact earlier narrow-proxy/admission memorandum before its replacement.
  The earlier SC066 and SC114 memoranda remain unchanged at their existing
  paths; the consolidated registry decision does not rewrite those records.
- `cascade_baseline/historical_partial_order.tsv` preserves the old
  Phase-3 constraint snapshot, including the superseded late ww proxy.
  Current independently supported interaction constraints come from
  `registry/chronology_edges.tsv`, not that snapshot.
- `cascade_baseline/cascade_baseline_outputs_legacy380.tsv` remains the immutable
  original 380-identity snapshot. Its archive digest is distinct from the active
  legacy-subset digest after an approved input migration.
- `cascade_baseline/cascade_baseline_{outputs,summary}_pre_sc031_sc098.*`
  preserve the selected387 baseline before the approved context transition;
  refresh and finalization protect them against mutation.
- `cascade_baseline/cascade_baseline_outputs_pre_sc056.tsv` and
  `cascade_baseline_summary_pre_sc056.json` preserve the selected387 state before
  the gift/ordinary-PD adjudication; never refreshed or repointed.
- `cascade_baseline/historical_audit_table.tsv` and
  `cascade_baseline/rename_migration_manifest.tsv` — ARCHIVE/FROZEN audit
  snapshots (banner comments in the files). NOT regenerated by `--finalize`;
  their builders (`tools/build_historical_audit_table.py`,
  `tools/build_rename_migration_manifest.py`) refuse to run without
  `--allow-archival-rewrite`. Current stage/scope/verdict authority is the
  registry; current positions come from the executable model.
  - **Position-field semantics (do not conflate).** In the frozen archive the
    `current_*` prefix means "current *at the time this snapshot was frozen*",
    not current repository state. In particular
    `historical_audit_table.tsv.current_cascade_position` MUST NOT be
    synchronized to later executable insertions, removals, or reorders: it is
    audit-time record, and it is *expected* to drift from the live cascade.
    The audit matrix `audits/sc001-sc020-chronology-audit.tsv` is likewise
    ARCHIVE/FROZEN (frozen at commit ce4fd3e5): its `cascade_position` and
    reader-placement columns are audit-time state and are never
    resynchronized. The only current-position table is the GENERATED
    `registry/current_sc_state.tsv` projection.
    `exec_index` in the executable model is the complete physical execution
    index. No further vague position synonym may be introduced.
- `registry/archival_orders.tsv` — ARCHIVE/FROZEN legacy order spaces
  (`inventory_order`: the chronology-experiment order space still used as
  archival coordinates by `tools/sound_change_order_sensitivity.py`;
  `staging_order`: the retired staging-map row sequence). Never
  resynchronized.
- `Germanic/docs/archive/` — DEV_NOTES.md, WORKFLOW.md, CANONICAL_STATE.md, HISTORICAL_CHRONOLOGY_AUDIT_PLAN.md, canonical_state_freeze_report.md (tombstones remain at old paths)
- `sound_changes/archive/next_batch_candidates.tsv` — retired candidate board; the registry owns lifecycle/candidate status
- `audits/sc001-sc020-chronology-audit.tsv` — the frozen SC001-SC020 audit matrix (see position-field semantics above)
- `order_tests/chronology_cards/*.md` and `chronology_cards/chronology_graph_nodes.tsv` — per-SC evidence records from past audits; cite but do not treat their metadata as current
- `chronology_card_index.tsv` — ARCHIVE record of the card set at experiment time (banner comment in the file; no live position column; the book pipeline reads its id set only)
- `reader_facing/archive/021-unstressed-o-raising.md` — unchanged retired SC021
  reader source, not a live publication authority. Older numbered reader
  aggregate/report/build-script experiments are historical records, not supported
  assembly entry points. Removed grouped sources remain recoverable through Git.
- `reader_facing/archive/reader_pilot_history.md` — unchanged former pilot README.
- `Germanic/docs/assembly/reader_architecture_migration.md` — architectural
  migration evidence and observed sequence snapshot, never an ordering authority.

## Standard workflow for one SC adjudication

1. `python3 Germanic/tools/adjudicate.py --next` (derived next SC)
2. `python3 Germanic/tools/adjudicate.py SCNNN --prepare`
3. `python3 Germanic/tools/adjudicate.py SCNNN --evidence` (container rebuild of the full cascade and stage bins, freshness-checked live firing census, witness pre/post — never run foma/flookup or trace scripts by hand)
4. Investigate per `RESEARCH_ADJUDICATION_PROTOCOL.md`; write the memo from `audits/ADJUDICATION_TEMPLATE.md` including a `Registry-verdict:` line.
5. Edit SOURCE files only: `sc_registry.tsv`, `chronology_edges.tsv`, memo, `germanic.txt` if the verdict requires, and the publication prose listed by `--prepare`.
6. `python3 Germanic/tools/adjudicate.py SCNNN --finalize` (control-plane refresh of every derived artifact via the artifact graph, then propagation checks — never choose generators by hand)
7. `cd Germanic/tests && python3 -m pytest -q`

An explicitly authorised coordinated adoption may name its owning SCs in the
run decision's `coordinated_adjudications` (the primary SC first). Each keeps
its own registry judgement and memorandum, and every named SC must supply its
actual `--finalize` receipt. Technical support-stage decisions do not acquire
historical stage, scope or confidence from this coordination.

A protected cell transition is a separate `cell_transition` declaration in
that decision: a new `approval_filename`, the measured `approval`, `candidate`
baseline and complete `migrations` list. Before SOURCE edits, the journal
rehearses the existing cell adopter in a temporary directory, validates the
exact transition and original legacy projection, requires append-only
preservation of the prior migration ledger and pins every permitted protected
effect's SHA256. Old approval files and pre-transition archives cannot be
overwritten. Ordinary SOURCE permission still never admits protected baseline
outputs. Write the declared new approval and migration-ledger extension, obtain
fresh production bins with `--evidence`, then use the existing
`--adopt-cell-baseline --approval ...` command. Its successful receipt is
mandatory in addition to all coordinated finalisations; no hand-edited
baseline can substitute for that interface.

## Moving a rule (or any other SOURCE-only edit)

1. Edit the real authority (`tools/oe_pipeline.py` / `Germanic/fsts/germanic.txt` for order; a registry TSV for metadata; a reader file for prose).
2. `python3 Germanic/tools/adjudicate.py --refresh` (rebuilds every stale projection; rebuilds bins/trace/matrix only if their recorded provenance is invalidated).
3. `cd Germanic/tests && python3 -m pytest -q`

No hand synchronization, no builder selection, no position editing anywhere else.

## Control-plane acceptance tests (executed 2026-02; rerun after any control-plane change)

These experiments define what "one authority + one refresh" means. Each was
run against the live tree and reverted; rerun them whenever the artifact
graph, adjudicate front-end, or projection renderers change materially.

1. **Move-a-rule.** Swap two adjacent commuting same-stage rules
   (`OEPrefixAReduction`/`OEInterStressRaising`, no chronology edge, disjoint
   witnesses) in `fsts/germanic.txt` — the ONLY manual edit — then run
   `adjudicate.py --refresh` and the suite. Result: the single refresh
   rebuilt order manifest, executable model, sandbox FST, stage bins
   (+ production/sandbox equivalence, 386 rows identical), full trace,
   registry views, and census; the interaction matrix correctly stayed fresh
   (move-invariant provenance); the suite passed with zero test edits; no
   SOURCE TSV, audit TSV, chronology card, or reader list needed touching.
   Revert = `git checkout` of the moved sources and generated files + one
   refresh (only the bins rebuild; the committed trace matches the restored
   sources), leaving a byte-clean tree.
2. **Add-a-valid-witness.** Append one corpus TSV row in an already-derived
   domain (a duplicate final-`*-z` protoform under a temporary concept),
   `--refresh`, suite. Result: trace and census update automatically; firing
   counts/lists absorb the new witness with no test edits; only the explicit
   corpus-identity guard (386-row equivalence count) flags the change, which
   is its job — a real corpus addition updates the baseline via
   `tools/cascade_baseline.py` as part of the adjudicated change.
3. **Idempotence.** From a clean tree, `--refresh` twice: zero file changes
   both times (~6.5 s each, no container work).
4. **Missing-runtime recovery.** Delete the bin build manifest (or clone
   without bins): `--check` names exactly what is stale and the refresh
   command to run; one `--refresh` restores runtime evidence without tribal
   knowledge.

## Provenance migrations (dependency changes, never scientific results)

- 2026-10-21: stage resolution (`resolve_stages`, `load_stage_metadata`,
  `STAGE_METADATA_PATH`) moved byte-for-byte from `docs/assembly/build_class_manifests.py`
  to `tools/entry_stages.py`, because the survey receipt had been hashing the
  editorial assembler. `survey_provenance.json` now differs from the SC112
  closure receipt in exactly three code-input keys (assembler removed,
  `entry_stages.py` added, survey script re-hashed for its import line); every
  output digest, the stage assignments of all 395 corpus rows, the survey
  projections, lexical manifests, books and index tables are unchanged.
  `test_sc112_lexical_publication.py` pins this exact migration (retire it when
  the next scientific closure re-pins its base) and
  `test_stage_resolution_authority.py` keeps the separation permanent.

## Known remaining duplications (accepted, machine-checked where possible)

- `tools/build_historical_audit_table.py` internally hard-codes the SC021 archival prose block; the table is now ARCHIVE/FROZEN, so the hard-coding is frozen historical record rather than a live duplication.
- `book_dossiers/sound_change_book_dossier_inventory.tsv` and book-entry planning files repeat display names/stages for the publication pipeline; the registry is authoritative and divergence would be a bug.
- Archived audit layers preserve legacy stage-label vocabulary (e.g. wgmc/ingvaeonic vs eaf/pwgmc) as historical record; do not normalize.
