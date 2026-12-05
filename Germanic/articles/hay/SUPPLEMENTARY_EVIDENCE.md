# Old English ‘hay’: supplementary evidence

This supplement accompanies *Old English ‘hay’ and the scope of
paradigmatic levelling*. It preserves the descriptive counts formerly
printed as Tables 4 and 6 and provides access to their underlying records.
Relocation is not a new census, manuscript collation or calibration.
The article's principal historical conclusions do not depend on treating
these samples as independent or representative observations.

## S1. Farman's accentuation

[Accent comparison data](FARMAN_ACCENT_CALIBRATION.tsv) record the
selected forms in Farman's gloss, Matthew 1:1–Mark 2:15, using Kenichi
Tamoto, *The Macregol Gospels or the Rushworth Gospels* (2013).
[Accent inventory](FARMAN_ACCENTS.tsv) preserves the broader extraction.
These are edited readings, not a new inspection of the target manuscript
folios. The two editions' predecessors are identified in the article.

| Comparison | Accented / total tokens | Accented / total surface types |
|-------------------------------------------|----------------------:|--------------------------:|
| *hóeg* | 2/2 | 1/1 |
| Short *weg*, *dæg*: all selected forms | 1/53 | 1/9 |
| Short *weg*, *dæg*: closed monosyllables | 1/26 | — |
| Short *weg*, *dæg*: following vowel letter | 0/27 | — |
| Long-*ī* *stīg*, *stīgan*: related forms | 1/14 | 1/10 |
| Potential homorganic lengthening: five lexical families | 5/133 | 5/23 |

**Table S1.** Descriptive accent counts; a dash marks a subset not
separately counted by surface type.

A surface type groups identical spellings apart from the acute and
counts as accented if any occurrence bears it. The data contain both
aggregate `control` rows and detailed `surface-form` rows: summing both
would count the same evidence twice. `source_forms` retains spelling
variants; `token_count`, `accented_tokens` and `unaccented_tokens` count
occurrences; the type fields count grouped spellings or lexemes.
`folios` locates the printed manuscript divisions, while `file_lines`
is a research locator, not a substitute for the edition's folio or
Gospel reference. `quantity_class`, `graphical_structure`,
`grammatical_form` and `notes` explain the selection, not an experimentally
measured pronunciation.

The long-*ī* noun *stīg* and verb *stīgan* share a root. The only
accented form is plural *stígas* (Mt 3:3); *astig* (Mt 27:40)
has a graphically closed stressed root but is a prefixed disyllable.
Neither is an independently long monosyllable with final /j/ matching
‘hay’. Forms with a following vowel letter or homorganic clusters are
less close comparisons. The supplementary homorganic families are
*gangan*, *lond*, *word*, *hond* and *cild*; their quantity may itself
reflect lengthening. Eight ambiguous *gang*-family tokens and one
*dægne* were excluded.

The extraction contains 301 accented English tokens in 197 surface
types, including both *hóeg* tokens, but has no denominator of all
eligible stressed vowels. It therefore supplies no general accent
probability. Two tokens of *hóeg* are one lexical spelling; quantity,
digraph convention and lexical convention are not distinguished by
repetition alone.

For vowel quality, Kuhn (1945:646, 659–661 §§12–13) and Tamoto's
corresponding passages supply the relevant comparisons: *gehóerde*
(Mt 9:12), *geherde* (Mt 15:12), *ceigde* (Mt 20:25),
*geceigde* (Mk 1:20), *soecaþ* (Mt 2:13) and *oele-* (Mt 24:3).
Mark 6:13 is outside Farman's hand and must not enter a same-hand
comparison. Short and long histories can both yield ⟨oe⟩; the relevant
long classes also have ⟨e⟩. The digraph does not independently
demonstrate contemporary rounding or protected-stem ancestry.

## S2. Morphological occurrences and textual authority

The [full occurrence-level concordance](MORPHOLOGICAL_CONCORDANCE.tsv)
contains 127 records. Excluding the two marked `duplicate` records
and two marked `excluded` readings leaves the 123 occurrences in
Table S2. The data are unchanged from the
[reviewed publication's concordance](https://github.com/nh36/caprWIP/blob/004b433f20127fca150659087a9bc95ee2c59d79/Germanic/articles/hay/MORPHOLOGICAL_CONCORDANCE.tsv).

| Syntactic classification | All | Verified | 9th–11th c. verified | Earliest secure dated verified witness |
|----------------------|-------:|----------:|--------------:|--------------------------------------|
| Nom. sg. | 2 | 2 | 2 | Late 10th c., Aldred *heig* and Owun *heg*, Jn 6:10 |
| Acc. sg. | 45 | 30 | 29 | 9th c., Vespasian *heg*, e.g. Ps 103:14 |
| Dat. sg., endingless | 1 | 1 | 1 | 11th c., Colloquy *mid hig* |
| Dat. sg., overt | 3 | 3 | 3 | Mid-11th c., Paris *hege*, PPs 101:4, 101:9, 102:14 |
| Uncertain case | 68 | 26 | 22 | 9th c., Vespasian comparisons |
| Isolated glossary equivalent | 4 | 4 | 3 | Cleopatra A.iii, late 10th/early 11th c. |
| Total | 123 | 66 | 60 |  |

**Table S2.** Simplex occurrences by grammatical function. “Verified”
means separately checked against an edition, apparatus or manuscript
image; it does not mean demonstrated phonological ancestry. The
remaining readings and assignments follow the corpus contexts recorded
in the concordance, not a complete occurrence inventory in Appendix A.

Each manuscript occurrence counts once, including textually dependent
witnesses. Of the 123 counted occurrences, 66 have separate checks:
54 edition, one apparatus and 11 image records. The other 57 are
corpus-derived. Of 51 case assignments, 47 are direct and four datives;
36 have separate checks. Grouping by text or gloss gives 24 source
groups, 19 checked. Related John glosses, copies of the *Dialogues*
and copies of the West Saxon Gospels each form one group; even
separately grouped Psalters may share transmitted material.

The “verified” columns document evidential authority, not historically
coherent sampling. The distribution cannot measure prehistoric case
frequency, prove a direction of levelling, or turn related witnesses
into independent innovations.

### Fields and reading conventions

| Field | Meaning |
|---|---|
| `id` | Stable occurrence identifier; retained for tracing an individual record, not a chronological rank. |
| `manuscript_date`, `text_date` | Separately recorded witness and underlying-text dates; `c` denotes century and qualifiers preserve uncertainty. Neither automatically dates the pronunciation. |
| `witness`, `tradition`, `provenance` | Manuscript or textual identification and transmitted affiliation; provenance alone does not identify dialect. |
| `locus`, `source` | Psalm, Gospel or other passage and the authority used. Abbreviated edition references correspond to the article's bibliography. |
| `spelling` | Recorded form, not a normalized phonemic reconstruction. |
| `case`, `number`, `ending` | Syntactic/morphological assessment. `uncertain` does not force a case from the Latin; `none` marks no case assignment, as with isolated glossary equivalents. |
| `context` | The construction or qualification supporting the classification. |
| `status` | `edition`, `apparatus` or `image` identifies the separate check; `corpus` retains the corpus reading; `duplicate` and `excluded` are not counted. |

The simple counts can be reproduced with Python's standard library:

```python
import csv
from collections import Counter

with open("MORPHOLOGICAL_CONCORDANCE.tsv", encoding="utf-8") as source:
    records = list(csv.DictReader(source, delimiter="\t"))
counted = [r for r in records if r["status"] not in {"duplicate", "excluded"}]
print(len(counted))                       # 123
print(Counter(r["case"] for r in counted))
print(Counter(r["status"] for r in counted))
```

The distinction between overt and endingless datives additionally uses
`ending`, and dates require the qualified witness dates rather than
assuming every transmitted text is contemporary with its copy.
Appendix A of the article remains a parallel Psalter comparison, not
a replacement for this full concordance.
