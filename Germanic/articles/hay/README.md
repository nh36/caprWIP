# Old English ‘hay’ article

**Status:** The second-round revision positively proposes direct-stem
survival in Kentish *heiweg* and possible Anglian continuation through
final gliding, restoring consonantal realization to inherited palatal
material. West Saxon favours protected vocalism; the protected account
remains the stronger comprehensive competitor, and Kentish spelling
does not favour direct over protected ancestry. The
[adjudication](research/ROUND_TWO_ADJUDICATION.md) records the
bounded source checks and independent reviewer decisions. Fulk's objection
qualifies the consonantal reconstruction; ‘river’ and quantity remain
material tests, not reasons to suppress the proposal.

## Entry points

1. Start with the [pinned baseline](BASELINE.md) and [thesis](THESIS.md).
   The [maintained historical model](ARGUMENT_CYCLE13.md) records dependencies,
   sensitivity analysis and counterevidence. The baseline indexes the
   original evidence, prior memos and frozen traces.
2. [`DRAFT.md`](DRAFT.md) is the current, self-contained article.
   The built PDF is committed at [`hay-article.pdf`](hay-article.pdf).
3. The [public supplement](SUPPLEMENTARY_EVIDENCE.md) links the complete
   occurrence-level and accent data, with unchanged counts and source
   definitions. [`MORPHOLOGICAL_CONCORDANCE.tsv`](MORPHOLOGICAL_CONCORDANCE.tsv) records
   individual readings and case decisions; [`DERIVATIONS.md`](DERIVATIONS.md)
   and [`experiments/`](experiments/) document the conditional derivations
   (research-only, not production).
4. [`SOURCE_PREPARATION_HANDOFF.md`](SOURCE_PREPARATION_HANDOFF.md) and
   [`RESEARCH_MEMO_CYCLE7.md`](RESEARCH_MEMO_CYCLE7.md) document the
   completed source-preparation phase.
5. The [Canterbury dossier](research/CANTERBURY_DOSSIER.md),
   [same-scribe concordance](SAME_SCRIBE_CONCORDANCE.tsv) and
   [revision review](research/CANTERBURY_REVISION_REVIEW.md) document
   the charted source holding, the historical recheck and outstanding
   discriminating evidence.
6. The [moraic hiatus dossier](research/MORAIC_HIATUS.md) records the
   two supplied studies, the candidate comparison, present source
   gaps and the accepted-production crosswalk.
7. [Second-round replies](REVIEWER_RESPONSES_ROUND_TWO.md) address each
   reviewer separately; [first-round replies](REVIEWER_RESPONSES.md)
   remain a historical record.

## Approved editorial architecture and staged implementation

The [rhetorical architecture](RHETORICAL_ARCHITECTURE.md),
[paragraph plan](PARAGRAPH_PLAN.md) and
[scholarly apparatus](SCHOLARLY_APPARATUS.md) are approved in principle.
The draft and PDF implement R0–R9, including the abstract, appendix
and scholarly apparatus review. The [Cycle 23 consolidation plan](REVISION_PROTOCOL.md#proposed-cycle-23-structural-and-rhetorical-consolidation)
was used for the bounded publication revision. The wider programme
and author-specific stylistic revision remain paused.
Use the [revision protocol](REVISION_PROTOCOL.md)
before any substantive edit; the [*heiweg* demonstration](HEIWEG_DEMONSTRATION.md)
shows which passages would change after a new lexical finding and
which would stay fixed.

From the repository root, run `python3 Germanic/articles/hay/validate_exposition.py`.
Add `--trace C05` to see its dependencies, planned paragraphs, and
apparatus; any model, block, paragraph or apparatus ID works.

## Current assessments versus historical conclusions

Use the [second-round adjudication](research/ROUND_TWO_ADJUDICATION.md),
[maintained model](ARGUMENT_CYCLE13.md),
[moraic hiatus dossier](research/MORAIC_HIATUS.md) and
[`UNRESOLVED.md`](UNRESOLVED.md) for present assessments. The
[Canterbury revision review](research/CANTERBURY_REVISION_REVIEW.md)
preserves the preceding, source-specific assessment.
Earlier cycle memos (including `RESEARCH_MEMO_CYCLE8.md`, now flagged as
superseded) preserve the research history; they are not current verdicts.
In particular:

- The cycle-8 reconstruction \*\*hewe, the refutation of
  `OEWLossBeforeI`, the eowu/cleweþa "controls", the
  obligatory-whole-stem-levelling verdict, the bedd-equivalent weighting
  of 'hay', and the mene/hay minimal-pair symmetry are all withdrawn.
- Quantity: long under H1b, H2 or protected-stem derivations;
  earliest Anglian spellings do not independently establish this
  quantity. Farman mildly favours local length conditional on the
  acute's interpretation; digraph and lexical convention remain possible.
- The Eadwine ⟨hieg⟩ readings remain directly verified but dialectally
  unassigned; normalized *hīeġ* is not a manuscript reading.
- ‘Hay-road’ has a provisional evidential advantage for S 1196
  *heiweg*. The exact ⟨hei⟩ is historically significant even though
  neither the inherited simplex paradigm nor the quantity follows.
- Farman sensitivity counts: use the cycle-7 6/147 figures,
  `FARMAN_ACCENT_CALIBRATION.tsv` and `calibrate_farman_accents.py`.

## Reproducing the morphological census

The tab-separated concordance has one row per witness reading, including
parallel copies and one record (not two tokens) for a corrected form.
`source` and `locus` identify the edition or corpus locator; `context`
states the grounds for `case`. A `none` case is an isolated equivalent;
`uncertain` is a construction without a decisive case marker.
`ending` describes the visible form, independently of case.
`image` means manuscript inspection, `edition` a printed reading,
`apparatus` a reported correction, `corpus` an additional indexed
reading, `candidate` an incompletely classified indexed result,
`locator` an incompletely identified source, and `excluded` a diagnostic
non-token. `unknown` does not imply absence. The article's dated set is
the 9th–11th-century rows with status `edition`, `image`, or `apparatus`;
all other rows remain available without contributing to its chronology.

```sh
awk -F '\t' 'NR > 1 && $2 ~ /^(09|10|11)c/ && $14 ~ /^(edition|image|apparatus)$/ {
    print $10, $12
}' Germanic/articles/hay/MORPHOLOGICAL_CONCORDANCE.tsv | sort | uniq -c
```

For group counts, count distinct `tradition` values within each case,
not manuscript rows. Century-level date ranges do not resolve the
relative order of overlapping witnesses.

## Private references and checkout dependency

Registered bibliographic records, holdings, and page maps are indexed in
`docs/references/catalogue.tsv`,
`docs/references/projects/hay-article.tsv`, and
`docs/references/hay-article-literature-2026-11-24/{holdings.tsv,page_map.tsv}`.
The private PDFs and searchable extracts are under the Git-ignored
`docs/references/local/` directory. The prior handoff verified 13
holdings and 26 files in its own checkout. This revision independently
verified both new PDF/extract pairs and their page maps in the article
worktree. `docs/references/validate_catalogue.py`
also checks catalogue paths, hashes, and privacy boundaries. This local
directory is per-worktree and does not automatically appear in a fresh
checkout. Before source-heavy work in another worktree, confirm that its
registered files exist and match the recorded SHA-256 values; do not
redistribute restricted copies.

The combined partial Brooks–Kelly holding is registered in the
[Canterbury dossier](research/CANTERBURY_DOSSIER.md); it is not the full
edition. See the moraic dossier's exact gaps for the Opalińska
dissertation and chapter, and the remaining targeted edition pages.

## Standalone article build

Run from the repository root:

```sh
bash Germanic/articles/hay/build_article_docker.sh
```

The generated PDF is
`.capr-work/hay-article-publication/hay-article.pdf` (ignored build output,
not a tracked source). The build also checks publication references. The
built PDF is also committed as `Germanic/articles/hay/hay-article.pdf` for review.

## Supporting evidence

`CONCORDANCE.tsv`, `DOE_CROSSWALK_2026-11-23.tsv`,
`COOPER_CHARTER_CORPUS.tsv`, `PARADIGM.md`, `LINDISFARNE_EVIDENCE.md`,
`SAME_SCRIBE_CONCORDANCE.tsv`, `FARMAN_ACCENT_CALIBRATION.tsv`, and the
remaining `RESEARCH_MEMO_CYCLE*.md` files provide the underlying
source-specific records. Historical assessments are retained for context;
follow the current evidence status above rather than reviving superseded
conclusions.
