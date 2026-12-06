# Representation and annotation protocol (v1)

The five JSON shards are the editable annotations. `build.py` combines them
with the local witness layer into `corpus.json` and one Markdown profile
per article. IDs are namespaced by article. Do not replace an annotation
with source text; preserve rights limits even if an extract is already held
locally.

## How the pilots shaped the schema

1. **Kroonen:** numbered units can begin with prose on the same line.
   Treat these as visible divisions, not as freestanding headings. Do not
   drop the first sentence or reconstruct a hierarchy from the outline.
2. **Laker:** a parent may own a real argument before its children. Store
   own allocation separately from subtree allocation. The sequence of
   objections in print and the claims that depend on their disposition
   need different representations.
3. **Versloot (2026):** separate prediction procedures, case displays and
   explanatory comparison. Support depths greater than two and a parent
   with either real prose or no own prose. Aggregate fit and the inference
   grounded in discriminating cases are different nodes.

These contrasts led to two separate sequences (presentation and inference),
three section types, separate parsers for Markdown and layout extracts, and
parallel coordinate systems for extract lines and printed folios. None
implies a prescribed introduction/method/results structure.

## Annotation fields

| Field | Meaning |
|---|---|
| `id`, `authors`, `year`, `title`, `publication`, `url` | Stable key and bibliographic identity. `null` URL means no verified link, not restricted access. The review manuscript is not assigned a publication year. |
| `genre`, `audience`, `access` | Comparative genre and inferred readership; witness provenance, edition status and access or extraction limits. |
| `witness`, `commit`, `body` | Root-relative source path and inclusive bounds of the measured argument. A Markdown target witness is read from its record's pinned Git `commit`, not current working text; library witnesses omit `commit`. |
| `sections` | `[id, parent-or-null, start, label, function]` in ascending order. Labels are descriptive, not transcripts. `[inline]` keeps the heading-line prose; `[unheaded]` marks an analytical division. Entries outside `body` describe paratext and are not counted. |
| `readings` | `[first, last, tag, judgment]`. Capture the rhetorical action through original description at a specific passage, not through borrowed prose. Tags are deliberately open vocabulary. |
| `arguments` | `[id, first, last, kind, interpretation, prerequisites]`; `kind` is `claim`, `evidence`, `objection` or `limit`. Links are inputs to an inference or assessment, not necessarily supports. This reading map neither models every proof nor overrides the scholarly ledger. |
| `exclusions` | `[first, last, reason]` for interleaved notes, headers, wrapping and similar contamination. Exclusions affect counts; the lines remain valid reading and argument locators. |
| `paragraph_starts`, `paragraph_joins` | Optional line numbers that force or suppress a layout boundary after collation. An explicit heading/analytical division still starts its own block. |
| `page_starts`, `pdf_heading_pages` | Optional `[line, printed-folio]` override pairs and `{section-id: PDF-page}` mappings. A heading locator does not purport to locate every paragraph on that page. |
| `block_annotations` | Optional `[start, function, [[other-start, relation], ...]]` for curated functions and directed rhetorical relationships, distinct from adjacency. |

Line numbers are 1-based physical newlines with CRLF normalized; literal
form feeds do **not** increment the line number. The export fingerprints
the exact source bytes. Printed-page locators use explicit page markers,
numeric form-feed headers, or checked overrides; when none exist, cite
the witness identifier and line range. A locator may span a page boundary
or cross lines filtered out of the measurement. The body bounds are not
the bounds of permissible discussion: abstract, notes, appendix and
references can be annotated outside them.

## Three different kinds of statement

- **Observed / transcribed metadata:** bibliographic identity, declared
  publication or reuse status, verified heading positions, source ranges,
  and literal source markers such as the manuscript's `P-…` anchors.
- **Computational:** source hash, estimated block boundaries and kinds,
  sequential neighbors, interval overlap with annotations, word proxies,
  own and subtree allocation. See `measurement` and `blocks`. Presence in
  `reading_ids` means overlap in source coordinates, not a claim that the
  same action occurs in every paragraph in the range.
- **Interpretive:** inferred audience, analytical divisions, section
  functions, close readings, curated block relations and argument graphs.
  A claim attributed to an article is not necessarily endorsed. Use the
  language of availability, evidence, conditionality and preference
  appropriate to that article rather than flattening verdicts to a boolean.

`pNNNN` is the start line of a block, not a universal paragraph number.
Reading IDs combine endpoints and tag; adding or reordering other readings
does not renumber them. These identifiers persist within the fingerprinted
witness. After re-extraction or manual splitting, keep the article and
argument IDs and record any old-to-new coordinate mapping needed by users.
One manuscript ledger unit may contain many printed paragraphs, displays,
or notes. See Appendix A and the abstract via the `hay` profile's readings.

## How to annotate or revise

1. Register the version and inspect the publication and all accessible
   running text in sequence. Check folios and order, including abstract,
   reference boundary, which notes travel with which claims and what the
   extraction loses. Do not infer the content of a missing plate or
   flatten a table into a continuous quotation.
2. Map visible divisions first, then add analytical divisions only as
   needed to support a reading. Collate uncertain paragraph starts with
   image or PDF when licensed and available. Capture a section's claim
   separately from its typographic function. If different drafter and
   analyst judgments matter, retain both as tagged interpretations.
3. Read for the opening problem, the order and burden of comparisons,
   exhibits and objections, what citations actually warrant, language of
   uncertainty, and the work done by the ending. Anchor examples at the
   smallest verifiable useful passage. Use paraphrases that identify the
   rhetorical move; do not reproduce the original verbal formulation.
   LLM-assisted readings here were prepared by article, with separate
   reader groups for philology, comparative sound histories and phonology;
   the comparative diagnosis is a synthesis, not a blind agreement study.
4. Draw the logical links after reading in publication order. Add
   localized paragraph relations where interpretation depends on adjacency
   or an explicit reprise. Check an inferred relationship against the
   passage before changing it; leave an unadjudicated interpretation
   identified rather than silently resolving it.
5. Add the record to a shard, run the build and both check modes, review the
   profile, update the index and describe rights and uncertainty. Never
   commit the witness or copy restricted source material to a remote system.

## Measurement limits

The compiler splits on blank gaps and, in layout text, conservative indent
changes after sentence endings. It removes registered exclusions and
recognizable page furniture. Not all furniture or interleaved notes are
identifiable; page/column alignment and display boundaries vary. Markdown
boundaries are stronger, but a display, caption, or introductory sentence
may be separate blocks. The word proxy counts whitespace-delimited units
after minimal cleanup, not linguistic words; tables and displays can
contribute. Inherited section functions and range-level readings provide
context for every eligible block, not a verified individual function for
each printed paragraph. The corpus is therefore suitable for witness-level
queries, qualitative triangulation and targeted collation, not precise
cross-author paragraph statistics until the relevant layouts are checked.
Nothing here measures an author, publisher requirement, or AI provenance.
