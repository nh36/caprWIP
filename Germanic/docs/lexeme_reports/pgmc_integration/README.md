# Proto-Germanic audit / lexical-volume integration

Status: bounded publication integration pilot; no scientific adoption.
The historical design began at `27c552bf`; the pilot used completed ERRATA
`b74e3ce3f60f05c8843555eb409b35020386dcf0` and is integrated on `update`
at `c06c896d`. The completed workstream is not a separate current authority.
The completed 49-tranche alignment supplies evidence, not 393 settled histories.

## Artefacts and authority

- [Population crosswalk](population_crosswalk.tsv) and
  [summary](population_summary.md): GENERATED, one record per live stable ID.
- [Editorial inventory](editorial_inventory.tsv): GENERATED inspection routes
  for the complete audit population, separate from reviewed judgements.
- [Editorial cases](editorial_cases.tsv) and [source checks](source-checks.md):
  SOURCE, fourteen scoped judgements covering eleven reviewed rows.
  Explicit selection and publication-source pointers live in this relation;
  no parallel selection ledger or scientific fact owner is introduced.
- [Schema proposal](schema-proposal.md): SOURCE proposal, not the live schema.
- [Resumption plan](resumption.md): SOURCE routing and research proposal,
  subordinate to the existing scientific registry and comparative synthesis.
- [Protocol record](../../sound_changes/audits/pgmc-lexical-integration-design.md):
  bounded investigation, explicitly no SC verdict.

The six [provisional examples](examples/) are outside production. They reuse
the existing model entries, source ledgers and pilots while incorporating the
completed survey. No existing production text or publication manifest is replaced.
The source checks retain evidence IDs and holding/page provenance outside the
reader-facing argument.

The SC053 lexical follow-up also preserves two provisional dossiers outside
the corpus and assembled book: [lend](provisional/lend-onleon.md) and
[strainer](provisional/strainer-seohhe.md). They document the remaining
selected-input and admission constraints at the time of SC053; neither is
admitted to the corpus. The subsequent West Saxon comparison retains the
independent early long broken nucleus in ‘lend’. Its simplex still gives
*lēoan* rather than *lēon* after the late merger, and the prefixed comparison
lacks a validated input analysis for the prefix, root stress and inflection.
In ‘strainer’, the earlier singleton probe now gives *seoe*; neither this
result nor the gate's rejection of the later geminate input disproves the
West Germanic gemination account. See the [SC086 residue](../../sound_changes/audits/sc086-adjudication.md#residue).

West Saxon is the ordinary target for new or migrated selected forms in
both model orders. See the [lexical admission standard](../report_schema.md#dialect-for-lexical-admission)
for the distinction between endpoint and comparative evidence.

The pilot adopts arguments into the six mature models and bake, rather than
inserting these prototypes. Knee's full quantity/paradigm scholarship and
hue's full glide analysis are retained verbatim. Beaver's consequential
formation question is certified in the existing `research_memos/` area and
inserted into the complete report without creating a full model. Barrow and
bind remain narrowly scoped negative controls, not whole-row closure.
See the [pilot protocol record](../../sound_changes/audits/pgmc-lexical-publication-pilot.md).

The subsequent SC034 publication integration explicitly selects straw's concise
late-analogy model for the compact report. This narrow editorial decision reuses
the adopted endingless development and documented levelling evidence; it neither
settles the noun/verb genealogical direction nor certifies the full survey.

`Germanic/tools/pgmc_lexical_integration.py` reuses the audit validator,
legacy migration resolver and existing report-selection logic. It has no
generation/write switch: inspection is read-only, and `--check` checks freshness.
The sole writing route is `python3 Germanic/tools/adjudicate.py --refresh`,
through the new research projection in the existing artifact graph.
The same graph now also calls the existing
`oe_derivation_report_with_lexeme_reports.py` insertion layer and regenerates
its audit/publish outputs plus coverage. Existing manifest pilots remain
separate; adder's format test is excluded even when its mature model is
independently certified. The older-policy crosswalk is preserved as such;
the generated summary separately reports current pilot requirements.
There is no second corpus, bibliography, sound-change registry or mutable database.
Current selected forms in the crosswalk are generated from live owners, not edited
in the editorial cases.

## Publication obligations and the completion gate

`editorial_cases.tsv` is the sole authoritative record that a specific row has
been *selected for publication*: a case with `requires_extended_discussion=1`
and a `model_entries/...` `publication_source` is a binding obligation, not a
suggestion. An adjudication that admits a lexical witness and commits to a
mature article must record that commitment as an editorial case in the same
assignment (this record was missing after the SC065 filth admission, which is
why the article's absence passed validation). Once recorded, the control plane
fails closed: `pgmc_lexical_integration.publication_gate()` (called by
`build()`) rejects a missing article file, a selected article absent from the
class assembly, an assembled model whose path is not exactly the approved
`publication_source` (another model for the same stable ID does not discharge
the obligation), and a missing `.source_ledger.md` companion. A missing ledger
is a publication-completion failure, not a scientific one. Corpus membership
alone still carries
no publication obligation. `python3 Germanic/tools/adjudicate.py --status`
prints the canonical read-only report across the three axes (scientific
adjudication, publication completion, full validation) without regenerating
anything.

## What the populations mean

| Population | Meaning at this base |
| --- | --- |
| 380 | Original runnable identity set in the immutable legacy output snapshot, not every live audit row |
| 387 | Current runnable OE rows and selected sound-change baseline |
| 393 | All live OE data points admitted to the reconstruction survey, including six without runnable targets |
| 148 | Selective requirement at the historical production-backlog commit `16fe8ad3`, on its then-380 runnable rows |
| 150 | Those same original 380 identities under today's selective policy |
| 157 | Older NOTE/class/pilot selective requirement across the 387 runnable rows |
| 159 | Current requirement including nine independently selected philological cases; only adder and beaver add to the older obligation set |
| 147 | Earlier model-entry assembly stage described in the assembly README, not current report-manifest coverage |
| 161 | Current class-assembly model entries actually consumed by the lexical-volume and combined-book builders |
| 11 + 1 | Eleven pilot production records and one adder format-test record in the separate report manifest |

The strict legacy resolver uses frozen selected-input/target/concept identities
and the exact approved migrations to recover stable IDs. It does not claim the
legacy table originally contained IDs, compare old inputs as live errors, or
join homonyms by gloss. Gift 2040 and knee 2085 are the two approved legacy
input transitions; their old bytes remain historical authority.

To reproduce current counts, run the read-only integration helper. To reproduce
the two historical counts independently without editing the worktree:

```bash
python3 - <<'PY'
import subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, "Germanic/tools")
import oe_lexeme_report_coverage as coverage
old = subprocess.check_output([
    "git", "show", "16fe8ad3:Germanic/data/germanic-aligned-final.tsv"])
with tempfile.TemporaryDirectory() as directory:
    path = Path(directory) / "historical.tsv"
    path.write_bytes(old)
    rows = coverage.load_oe_rows(path)
    print(len(rows), sum(row.requires_report for row in rows))  # 380, 148
manifest = subprocess.check_output([
    "git", "show", "97face4b:Germanic/docs/assembly/manifest_all_by_class.tsv"])
print(len(manifest.splitlines()) - 1)  # 147
PY
```

The seven later runnable witnesses are who 2322, you 2326, wound 2327, sow 2328,
betray 2329, thought 2330 and hue 2332. All seven currently satisfy the NOTE
criterion. The remaining difference from 148 to 157 is two legacy entries:
gift gained its source-choice NOTE; knee gained its short-dative NOTE and
late-analogy/paradigm selection class. This was checked against the corpus at
`16fe8ad3`; it is not a guessed subtraction.

The six research-only rows are ball 1935, the two bid data points 1947/1948,
dove 1994, roe 2156 and stilt 2218. Their live target is `-`. Audit membership
does not make them runnable or silently authorize an attested publication target.
They remain visible in the crosswalk and editorial inventory, not missing from
the reconstruction research. Additional paradigm cells 2309–2318 were already
in the original 380: they are not ten new post-baseline witnesses.

The report manifest and class assembly are separate production contracts.
Regularity refers to the explicitly selected, source-backed historical span.
A regular inherited oblique may be selected even when wider citation or
paradigm histories remain unsettled; do not imply that every form is regular
or that the whole paradigm lacked analogy. Conversely, retain a late-analogy
classification when it describes the wider paradigm motivating selection
of a surviving regular cell. Grammatical selection, source quotation,
historical stage and confidence remain separate facts.

The coordinated find/hammer/soul/west selections update current cell
relationships in `pgmc_reconstructions/analyses.tsv` and explicit article
pointers in `editorial_cases.tsv`. Diplomatic source forms and historical
reading receipts remain unchanged; their older selection references record
the extraction-time context, not a second current cell authority.

`oe_lexeme_report_coverage.py` validates the former and selects extended-report
obligations from NOTE, nonregular class or pilot/full status.
The bounded pilot adds the independent editorial criterion without changing
those earlier axes. It certifies eight selected source entries, not all models.
`build_class_manifests.py` assembles stable-ID `.model.md` entries;
`build_full_lexical_volume.py` consumes its class manifest and compact traces;
`build_capr_book_draft.py` consumes that lexical aggregate. The generated
manuscript confirms the live 82/4/36/28/3/2/5 class counts, totalling 160.
A model entry in the book is therefore real assembled prose even if the older
pilot/full manifest has not certified it as a production report.

## Actual coverage discrepancies

Of 157 required entries, 152 are in the 160-model assembly. Five are absent:
handle 2055, boundary noun march 2120, wound 2327, sow 2328 and betray 2329.
These are genuine policy-versus-assembly gaps, not absent audit research.
All are retained by stable ID in the crosswalk with their audit and
filename-owned materials. The seven new witnesses split into four assembled
(who, you, thought, hue) and those three unassembled witnesses.

Eight assembled entries do not meet the older selective trigger:
adder 1933, book 1955, dew 1989, flea 2018, four 2029, goose 2044,
hew 2074 and louse 2113. They are neither duplicates nor erroneous additions:
the assembly has a broader editorial history than that policy.
Adder's `format_test` alone does not activate the production requirement.
Its historical format-test body remains excluded; the completed ERRATA
notice and independently selected mature model replace the old control claim
for current publication purposes, without changing its manifest status.

The old handle "no source material" warning came from fuzzy discovery that
assigned handle-named files to hand 2054. Filename-prefix discovery now records
2055's own packets/memos without that misassignment. It certifies
stable-ID ownership of a file, not its philological correctness or readiness.
Shared batch summaries and unprefixed materials are deliberately not inferred
to belong to every word they mention. Existing audit evidence supplies explicit
shared links without duplicating author votes.

The completed ERRATA routes current assembly/backlog navigation to generated
counts, preserving dated production narratives as history. The historical
assembly manifest at `97face4b` reproduces 147 entries.
Do not promote all 160 models into
the pilot/full manifest by assumption: author approval should select the
production contract and validation status first.

## Editorial method and first-pass result

The classification unit is a named question about a formation, cell or feature,
not the entire etymological family. Establish identity, author commitment,
historical endpoint and comparison unit before deciding scholarly significance.
Then ask whether the difference changes the account of the selected formation:

1. Substantive disagreement: competing analyses of that relevant object with a
   consequential formation, vowel, consonant, quantity, accent, dating or
   etymological difference. The cause can remain unknown.
2. Qualified alternative: a potentially consequential alternative whose
   comparability, admission premise or explanation is still missing.
3. Non-substantive difference: established presentation, cell, endpoint or
   related-unit distinction rather than rival analyses of one object.
4. No special discussion: ordinary support for the selected object within an
   explicitly reviewed scope, without a consequential interpretative issue.

These judgements are independent of derivation class and match status.
Different-unit evidence may coexist with a genuine formation controversy;
one case does not inherit another case's resolved cause.
Transcription equivalence needs a source-backed convention, not a global
character substitution. Explicit quotation, endorsed theory, reported theory,
rejected hypothesis and CAPR component assembly must remain different.

The first-pass inventory is complete as an inventory, not as a new 393-row
editorial adjudication. Its reproducible routes are 91 focused-comparison
reviews, one other candidate-comparison review, eight unit-comparability
reviews and 293 ordinary-evidence reviews. Those are workloads, not counts of
controversies. They use existing scoped comparisons and comparability outcomes,
not `bounded_limit`, output success, source counts or `type_tags`.
All 393 bounded audit alignments remain unchanged. Ten rows now have
scoped manual assessments; the other 383 say `not_editorially_reviewed`.
Even an ordinary inspection route does not grant "no special discussion".

The calibration shows why classification must be scoped: adder is a qualified
feminine alternative; knee's cell contrast is non-substantive but its ending
premise is qualified; you and hue have consequential competing accounts;
thought has explicit inherited finite evidence but an unsettled formation;
fire combines substantive ancestry differences with an unverified exact
selected proxy. Barrow 1937 is the control: the overlapping m./n. presentations
are not a gender dispute, and the selected masculine hill/mound has ordinary
support. Its remote etymology and phonemic sign interpretation are not declared
settled by that scoped negative assessment.

The bounded pilot adds beaver's source-stated opposed formation directions
and bake's qualified present alternatives. Bind supplies a second negative
control: selected realised-i support and distinct past cells do not resolve
Orel's particular written e. Eight rows are explicitly selected for discussion.

## Author decisions and next bounded task

The current pilot adopts the two-axis policy and named source certification,
not the provisional examples or a second editable completion-status ledger.
Review the actual integrated prose and its density before broader scaling.
Next, perform a bounded editorial review of a small subset of the 91
focused-comparison routes, prioritizing comparisons relevant to selected inputs.
Record scoped judgements and missing premises using the same SOURCE relation.
Include ordinary and non-substantive controls; do not generate 393 long reports.

In parallel as a separate authorized scientific task, resume SC032's
component specification using the existing sources and queue, not another
thirteen-source comparative survey. Separately prioritize the five
real assembly gaps before scaling optional regular-controversy entries.
Keep reporting repairs, input legitimacy, sound-law validity and final-output
correctness separately reviewable throughout.
