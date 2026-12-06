# Comparative editorial corpus

Fifteen published comparisons and two separately identified manuscript
snapshots: the [second-round ‘hay’ revision](profiles/hay.md) at
`d90e8dddd2b47ff831472c1241bda73fd1d731c4` (the diagnosis baseline) and the
[post-corpus structural revision](profiles/hay-r3.md) at
`697a5bfcd6d586ac0ee78f90983ce24af822f9ad`. Each manuscript record carries
its own `commit` pin. This corpus supports editorial
comparison, not new historical adjudication or attribution of authorship.
See the [comparative diagnosis](DIAGNOSIS.md) and [proposed article](PROPOSAL.md).

| Comparison | Profile | Why it is here |
|---|---|---|
| Bammesberger 1997 | [Harvest](profiles/bammesberger1997.md) | Single Old English lexeme; regular regional outcomes and proposed transfer |
| Cercignani 2022 | [Distance assimilation](profiles/cercignani2022.md) | Systematic rule history, inventory and chronology |
| Goblirsch 1991 | [Anglo-Frisian diphthongs](profiles/goblirsch1991.md) | Short comparative question with a competing phonetic reconstruction |
| Howell & Salmons 1997 | [Umlautless residues](profiles/howell-salmons1997.md) | Exceptions turned into historical evidence; staged explanatory argument |
| Kostakis 2025 | [Coda nasals](profiles/kostakis2025.md) | Several independent historical diagnostics for one formal proposal |
| Kroonen 2006 | [Bottom and rime](profiles/kroonen2006.md) | Comparative allomorphy, remodelling and lexical separation |
| Laker 2007 | [Palatalization](profiles/laker2007.md) | Comparative chronology and ranked rebuttal; thematic volume |
| Lloyd 1966 | [a-Umlaut of i](profiles/lloyd1966.md) | Regular change versus analogy; multiple evidential controls |
| Mees 2020 | [Dziedzice](profiles/mees2020.md) | Single primary witness and downstream historical inference |
| Mosionek & Zembrzuski 2019 | [Hiatus](profiles/mosionek-zembrzuski2019.md) | Alternative syllable repairs; formalized contrast |
| Opalińska 2004 | [Compensatory lengthening](profiles/opalinska2004.md) | Separate derivations of similar surface quantity |
| Repanšek 2012 | [Anglo-Frisian vowel systems](profiles/repansek2012.md) | Relative order as a test of shared change |
| Stausland Johnsen 2015 | [Vowel reduction](profiles/stausland-johnsen2015.md) | Quantitative historical test, phonetic mechanism; selected proceedings |
| Versloot 2017 | [Germanic *ai*](profiles/versloot2017.md) | Broad areal argument with independent runic and onomastic tests |
| Versloot 2026 | [Old English phonology](profiles/versloot2026.md) | Large explicit comparison of competing chronologies |

This purposive sample privileges comparable *argumentative problems*, not a
representative sample of everything published in Germanic linguistics. The
closest comparisons are lexical, philological or relative-chronological;
the formal, corpus-led and geographical studies test how scale and method
alter exposition. Holdings constrain selection. The sample is mainly
Anglo-Frisian/West Germanic, mainly English-language, and not balanced by
period, author or venue. Two Versloot articles are useful within-author
contrasts, not independent votes for a norm. Stausland Johnsen is a
published proceedings chapter; Laker appears in a thematic journal volume.
The source for Howell & Salmons is identified by its printed title and
date, not its misleading local filename. Unpublished presentations and
theses are outside the sample.

## Use and reproduce

- **Read or query:** use the linked profiles and [`corpus.json`](corpus.json).
  Neither requires the witnesses. For example, `jq '.[] | select(.id == "hay") |
  .arguments' corpus.json` extracts the target's inference map.
- **Check the distributed representation:** run `python3 build.py --check-export`
  in this directory. This checks profile rendering and correspondence to the
  annotation hashes; it does not certify witnesses, rights, or interpretations.
- **Reproduce from witnesses:** run `python3 build.py --check`. This requires
  the recorded extracts at their repo-relative paths and the baseline Git
  object. `python3 build.py` regenerates the exports. Use Python 3.10 or later.
  Compare each exact witness hash before reusing coordinates. Similar-looking
  editions, alternative PDF extractors and even inserted blank lines can
  invalidate locators.
- **Extend:** follow the [schema and annotation protocol](SCHEMA.md). A new
  source-independent implementation can consume the export without recreating
  the local library. Nominated findings can later inform Nathanification, but
  this corpus neither models Nathan's voice nor recommends reproducing any
  comparator's wording.

The corpus distributes original descriptions, bibliographical metadata,
coordinates and measurements, not the published text or illustrations.
Profiles identify the actual witness and access restrictions; use the
publisher link, bibliographical record or lawful library access to consult
the article. Some witnesses are restricted, OCR-damaged, or missing display
geometry. Source availability and confidence in a rhetorical interpretation
are separate questions.
