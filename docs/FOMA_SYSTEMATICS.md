# CAPR foundational grammar: segments, stems and admission

Campaign VI keeps the Campaign V grammar intact. It names two demonstrably
coherent families of weak tails, reuses the established stress classes, and
gives the downstream weak-tail context its own name. None of these changes
introduces a paradigm, revises a historical rule, or makes external metadata a
production dependency.

## What the segment inventory describes

The [segment matrix](foma-systematics-segments.json) separates lexical input,
starred cascade representations, later or rule-local products, and the daughter
surface alphabets. Its `operational_classes` records actual compiled label
sequences and direct named source consumers. A class membership is an
executable fact, not a feature assignment. The lexical-to-starred
correspondences describe the input machinery, not a claim that every input
symbol is a reconstructed PGmc phoneme: the gate also supports diagnostics
and later starting points. Legacy `ProtoVowel`/`ProtoConsonant` are a separate
unstarred inventory, not the current paired input gate.

For the reconstructed layer, start with the contrastive vowel and consonant
series, not with the union of the program's vocalic and consonantal sets.
For example, `a/e/i/u`, the long series, and `ai/au/eu` can represent
inherited vowel material; the acute and grave variants mark prosody in CAPR,
not additional segmental contrasts. CAPR also distinguishes unstressed,
nasal and trimoric inputs where the historical analysis needs them. Fulk
§3.3 distinguishes PGmc long vowels from their daughter realizations; his
Gothic spelling discussion (p. 20) also illustrates why a reflex written
`ai` or `au` cannot be read off as the original diphthong. Similarly
`b/d/g` versus their fricative reflexes, and `n` versus `[ŋ]` before a
velar, require a phonetic and positional interpretation before they are
counted as separate reconstructed phonemes. The operational `o`, `y`,
`*æ`, `*ǽ`, and orthographic or IPA daughter symbols must not be added to a
reconstruction merely because their tokens are available.

| Property | Operational use and limitation |
|---|---|
| Vowel quantity and weight | `pgrmShortVowel`, `pgrmNasalVowel`, `pgrmLongVowel`, and `pgrmDiphthong` are separate paired relations. `EnglishStarShortNucleus`, `EnglishStarLongVowel`, and `EnglishStarLongDiphthong` select inputs for later operations. Classifying a nucleus as diphthongal does not decide the weight or syllabification of its word. Oral `ō`, nasal `ǭ`, and trimoric `ô` are distinct. |
| Stress | `PGmcStarAcuteVowel` and `PGmcStarGraveVowel` cover the acute primary and grave secondary tiers used in `PGmcStarVowel`. Short `ǽ` is the secondary-stress product of fronted `à`, not a primary-marked long vowel. An unmarked vowel is not necessarily unstressed; `ˈ` is a surface stress sign, not an input vowel. |
| Place, manner, voicing | `EnglishStarNasal` is the operational `*m/*n` set, not all nasal representations; `ŋ` is available elsewhere. `EnglishStarFricative` has a deliberately bounded starred inventory, not all daughter fricatives. Velar stops, liquids, and palatals have different operational consumers; neither stage inventories nor consonant and sonorant classes are interchangeable. |
| Mutation triggers | `EnglishIUmlautTrigger`, `EnglishBackMutationTrigger`, and `OEARestorationTriggerVowel` are rule-specific. A trigger may be a consonant or a diphthong, and a phonetic vowel class cannot in general replace it. The matrix lists their actual paths rather than extrapolating phonetic membership. |
| Annotations and daughter forms | `*`, `ᵘ`, `ᶜ`, `ᶠ`, `ᵇ`, `-`, and `ˈ` carry different representational functions. Encoded `Kn`, `Gn`, and `GH` are not new PGmc segments. OE `c`, `ċ`, `ġ`, `sc`, and `sċ` are spelling representations; for example, membership of `sc` in a surface class does not assign a unique phonetic value. |

### Representation boundary

Campaign V correctly rejected a lexical-to-starred mapper composed with a
separate structural acceptor. Its description of braced `ai` as an *atomic
Foma label* was imprecise. In the pinned compiler, `{ai}` compiles to the
successive labels `a i`; quoted `"ai"` compiles to one label. The actual
`pgrmDiphthong` path is upper `a i`, lower `* a i`, as against a hiatus
sequence lower `* a * i`. The printed upper spelling alone cannot distinguish
the analyses. The rejected construction introduced the latter lower path
and extra upper labels; this correction does not change that result or any
of Campaign V's equivalence proofs. The same distinction applies to surface
`pf`, `ts`, `sc`, and sequences containing combining marks. Keep literal
codepoints, both tapes, and arc alignment distinct. The JSON arrays describe
tape strings; the archived equivalence proof, not those arrays, checks the
paired arc alignment.

## Admission, morphological interpretation and coverage

The [tail matrix](foma-systematics-tails.json) gives each finite pair, its
owning relation, alternative readings where justified, and matching selected
suffixes. A suffix match requires agreement with the recorded admission
output but does **not** locate a morpheme boundary. Residual rows are deliberate:
a string admitted without an identified analysis is neither a justified
reconstruction nor evidence of an error in the whole gate.

Of the 124 recorded paradigm probes, bare lookup places 96 in native
`pgrmWord`, ten in the native `PGWeakTails` branch, eight only in the
productive fallback, and eight only in SC047. Two archived youth probes,
`xúsjaz` and `xúsjai`, return no path as bare input. Examples that isolate
the divisions are `nátją` (net, direct), `nátjamaz` (net, dative plural),
`rástôz` (rest, trimoric genitive singular or nominative plural), and
`rástōi`/`rástōmiz` (rest, dative singular/instrumental plural).
These classifications include unselected probes and describe the actual
priority gate, not just overlaps among the raw alternatives. Fulk §7.8
discusses the thematic dative singular `*-ai` (including early OE *hrōfæ*)
and the masculine accusative plural `*-anz` separately; identical endings
or daughter reflexes are not necessarily identical original cells.

Within the native `pgrmWord`, the alternatives encode specific combinations
of roots, prefixes, and tails, including vowel-final and nasal-nucleus roots.
`pgrmInputTailVowel` keeps the 78 shared pairs and admits two more, `aizōz`
and `izōz`, only from input. The further nine `PGWeakTails` paths are **native
English** admissions, with heavy or nasal root templates; they are not part
of the tail relation used to condition sound changes. The two prefixes `bi`
and `ga`, the explicitly scoped causative, and the four finite compound
linker paths are not endings. They retain their original root dependencies.

`PGCellStem` is a repeatable carrier (five vowels × 19 singleton codas);
`PGCellEnd` lists twelve terminal shapes, including ε. The cross-products
are computational coverage, not independently reconstructed cells. The
productive branch removes the full native upper domain before its own
ambiguity gate; native ambiguities are not reassigned to the fallback. SC047
adds its separate heavy-root/carrier-plus-ending family (`ōi`, `ōmiz`, `idē`,
`amaz`, `amiz`, `umaz`, `umiz`), a nasal-before-velar weak infinitive family,
a `kw` plus dental family, and a long `ī`/`ū` ending family, with an optional
prefix. It subtracts the accepted `EnglishProtoInput` upper domain and then
rejects ambiguity. A shape listed in SC047's construction is therefore not
necessarily exclusive to it.

| Class or formation | What is present | What the evidence does and does not establish |
|---|---|---|
| Thematic nominal and strong adjective | Native `az`, `as`, `ą`, `ai` and other bounded shapes; input-only `aizōz/izōz`. Fallback includes `as`, `anz`, `a`, `ą`, `ai`, `i`, and o-vowel shapes. SC047 has the separate `ōi`/`ōmiz` branch. | Fulk (2018), ch. 7 and §9.2, pp. 209–210, distinguishes inherited nominal and pronominal adjective inflections. The input-only shapes are feminine genitive singular candidates, not a license to complete a strong adjective paradigm. Distinct intermediate forms and complete original cells can share a terminal spelling. |
| Masculine *-ila-* derivative | Native `ilaz` and `ilas` are now named together; `ilō` and `ilōn` stay residual. | The nominative/genitive contrast is represented in selected `skútilaz` and `θístilas`. The source cites Campbell §363 and Hogg §6.36 on the relevant cluster development. `nátilōn` shows why a shared `il` is insufficient to identify the same inflection. |
| Weak nasals: an-/ōn-stem | The core admits `onų` and several `an`/`ōn` strings; `PGWeakTails` includes `anų`, `ōnų`, `ōni`, `ōniz`, `ōnunz`, `ōmaz`, `amaz`, `ammaz`, `onmiz`. | Fulk §§7.30–7.31, pp. 168–170, documents daughter alternations and issues reconstructing the inflection; §§7.32–7.34 distinguish the feminine systems. `hemonų` is a cited accusative example. Neither `an` alone nor `anǭ` (also a strong participial parse) establishes a nasal-stem cell. |
| Feminine īn-stem | Native tail shapes `īnaz`, `īni`, `īniz`, `īnų`, and bare `īn`. No new permutation is included. | Fulk §7.34, p. 173, compares Gothic *managei*, *managein*, and *manageins* with other daughters. It supports the formation and oblique distinctions, not a direct identification of every CAPR spelling with a Gothic form. Ringe and Taylor (2014), §7.2.2, supports the later loss of *n* in this formation. Selected `fúrxtīnaz` witnesses the full shape; bare `īn` also represents an intermediate outcome. Exploratory full-word `mánagīnō` (compare Gothic genitive plural *manageinō*) is absent from the native word grammar but admitted productively; `mánagīnų` remains unadmitted even though `īnų` is a native tail. These are probe spellings, not adjudicated reconstructions. |
| Weak verbs and stem formation | Native `janą/ijaną`, plus bounded ō-/ē-stem material and a causative template; SC047 adds bounded dental and velar forms. The fientive infinitive may be divided between root and tail, so `ōną` alone is not the whole stem suffix. | Ringe and Taylor §3.3.1, p. 38, supports earlier fientive *-nō- ~ -na-* and supplies the nonselected *wakn-* comparandum (`wáknōną` passes native admission). `wúndōdē` is a selected dental-preterite witness; the archived `θínxaną` control is admitted only by SC047. Shortened present `ōθ/aθ` and the Class III samples are explicit diagnostic or intermediate allowances; they do not prove full indicative and imperative paradigms. |
| Diagnostics, special and uncertain | `unθ/unθiz`, `wōr/ōr/or`, `um`, and residual strings such as `ukz` and `ōndz` remain explicit. | Selected `júgunθ` is an endingless allowance; the source points to the unselected comparison *dugunþ* (Campbell §332; Ringe and Taylor p. 141). Numeral and reduced plural residues need individual analyses. Plausible gaps such as further weak obliques, verbal plural or mood endings, and cells of r-/s-/nd-stems require full-word probes and source-backed reconstructions, not indiscriminate suffix addition. |

## Conditioning is not admission

`EnglishWeakTailContext` is the complete paired `pgrmWeakTailVowel`
relation plus the identity path `*ɔ̆`; `EnglishWeakTailVowel` preserves
the old identifier. `EnglishWeakTailVowelStar` is a separate 47-path
historical SC017 replay relation, not the new context or its projection.
The four direct production consumers below take the **full expression**
in their source, not a requested `.u` or `.l`. That distinction is about the
executable construction; it does not assert a general tape-projection
theorem for the compiler's replacement contexts.

| Consumer | Actual use | Effect of extending the shared relation |
|---|---|---|
| `EnglishShortVowelContextual` | Unstarred `u → ʊ` before `*z` followed by a tail, or after `*w` and before `*l` followed by a tail; other parallel contexts also apply. | Can add phonological environments, including some masked by existing alternatives. No nominal or verbal feature is consulted. |
| `EnglishStrutRescue` | `ʊ → ʌ` before the restricted starred nasal class plus tail (also a separate consonant/boundary clause). | Can add pre-nasal opportunities. `ŋ` is not inferred from the class name. |
| `EnglishWeakTailReductions` | One composed clause reduces `*a → *ə` before this relation, separately from the boundary and nasal-vowel clauses. | Can add reduction sites. The name does not license a grammatical conditioning analysis. |
| `OEARestorationWeakTailVowel` | Subtracts `OEARestorationStrongOTail` from the full context. `OEARestoration` subtracts intervening-plus-weak-tail from intervening-plus-trigger in its primary and secondary `FootCtx` clauses. | Can remove restoration opportunities; strong-o subtraction and the prosodic domain matter. A new admission is not in itself evidence for changing restoration. |

Adding an input-only pair does not directly extend any of these contexts.
It can of course expose a newly admitted word to existing rules. Campbell
(1959), §§158–159, describes restoration before particular environments
including singleton/geminate consonants and certain f/s clusters, with
exceptions and possible analogical explanations. Those observations motivate
testing a phonological account; they do not justify substituting a generic
tail or a projected tape for the live relation.

For each of the 79 context pairs, both tape spellings were tested at the
same six diagnostic frames in baseline and candidate. In `*a_`, 77 lower
spellings yield initial `*ə`; `*a` and `*ɔ̆` are the two exceptions in
that frame, and the upper spellings yield no initial reduction. In
`*b*æ*r_` and `*b*ǽ*r_`, 47 lower spellings permit restoration each;
none of the upper spellings does. These counts describe the complete
rules, not the isolated contribution of a single tail clause. In the
`u*z_`, `*wu*l_` and `ʊ*n_` frames all 79 spellings on either tape
produce the diagnostic output; parallel contexts can mask the tail clause.
For example, even `u*z` alone gives `ʊ*z` in the compiled rule. Neither
the counts nor the source spelling establish a general tape-projection
identity.

## Root and stem edges are not syllable parses

The initial template allows bounded sequences of consonants before the
nucleus; it is reused after prefixes and inside compounds. This is not a
list of possible onsets for all syllables. Likewise, `pgrmCodaComplex` is a
stem-edge allow-list. A stem ending in `ll` or `nn` need not put both timing
positions in the coda before a tail; a cluster such as `nd`, `nk`, or `rt`
may straddle a boundary or later
resyllabify. Stop-plus-glide sequences such as `kw` may have a root-level
analysis different from a succession of unrelated segments; `kw` in the
SC047 dental branch is not evidence that all such clusters are single
phonemes. Extended `str`-type edges and clusters created by concatenating a
stem and a consonant-initial tail must be examined separately. A linker or
secondary stress in a compound changes the interpretation of what would
otherwise look like a single stem edge.

The cascade measures actual operational domains with its vowel, consonant,
and boundary/weight helpers, not by inspecting the branch that admitted the
word. A stem-edge split leaving the same lower tape is not a second phonetic
syllabification; a split that inserts different stars can be a genuine
ambiguity. In particular, raw native `gai` has a diphthong and a hiatus
reading, whereas the final English gate rejects the ambiguous word rather
than choosing a fallback. The `-ila-` and `-īn-` changes retain both the
admission path and subsequent weight-sensitive environments.

The compiled templates illustrate the distinction: both edge inventories
accept `ll`; the coda accepts `nn`, `nk`, `rt` and `ttm` (not `ŋk`), while
the onset accepts `kw` and `str`, which the coda rejects. In the unchanged
downstream context
probes, `ʊ*n*ɔ̆` is rescued but `ʊ*ŋ*ɔ̆` and `ʊ*p*ɔ̆` are not;
`*a*ī*n*a*z` reduces while the superficially similar `*aīnaz` does not in
that complete rule. Testing both tapes as complete compiled networks avoids
assuming that a positive use of a tail makes all spellings interchangeable.

Compare Campbell §§158–159 and §363 for the specific consequences of
intervening consonants and medial clusters, and Fulk §§7.30–7.31 for how stem
and ending alternations can obscure the original boundary. Neither is a
catalogue of every licensed CAPR cluster. In particular, possible unit
status of stop-plus-glide, historical plausibility of extended stem edges,
and boundaries before diagnostic tails remain open.

Fulk §§6.8–6.9, pp. 112–117, distinguishes inherited geminates from
convergent outcomes of consonant combinations; for instance, the `zn`
comparison of Gothic *razn*, Old Norse *rann*, and Old English *ærn* is
not evidence that each daughter inherited the same geminate. His §6.15,
pp. 126–127, contrasts pre-*j* gemination with much narrower pre-*w* and
pre-*m* evidence; the labiovelar examples are chiefly Old High German.
They cannot certify a CAPR OE syllabification of all `kw` words. The rare
late West Saxon *māþþm* also shows why the surface plausibility of a
geminate-plus-nasal sequence does not certify the particular input `ttm`.
For the fientive comparanda, Fulk §6.8, p. 114, considers *lizn-* likely a
West Germanic innovation: the evidence for the formation is not evidence
that each lexical witness dates to PGmc.

## Equivalence and validation

The existing named-export tool built the Campaign V and VI sources
independently in the pinned Foma runtime. Compare the 176 names in
[`foma-foundations-baseline.json`](foma-foundations-baseline.json) and seven
additional names: `pgrmIlaStemTails`, `pgrmInStemTails`,
`EnglishWeakTailContext`, `EnglishShortVowelContextual`,
`EnglishStrutRescue`, `EnglishWeakTailReductions` and `OEARestoration`.
For the three new names only, append proof definitions to the old source:
the two finite suffix subrelations as explicit paired unions and the
context as an alias of the old `EnglishWeakTailVowel`. The first two prove
the exact cells named by the new definitions, independently of the
factored spellings in the candidate. The original 176 names still compare
against their original relations. No projection or join on spelling was
used to decide equality.

All 183 foundational and 131 independently archived canonical
networks compare equal by validated normalized serialization. That includes
both tapes, paired arc alignment, sigma and finality, not just output on a
test list. The executable checkpoint order is unchanged, and the fresh
full trace retains the same body for all 404 derivations across 122
checkpoints. The two A/B2 captures differ only in FST provenance: Model A
still has 395 matches and Model B2 has 396, with no ambiguous selected output
in either. Exact comparisons retain the full admitted inverse candidate
space as well as forward behavior. The unrestricted research network is
also identical (2,392,335 states and 31,734,200 arcs).

Measured in separate cold compiler processes, using one matched pair per
lane in the pinned arm64 backend, excluding Docker startup and cache hits:

| Lane | Campaign V → VI wall seconds | CPU seconds | Peak RSS KiB |
|---|---:|---:|---:|
| Production plus 122 checkpoints | 104.36 → 104.81 | 104.35 → 104.79 | 1,902,628 → 1,902,680 |
| Unrestricted research | 109.35 → 108.10 | 109.32 → 108.06 | 5,448,092 → 5,450,400 |
| Named-export proof build | 48.95 → 53.27 | 48.90 → 53.26 | 1,012,496 → 1,012,432 |

The named-export timing difference accumulated mainly in unchanged
whole-network constructions, not in the refactored early definitions.
The checkpoint archives total about 139.4 MB in both runs and the research
archive is byte-for-byte the same size. This is not a speedup claim or a
precise throughput estimate; the matched stage and research measurements
show no material regression.

The executable commit `ced1d1f454224f060bb002e38c16114e216e5b01` includes the
FST, the narrow literal-source historical test adapter, and its canonical
projections together. The adapter authenticates only the ten reviewed
definition bodies before replaying the previous historical source check;
it adds no runtime fixture or Foma invocation. The interaction table stayed
byte-identical and no scientific baseline was refrozen.

Strict serial (2,165 tests and 10,249 subtests, five expected skips),
exclusive (26 tests), and the strict publication build ran on the clean
revision `e271694ff36d3515b735d4a6b00cbf4d999d974b`. All four regenerated
publication PDFs and both model companion PDFs match Campaign V's
layout-extracted text. The publication worktree's generated PDF/build-log
changes and default cleanup of the generated TeX were not adopted.
The [machine-readable results](foma-systematics-results.json) bind the
proofs, traces, probes, timings, and validation receipts to their exact
identities; the subsequent evidence-only commit is not a separate strict
execution.

## Campaign V adoption boundary

Campaign V's final branch tip is `aa7a1c4ce3d637e700ab4560e1cfdeeecd8407ee`,
descended from integration-ready `a2321b7fe96be8b4f1f54c0f90891d4b2b5b57b7`.
Its strict serial/exclusive receipt was at
`658c2b36161ca89ce143830a79a7d1846cdb19d1`; strict publication was at
`da9cf7a35c28bbcaace7f1373de918817d2b96e0`. The first transition changes
only the engineering report; the second changes that report and the
machine-readable engineering evidence. No FST, source, tests, book input, or
canonical projection changes in those transitions. These are inherited
assurances about unchanged inputs, not fresh exact-tip certificates; the
[Campaign V report](FOMA_PHONOTACTIC_RATIONALIZATION.md) gives the receipts.
No integration into `update` was authorized. Campaign VI is a descendant
for review, not a merge or replacement of Campaign V.
