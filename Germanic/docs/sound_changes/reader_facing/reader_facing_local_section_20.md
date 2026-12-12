# The ordered sound-change sequence

## Scope and orientation

The sequence follows Model A from its early Germanic developments through the Old English written surface.

Rhotacism, brightening, breaking, umlaut, and apocope alternate with narrowly conditioned changes whose relative order rests on particular witness words.

The evidence ranges from broadly attested sound laws to lexical constraints that establish only one chronological boundary.

## Reading a formalization

The star in `{*a}` is part of the cascade's internal spelling. Lexical input and written output use unstarred forms. Braces write a string of labels: `{ai}` is `a i`, not the single label `"ai"`. In the starred representation `{*ai}` is one marked nucleus, whereas `{*a}{*i}` marks two. The label sequence and the historical interpretation are separate questions.

`A -> B || L _ R` replaces `A` with `B` between `L` and `R`; `.#.` marks the edge of the string seen by the rule and `0` the empty string. Square brackets group expressions, and `|` gives alternatives; `[0 | X]` explicitly allows `X` to be absent. Parentheses belong to function calls, not ordinary grouping. A named class such as `EnglishStarShortVowel` selects exactly the spellings used by that operation. Comma-separated mappings before one `||` share its environment and apply in parallel. Context pairs after one `||` keep each left and right flank together. In `A .o. B`, `B` instead reads the output of `A`.

A named consonant or nucleus class is a fixed inventory, not an instruction to use every segment of that type. `OEAnyConsonant` adds the palatal consonant set to `EnglishStarConsonant`; neither name broadens the inherited inventory used in early i-apocope. A named environment can also subtract a blocking sequence, as in [SC006 PWGmcEarlyIApocope](#rule-PWGmcEarlyIApocope).

### Which left edge does the rule see?

`SentenceCtx` passes an optional leading sentence marker through unchanged, outside the rule. The remaining input is restricted to the licensed segment inventory plus the foot marker. `Ctx` also passes a leading foot marker outside the rule, leaving the full segmental word visible. `FootCtx` instead passes that marker, an initial consonant run, and the first nucleus outside the rule. Without a foot marker, both `Ctx` and `FootCtx` expose the same full segmental input. Neither inserts a marker.

For example, consider a test rule that changes `a` to `o` in the first nucleus. With no markers, all three wrappers expose the first `a` of the test string `batak`. With a leading foot marker, `SentenceCtx` leaves the marker visible: an initial consonant run cannot cross it. `Ctx` hides just the marker and still yields `botak`; `FootCtx` hides the marker and `ba`, so its rule sees `tak` and yields `batok` when the prefix is put back. A leading sentence marker outside that scope makes no difference to the three results.

Sentence annotations encode unstressed final or nonfinal context; they are not lexical accents. The foot annotation is added within the cascade when one initial short-vowel sequence is followed by positive primary accent. It does not follow from a listed prefix or from the absence of an accent. Thus a pretonic sequence may be set aside by `FootCtx`, but a later member of a compound is not automatically treated as a new annotated foot. See [SC098 PWGmcUnstressedWordFinalIApocope](#rule-PWGmcUnstressedWordFinalIApocope) for sentence context and [SC063 OEHighVowelApocope](#rule-OEHighVowelApocope) for the separate quantitative groups.

## Numbering note

SC numbers remain stable legacy identifiers, not chronological positions. Each published entry has one authoritative source. The book automatically follows the individual stages of Model A; neither filenames nor chapter membership can override that order.

This is the main book's order, not a claim that every pairwise historical chronology has been independently proved. Adjudication records distinguish demonstrated chronology, stage-entailed relations and computational serialization. Chapter boundaries and titles remain editorial; they divide the sequence without rearranging its entries.

Explicitly retained technical explanations are published at their executable positions without becoming adjudicated historical sound laws.

SC038, SC062, and SC084 mark technical or prosodic stages rather than sound changes; SC113 annotates stress-foot context and is not a published law. SC077 is unused.


\newpage

# Chapter 1. From Proto-Germanic to Proto-Northwest Germanic


## Historical interval

This chapter covers developments that took place within the Proto-Germanic
period, from the inherited consonant system to the first changes that separate
the Northwest Germanic line from the rest of the Germanic family.

The reconstruction labelled Proto-Germanic here is the common ancestor of Gothic,
North Germanic, and West Germanic, reconstructed through the classical comparative
method from attested descendant languages. The label Proto-Northwest Germanic
designates the hypothetical node linking the ancestors of North Germanic (Old
Norse and its relatives) and West Germanic (Old English, Old High German, Old
Saxon, and Old Frisian among others), to the exclusion of Gothic and the other
East Germanic varieties.

## What this chapter contains

Chapter 1 contains one reader-facing sound-change section: the Proto-Germanic
loss of a nasal before \emph{*x} (`SC103 PGmcNasalLossBeforeX`), with
compensatory lengthening and nasalization of the preceding vowel. Its results
are shared by every daughter language, Gothic included, so the change belongs
to Proto-Germanic itself and precedes every Northwest Germanic and West
Germanic development treated in the chapters that follow
[@Campbell1959, p. 44, §119; @Fulk2018, p. 55, §4.1;
@Ringe2017, pp. 149--150, §3.2.7].

Another historically Proto-Germanic rule, the positional allophony of
Proto-Germanic \emph{*b} (`SC049 PGmcBAllophony`), executes late in the
computational cascade because the alternation interacts with environments
shaped by intermediate rule applications; its section therefore appears in
Chapter 4, where the divergence between cascade placement and historical
stage is noted explicitly.

One other historically Proto-Germanic change, Gm-simplification
(`SC002 PGmcGmSimplification`), is documented in the book-entry plan and
its literature dossier confirms the source base is narrow (two lexical
families: [draugma-]{.recon .iv lang=pgmc sort=draugma} 'dream' and
[taugma-]{.recon .iv lang=pgmc sort=taugma} 'team'; [@Kroonen2013, pp. 101, 511]).
A reader-facing section for SC002 awaits a stronger explanatory source base
and is not yet assembled in the reader-facing sequence.

A generative counterpart to the handbook accounts is Barrack's formal
cascade from Proto-Germanic to West Saxon, which states the nasal-loss
development as its Proto-Germanic rule 119 [@Barrack1975, pp. 42--43].
Barrack's rule numbers are anchors to Campbell's paragraph numbering, which
he names as his principal data source [@Barrack1975, p. 21], and his
ordering statements are formal, not chronological: ordering between rules
"only implies a logical relationship—in no sense a chronological
relationship" [@Barrack1975, p. 34]. His cascade therefore corroborates the
handbook conditioning for this change without constituting independent
dating evidence, and it keeps the Proto-Germanic law distinct from the later
Ingvaeonic nasal-spirant development, which he states separately as rule 121
[@Barrack1975, p. 44].

## Scope and genealogical context

Changes in this chapter are pan-Germanic in scope: they apply to ancestral forms
that feed both the North Germanic and West Germanic descendants, or they represent
internal Proto-Germanic processes visible across the Germanic family.

The boundary between Proto-Germanic and Proto-Northwest Germanic is not sharp in
the textbook literature. Ringe and Taylor treat many of the traditionally
"Proto-Germanic" changes as part of a shared innovation package that is
diagnostically older than North–West Germanic divergence but not necessarily
earlier than the separation of the East Germanic line
[@RingeTaylor2014, pp. 1--30]. For book purposes, the distinction matters
primarily because it separates the features inherited uniformly from all Germanic
from those shared selectively by North and West Germanic to the exclusion of
Gothic.

## A note on the rule names

The CAPR rules implemented in this chapter carry names beginning with `PGmc`.
Those names are intended as stable internal identifiers, not as claims about
the precise historical stage of every rule so labelled. A rule named `PGmcX`
may in some cases be a later development that affects only the West Germanic
or Northwest Germanic branch. Each entry's source-supported historical
analysis takes priority over both its identifier and its chapter placement;
the latter follows executable order, not an independent historical-stage map.


## Proto-Germanic loss of \emph{*g} before \emph{*m}

### \CAPRRuleHeading{SC002. Proto-Germanic simplification of \emph{*gm}}{PGmcGmSimplification} {#rule-PGmcGmSimplification}

```foma
define PGmcGmSimplification Ctx([
    [{*g} -> 0 || _ {*m}]
]);
```

In the inherited nouns for ‘dream’ and ‘rein’, the consonant of the verbal
root was followed by the \emph{*m} of the nominal suffix. Kroonen
reconstructs \emph{*draugma-} and \emph{*taugma-} behind
\emph{*drauma-} and \emph{*tauma-}. His derivations with Verner's law
identify the lost consonant as voiced, not the voiceless fricative
\emph{*x}. Compare the preserved root consonants of \emph{*dreugan-}
and \emph{*teuhan-} outside the nominal cluster. The agreement of Old
Norse *draumr* ‘dream’, *taumr* ‘rein’ with Old High German *troum*
‘dream’, *zoum* ‘rein’ and Old English *drēam* ‘joy, music’, *tēam*
‘line of descendants, team’ points to loss in their common prehistory,
not parallel late English shortening. The reconstructible clusters
are Proto-Germanic; those reflexes place their simplification no later
than common Northwest Germanic but do not by themselves order it
against the other early loss before *x* [@Kroonen2013, pp. 100--101,
511].

The rule takes the voiced consonant of the reconstructed nominal stems
as given. It maps \emph{*dráugmaz} to \emph{*dráumaz} and
\emph{*táugmaz} to \emph{*táumaz}, without changing vowel quantity or
removing \emph{*m}. The English long nuclei emerge later; they are not
compensatory lengthening asserted by this definition. The source supports
the inherited nominal clusters. The unrestricted adjacent-symbol
replacement does not independently establish a law for a new cluster
brought together at a later date or across a word boundary.

## Proto-Germanic loss of a nasal before \emph{*x}

### Historical discussion

This early change is common to the whole family. In the
group [-nx-]{.recon} the nasal consonant was lost, the preceding vowel was
lengthened in compensation, and that lengthened vowel was nasalized. Its results
are shared by every daughter language: Gothic *þeihan* ‘thrive’, *brāhta* ‘brought’, *þūhta* ‘seemed’ stand
beside Old High German *dīhan* ‘thrive’, *brāhta*, *fūht* ‘damp’ and Old English *þēon* ‘thrive’,
*brōhte* ‘brought’, *þūhte* ‘seemed’, *fūht* ‘damp’
[@Campbell1959, p. 44, §119; @Fulk2018, p. 55, §4.1;
@Ringe2017, pp. 149--150, §3.2.7]. Because no daughter keeps the nasal, the
change belongs to Proto-Germanic itself, and it precedes every Northwest
Germanic, West Germanic, North Sea Germanic and Anglo-Frisian development
described in the chapters that follow.

Only [a]{.recon}, [i]{.recon} and [u]{.recon} occur in this position. Germanic
had already raised [e]{.recon} to [i]{.recon} and [o]{.recon} to [u]{.recon}
before a nasal followed by a consonant, so the mid vowels are absent from the
input [@Fulk2018, p. 55, §4.1].

The vowel that the change creates is long and nasalized, and it is not yet
rounded. Fulk emphasizes that the lengthened vowels remained nasalized for a
considerable time, well past the close of the Northwest Germanic period, since
the nasalized low vowel produced in this way went on to develop to *ō* in
Anglo-Frisian and did not fall together with the Old English *ā* that came from
[ai]{.recon} [@Fulk2018, p. 55, §4.1]. The comparative material makes the same
point directly: Gothic, Old Norse, Old High German and Old Saxon all reflect the
Proto-Germanic nasalized low vowel as unrounded *ā*, and only Old English and
Old Frisian show *ō* [@Campbell1959, p. 44, §119; @Fulk2018, p. 72, §4.11].
Ringe describes Proto-Germanic \emph{*hanhaną} as \emph{*[xą̄xaną]} and observes
that its low vowel was rounded, along with the other nasalized low vowels, in
the northernmost West Germanic dialects [@Ringe2017, pp. 149--150, §3.2.7].
That rounding is a separate and much later change, and it is treated in the
chapter on the rounding of the long nasalized low vowel.

Barrack's formal cascade states this development as his Proto-Germanic
rule 119 [@Barrack1975, pp. 42--43] and, in agreement with the comparative
argument above, keeps it distinct from the later North Sea law, which he
states separately as Ingvaeonic rule 121 and explicitly orders after 119
[@Barrack1975, p. 44]. His rule numbers are anchors to Campbell's paragraph
numbering [@Barrack1975, p. 21], and his orderings are formal rather than
chronological [@Barrack1975, p. 34], so the agreement concerns the identity
and conditioning of the two laws, not an independent dating.

### SC103. Proto-Germanic nasal loss before \emph{*x} (`PGmcNasalLossBeforeX`) {#rule-PGmcNasalLossBeforeX}

```foma
define PGmcNasalLossBeforeX Ctx([
    [
    {*a} -> {*ã},
    {*i} -> {*ī},
    {*u} -> {*ū},
    {*á} -> {*ã},
    {*í} -> {*ī},
    {*ú} -> {*ū}
        || _ EnglishStarNasal {*x}
] .o. [
    EnglishStarNasal -> 0 || _ {*x}
]
]);
```

The rule performs the three parts of the change together: it lengthens the
vowel, it marks the lengthened low vowel as nasalized, and it then removes the
conditioning nasal. The low vowel is written [ą̄]{.recon} and the high vowels are
written [ī]{.recon} and [ū]{.recon}, because the nasality of the high vowels has
no further consequence: they go on to develop exactly as the inherited long
[ī]{.recon} and [ū]{.recon} do [@Campbell1959, p. 47, §121]. The nasality of the
low vowel is carried forward because its later fate depends on it. In the
executable definitions, `ã` is the single-symbol encoding of long nasalized
\emph{*ą̄}, not a different or short vowel. The historical notation in the
discussion retains its explicit length mark.

The corpus witnesses both branches of the rule. The high branch is
[fúnxstiz]{.recon} ‘fist’, which becomes [fū́xsti]{.recon} ‘fist’ and, after the loss of
[x]{.recon} before the cluster in
[SC028 PNWGmcPreconsonantalXLoss](#rule-PNWGmcPreconsonantalXLoss), gives Old
English *fȳst* ‘fist’. The long vowel of Old High German *fūst* ‘fist’, Dutch *vuist*
and German *Faust* shows that the word belongs here and to no later law
[@Kroonen2013, p. 160]. The rule also supplies the [xst]{.recon} cluster on
which the loss of [x]{.recon} before a consonant operates, so the two stand in a
feeding relation.

The low branch is [θánxtē]{.recon} ‘thought’, the preterite of the verb ‘to think’, whose
principal parts are reconstructed as [þankijaną]{.recon} ‘to think’, [þanhtē]{.recon} ‘thought’,
[þanhtaz]{.recon} ‘thought (past participle)’ with the nasal still standing before the fricative
[@Ringe2017, p. 281; @Ringe2017, p. 136]. Here the rule yields
[θą̄xtē]{.recon} ‘thought’, and the nasalized low vowel is later rounded by
[SC104 EAFNasalizedLowRounding](#rule-EAFNasalizedLowRounding) to give Old
English *þōhte* ‘thought’. This is the form the handbooks themselves cite for
the Anglo-Frisian rounding of the vowel produced here [@Fulk2018, p. 55, §4.1]. It does not enter the loss of [x]{.recon} before a
consonant, in which respect it differs from ‘fist’, so the fricative survives to
the surface and the word displays the vowel history alone.

\newpage

# Chapter 2. From Proto-Northwest Germanic to Proto-West Germanic


## Historical interval

This chapter covers the sound changes that took place in the proto-language shared
by the West Germanic languages — Old English, Old Frisian, Old Saxon, Old High
German, and Old Dutch — before the individual languages diverged. The starting
reconstruction is Proto-Northwest Germanic (PNWGmc), the hypothetical common
ancestor of North Germanic and West Germanic together; the ending reconstruction
is Proto-West Germanic (PWGmc), the immediate common ancestor of the West Germanic
languages specifically.

## Scope and internal diversity

Changes in this chapter are not all equally pan-West-Germanic in scope. They
may be grouped broadly as follows:

Northwest Germanic innovations (shared by both North and West Germanic):
innovations in the unstressed vowel system, certain final-syllable vowel changes,
and selected consonant cluster simplifications. Their historical scope must
be established from comparative evidence, not from executable identifiers.

Proto-West-Germanic innovations (shared within West Germanic but not in
North Germanic): the cluster of morphological and phonological changes that
distinguish Old English, Old High German, Old Saxon, and Old Frisian from Old
Norse. They include early apocope rules, certain consonant assimilations, and the
West Germanic gemination of consonants before `*j`.

## Major changes

The chapter opens with the root-noun nominative `*-z` loss (SC096), the
generalization of endingless nominatives through the athematic consonant
stems, complete before Proto-West Germanic: none of the West Germanic
daughters shows any ending in this class [@RingeTaylor2014, p. 118]. It is
the earliest of the three historically distinct final-`*z` developments; the
other two (SC020 and SC097) recur in Chapter 3, on either side of the
low-vowel-loss and gemination sequence in Model A.

Barrack's formal cascade covers the same final-syllable territory with a
family of rules keyed to Campbell's paragraphs: rhotacism and the loss and
retention of final \emph{*z} appear as rules 404a--e
[@Barrack1975, pp. 101--102], and the final-syllable reductions as the 331
series, including final \emph{*a} syncope as West Germanic rule 331.4b
[@Barrack1975, p. 78]. He grades the evidence candidly — the material for
404b, which deletes the rhotic before a voiced dental with compensatory
lengthening to derive \emph{mēd} 'reward', he calls "very sporadic", and he
refers the rival development that yields \emph{meord} to his rule 139zc
[@Barrack1975, pp. 101--102] — and his orderings among these rules are
formal rather than chronological [@Barrack1975, p. 34]. The crosswalk in the
Barrack dossier records where these statements agree with, and where they
subdivide differently from, the SC096/SC020/SC097 split adopted here.

The unstressed \emph{*ai > *ē} development
([SC014 PNWGmcUnstressedAiMonophthongization](#rule-PNWGmcUnstressedAiMonophthongization))
is one of the widespread Northwest Germanic vowel shifts. Unstressed
dative-singular and strong-adjective plural endings provide examples of
monophthongization and merger with inherited unstressed \emph{*ē}.
Ringe and Taylor distinguish this broad correspondence from the more
questionable claim of a single completed Proto-Northwest Germanic event
[@RingeTaylor2014, pp. 25--26]. The stressed monophthongization is treated
separately under [SC004 EAFAiMonophthongization](#rule-EAFAiMonophthongization).

The later [SC015 PNWGmcILowering](#rule-PNWGmcILowering) concerns
stressed first-syllable \emph{*i}, not further unstressed-vowel reduction.
Its following-vowel hypothesis has traditional authority, but its
comparative regularity and precise consonantal conditioning remain
disputed. The section compares vowel-conditioned and consonant-conditioned
accounts and explains the provisional restrictions of the current
implementation [@Campbell1959, p. 43, §§114--116;
@Fulk2018, pp. 56--57; @Hill2017, pp. 149--158].

The West Germanic consonant changes of this chapter — j-gemination (SC010),
early i-apocope (SC006), coronal-w assimilation (SC008), and related rules —
represent the most productive phonological territory for the CAPR derivations.
They feed a large proportion of the distinctive consonant clusters of Old
English. Handbooks vary in exactly how they group and name these changes
[@Campbell1959, §§ 404, 406; @HoggGrammar1992, p. 71, §4.11 (held 2011 reissue)].

Coronal assimilation also supplies the geminate in *fēower* 'four' and
*ēow* 'you', before inherited short-vowel-plus-geminate-glide reanalysis.
[SC031 OEWWSimplification](#rule-OEWWSimplification) now represents that
earlier development, not an unrestricted late deletion. The resulting
diphthong-plus-glide sequence is inherited by later English realization;
j-created and singleton paths remain distinct
[@RingeTaylor2014, pp. 41--42, 65--66; @Campbell1959, pp. 45--47].

The quoted definitions use `Ctx(...)` to carry selected sentence context
outside the segmental operation. It is computational transport, not a
reconstructed segment or an additional sound law. Lexical accent,
sentence stress and phonological-word finality are separate: the early
high-vowel-loss account requires a heavy syllable in a sentence-unstressed,
phonologically final word, not simply the absence of an acute. Ordinary
evaluation selects strong-final citation context; the explicit weak-final
selection for *ēow* is discussed with
[SC098 PWGmcUnstressedWordFinalIApocope](#rule-PWGmcUnstressedWordFinalIApocope)
[@RingeTaylor2014, pp. 55, 57--58].

The nasal spirant corridor (SC026–SC027), treated in Chapter 3 at its cascade
position, illustrates a type of change common
in historical grammars of the "Ingvaeonic" or "North Sea Germanic" area:
nasals disappear before voiceless fricatives, with compensatory vowel
lengthening [@Campbell1959, §§ 462--463; @HoggGrammar1992, p. 56, §3.14 (held 2011 reissue)]. The CAPR model
splits this into two ordered steps to make the vowel effect computationally
tractable; the book prose explains that split against the handbook tradition,
which typically presents the change as a single process.

Chapters in this part of the book follow the executable reconstruction's
adopted serialization, not an independently demonstrated total historical
chronology. Several rules that carry `PWGmc`
labels — final bare-`*a` loss (SC041), surviving bimoric `*ō` unrounding
(SC042), and Sievers-law syncope (SC050) — execute later in the cascade and
are therefore presented in Chapter 4, where their individual sections discuss
their historical stage labels. Conversely, one rule with a West Saxon label,
the palatal-glide rule (SC016), is an orthographic rule of the written surface:
it executes after the Old English orthography stage and is presented in
Chapter 5.

## A note on source terminology and subgrouping

The literature uses several partly overlapping stage labels for this period:

* Northwest Germanic: the node uniting North and West Germanic.
* Proto-West Germanic: the node uniting only the West Germanic languages.
* North Sea Germanic or Ingvaeonic: a proposed subgroup within West
  Germanic covering Old English, Old Frisian, and Old Saxon (and sometimes Old
  Low Franconian), sharing certain innovations over a broader area.
* Anglo-Frisian: a narrower proposed subgroup linking only Old English
  and Old Frisian.

These labels are not always used consistently across sources. Ringe and Taylor
are cautious about reconstructing a discrete Proto-West-Germanic node
[@RingeTaylor2014, pp. 50--55]. Campbell notes that many of the
"West Germanic" shared features could alternatively be treated as parallel
developments rather than common inheritance [@Campbell1959, §§ 1--5].

CAPR uses `PWGmc` and `NWGmc` as organizing labels for this chapter without
claiming to have settled all questions about West Germanic subgrouping. Changes
that appear in the literature under "Ingvaeonic" labels but affect the Old
English–to-Proto-Germanic derivation chain are treated here as late expressions
of the same West Germanic developmental period unless existing CAPR dossier
research specifically argues for Anglo-Frisian or English-specific placement.

## Rule names

Most CAPR rules in this chapter carry names beginning with `NWGmc` or `PWGmc`;
the reformulated inherited-glide rule retains its older `OE` identifier.
These names are stable internal identifiers. A name beginning with `NWGmc` does
not guarantee that the change is exclusive to Northwest Germanic, and a name
beginning with `PWGmc` does not guarantee that it is absent from North Germanic.
The historical analysis in each sound-change section takes priority over the
name prefix.

## Early Northwest Germanic vowel developments

These two developments affect different parts of the vowel system.
[SC014 PNWGmcUnstressedAiMonophthongization](#rule-PNWGmcUnstressedAiMonophthongization)
monophthongizes unstressed \emph{*ai};
[SC015 PNWGmcILowering](#rule-PNWGmcILowering) represents the disputed lowering
of stressed short \emph{*i}. This thematic comparison does not make their
separated rule sections adjacent or identify them as successive stages of
unstressed-vowel reduction.


## Root-noun nominative \emph{*-z} loss

### Historical discussion

The athematic consonant stems — the "root nouns" of the handbooks — attached the nominative-singular marker directly to a consonant-final root, and the Proto-Germanic outcome of that collision is genuinely uncertain. Ringe gives the consonant-stem nominative ending as zero, \emph{*-z}, or possibly \emph{*-s}, and states plainly that the distribution is unrecoverable for monosyllabic stems [@Ringe2017, p. 306, §4.3.4]. His own paradigm tables carry the uncertainty into print: the nominative of 'foot' appears as "fōts? (fōs?)", while 'mouse' is plain \emph{*mūs}, its expected extra sibilant already absorbed by degemination [@Ringe2017, pp. 149, 313]. Ringe and Taylor repeat the same three-way agnosticism — the root-noun nominative "either ended in \emph{*-s} or \emph{*-z}, or was endingless" [@RingeTaylor2014, p. 28, §2.3.1].

The dictionary traditions encode this situation in different notations, and the differences are conventions of citation rather than competing claims of fact. Orel prints morphologically explicit nominatives with final \emph{-z} across the whole class: \emph{*bōkz} 'book', \emph{*ǥansz} 'goose', \emph{*lūsz} 'louse' [@Orel2003, pp. 52, 126, 252]. Kroonen cites the same words as bare stems or endingless forms, \emph{*bōk-} and \emph{*gans-} [@Kroonen2013, pp. 71--72, 168--169], and Kluge/Seebold print a third variant with voiceless \emph{-s}, as in \emph{*bōks} 'Buch' [@KlugeSeebold2011, p. 158]. Bammesberger shows why the marker is nonetheless real: for voiced-final stems the overt nominative \emph{*-z} is positively reconstructible — \emph{*burgz} (Gothic \emph{baúrgs}), \emph{*frijōndz} (Gothic \emph{frijonds}) — even though \emph{*fōt-z} is "phonotaktisch kaum denkbar", and in West Germanic the ending simply "fiel es ab" [@Bammesberger1990, pp. 190--192, §8.2.3.1]. CAPR retains Orel's morphologically explicit forms as its inputs precisely because they record the inflectional marker whose fate this rule describes.

The three focal words are only superficially parallel. The root-final \emph{s} of 'louse' is itself an extension of \emph{*luw-} on the model of 'mouse' [@Bammesberger1990, p. 195, §8.3]. For 'goose', Szemerényi's lengthening would give a Proto-Indo-European nominative \emph{*ǵʰanss} > \emph{*ǵʰān}, after which the Proto-Germanic nominative was rebuilt with a final voiced sibilant, \emph{*ganz}, reanalyzed within the paradigm [@Bammesberger1990, p. 196, §8.3; @Kroonen2013, pp. 168--169]. 'Book' preserves a plain obstruent-final root. What unites them is not a single phonetic history but membership in a paradigm class that generalized the endingless nominative.

The branch evidence dates and localizes that generalization. Gothic keeps its sibilant throughout the class (\emph{baúrgs}, \emph{nahts}, \emph{reiks}) [@Fulk2018, pp. 165--166, §§7.26--7.27]. Old Norse redistributes the ending morphologically: masculine root nouns keep \emph{-r} (\emph{fótr}), feminines are endingless (\emph{nótt}, \emph{geit}), while the vocalic-stem feminines \emph{kýr}, \emph{sýr}, \emph{ær} retain \emph{-r} from \emph{*-z} with R-umlaut [@Fulk2018, p. 167, §7.28; @Bammesberger1990, pp. 192--193]. West Germanic alone is uniform: there was "no ending in PWGmc, as none of the daughters exhibits any" [@RingeTaylor2014, p. 118, §3.4]. Fulk supplies the mechanism: Szemerényi's law removed the nominative sibilant after sonorant-final stems, and endinglessness then spread analogically through the class [@Fulk2018, p. 143, §7.2]. The development is therefore best understood as a morphological generalization enacted differently in each branch — absolute in West Germanic, consonant- and gender-conditioned in North Germanic, absent in Gothic — rather than as one exceptionless sound law.

This change is distinct from the two later final-\emph{*z} developments. It was complete before Proto-West Germanic, whereas the loss of \emph{*-z} in unstressed syllables ([SC020 EAFFinalZDeletion](#rule-EAFFinalZDeletion)) is itself a Proto-West Germanic change: polysyllabic consonant-stem nominatives such as \emph{*fadurz} 'father' — and, in this corpus, \emph{*frijōndz} 'friend', \emph{*melukz} 'milk', and \emph{*mēnōþz} 'month' — kept their ending into Proto-West Germanic and lost it there in an unstressed syllable [@RingeTaylor2014, pp. 44--45, §3.1.1]. The still later northern loss of \emph{*-z} in stressed monosyllables ([SC097 MonosyllabicFinalZLoss](#rule-MonosyllabicFinalZLoss)) affects vowel-final monosyllables like \emph{*hwaz} and does not touch the consonant-final root nouns at all, whose ending was gone long before.

### SC096. Root-noun nominative \emph{*-z} loss (`RootNounNomZLoss`) {#rule-RootNounNomZLoss}

```foma
define RootNounNomZLoss Ctx([
    [{*z} -> 0 || .#. OEOnset EnglishStarVocalic+ OEAnyConsonant+ _ .#.]
]);
```

The rule deletes word-final \emph{*z} after a consonant in a monosyllable. Three claims of different kinds meet here and must be kept apart. The historical claim is morphological: the nominative-singular ending was lost in the athematic root-noun class, so that this one paradigm cell came to lack its marker — a development complete before Proto-West Germanic [@RingeTaylor2014, p. 118, §3.4]. The lexical claim belongs to the dictionaries: Orel's citation forms, which supply the corpus inputs, print that marker explicitly as \emph{-z} in \emph{*bōkz}, \emph{*flauxz}, \emph{*ǥansz}, and \emph{*lūsz} [@Orel2003, pp. 52, 105, 126, 252]. The executable statement is neither of these but a computational proxy for them: 'delete word-final \emph{*z} after a consonant in a monosyllable'. It is not proposed as a Proto-Germanic sound law; it earns its place only because every form the corpus submits to the morphological development is a consonant-final monosyllable, so the narrow phonological statement covers the class exactly. Four corpus derivations witness the rule, each yielding its expected Old English outcome: PGmc [bōkz]{.recon} 'book' yields OE *bōc* 'book', [gánsz]{.recon} 'goose' yields *gōs* 'goose', [lūsz]{.recon} 'louse' yields *lūs* 'louse', and [fláuxz]{.recon} 'flea' yields *flēah* 'flea'. Should the corpus ever acquire a consonant-final monosyllable in \emph{*-z} that is not a root-noun nominative, the proxy and the morphology would come apart, and the rule would need to be re-scoped; the project's regression tests pin the firing population to exactly these four words so that any fifth firing forces that adjudication rather than passing silently.

The rule applies at the head of the English line, before [SC009 PWGmcIjContraction](#rule-PWGmcIjContraction). That ordering is fixed by the identity of the process rather than by a wrong form: contraction turns the polysyllabic [fríjōndz]{.recon} 'friend' into a monosyllable, and if the root-noun rule applied after contraction it would capture \emph{*friundz} — yet the ending of 'friend' survived into Proto-West Germanic and fell in an unstressed syllable, the change described under [SC020 EAFFinalZDeletion](#rule-EAFFinalZDeletion) [@RingeTaylor2014, pp. 44--45, §3.1.1]. Because both rules delete the same segment, moving this rule later changes no Old English output; the early placement keeps the derivation of 'friend' aligned with the historical account rather than with an accident of the cascade.

Negative controls behave as the morphology predicts. Stressed monosyllables whose \emph{*z} follows a vowel — the domain of the later northern change — do not meet the post-consonantal environment. Medial \emph{*z} is untouched and remains available for rhotacism ([SC003 EAFRhotacism](#rule-EAFRhotacism)): PGmc [déuzą]{.recon} 'deer' still yields OE *dēor* 'deer' with its rhotacized medial consonant.

## Unstressed ai monophthongization

### Historical discussion of unstressed \emph{*ai} monophthongization

Ringe and Taylor describe the widespread monophthongization of unstressed
\emph{*ai} to a long mid vowel, largely merging with inherited unstressed
\emph{*ē}. Their examples include final dative-singular and nonfinal
inflectional syllables. They nevertheless question a single completed
Proto-Northwest Germanic merger: Runic evidence suggests that some
unstressed diphthongs survived later than others
[@RingeTaylor2014, pp. 25--26]. The stressed development of \emph{*ái}
to \emph{*ā} is treated separately as
[SC004 EAFAiMonophthongization](#rule-EAFAiMonophthongization).

### \CAPRRuleHeading{SC014. Monophthongization of unstressed \emph{*ai}}{PNWGmcUnstressedAiMonophthongization} {#rule-PNWGmcUnstressedAiMonophthongization}

```foma
define PNWGmcUnstressedAiMonophthongization Ctx([
    [
    {*ai} -> {*ē}
]
]);
```

The dative-singular endings span [spánnai]{.recon} 'span' and meed [mízdai]{.recon} 'meed' carry this change; both give a final \emph{*ē}. If [SC014 PNWGmcUnstressedAiMonophthongization](#rule-PNWGmcUnstressedAiMonophthongization) is delayed until after [SC072 OEUnstressedLongVowelShortening](#rule-OEUnstressedLongVowelShortening), the \emph{*ē} is no longer present for shortening, so PGmc [spánnai]{.recon} 'span' yields [*spannē*]{.pred} rather than expected OE *spanne* 'span'. This shows that [SC014 PNWGmcUnstressedAiMonophthongization](#rule-PNWGmcUnstressedAiMonophthongization) must come before [SC072 OEUnstressedLongVowelShortening](#rule-OEUnstressedLongVowelShortening) in the modeled sequence.

## Unstressed \emph{*a}-raising before \emph{*m}

### Historical discussion

North and West Germanic agree in raising the short unstressed vowel immediately before \emph{*m}. I follow Ringe and Taylor in identifying the input as \emph{*a} after the merger of short \emph{*a} and \emph{*o}. Fulk instead describes early unstressed \emph{*o} as the input; the comparative reflexes establish raising more securely than they date it against the earlier vowel merger. Gothic normally preserves the lower vowel. Its exceptional [*ainummehun*]{.iv lang=goth sort=ainummehun role=evidence_form} ‘anyone’ beside [*ainamma*]{.iv lang=goth sort=ainamma role=evidence_form} ‘one’ could reflect separate raising or a more limited precursor in a weakly stressed position [@RingeTaylor2014, pp. 17--18; @Fulk2018, pp. 16, 81--82].

The best controls are independently reconstructed a-stem dative plural [dágamaz]{.recon .iv lang=pgmc sort=dagamaz role=comparison_form} 'days' and instrumental plural [dágamiz]{.recon .iv lang=pgmc sort=dagamiz role=comparison_form} 'days'. In Northwest Germanic they had \emph{*-umaz} and \emph{*-umiz}; after West Germanic loss of final \emph{*z}, the dative lost final \emph{*a} and the instrumental initially retained final \emph{*i}. The later merged case usually shows the dative ending. Neither a form that already contained \emph{*u} nor a form that acquired \emph{-um} by levelling need have undergone this raising. Campbell's account of preserving unstressed \emph{u} before \emph{m} concerns that later survival, not the ancestry of every merged plural [@Ringe2017, p. 300; @RingeTaylor2014, pp. 17, 55--58; @Campbell1959, p. 156, §373].

### SC005. Unstressed \emph{*a}-raising before \emph{*m} (`PNWGmcAToUBeforeM`) {#rule-PNWGmcAToUBeforeM}

```foma
define PNWGmcAToUBeforeM Ctx([
    [
    {*a} -> {*u} ||
    EnglishStarVocalic EnglishStarConsonant+ _ {*m}
        [0 | {*i} | {*z} | [{*i}|{*a}] {*z}] .#.
]
]);
```

The selected dative [skúldramaz]{.recon .iv lang=pgmc sort=skuldramaz role=evidence_form} 'shoulders' raises to \emph{*skúldrumaz}. It yields attested [*sċuldrum*]{.iv lang=oe sort=sculdrum role=evidence_form} 'shoulders' after loss of the final \emph{*z} and \emph{*a}. Starting with the already raised \emph{*skúldrumaz} would miss the operation. In the parallel instrumental [skúldramiz]{.recon .iv lang=pgmc sort=skuldramiz role=comparison_form} 'shoulders', the raised vowel protects final *i* from [SC006 PWGmcEarlyIApocope](#rule-PWGmcEarlyIApocope); the model predicts [*sċyldreme*]{.pred}, not a separate attestation. The dative preserves the unmutated root; the northern spelling *scyldrum* 'shoulders' is also susceptible to independent postpalatal fronting [@Sweet1871, p. 52, l. 1; @Kroonen2013, p. 450; @SieversBrunner1965, p. 66].

The independent nominal example is ON [*dǫgum*]{.iv lang=on sort=dogum role=evidence_form} 'days', OE [*dagum*]{.iv lang=oe sort=dagum role=evidence_form} 'days', OS [*dagun*]{.iv lang=os sort=dagun role=evidence_form} 'days', OHG [*tagum*]{.iv lang=ohg sort=tagum role=evidence_form} 'days', beside Gothic [*dagam*]{.iv lang=goth sort=dagam role=evidence_form} 'days'. Hatton *æfter his dagum* ‘after his days’ supplies a syntactic dative, not just another spelling of the lemma [@Sweet1871, p. 39, l. 5].

The strong-adjective dative singular ON [*góðum*]{.iv lang=on sort=godum role=evidence_form} 'good', OE [*gōdum*]{.iv lang=oe sort=godum role=evidence_form} 'good' and OS [*gōdum*]{.iv lang=os sort=godum role=evidence_form} 'good' compare with Gothic [*godamma*]{.iv lang=goth sort=godamma role=evidence_form} 'good'. This has the same immediately following nasal, but in inherited \emph{*-ammai}; loss of the last syllable remains a separate problem, and OHG remodelled its ending on the determiner. First-plural ON [*berum*]{.iv lang=on sort=berum role=evidence_form} 'we carry' and OHG [*berumēs*]{.iv lang=ohg sort=berumes role=evidence_form} 'we carry' compare with Gothic [*baíram*]{.iv lang=goth sort=bairam role=evidence_form} 'we carry'. The northern West Germanic languages generalized the third-plural form, so an Old English first plural is not a direct witness of the old verbal ending [@RingeTaylor2014, p. 17].

The definition implements the narrower word-edge shapes needed for the inherited plurals. The adjective and verbal parallels support the conditioning and Northwest Germanic scope; they do not justify adding an unconditioned repair for their later English endings.

## Northwest Germanic lowering of long \emph{ē}

### Historical discussion

Proto-Germanic \emph{*ē₁} (the long mid vowel of PIE origin, as against the later \emph{*ē₂}) split East Germanic from the rest of the family. Gothic keeps a mid vowel, written ⟨e⟩, in *gadēþs* 'deed', *slēpan* 'to sleep', *mēna* 'moon', and *jēr* 'year', while Norse and all of West Germanic show a low vowel, as in Old Norse *ráða* 'to consider, to advise', *láta* 'to let go, to allow', *ár* 'year', *nál* 'needle', Old High German *tāt* 'deed', *slāfan* 'to sleep', *jār* 'year', *māno* 'moon', Old Saxon *dād* 'deed', *slāpan* 'to sleep', *jār*. Ringe and Taylor assemble the comparative set and reconstruct a Northwest Germanic sound change \emph{*ē₁} > \emph{*ā} [@RingeTaylor2014, pp. 11--13]. The change is directly dated by the earliest epigraphy. The Early Runic accusative \emph{mākija} 'sword' (beside Gothic *mēkeis* 'sword') already shows ⟨a⟩ in the second half of the second century AD [@RingeTaylor2014, p. 12], and the a-rune likewise writes the stressed reflex in the Opedal stone's *swestar* 'sister' [@Stiles2017, p. 4]. Loanwords borrowed into Sami from early Proto-Scandinavian point the same way. Lid showed that the root vowel of Sami *mānno* 'moon', Proto-Germanic \emph{*ē} as in Gothic *mēna*, "had gone over to \emph{ā} before the word was borrowed into Sami", and adduced the parallel Sami *saððo* 'bran' beside Proto-Nordic \emph{*sāðō} from \emph{*sēðō-}, Old Norse *sáð* 'bran' [@Lid1952, p. 238]. This is Sami borrowing from Proto-Scandinavian, so it dates and localizes the \emph{ā} stage in the North; its application to West Germanic rests on the daughter correspondences above.

The change affected stressed syllables only. Ringe and Taylor restrict it explicitly: unstressed \emph{*ē} did not lower but was eventually shortened, as in \emph{*fadēr} > \emph{*fader} 'father' [@RingeTaylor2014, p. 13, and p. 147]; in the runic material the unstressed final vowel of *faþiR* 'father' has already merged with \emph{*-i} [@Stiles2017, p. 4]. Within stressed syllables, however, the lowering was unconditioned: it applied before nasals exactly as elsewhere, and Ringe and Taylor accordingly print the intermediates \emph{*mānō} 'moon', \emph{*mānōþ-} 'month', and \emph{*spānuz} 'spoon' [@RingeTaylor2014, p. 11]. The later, dialectally narrower fates of this \emph{*ā} — fronting in the North Sea area when oral, rounding when nasalized — are separate sound changes treated in their own chapters.

The reconstruction of the intermediate value is disputed. The objection is an old one: Bennett observed that the received account obliges Gothic to move \emph{ē} to \emph{ǣ} and back to \emph{ē}, and the non-West-Saxon dialects and Old Frisian to run through \emph{ē > ǣ > ā > ǣ > ē}, "with no apparent agreement among the languages and no discernible phonological trend", and that the Proto-Germanic \emph{ǣ} is on that account preserved directly nowhere [@Bennett1950, pp. 232--233, 235]. In its place he proposed that the backing to \emph{ā} began in the north of the Germanic homeland and spread southward, never reaching Gothic in the east or Anglian and Frisian in the west, so that West Saxon \emph{ǣ} is a retention of the intermediate stage rather than a re-fronting [@Bennett1950, pp. 234--235]. Fulk argues in the same direction on modern evidence: the Northwest Germanic vowel was a low front \emph{*ǣ}, retained unchanged in Anglo-Frisian, with the backing to \emph{ā} of Norse and inner West Germanic a separate areal development spreading northward from Upper German territory; on that reading the runic ⟨a⟩ spellings write a front [æː] for which the futhark had no better grapheme [@Fulk2018, pp. 60--61, §4.6]. Campbell is deliberately noncommittal, finding the \emph{*ā} stage "tempting to assume, though not definitely demonstrable" [@Campbell1959, pp. 50--51, §§128--129]. Ringe and Taylor answer with the lengthened place-adverbs *þǣr* 'there' and *hwǣr* 'where', whose front vowels are most naturally the output of fronting applied to a back \emph{*ā} [@RingeTaylor2014, pp. 13--14]. The present model adopts the two-step reconstruction while recording that the alternative remains live.

### SC024. Lowering of stressed long \emph{ē} (`PNWGmcLongELowering`) {#rule-PNWGmcLongELowering}

```foma
define PNWGmcLongELowering Ctx([
    [
    {*ḗ} -> {*ā}
]
]);
```

The rule reads the stressed tier \emph{*ḗ} only, in keeping with the stress restriction; unstressed \emph{*ē}, as in \emph{*fadēr} 'father', is left for the unstressed-shortening rules of the Old English stage and never lowers. No segmental environment is imposed: nasal forms such as [mḗnōþz]{.recon} 'month' and [spḗnuz]{.recon} 'spoon' pass through \emph{*mānōþ-} and \emph{*spānuz} on their way to *mōnaþ* 'month' and *spōn* 'spoon', exactly as reconstructed by Ringe and Taylor [@RingeTaylor2014, p. 11].

The rule stands near the head of the cascade, before the genuinely West Germanic innovations such as early \emph{i}-apocope, \emph{*ij}-contraction, and \emph{j}-gemination — the placement follows from the dating: the second-century runic evidence puts the lowering among the earliest Northwest Germanic developments, well before the changes that separate West Germanic from Norse. Its output \emph{*ā} is consumed much later in the cascade by [SC102 EAFHiatusWInsertion](#rule-EAFHiatusWInsertion), [SC025 EAFLongANasalRounding](#rule-EAFLongANasalRounding), and [SC101 EAFLongAFronting](#rule-EAFLongAFronting): if the lowering is instead displaced after those rules, [mḗnōθz]{.recon} 'month' yields [*mānaþ*]{.pred} rather than OE *mōnaþ* 'month', [skḗpą]{.recon} 'sheep' yields [*sċāp*]{.pred} rather than *sċēap* 'sheep', and [sḗaną]{.recon} 'to sow' never acquires the hiatus-filling \emph{w} of *sāwan* 'to sow'. Within the cascade no earlier boundary has been demonstrated; the second-century runic attestation supplies the absolute dating.

## Word-final \emph{n}-loss

### Historical discussion

The change isolated here is far older than its position in the cascade suggests: it is the general (pre-)Proto-Germanic loss of word-final \emph{*n}, with nasalization of the preceding vowel, in polysyllables. Ringe's proof set for the law spans the whole grammar — nouns such as \emph{*yugón} > \emph{*juką} 'yoke', pronouns such as \emph{*tón} > \emph{*þanǭ}, and even the verb form \emph{*dedǭ} 'I did' — so it is general phonology, not a fact about any one declension [@Ringe2017, pp. 101--103]. Gothic \emph{tuggo} shares the weak nominative-singular outcome, and the nasalized reflex \emph{*-ǭ} remained contrastive into Proto-West Germanic before yielding OE \emph{-e} [@RingeTaylor2014, pp. 54--55, 58--59].

Within the present corpus the change surfaces in exactly one shape: the weak nouns are cited in the stem form \emph{*-ōn-}, and this rule carries them to the Proto-Germanic nominative singular in \emph{*-ǭ}, as in \emph{*túngōn} > \emph{*túngǭ} > *tunge* 'tongue', alongside *eorþe* 'earth', *heorte* 'heart', *nǣdre* 'adder', and twelve further weak nouns. The masculine weak nominative singular in trimoric \emph{*-ô} never had a final \emph{*-n} to lose, and Proto-Germanic \emph{*sebun} 'seven', \emph{*nigun} 'nine', and \emph{*tehun} 'ten' kept their \emph{-n} by lexical analogy among the numerals [@Ringe2017, p. 103]; the rule's narrow \emph{*-ōn} environment leaves all of these correctly untouched.

### SC023. Loss of word-final \emph{*n} after \emph{*ō} (`PNWGmcNStemNLoss`) {#rule-PNWGmcNStemNLoss}

```foma
define PNWGmcNStemNLoss [
    {*ō} {*n} -> {*ǭ} || _ .#.
];
```

The verb *dōn* 'do' supplies the negative, counterfeeding witness for the chronology. PGmc [dōną]{.recon} 'do' passes this rule untouched; only [SC047 OEHeavySyllableNasalApocope](#rule-OEHeavySyllableNasalApocope) later strips the final [ą]{.recon} and creates a new word-final [-ōn]{.recon}. That secondary [-n]{.recon} survives into *dōn* precisely because the old loss was no longer active: if [SC023 PNWGmcNStemNLoss](#rule-PNWGmcNStemNLoss) is displaced after the apocope, it consumes the new nasal and the derivation collapses entirely (\emph{+?}).

The retained \emph{-n} of *dōn* 'do' therefore supplies a terminus ante quem for the loss — it must be dead before the apocope — while the sixteen selected weak nouns above are its positive witnesses; the lower boundary remains unattested within the cascade, as befits a change already complete in Proto-Germanic.

The rule now executes before early apocope. After that apocope,
\emph{*fláskōniz} 'flasks' and dative singular \emph{*fláskōni}
'flask' have secondary final nasals, like the independently later nasal
of *dōn* 'do'. The completed old loss leaves them untouched.
Flask's unselected singular remains a positive diagnostic, but the
selected plural is not a live application of this rule. The
[weak-paradigm comparison after early apocope](#weak-n-paradigms-after-apocope)
sets out the adopted late-shortening route to *flascan* and the
alternative raising-and-redistribution account
[@Ringe2017, pp. 312--313; @RingeTaylor2014, pp. 117--118, 163--164].

## Early final high-vowel shortening

### SC124. Early final high-vowel shortening (`PNWGmcFinalHighShort`) {#rule-PNWGmcFinalHighShort}

```foma
define PNWGmcFinalHighShort Ctx([
    {*ī} -> {*i},
    {*ū} -> {*u}
        || EnglishStarVocalic EnglishStarConsonant+ _ .#.
]);
```

In Northwest Germanic, inherited long high vowels shortened at the
end of unstressed syllables when those syllables were word-final.
The strongest North Germanic evidence is Old Norse [vil]{.iv lang=on sort=vil role=evidence_form} ‘wants’:
a long vowel after the light initial syllable of Proto-Germanic [wilī]{.iv .recon lang=pgmc sort=wili role=source_protoform}
would have survived. The form instead presupposes shortened Northwest Germanic [wili]{.iv .recon lang=pnwgmc sort=wili role=comparison_form}
and subsequent loss. In West Germanic the best parallel evidence
comes from the small class of feminine nouns with inherited
\emph{*-isī}, notably ‘axe’ and ‘bliss’. Their histories involve
additional changes and, for ‘axe’, competing stem reconstructions.
Gothic [bandi]{.iv lang=goth sort=bandi role=evidence_form} ‘fetter’ would not preserve its last vowel if it
had originally been short. Old English [bend]{.iv lang=oe sort=bend role=evidence_form} ‘fetter’, from
Proto-Germanic [bándī]{.iv .recon lang=pgmc sort=bandi role=source_protoform}, behaves as
if it had a short ending: the vowel causes front mutation and
then disappears after the heavy root. An analogically renewed
ending could have had the same fate, so this English noun agrees
with the inherited account but does not independently exclude all
remodeling [@RingeTaylor2014, pp. 14--16, 24, 286, 293].

The contrast is with forms whose long vowel was not yet final.
Proto-Germanic [gastīz]{.iv .recon lang=pgmc sort=gastiz role=source_protoform} ‘guests’ kept a vowel that appears
in Old High German [gesti]{.iv lang=ohg sort=gesti role=evidence_form} ‘guests’; the consonant originally
shielded it. Proto-Germanic [andijaz]{.iv .recon lang=pgmc sort=andijaz role=source_protoform} ‘end’ acquired
final long \emph{*ī} only after loss and coalescence. The
surviving vowel of Old English [ende]{.iv lang=oe sort=ende role=evidence_form} ‘end’ and Old High German
[enti]{.iv lang=ohg sort=enti role=evidence_form} ‘end’ shows that this younger vowel escaped the early
shortening. The two forms are not exceptions to the sound law.
They show that it had ceased before West Germanic ending loss
exposed or created the younger final vowels. By contrast,
[SC072 OEUnstressedLongVowelShortening](#rule-OEUnstressedLongVowelShortening)
affected final vowels too late to feed quantitative apocope
[@RingeTaylor2014, pp. 14--15, 298--300].

Ringe and Taylor connect shortening to the well-attested Northwest
Germanic change of oral bimoric final \emph{*ō} to \emph{*u}.
They prefer raising to \emph{*ū} followed by the same shortening
that affected \emph{*ī}; shortening to \emph{*o} followed by its
reinterpretation as \emph{*u} is also possible. There is no secure
independent example of inherited unstressed final \emph{*ū} to
decide between the accounts. The grammar retains the combined
mapping in [SC019 PNWGmcFinalLongORaising](#rule-PNWGmcFinalLongORaising)
and applies the high-vowel mapping directly where the input
already has a long high vowel. It places this step before
[SC006 PWGmcEarlyIApocope](#rule-PWGmcEarlyIApocope); the two
operations are not equivalent, and the short vowel of ‘fetter’
survives until the later quantitative loss
[@RingeTaylor2014, pp. 15--16, 24, 55--56, 285--286].

## Early i-apocope

### Historical discussion

Old English [geoguþ]{.iv lang=oe sort=geoguth role=evidence_form} ‘youth’ and [duguþ]{.iv lang=oe sort=duguth role=evidence_form} ‘troop’ have no trace of the i-mutation expected from their inherited final *i*. In ‘youth’, the sequence \emph{*jugunþi} lost the last vowel before medial nasal loss. The case is evidence from the unchanged vowels, not merely from the absence of an ending. Sievers and Brunner infer early loss of *i* in the third and fourth syllables, whether originally final or followed by *z*, but note Anglian reflexes of \emph{*miluki} ‘milk’ and \emph{*aluþi} ‘ale’ with evidence of a surviving trigger. They find the date of comparable *u*-loss less secure because it cannot be diagnosed by front mutation [@SieversBrunner1965, pp. 123--124; @Campbell1959, p. 140; @RingeTaylor2014, p. 141].

### SC006. Early i-apocope (`PWGmcEarlyIApocope`) {#rule-PWGmcEarlyIApocope}

The protected penultimate sequence is plain short \emph{*i} or \emph{*u}
followed by exactly one consonant. Subtract that sequence from the more
general nucleus-plus-consonants environment:

```foma
define PGmcStarShortHighVowel [{*i}|{*u}];
```

```foma
define PWGmcUnprotectedPenult [
    [PGmcStarVocalic PGmcStarConsonant+]
    - [PGmcStarShortHighVowel PGmcStarConsonant]
];
```

```foma
define PWGmcEarlyIApocope Ctx([
    {*i} -> 0 || PGmcStarStressedVowel PGmcStarConsonant+
        PWGmcUnprotectedPenult
        _ [0|{*z}] .#.
]);
```

The earlier stressed nucleus and its following consonant sequence remain
required, but need not start the word. The target is plain \emph{*i},
at the edge or immediately before edge-final \emph{*z}.

#### The protected sequences

Ringe and Taylor propose that in Proto-West Germanic, word-final short high vowels in the third and later syllables escaped loss when a single nonsyllabic intervened between two short high vowels. Their four protected sequences are \emph{*-iCi}, \emph{*-iCu}, \emph{*-uCi}, and \emph{*-uCu}. A consonantal glide counts as one nonsyllabic: \emph{*-iju} is protected, and in the unremodeled oblique of ‘son’ the continental evidence supports \emph{*-iwi}. The northern West Germanic replacement \emph{*-awi} permits loss instead. A group of two consonants, including two glides if both survive, is not a singleton. The *nþ* of ‘youth’ therefore permits loss even after short *u*. Present plural \emph{*-anþi} and weak class-II singular \emph{*-ōsi, *-ōþi} likewise permit it; the latter have a long preceding vowel rather than a short high one. The early loss in [skáwwōθi]{.recon} ‘shows’ concerns the ending, independently of the inherited root history in [SC031 OEWWSimplification](#rule-OEWWSimplification). Displacement against the former singleton proxy does not establish a lower chronology bound [@RingeTaylor2014, pp. 55--58].

The old analysis treated early loss as more general, including the final *i* of plural instrumental endings. Ringe and Taylor distinguish instrumental \emph{*-umi, *-imi} from \emph{*-ōmi}, and the inherited instrumental from dative \emph{*-um}. Old English *twǣm* ‘two’ and *þǣm* ‘those’ attest mutation in the instrumental family, although neither is trisyllabic. In ‘shoulder’, the retained instrumental vowel can mutate the root. The inherited dative instead supplies the unmutated stem and ending of [sculdrum]{.iv lang=oe sort=sculdrum role=evidence_form} ‘shoulders’. Northumbrian [scyldrum]{.iv lang=oe variety=north sort=scyldrum role=evidence_form} ‘shoulders’ is not decisive: Sievers and Brunner and Luick treat it under fronting after palatal *sc*, a competing explanation that does not require the former instrumental trigger. The case merger could spread a dative ending to an instrumental cell, but the English spellings do not establish that the two sources were actually combined in this word [@RingeTaylor2014, p. 58; @SieversBrunner1965, p. 66; @Luick1914, pp. 229--230].

#### Early survival and later loss

The regular dative of ‘shoulder’ is now selected; the instrumental
remains an independent test of protection. The same distinction holds
for ‘net’ and ‘bed’: the inherited instrumental plural retains *i*,
whereas the inherited dative supplies the attested ending without that
trigger. See [SC005 PNWGmcAToUBeforeM](#rule-PNWGmcAToUBeforeM).

Inherited strong present \emph{*-isi, *-iþi} and the endings in \emph{*-iju} (including the heavy-root class-I weak first singular and certain nominal cells) are retention comparisons, not exceptions based on word class. The later retention or deletion of both weak vowels in a particular English dialect poses a different problem. Ringe and Taylor derive the syncopated strong forms by medial syncope and quantitative apocope, followed where needed by analogical renewal; Fulk argues that pronoun-conditioned erosion and dialect-specific leveling explain important parts of that distribution. The early-retention hypothesis can be tested independently of adopting one universal later order. The nominal suffix in \emph{*strangiþu} ‘strength’ supplies a corresponding \emph{*-iCu} comparison. Conversely an inferred late restoration of final *u*, such as the model of short nominatives supplying the ending in ‘soul’, is not evidence that the earlier vowel actually survived [@RingeTaylor2014, pp. 55--57, 292--293; @Fulk2010, pp. 132--136; @Fulk2018, pp. 91--94].

Historically, final *z*-loss and loss of nasalization had already exposed or merged endings before this change, as in Proto-West Germanic \emph{*gasti} ‘guest’ and \emph{*sunu} ‘son’. These disyllables do not undergo early deletion. The executable rule still sees *z* on some forms and treats it as an edge proxy; it does not assert that early loss happened before historical *z*-loss. The adopted restriction implements the independently supported short-high protection against early *i*-loss in the represented third-syllable environment. The broader loss of unprotected *u* and the exact behavior in longer or compound prosodic domains are not implemented. [SC124 PNWGmcFinalHighShort](#rule-PNWGmcFinalHighShort) can supply short *i* before this point. In [bend]{.iv lang=oe sort=bend role=evidence_form} ‘fetter’ its disyllabic position protects it here, but it still triggers mutation and is lost by [SC063 OEHighVowelApocope](#rule-OEHighVowelApocope). The inherited formation of ‘bliss’ reaches early retention too, but requires additional later syncope and cluster history; it is not a selected application [@RingeTaylor2014, pp. 14--15, 55--58, 285--286, 292--293].

## Final \emph{*ō}-lowering before \emph{*r}

### Historical discussion

Ringe and Taylor separate two points here: a broader shortening of vowels before word-final \emph{*r} in unstressed syllables (for which kinship \emph{*r}-stems such as PGmc \emph{*fadér} > PWGmc \emph{*fader} are a key diagnostic), and the specific \emph{*ō}-before-\emph{*r} development needed here [@RingeTaylor2014, pp. 58--59]. The direct lexical witnesses for \emph{*ō} in that environment are two independent etyma: PGmc [fedwōr]{.recon .iv lang=pgmc sort=fedwor role=evidence_form} 'four' with WGmc reflexes OE [*fēower*]{.iv lang=oe sort=feower role=evidence_form} 'four', OFris [*fiuwer*]{.iv lang=ofris sort=fiuwer role=evidence_form} 'four', OS [*fiuwar*]{.iv lang=os sort=fiuwar role=evidence_form} 'four'; and PGmc [watōr]{.recon .iv lang=pgmc sort=wator role=evidence_form} 'water' with OE [*wæter*]{.iv lang=oe sort=waeter role=evidence_form} 'water'.

The rule is historically secure but narrow: final or pre-final \emph{*ō} before word-final \emph{*r}. The clearest evidence remains concentrated in the `four` and `water` material.
No broader environment for \emph{*ō} is attested.

### \CAPRRuleHeading{SC007. Lowering of final bimoric \emph{*ō} before \emph{*r}}{PWGmcFinalOrLowering} {#rule-PWGmcFinalOrLowering}

```foma
define PWGmcFinalOrLowering Ctx([
    [
    {*ō} -> {*a} || _ {*r} .#.
]
]);
```

OE *wæter* ‘water’ reveals why lowering must precede [SC043 EAFBrightening](#rule-EAFBrightening). If [SC007 PWGmcFinalOrLowering](#rule-PWGmcFinalOrLowering) is delayed until afterwards, PGmc [wátōr]{.recon} ‘water’ yields [*water*]{.pred} rather than expected OE *wæter* ‘water’: brightening can affect the vowel only after lowering has created its input. Moving the change earlier within the tested range alters no output.

The witness thus supplies a terminus ante quem at brightening but no earlier boundary. Comparative support for the \emph{*ō}-before-\emph{*r} rule comes from the two lexical witnesses [fedwōr]{.recon .iv lang=pgmc sort=fedwor role=evidence_form} 'four' and [watōr]{.recon .iv lang=pgmc sort=wator role=evidence_form} 'water' and their WGmc reflexes; kinship \emph{*r}-stems belong to the broader pre-\emph{*r} shortening context, not to a direct \emph{*ō} > \emph{*a} control. Within CAPR, [*wæter*]{.iv lang=oe sort=waeter role=evidence_form} 'water' is the form that establishes ordering before brightening. No broader lowering of \emph{*ō} is attested.

## Coronal-w assimilation

### Historical discussion

Ringe and Taylor treat the assimilation of \emph{*dw} and \emph{*zw} to \emph{*ww} as a shared Proto-West-Germanic innovation supported by one example of each input cluster [@RingeTaylor2014, pp. 56--57; @Stiles1985, pp. 89--94]. The \emph{*dw} example is the numeral 'four': PGmc \emph{*feðwor} (Gothic \emph{fidwor}) → WGmc \emph{*fewwar} → OE \emph{fēower}, Old Frisian \emph{fiuwer}, Old Saxon \emph{fiuwar}. The \emph{*zw} example is the second-person plural pronoun, where two oblique case forms show the change: acc./dat.\ PGmc \emph{*izwiz} (Gothic \emph{izwis}) → OE \emph{eow}, Old Frisian \emph{iu}, Old Saxon \emph{iu}, OHG \emph{iu}; and gen.\ Ringe and Taylor's PGmc \emph{*izweraz} (Gothic \emph{izwara}) → OE \emph{eower}, OHG \emph{iuwer} [@RingeTaylor2014, p. 56]. Stiles discusses the same pronominal material using his own reconstruction conventions and explicitly treats Gothic \emph{izwara} among the relevant comparanda [@Stiles1985, pp. 89--94]. These two case forms belong to a single pronominal paradigm, not to two independent etyma.

The historical support rests on a small witness set. Both coronal inputs assimilate before \emph{*w}, but the evidence for each cluster is confined: the numeral alone supplies the \emph{*dw} instance, and the oblique case forms of the second-person plural pronoun supply the \emph{*zw} instance. Both clusters are now witnessed in the corpus: 'four' for \emph{*dw}, and 'you' — selected in its dat.(-acc.) plural cell \emph{*izwiz} — for \emph{*zw}, deriving through \emph{*iwwi}, apocopated \emph{*iww}, to OE *ēow* 'you' [@RingeTaylor2014, pp. 41--42, §3.1.1; @Fulk2018, §8.3, pp. 204--205].

### \CAPRRuleHeading{SC008. Assimilation of coronal consonants before \emph{*w}}{PWGmcCoronalWAssimilation} {#rule-PWGmcCoronalWAssimilation}

```foma
define PWGmcCoronalWAssimilation Ctx([
    [{*d}|{*z}] -> {*w} || _ {*w}
]);
```

OE *fēower* ‘four’ exposes a feeding relation: coronal assimilation creates the \emph{*ww} input of the early reanalysis in [SC031 OEWWSimplification](#rule-OEWWSimplification), yielding the diphthongal intermediate before later English realization. Ringe and Taylor explicitly give the coronal-assimilation and glide-reanalysis sequence [@RingeTaylor2014, pp. 41--42]. The earlier displacement result belonged to the superseded late \emph{*ww}-deletion proxy and does not by itself predict the result of displacing the reformulated early operation.

The numeral fixes that relative order. The pronoun now fixes a second one: assimilation must precede rhotacism ([SC003 EAFRhotacism](#rule-EAFRhotacism)). The \emph{*z} of \emph{*izwiz} stands between vowel and \emph{*w}; had rhotacism applied first, it would have produced [*irwiz*]{.pred}, from which OE *ēow* 'you' can never be derived. The executable cascade composes the assimilation well before rhotacism, and the corpus derivation of *ēow* 'you' fails if the two are reversed. 'Four' remains the sole \emph{*dw} witness and the sole source of the coronal-assimilation → *ww*-simplification ordering constraint. The earlier boundary of the assimilation remains undetermined.

## Inherited short-vowel-plus-geminate-glide reanalysis

### Historical discussion

Inherited geminate glides after short vowels underwent reanalysis in
Proto-West Germanic: the first glide became the offglide of a diphthong,
while the second remained consonantal. This is not simply deletion of one
\emph{w}, and it is not the later English realization of the new diphthong.
Ringe and Taylor distinguish those histories explicitly; Fulk specifies
the short-vowel environment ([@RingeTaylor2014, pp. 41--42, 65--66,
171--175; @Fulk2018, p. 117]).

Coronal assimilation feeds the change in *fēower* 'four' and *ēow* 'you':
[SC008 PWGmcCoronalWAssimilation](#rule-PWGmcCoronalWAssimilation) supplies
the geminate that becomes \emph{eu+w} or \emph{iu+w}. Inherited geminates
also supply the histories of *ċēowan* 'chew', *dēaw* 'dew' and *hēawan*
'hew'. The resulting diphthongs enter the separate English realization
described under [SC032 OEDiphthongLeveling](#rule-OEDiphthongLeveling)
([@RingeTaylor2014, pp. 41--42, 65--66, 172--175;
@Campbell1959, pp. 45--47]).

Homorganic \emph{uww} requires a separate quantity decision. We adopt
Ringe and Taylor's preferred long-\emph{u} account for *sċūwa* 'shadow',
but retain their qualification of its evidence rather than treating the
quantity as independently certain. Hypothetical inherited long-vowel-plus-
\emph{ww} sequences are not additional reconstructed witnesses: the held
description specifies inherited geminates after short vowels. The
parallel inherited \emph{jj} development is independently governed and
is not changed here ([@RingeTaylor2014, pp. 65--66; @Fulk2018, p. 117]).

#### The inherited stem of ‘show’

The infinitive [sċēawian]{.iv lang=oe sort=sceawian role=comparison_form}
'show' belongs with the retained-glide examples in Campbell and
Brunner. Old Saxon [skauwon]{.iv lang=os sort=skauwon role=comparison_form}
'show' in Luick's comparison and Old High German
[scouwōn]{.iv lang=ohg sort=scouwon role=comparison_form} 'show'
preserve evidence for an offglide followed by consonantal \emph{w}
outside English. The variant Old Saxon spelling *skawon* 'show'
does not independently measure the duration of the ancestral glide.
Orel and Kroonen prefer a singleton derivative alongside Gothic
*us-skaws* 'sober'; the adjective establishes neither that the
verb had the same consonant quantity nor when its geminate arose.
The relevant class-II vowel separates the root from \emph{j} in the
infinitive, and the two finite forms have no \emph{j} to trigger
gemination. The geminate account explains all three through the
existing reanalysis; there is no general lengthening of short
prevocalic \emph{aw}
[@Campbell1959, p. 45; @SieversBrunner1965, p. 49;
@Luick1914, pp. 115--116; @Orel2003, p. 337; @Kroonen2013, p. 442].

### SC031. Inherited short-Vww reanalysis (`OEWWSimplification`) {#rule-OEWWSimplification}

```foma
define OEWWSimplification Ctx([
    [
    {*a} {*w} {*w} -> {*au} {*w},
    {*á} {*w} {*w} -> {*áu} {*w},
    {*e} {*w} {*w} -> {*eu} {*w},
    {*é} {*w} {*w} -> {*éu} {*w},
    {*i} {*w} {*w} -> {*iu} {*w},
    {*í} {*w} {*w} -> {*íu} {*w},
    {*u} {*w} {*w} -> {*ū} {*w},
    {*ú} {*w} {*w} -> {*ū} {*w}
]
]);
```

The transport wrapper carries an independently selected sentence context
outside the segmental rewrite; it adds no reconstructed sound and does not
condition the reanalysis. Acute and unmarked spellings are notation
variants, not alternatives in sentence stress. The retained executable
name likewise does not determine the historical stage.

The modeled position after coronal assimilation and before j-gemination
is a representative serialization that keeps inherited/coronal-created
geminates distinct from the subsequently created j-path. It is not a
newly proved strict chronology between the whole events. *Hīeġ* 'hay'
and reconstructed West Saxon strew retain the separately adjudicated
[SC029 OEAwwjResolution](#rule-OEAwwjResolution) path. *Hīew* 'hue'
has distinct j-created reanalysis at
[SC033 OEEwLongDiphthong](#rule-OEEwLongDiphthong) and long-io
realization at [SC110 OEJGlideIO](#rule-OEJGlideIO).
The retained [SC106 OEJWWSimplification](#rule-OEJWWSimplification)
compatibility operation is no longer fed by hue
([@Campbell1959, pp. 45--47; @RingeTaylor2014, pp. 173, 250]).

For you, early \emph{iu+w} now reaches
[SC098 PWGmcUnstressedWordFinalIApocope](#rule-PWGmcUnstressedWordFinalIApocope).
Its weak-final context, not the former presence of literal \emph{ww},
licenses apocope before mutation. Earlier source-backed reanalysis thus
coexists with genuine prosodic conditioning rather than an output-restoring
segment proxy ([@RingeTaylor2014, pp. 41--42, 55, 57--58]).

## \emph{ij}-contraction in \emph{friend}

### Historical discussion

Ringe and Taylor describe a change of \emph{*ijō} to \emph{*iu} in the ancestor of \emph{friend}. The Proto-Germanic \emph{*frijōnd-} has a Gothic comparison in *frijonds* 'friend'; the contracted West Germanic \emph{*friund-} accounts for early Old English *friond* 'friend', Old Frisian *friūnd* 'friend', Old Saxon *friund* 'friend', and Old High German *friunt* 'friend'. The same source warns that the preconsonantal sequence is unusual enough that wider generalization is inadvisable [@RingeTaylor2014, pp. 62, 174--175]. Luick notes that \emph{iu} was generalized within several \emph{j}-stem paradigms, but does not supply a second example of this preconsonantal sequence [@Luick1914, p. 118].

The change concerns a rare sequence attested only in the \emph{*frijōnd-} etymon and cannot safely be generalized into a broadly productive rule.

### SC009. \emph{ij}-contraction in \emph{friend} (`PWGmcIjContraction`) {#rule-PWGmcIjContraction}

```foma
define PWGmcIjContraction Ctx([
    {*i} {*j} {*ō} -> {*iu}, {*í} {*j} {*ō} -> {*íu}
        || _ EnglishStarConsonant
]);
```

Only the \emph{*frijōnd-} etymon tests this contraction. If the rare \emph{*ijō} sequence survives until after [SC032 OEDiphthongLeveling](#rule-OEDiphthongLeveling), PGmc [fríjōndz]{.recon} ‘friend’ yields [*friund*]{.pred} rather than expected OE *frēond* 'friend'; moving contraction earlier within the tested range changes no output.

The displacement shows that the English realization needs an input already
containing \emph{*iu}; it does not date the contraction. The continental
comparisons independently support a West Germanic precursor. English
realization gives \emph{*frīond}, and
[SC118 OEWsIoMerger](#rule-OEWsIoMerger)
gives *frēond* 'friend'. Neither this contraction nor its chronology
extends to the final ending of neuter ‘three’
[@RingeTaylor2014, pp. 62, 174--175, 338--339].

## Northwest Germanic u-lowering

### Historical discussion

Northwest Germanic lowered \emph{*u} to \emph{*o} when the following
syllable contained a non-high vowel. Campbell describes the change and
lists *ġeoc* 'yoke' among its regular outcomes [@Campbell1959, pp. 42--43,
§115]; Fulk gives the same word as a standard example — "OIcel. ok, OE
geoc, OHG joh beside juh and OS juk" — and notes the paradigmatic
alternation between lowered and unlowered stems that the conditioning
produced [@Fulk2018, p. 56, §4.3]. A word-initial \emph{*j} does not block
the change: the blocking effect of \emph{j} concerns only a consonantal
\emph{j} standing between the target vowel and the conditioning vowel, as
in the class I weak verbs of the *cnyssan* 'strike' type
[@Fulk2018, p. 56, §4.3]. Ringe and Taylor accordingly reconstruct the
Proto-West Germanic paradigm of 'yoke' with the lowering applied
[@RingeTaylor2014, p. 129].

Regular corpus witnesses include [ġeoc]{.iv lang=oe sort=geoc role=evidence_form} 'yoke', *nosu* 'nose',
*sċofl* 'shovel', and *sorg* 'sorrow'. Where the following syllable kept a
high vowel the lowering did not apply, as in *ġeoguþ* 'youth', whose root \emph{u}
survived [@SieversBrunner1965, pp. 64--65, §92.1].

Regular lowering does not imply that every attested inherited word preserves
the lowered vowel. The masculine noun
[rust]{.iv lang=oe sort=rust role=comparison_form} 'rust' is a lexical residue:
selected PGmc [rústaz]{.recon} 'rust' regularly predicts
[rost]{.recon form_role=regular_output} 'rust'. Orel's alternative
[rustō]{.recon} 'rust' gives the same lowered root; his masculine alternative
is independently supported by Ringe [@Orel2003, p. 309;
@Ringe2017, pp. 247--248]. Since [frústą]{.recon} 'frost' regularly gives
[forst]{.iv lang=oe sort=forst role=comparison_form} 'frost', a general
_-st-_ exemption is unwarranted. The retained *u* remains unexplained,
alongside the other retained-*u* cases such as *bucc* 'buck', *fugol*
'bird', *wulf* 'wolf' and *wulle* 'wool'; their consonantal environments
do not establish a general replacement law [@Campbell1959, p. 43, §115;
@RingeTaylor2014, pp. 27--34]. The lowering law is retained; its non-high
conditioning class includes nasalized long \emph{*ǭ}, not just oral
\emph{*ō}. The independently reconstructed accusative \emph{*wullǭ}
therefore lowers just as the nominative \emph{*wullō} does under the
preferred chronology [@Ringe2017, pp. 242--243]. This does not merge either
ending with trimoric \emph{*ô}. The
[rust lexical discussion](#rust-oe-rust) distinguishes the selected
masculine citation, Orel's alternative and diagnostic paradigm constructions.

#### The second root of rainbow

The independent noun *boga* 'bow' supplies an important comparison.
Its short \emph{o} continues inherited \emph{u} lowered before a
following non-high vowel; Kroonen identifies the noun as a masculine
n-stem derived from 'bend'. Colman explicitly gives this early explanation
of *boga*, while Ringe and Taylor include its ancestor among the lowering
examples [@Kroonen2013, p. 82; @Colman2011, pp. 95--96;
@RingeTaylor2014, pp. 27--29].

CAPR extends the same assimilation to the subordinate-stressed root in
\emph{*régna-bùgô} 'rainbow'. The reconstruction retains primary
accent on 'rain' and subordinate accent on 'bow'; these are reconstructed
prosodic properties, not manuscript accent marks. The proposed development
begins \emph{*régna-bùgô > *régna-bògô > *régnabogô},
followed by palatalization of the first velar and the ordinary ending
developments to *reġnboga* 'rainbow'. The early non-high ending still
conditions lowering. The resulting \emph{ò} is decoded by the existing
technical stress operation; the first-member vowel survives until
[SC114 OENonHighSyn](#rule-OENonHighSyn), giving \emph{*réʝnbogô}.
Positional realization of underlying \emph{b} is computed after that loss,
without a new late fricative-to-stop sound law.
Neither early lowering nor syncope requires an optional rewrite.

The general early change is source-backed; its extension to this precise
compound and its reconstructed secondary accent is CAPR's phonological
inference. The authorities do not print the complete accented derivation
[@Campbell1959, p. 43, §§115--116;
@HoggGrammar2011, pp. 54--55, §§3.10--3.11;
@Fulk2018, pp. 56--57, §4.3]. Analogy from the independent noun is
conceivable but is not independently demonstrated here. The significant
consequence is chronological: *rainbow* already has \emph{o} before
[SC040 OEMedUnstressedULowering](#rule-OEMedUnstressedULowering).
It therefore cannot establish that secondary stress had to disappear
before that late lowering.

Colman's moneyer-name evidence remains a genuine qualification.
*Buga* beside *Boga*, including coin spellings with both vowels, cannot
be dismissed by exempting names from sound change. Transmission to
die-cutters and the interpretation of individual spellings complicate
phonological and dialect attribution. The ordinary noun's regular early
history does not by itself resolve the name's retained vowel
[@Colman2011, pp. 95--98].

### \CAPRRuleHeading{SC017. Lowering of \emph{*u} before following non-high vowels}{PNWGmcULowering} {#rule-PNWGmcULowering}

```foma
define PNWGmcULoweringIntervening [
    [EnglishStarConsonantNoJ - EnglishStarNasal]
    EnglishStarConsonantNoJ*
];
```

```foma
define PNWGmcULowering [Ctx([
    {*u} -> {*o},
    {*ú} -> {*ó}
        || .#. EnglishStarConsonant* _
           PNWGmcULoweringIntervening EnglishStarNonHighVowel
]) .o. Ctx([
    {*ù} -> {*ò} || _
        PNWGmcULoweringIntervening EnglishStarNonHighVowel
])];
```

The plain and acute clauses lower the first nucleus; the grave clause
recognizes subordinate root stress without lowering ordinary unstressed
medial \emph{u}. Each uses a consonantal interval without \emph{*j};
the immediately following consonant must not be nasal.
This literal guard is not a claim that every nasal anywhere in the interval
blocks the historical process. Fulk distinguishes tautosyllabic and
heterosyllabic nasal environments [@Fulk2018, p. 56].

The lowering feeds the much later West Saxon palatal-glide spelling
([SC016 OEWsPalatalGlide](#rule-OEWsPalatalGlide)): the \emph{o} that the
scribes wrote in *ġeoc* 'yoke' is the output of this change, so PGmc
[júką]{.recon} 'yoke' passes through \emph{*joką} on its way to the
attested spelling [@Fulk2018, p. 56, §4.3; @RingeTaylor2014, p. 129].
If lowering is placed after
[SC019 PNWGmcFinalLongORaising](#rule-PNWGmcFinalLongORaising), selected
[núsō]{.recon} 'nose' yields [*nusu*]{.pred} rather than expected *nosu*,
PGmc [skúflō]{.recon} 'shovel' yields [*sċufl*]{.pred} rather than expected
*sċofl* 'shovel', and PGmc [súrgō]{.recon} 'sorrow' yields [*surg*]{.pred} rather
than expected *sorg*. These are conditional computational consequences,
not independent proof that those paradigms underwent no levelling.
CAPR provisionally prefers lowering before final raising because it
regularly accounts for these low-root forms without additional,
individually unproved analogical generalizations. Nose already involves
earlier stem remodelling, and the retained high vowels of wool and love
remain a genuine cost of that preference. The main comparison of Fulk,
Ringe and Taylor, and Stiles, including the Runic evidence and the
plausible but unproved nominative-generalization account of wool, is in
[SC019 PNWGmcFinalLongORaising](#rule-PNWGmcFinalLongORaising).

## Monosyllabic lengthening before final \emph{r}

The model admits Old English *þǣr* ‘there’ and *hwǣr* ‘where’ from
source-supported short-*a* antecedents. Their quantity and the date of the
lengthening remain qualified: the forms do not establish a Proto-Germanic
date, and they do not determine the order of
[SC015 PNWGmcILowering](#rule-PNWGmcILowering).

### \CAPRRuleHeading{SC112. Stressed monosyllabic lengthening before inherited final \emph{r}}{PNWGmcMonosyllabicFinalRLengthening} {#rule-PNWGmcMonosyllabicFinalRLengthening}

```foma
define PNWGmcMonosyllabicFinalRLengthening MonosyllableRewrite(
    [{*á}:{*ā} | {*é}:{*ē} | {*í}:{*ī} | {*ó}:{*ō} | {*ú}:{*ū}],
    EnglishStarConsonant*, {*r}
);
```

The early working placement preserves inherited final \emph{r} before
rhotacism, so secondary \emph{r} does not trigger the rule. The guard also
excludes disyllabic forms. This is a general formalization of the two
admitted witnesses, not a lexical exception list or a claim of strict
relative chronology against
[SC015 PNWGmcILowering](#rule-PNWGmcILowering) or
[SC024 PNWGmcLongELowering](#rule-PNWGmcLongELowering).

Hill's comparison of monosyllabic local with longer directional
forms supplies a broader phonological argument than the two selected
adverbs alone; the pan-Germanic extension additionally involves his
Scandinavian levelling analysis. Ringe and Taylor allow deictic stress
or reanalysis involving *hēr* 'here'. The long adverbs therefore
motivate the working generalization without uniquely deciding its
cause or date [@Hill2017, pp. 142--148;
@RingeTaylor2014, p. 65; @Stiles2013, pp. 15--16].

The short neuter *dor* 'door', compared with OS *dor* and OHG *tor*,
is distinct from feminine *duru* 'door'; the selected direct cell
must not be replaced by the latter paradigm
[@Fulk2018, pp. 56--57, §4.3; @RingeTaylor2014, p. 385].
In the controlled early-apocope experiment, placing this unchanged
rule before [SC047 OEHeavySyllableNasalApocope](#rule-OEHeavySyllableNasalApocope)
makes it see still-suffixed \emph{*dorą}. No lengthening occurs,
and subsequent loss gives short *dor*. The same two there/where
applications survive, while z has not yet supplied secondary r.
This establishes a viable executable prerequisite for that candidate,
not a newly proved historical edge. The production order is unchanged.

## Raising of final unstressed long \emph{*ō}

### Historical discussion

Final unstressed oral bimoric \emph{*ō} became short \emph{*u} in Northwest
Germanic. The qualification matters: oral \emph{*ō}, nasalized \emph{*ǭ}
and trimoric \emph{*ô} were not interchangeable endings. Ringe and Taylor
distinguish the first two developments explicitly; Fulk also distinguishes
the quantities when reconstructing the endings [@RingeTaylor2014,
pp. 15--16, 58--60; @Fulk2018, pp. 82--86, 155--156].

The nominative singular \emph{*wullō} 'wool' and accusative singular
\emph{*wullǭ} are independently reconstructed by Ringe. Their distinct
endings must survive the comparison even when a later paradigm levels
the root vowel [@Ringe2017, pp. 242--243]. Likewise, an oral vowel
followed by \emph{*z} was not yet word-final. These distinctions explain
both the scope of raising and its interaction with later loss.

### \CAPRRuleHeading{SC019. Raising of final unstressed long \emph{*ō}}{PNWGmcFinalLongORaising} {#rule-PNWGmcFinalLongORaising}

```foma
define PNWGmcFinalLongORaising Ctx([
    [
    {*ō} -> {*u} || EnglishStarVocalic OEAnyConsonant+ _ .#.
]
]);
```

The preceding vowel and consonants select a polysyllabic input. The
distinct stressed-monosyllable development is retained separately in
[SC018 PNWGmcStressedMonosyllableORaising](#rule-PNWGmcStressedMonosyllableORaising);
it is not absorbed into this unstressed ending law.

#### Lowering before raising: the preferred account

Fulk argues that *scolu* 'troop, shoal', from \emph{*skulō}, requires
lowering of the root before final \emph{*ō} became \emph{*u}. If raising
had already removed the non-high conditioner, an unchanged nominative
would retain root \emph{*u} [@Fulk2018, p. 56]. CAPR provisionally follows
this order:
[SC017 PNWGmcULowering](#rule-PNWGmcULowering), then final oral raising.
It regularly gives the low roots of *nosu* 'nose', *sċofl* 'shovel' and
*sorg* 'sorrow', rather than requiring a later root-vowel generalization
for each selected form.

This is an argument from explanatory economy, not from the number of
matching outputs. Fulk supplies the direct *scolu* argument; the comparison
of its explanatory costs with the other selected paradigms is CAPR's
assessment. The witnesses are not equally independent. *Nosu* already
depends on an earlier remodeled zero-grade stem beside the comparative
\emph{*nasō-}; it is not an untouched inherited nominative
[@Kroonen2013, p. 383; @Campbell1959, p. 43, §115]. For *sċofl* 'shovel', Luick
also infers an earlier high-root doublet, \emph{*scufel}, beside
*scofel* 'shovel'; that inference makes an alternating paradigm credible
but does not establish its direction of levelling [@Luick1914,
pp. 105--106, §78]. The comparative formations of shovel and sorrow
support the selected short-vowel stems, not a directly attested early
English levelling operation [@Orel2003, p. 347; @Kroonen2013, p. 493].
The preferred sequence avoids those additional operations, but it does
not thereby explain every retained high vowel.

#### Raising before lowering: a coherent alternative

Stiles expressly places final \emph{*ō} raising before a-umlaut of
\emph{*u} [@Stiles2012, p. 45]. Ringe and Taylor explain how *wull*
'wool' and *lufu* 'love' could preserve a nominative root \emph{*u} by
generalizing it through a paradigm whose other cells had lowered
\emph{*o}; they also leave open genuine exceptions [@RingeTaylor2014,
p. 32]. With the nasal accusative correctly recognized, the alternative
has the following regular consequences. The table gives reconstructed
sound-law predictions, not unattested forms promoted to attestations.

| Paradigm | Lowering before raising | Raising before lowering |
| --- | --- | --- |
| Wool: nominative / accusative | \emph{*woll} / \emph{*wolle} | \emph{*wull} / \emph{*wolle} |
| Love: nominative / accusative | \emph{*lofu} / \emph{*lofe} | \emph{*lufu} / \emph{*lofe} |
| Shoal: nominative / accusative | \emph{*sċolu} / \emph{*sċole} | \emph{*sċulu} / \emph{*sċole} |

The inherited ending opposition follows Ringe's reconstructed paradigm
and the independently described ō-stem inflections; it is not a special
ending invented to rescue wool [@Ringe2017, pp. 242--243;
@Fulk2018, pp. 154--156]. Under earlier raising, nominative-to-oblique
generalization can account for attested *wull* and *lufu/lufe* 'love'.
Conversely, generalization of the lowered oblique root can account for
*scolu* without replacing its nominative ending. The same possibility
exists for nose, shovel and sorrow. Neither particular direction is
directly witnessed in the reconstructed early English paradigms.

There is independent evidence that levelling occurred: Ringe and Taylor
discuss early *Holtijaz* and the daughter and ox paradigms, while Stiles
distinguishes conditioned Runic forms from analogical generalizations
[@RingeTaylor2014, pp. 33--34; @Stiles2012, pp. 47--48]. That establishes
the mechanism's credibility, not its occurrence in every inconvenient
lexeme. Continental *skola* is not an untouched nominative control
either: Fulk describes accusative-ending generalization into the
nominative in Old Saxon and Old High German [@Fulk2018, pp. 154--155].
Thus his *scolu* argument is strong only conditional on the inherited
nominative root not having been remodeled. It does not refute Ringe
and Taylor's phonologically coherent wool account.

There is a further lexical caution: Fulk elsewhere calls *scolu* 'host'
a loan from Latin *schola* 'school', whereas his chronology argument
expressly starts from inherited \emph{*skulō} [@Fulk2018, pp. 47, n. 1,
56]. These analyses cannot silently supply independent confirmation of
one another. The comparison here evaluates his inherited analysis.

The balance nevertheless favors retaining lowering first as a working
account: several independently selected low-root forms follow without
additional, individually unproved levelling. Wool and love remain its
real explanatory cost. Ringe and Taylor's alternative is plausible but
unproved, not a demonstrated error. Analogy belongs to the separately
argued history of a paradigm, not to the exceptionless sound laws.

#### What the Runic evidence dates

Fulk cites *horna* 'horn' on the Gallehus horn, about 400, for lowering
and *waritu* 'I write' on the Järsberg stone, about 450, for final oral
raising [@Fulk2018, pp. 56, 82]. These are separate positive chronological
bounds. An occurrence of raising around 450 does not establish that it
began after 400. Nor does a written final *o* in another inflection
establish retention of oral bimoric \emph{*ō}: nasalization, quantity
and a following consonant must first be identified. Stiles's treatment
of the Runic distribution also requires distinguishing conditioned
realization, phonemicization and analogical extension [@Stiles2012,
pp. 47--48, 54--60]. No new general revaluation law follows from those
distinctions.

Fulk's note cites Ringe and Taylor on lowering and final \emph{*-az}
loss, not as an explicit rebuttal of their wool explanation
[@Fulk2018, p. 57, n. 1; @RingeTaylor2014, pp. 27--34]. Stiles predates
their book. Luick discusses alternation and rejects a proposed labial
protection law using regular low-root counterexamples; Campbell and
Bülbring list retained-high-vowel cases [@Luick1914, pp. 104--106,
§§77--79; @Campbell1959, p. 43, §115; @Bulbring1902, pp. 45--46,
§116]. None of these checked passages supplies our exact comparative
economy argument. No specific later criticism or defence was verified
in the bounded literature search; this is not a claim of novelty or
of its absence from all scholarship. The Campbell and Bülbring passages
remain text-checked rather than newly certified against original images.

#### Final consonants and later ending reduction

In \emph{*rástōz} 'rest', \emph{*z} protects oral \emph{*ō} from this
raising. After [SC020 EAFFinalZDeletion](#rule-EAFFinalZDeletion), the
newly final long vowel can undergo
[SC042 PWGmcSurvivingBimoricOUnrounding](#rule-PWGmcSurvivingBimoricOUnrounding)
and later fronting and shortening, yielding *ræste* 'rest'.
Moving raising after final consonant loss wrongly exposes that vowel
and gives \emph{*rast} instead. This relation is retained separately;
qualifying the lowering/raising comparison does not weaken it.

Nasal \emph{*ǭ} does not raise here. Its later reduction yields the
accusative ending in \emph{*wolle}; the current serialization carries
the nasal symbol to that reduction rather than claiming that nasality
historically lasted until then. The genitive alternatives must also
remain distinct: Ringe and Taylor reconstruct bimoric \emph{*-ōz},
where Fulk argues for trimoric \emph{*-ôz} [@RingeTaylor2014,
pp. 59, 299; @Fulk2018, p. 155]. The trimoric genitive's complete
pathway remains unmodeled; it is not silently replaced by a bimoric
genitive or covered by the present nasal-vowel repair.

## Resolution of a palatal juncture before final \emph{*u}

### SC127. Final \emph{*iju} hiatus formation (`FinalIju`) {#rule-FinalIju}

```foma
define FinalIju Ctx([
    {*j} -> 0 || [{*i}|{*í}] _ {*u} .#.
]);
```

In the inherited neuter direct plural ‘three’, the final oral
bimoric ending \emph{*-ō} becomes short \emph{*u}. Gothic
[þrija]{.iv lang=goth sort=thrija role=comparison_form} 'three'
supports a palatal juncture in the older form. Old Norse
[þrjú]{.iv lang=on sort=thrju role=comparison_form} 'three',
Old Saxon [thriu]{.iv lang=os sort=thriu role=comparison_form}
'three', and Old High German [driu]{.iv lang=ohg sort=driu role=comparison_form}
'three' constrain the later nucleus. Ringe and Taylor reconstruct
Proto-Germanic \emph{*þrijō} and a Northwest Germanic outcome
\emph{*þriu}, while leaving the glide optional in their West Germanic
paradigm. Hogg starts from a sequence of vowels in hiatus following
shortening and raising; his account does not require a separate
phonemic stage with an independently datable palatal consonant
[@RingeTaylor2014, pp. 30--31, 121, 174--175;
@HoggGrammar2011, p. 58, §3.19].

The rule resolves the palatal juncture after
[SC019 PNWGmcFinalLongORaising](#rule-PNWGmcFinalLongORaising)
and supplies a split sequence for
[SC126 LabJoin](#rule-LabJoin).
That order distinguishes the model's formation and incorporation
outputs. It does not show that the articulatory loss of the glide
occurred in a separate historical period from the development of the
ending. A medial \emph{*iju} followed by a consonant and a final
\emph{*ija} do not meet the condition. In particular
[SC009 PWGmcIjContraction](#rule-PWGmcIjContraction)
has a different ending and a preconsonantal sequence.

The West Saxon Gospel reads *nu synt þreo ger* 'it is now three
years'. The corresponding Lindisfarne form has a high first
element. The governing noun secures the neuter cell independently
of these spellings. Neither that direct plural nor the comparative
ending licenses a general law for the distinct masculine, the
later renewed feminine or the genitive
[@Skeat1874, pp. 138--139, Luke 13:7;
@Campbell1959, pp. 46--47, 283;
@RingeTaylor2014, pp. 24, 121].

\newpage

# Chapter 3. From Proto-West Germanic to Anglo-Frisian


## Historical interval

This chapter covers the sound changes that occurred after the Proto-West Germanic
period and before, or during the emergence of, the specifically English line. The
starting reconstruction is Proto-West Germanic; the end point is the
Anglo-Frisian ancestor required by the model's historical tree. Its existence
and the identification of its innovations are separate questions. Its inventory
must be reconstructed from conditioned laws and daughter chronologies, not
from the traditional subgroup label alone.

The opening still includes the West Germanic apocope and gemination
sequence. In Model A, final z-loss exposes oral apocope, and both low-vowel
losses precede gemination. The following comparison explains why B2 places
nasal loss after gemination; the chapter boundary itself supplies no dating
evidence.

## A necessary terminological caution

The title of this chapter uses "Anglo-Frisian" as an organizing historical
concept. That choice requires an explicit qualification.

The scholarly literature uses several overlapping terms for this developmental
period:

* North Sea Germanic and Ingvaeonic: labels used by some scholars for a
  proposed subgroup comprising Old English, Old Frisian, and Old Saxon (or more
  narrowly, Old English and Old Frisian only). The innovations associated with
  this label — especially the nasal spirant changes and certain vowel
  developments — are sometimes described as diffusion rather than shared
  inheritance [@Bremmer2009, pp. 24–27, 126–128].
* Anglo-Frisian: a label used specifically for the Old English / Old Frisian
  branch, or for innovations shared between the two languages. Its use presupposes
  a tighter relationship between English and Frisian than between either and
  Old Saxon.
* Proto-Anglo-Frisian (PAF): the strongest interpretation, positing a discrete
  reconstructed common ancestor for Old English and Old Frisian specifically.
  This is the position of Ringe and Taylor, who reconstruct a PAF stage between
  Proto-West Germanic and Proto-Old-English [@RingeTaylor2014, pp. 54--68].

CAPR requires a discrete Anglo-Frisian ancestral node. This does not guarantee
that every traditionally associated innovation is inherited from it, or exclusive
to English and Frisian. A broader innovation can already be present in its
input; similar daughter outcomes can also result from independent events.
Authors' diffusion interpretations remain accurately attributed, but they
cannot resolve an incompatible chronology within CAPR's ordered tree
[@Versloot2017, pp. 302--319; @Bremmer2008, pp. 284, 292--293].

## A worked historical tree test

If a supposed shared innovation obligatorily follows a daughter-only change
in Frisian which English never underwent, it cannot occupy the common stem
under those premises. Either the ordering or scope premise must change,
the innovation happened independently, or the apparently identical events
are historically different. The required ancestor is not removed.

Campbell reconstructs Frisian au contraction before ordinary fronting;
Goblirsch instead proposes a shared diphthong followed by Frisian stress shift
and contraction [@Campbell1939, pp. 91, 104; @Goblirsch1991, pp. 17, 20--21].
The daughter-only event is a predecessor in the first account and a follower
in the second. The second is compatible with sharing, but does not attest
the reconstructed Frisian intermediate. Surface agreement, compatibility
with inheritance, compelled parallelism under premises, and unresolved history
must therefore remain distinct judgments.

## The working account and why it is used

The English reconstruction adopted as a working scaffold is the conventional
account developed by Campbell and critically refined by Ringe and Taylor.
It distinguishes inherited long vowels from the long vowels produced by
diphthong contraction, and it treats fronting, breaking, restoration and
mutation as conditioned phonological developments. That scaffold is useful
because it specifies contrasting inputs and intermediate states, not because
one author's authority decides the history
[@Campbell1959, pp. 52–53, 60–72; @RingeTaylor2014, pp. 170–173, 215–237].

The comparative specialists test particular load-bearing premises.
Campbell's argument about English and Frisian fronting, Versloot's runic
interpretations and Goblirsch's proposed lost Frisian diphthong do not form
one automatically compatible package
[@Campbell1939, pp. 90–91, 104; @Versloot2017, pp. 295–297, 318;
@Goblirsch1991, pp. 17–21]. Where an alternative changes the inherited
inventory or the identity of an event, it must be evaluated as that
alternative, not inserted into the conventional chain without its premises.

CAPR implements regular sound laws. Prosodic and phonological conditions
may distinguish environments, but lexical diffusion, grammatical categories
and individually selected exceptions cannot repair a contradiction.
Paradigm remodeling and borrowing may affect which historical form a
lexical entry represents; they are not thereby conditions on a sound law.
This methodological choice is distinct from faithfully reporting an author's
different theoretical account.

Barrack's West Saxon cascade supplies a formal generative restatement of
parts of this interval. He states the Ingvaeonic nasal-spirant development
as rule 121, locating it in the Old English/Old Frisian area with Old Saxon
retaining free variation, with \emph{ōþer} 'other' among his witnesses
[@Barrack1975, p. 44]; the fronting-and-rounding complex appears as rules
130a--c [@Barrack1975, pp. 47--48]; and a loss of \emph{*i} after \emph{*w}
is marked "apparently Anglo-Frisian" as rule 406 [@Barrack1975, p. 104].
Two cautions from the Barrack dossier apply throughout. First, his changes
are modelled as windows of free variation with overlapping phases — his
worked example is precisely the retraction/breaking overlap of rules
143a--b yielding attested \emph{æll}/\emph{all}/\emph{eall} variation
[@Barrack1975, pp. 21--23, 53--54] — so his rule boundaries do not map
one-to-one onto CAPR's categorical laws. Second, his orderings are formal,
not chronological [@Barrack1975, p. 34], and cannot by themselves settle the
stem-versus-daughter placement questions this chapter has just outlined.

## Long vowels, diphthongs and the ancestral inventory

The inherited-long contrast is central. On the conventional reconstruction,
inherited oral long \emph{*ā} has already acquired a front quality when
English stressed \emph{*ai} completes its development to a new back
\emph{*ā}. Otherwise the new vowel should share the inherited vowel's
fronting. Ringe and Taylor formulate this as a relation between temporal
milestones: inherited-long fronting must be well under way before
contraction completes. They allow overlap; a serial implementation is not
proof that the changes occupied disjoint periods
[@Campbell1939, p. 90; @RingeTaylor2014, p. 170].

The inherited vowel itself is disputed. Fulk's retained-front reconstruction
does not require precisely the same earlier backing and re-fronting as
Ringe and Taylor's account. That is a disagreement about the input
inventory, not a small adjustment to the position of an otherwise identical
rule [@Fulk2018, pp. 60–61; @RingeTaylor2014, pp. 10–13].
Nielsen also proposes a different causal relation between contraction and
long-vowel restructuring, allowing co-occurrence rather than imposing the
conventional strict sequence [@Nielsen2001, pp. 514–516, 521].

Luick's proposed fronted-ai path is a further alternative, not an observed
intermediate series. His conjecture is \emph{*æe > *æə > *æa > *ā};
the middle offglide is schwa. Campbell rejects that explanation, but the
rejection is not an independent observation that such a phonetic path is
impossible [@Luick1914, pp. 132–133; @Campbell1939, p. 90, n. 3].
The inherited-long and secondary-long histories must consequently remain
separate even where later mutation makes their final vowels converge.

Nasal environments require another distinction. Nasalization, loss of a
nasal with compensatory lengthening, rounding and eventual merger are not
one event. The nasalized input can escape an oral-fronting law before its
later rounded outcome is established. A shared final vowel therefore does
not place every substep at the same ancestral node
[@Bremmer2009, pp. 24–27; @RingeTaylor2014, pp. 142–146].

The following table specifies the relevant inventory questions at a
conservative ancestral cut. It is a working reconstruction, not a newly
adjudicated full phoneme inventory. Earlier West Germanic developments can
be inherited at this cut without being exclusively Anglo-Frisian innovations.

| Input class | Conservative working ancestral state | English daughter consequence | Remaining premise |
|---|---|---|---|
| Inherited oral long vowel | Front long vowel under the conventional account | Subsequent dialectal and palatal treatment | Earlier back versus retained-front input |
| Nasal long vowel | Distinguished from the oral long vowel | Rounding and merger must be dated separately | Which nasal substeps precede the cut |
| Stressed ai | Retained diphthong before completed English contraction | Secondary back long vowel, eligible for later mutation | Runic interpretation and any limited ancestral onset |
| Ordinary short non-nasal a | Unfronted at this conservative cut | Ordinary English fronting | Daughter contraction before fronting |
| Inherited au | Not identified with completed English or Frisian outcome | English front element and later offglide development | Identity with ordinary short fronting |
| Supported inherited Vww classes | Adopted West Germanic a/e/i-ww reanalysis; separate homorganic uww quantity | Later English diphthong realization, not inherited English surface vowels | Qualified long-u shadow account; j-created classes remain separate |
| Velars and palatal tendencies | No blanket completed assibilation is stipulated | Class-specific daughter histories | Articulation, cutoff and merger are distinct |

The evidence underlying these qualifications is component-specific
[@RingeTaylor2014, pp. 41–42, 65–66, 170–173;
@Versloot2017, pp. 295–297, 318; @Laker2007, pp. 167–184].
The table does not assign inherited-short fronting to the stem merely
because the node is called Anglo-Frisian.

The inherited-glide component is now implemented rather than left as a
possible future decomposition.
[SC031 OEWWSimplification](#rule-OEWWSimplification) belongs to the earlier
West Germanic account discussed in Chapter 2: short nonhomorganic
\emph{*Vww} gives \emph{*Vuw}, with retained consonantal \emph{*w};
homorganic \emph{*uww} separately gives long \emph{*ūw}.
The latter follows Ringe and Taylor's preferred but qualified shadow
analysis. These earlier products can be inherited at the Anglo-Frisian
node without placing the later English long diphthongs there.
The selected sentence context for early apocope is independent of the
segmental reconstruction and of lexical accent
[@RingeTaylor2014, pp. 41--42, 55, 57--58, 65--66, 171--175;
@Fulk2018, p. 117].

## Weak paradigms after early apocope {#weak-n-paradigms-after-apocope}

Early apocope exposes a class-wide question which a nominative citation
form alone cannot answer. Ringe reconstructs feminine \emph{*tungōniz}
'tongues' for the nominative plural, with the same ending in the genitive
singular, beside accusative singular \emph{*tungōnų}, dative singular
\emph{*tungōni} and dative plural \emph{*tungōmaz}
[@Ringe2017, pp. 312--313]. After loss of final \emph{*i} and \emph{*z},
the resulting final \emph{*n} is secondary. It must not be consumed as
though it were the old nominative nasal lost in
[SC023 PNWGmcNStemNLoss](#rule-PNWGmcNStemNLoss). The survival of a
secondary nasal and the subsequent vowel outcome are separate questions.

The daughter paradigms disagree in ways that prevent simply reading
Old English \emph{-an} back into every inherited cell. Ringe and Taylor
give the following contrasts [@RingeTaylor2014, pp. 117--118, 163--164].

| Cell | Old English | Old Frisian | Old Saxon | Old High German |
|---|---|---|---|---|
| Masculine nominative singular | *nama* 'name' | *noma* | *namo* | *namo* |
| Masculine accusative singular | *naman* | *noma* | *namon*, *-an* | *namon*, *-un* |
| Feminine nominative singular | *tunge* 'tongue' | *tunge* | *tunga* | *zunga* |
| Feminine accusative singular | *tungan* | *tunga* | *tungun* | *zungūn* |
| Feminine nominative–accusative plural | *tungan* | *tunga* | *tungun* | *zungūn* |
| Feminine dative plural | *tungum* | *tungum* | *tungon* | *zungōm* |

The Old English masculine *nama : naman* paradigm is not an inherited
Proto-Germanic masculine paradigm: Ringe's earlier 'name' paradigm is
neuter, \emph{*namô : *naminiz : *namini}. Its gender history must be
distinguished from the genuinely inherited masculine \emph{*gumô}
'man' class [@Ringe2017, pp. 312--313; @RingeTaylor2014, p. 117].
Likewise, Northumbrian *foldu* and *eorðu* 'earth' are accusative-singular
relics, not nominatives or evidence that every weak cell ended in
\emph{-u} [@RingeTaylor2014, p. 164;
@HoggGrammar2011, pp. 65, 298--299, §§3.34, 7.98].

Three accounts remain distinguishable. First, inherited
\emph{*-ōn > *-ūn}, followed by redistribution of masculine
\emph{*-an}, can explain the northern feminine endings; the relics
then preserve part of the unlevelled development. Second, the same
raising account can start with an earlier replacement of masculine
genitive–dative \emph{*-ini} by \emph{*-ani}, changing the basis for
generalization. Third, northern \emph{*-ōn > -an} can be regular, with
feminine endings subsequently spreading into the other genders.
Ringe and Taylor explicitly leave the complete solution open
[@RingeTaylor2014, p. 164]. Fulk's raising discussion and Hogg's
account connect the accusatives and dative plurals with conditioned
raising; Fulk describes northern masculine conformity in the feminine,
without declaring the competing reconstructions settled
[@Fulk2018, pp. 88--90, 171--172, §§5.5--5.6, 7.32--7.33;
@HoggGrammar2011, pp. 64--65, §§3.32--3.34].

The northern relics constrain raising before the later loss of final
\emph{*n}, not the date of the old loss in
[SC023 PNWGmcNStemNLoss](#rule-PNWGmcNStemNLoss). Hogg identifies
*foldu* 'earth' in Cædmon's Hymn and *eorðu* 'earth' in the Leiden Riddle as early
Northumbrian accusatives; the same texts also retain final \emph{-n}
[@HoggGrammar2011, pp. 298--299, §§7.98--7.100].
Their \emph{-u} supports a raising history, but does not choose the
quantity and nasalization history of the secondary-nasal plural.

CAPR adopts the third, regular northern ending history for the selected
Flask nominative plural, while retaining the other accounts as
historical alternatives. Hill argues specifically for common West
Germanic raising before tautosyllabic \emph{n}, with redistribution
in English and Frisian; his later North Germanic raising is a separate
development [@Hill2010, pp. 433--443]. The northern following-\emph{u}
accusatives do not independently date raising in every newly final
\emph{*-ōn} cell.

The adopted derivation retains \emph{*ō} in nominative plural
\emph{*fláskōniz} and dative singular \emph{*fláskōni}. Old n-loss
precedes apocope, so the newly exposed final nasal survives. Root
fronting and restoration give \emph{*flæskōn > *flaskōn};
[SC069 OEEarlyOShortening](#rule-OEEarlyOShortening) now applies before
\emph{m} and nonfinal \emph{n}, not before final \emph{n}. The long
vowel therefore survives unstressed fronting and follows the existing
late route, \emph{*flaskōn > *flaskon > *flaskan}, under
[SC071 OELateOShortening](#rule-OELateOShortening) and
[SC100 OEFinalUnstressedOLowering](#rule-OEFinalUnstressedOLowering).
Both attested cells give *flascan* through normal entry; the nominative
plural is selected, not an identically spelled singular substituted
for it [@Hecht1900, C p. 141, line 27; p. 142, lines 2--4].
The parallel plural gives *tungan*, while inherited nominative
singular \emph{*túngōn} still gives *tunge*.

Campbell and Hogg support late shortening of retained long vowels;
Stausland Johnsen supplies the late medial/final split
[@Campbell1959, pp. 147--148, §355;
@HoggGrammar2011, pp. 227--228, §§6.27--6.28;
@StauslandJohnsen2015, pp. 28--31]. His corpus test concerns West
Saxon class-II verbs, not a separately demonstrated history of every
noun ending [@StauslandJohnsen2015, p. 36]. Retention of \emph{*ō}
in these secondary-final-n cells is the adopted synthesis of these
analyses and Ringe and Taylor's third account, not a new inference
from output agreement alone.

Earlier experiments distinguished other possible mechanisms. If inherited \emph{*ō}
remains before the retained nasal, it can feed
[SC046 OEARestoration](#rule-OEARestoration). If it then shortens only
after [SC048 OESecondaryNasalization](#rule-OESecondaryNasalization),
the newly short vowel can still front under
[SC070 OEUnstressedFrontingEarly](#rule-OEUnstressedFrontingEarly),
giving predicted \emph{-en}. Earlier shortening before nasalization,
or an independently justified earlier unrounding, offers a different
route to \emph{-an}. Both routes derive *flascan* 'flasks' and
*tungan* from the full inherited inputs through an experimental
normal-entry relation admitting the independently reconstructed weak
endings. A conditional ashes plural gives *ascan* 'ashes'; it is not
an additional case-secure textual witness. Protecting the secondary
nasal without either vowel change under the former unrestricted early shortening instead gave predicted
[flascen]{.pred}, [tungen]{.pred} and [ascen]{.pred}.
These are alternative histories to evaluate against the entire
paradigm, not grammatical conditions on a sound law. They differ before
another vowel: early shortening of accusative \emph{*tungōnų} feeds
syncope and gives predicted [tungn]{.pred}, whereas final-only unrounding
leaves predicted [tungunu]{.pred}. Neither result completes the raising
and ending history. In particular,
the inherited dative-plural route must also account for attested
*tungum*, rather than predicted [tungem]{.pred}. The adopted admission and late-final-n route remove the input-coverage
and selected-plural obstacles, not these accusative and pre-\emph{m}
raising problems. They do not purport to regularize the whole paradigm.

### The genitive plural is a separate test

The genitive plural does not have the nominative plural's
\emph{*-ōniz}. Ringe's inherited feminine *tunge* 'tongue' class has
the stem \emph{*tungōn-}, whereas inherited masculine *guma* 'man'
has \emph{*guman-}; both take a nasal trimoric genitive-plural final
[@Ringe2017, pp. 312--313]. After denasalization, Ringe and Taylor
give \emph{*tungōnō} beside masculine \emph{*gumanō}.
They explicitly explain the feminine genitive's stem syllable by
levelling from the masculine [@RingeTaylor2014, pp. 59, 153--154].
The contextual *flascena* 'flasks', with parallel *flaxena*, in
Gregory's *Dialogues* is therefore a useful independent cell, not a
genitive-singular substitute for the nominative [@Hecht1900, p. 141,
lines 28--29].

The comparison distinguishes the medial stem vowel from the final
vowel's quantity. Quantity-preserving diagnostic histories give
feminine [flascona]{.pred} and [tungona]{.pred}, but masculine-source
*flascena* 'flasks' and *tungena* 'tongues', alongside masculine
*gumena* 'men'. These are named-boundary diagnostics: the full
inherited nasal-trimoric forms are not admitted by the normal input
relation. More importantly, the apparent masculine-source success
depends on the diagnostic carrier escaping ordinary syncope's
immediately following-vowel class. Recognizing that carrier instead
gives predicted [flascna]{.pred}, *tungna* 'tongues' and
[gumna]{.pred}, without changing any selected-corpus output.
The expected medial e cannot therefore be credited to a completed
regular inherited derivation simply because the first replay fits.

This distinction agrees with the need to examine the ending's history
in layers. Ringe and Taylor cite early West Saxon *tungna* 'tongues'
and poetic syncopated forms, then restored \emph{-ana} and its later
development to \emph{-ena} [@RingeTaylor2014, pp. 153--154].
Campbell places \emph{-ena} beside older \emph{-ana} in a wider
medial-vowel process [@Campbell1959, pp. 158--159, §385].
Supplying restored \emph{-ana} before syncope still loses its vowel;
supplying it after syncope gives *flascena* 'flasks', *tungena*
'tongues' and *gumena* 'men' in the downstream experiment.
That result explicitly presupposes morphological restoration.
It does not date the later vowel process, justify a new transponent,
or prove that the nominative's root vowel was levelled. The cell
supports a class-wide ending comparison while leaving the separate
root and consonant histories open.

Root-vowel levelling is a further, not identical, issue. Campbell and
Luick derive singular *flasce* 'flask' from the oblique or plural
root, as with *asce* 'ash' beside *ascan*
[@Campbell1959, p. 61, §158; @Luick1914, pp. 152--153, §161].
Wright and Wright instead motivate a retention formulation before
an originally back vowel, including \emph{*sk} and \emph{*st}
[@Wright1908, pp. 37--38, §57]. Their account does not independently
establish a narrow \emph{*sk}-only condition or date the following-vowel
clause of [SC051 OESkPalatalization](#rule-OESkPalatalization) before
final \emph{*ā}-fronting. Versloot motivates comparing restricted
fronting, but not that particular combination of conditions
[@Versloot2025, pp. 122--124]. The lexeme discussion therefore compares
regular alternatives with the explicit levelling account, without
treating either the existing output or the formation label as proof.
CAPR declines to adopt retention; the historical possibility remains
open. The working singular account is root-vowel extension from the
inflected paradigm, as explained under
[SC043 EAFBrightening](#rule-EAFBrightening). That decision does not
settle which ending history produced the plural.

## Alternative cuts and their tree consequences

A more expansive common-stem reconstruction is possible only with different
premises. In Luick's account, participation of the diphthong nucleus in
fronting can coexist with a conjectured later Frisian development.
In Goblirsch's account, a common fronted au diphthong precedes Frisian
stress shift and contraction. Both require historical intermediates whose
existence must be argued, not obtained from the name of the subgroup
[@Luick1914, pp. 130–133; @Goblirsch1991, pp. 17, 20–21].

| Proposed common-stem content | Required premise | Conditional consequence |
|---|---|---|
| Inherited-long restructuring, but retained ai and short a | Completed English contraction is later | Compatible conservative cut |
| Ordinary short fronting | Its secure predecessors can also occur before the split | Excluded if daughter-only English contraction obligatorily precedes it |
| Shared fronted-au development | Frisian stress shift/contraction follows that development | Compatible in Goblirsch's account, not proof of inheritance |
| Shared consonantal palatalization | Corresponding consonant classes and necessary predecessors are genuinely identical | Unresolved; apparent similarities do not settle all layers |

Campbell's English chain makes the second row especially consequential:
if completed contraction is English-only and ordinary fronting must follow
it, the latter cannot be inherited from the common stem. The corresponding
English and Frisian frontings are then parallel under those premises.
Changing a disputed premise can change that conclusion, but cannot remove
the required ancestor [@Campbell1939, pp. 90–91;
@Versloot2017, pp. 295–297, 318].

## Palatalization is not a single subgroup character

A palatal articulation can precede phonemic contrast, and the productive
cutoff of a conditioning process can precede its eventual assibilated
reflex. Fricative-g merger with j is different again. Geminate and
postnasal stops, singleton fricatives, k, h and sk must not be treated as
one dated change simply because later spellings look palatal
[@Hogg1979, pp. 100–111; @Laker2007, pp. 167–168, 175–184].

The shared-palatalization hypothesis must therefore identify which layer
is inherited. A daughter-specific predecessor can exclude a completed
component from the stem without excluding every earlier articulatory
tendency. Conversely, removing an argument against sharing establishes
compatibility, not that one common event actually occurred
[@Laker2007, pp. 175–184].
The vowel diphthongization following initial palatals is another event;
Luick explicitly distinguishes the similar Frisian and English outcomes
[@Luick1914, pp. 162–163].

The English implementation now distinguishes singleton palatal fricatives
from gg/ng stops and adopts postmutation fricative merger as a working
account [@RingeTaylor2014, pp. 203–204; @Fulk2018, pp. 130–132].
Hogg's objection remains explicit [@Hogg1979, pp. 102–111].
This daughter account does not select a complete ancestral inventory,
exclude every shared early articulatory tendency, or date stop affrication
from an eventual written reflex.

## What the runes date

An inscription dates a written object. A sound-change terminus additionally
requires the reading, etymology, linguistic affiliation and relation of the
grapheme to phonetic or phonemic structure. The interpretation of the
Caistor inscription as retaining ai and the interpretation of Frisian
retention are consequential but conditional
[@Versloot2017, pp. 295–297, 318].
Waxenberger likewise distinguishes early allophonic mutation from later
phonemicization and lacks immediate runic evidence for every short-vowel
split [@Waxenberger2019, pp. 63–74].

No one calendar date is therefore attached here to every change described
as Anglo-Frisian. The English discussion that follows starts from the
working inventory and makes its necessary daughter developments explicit.
Canonical classification, preferred reconstruction and an unresolved
component are kept distinct until individual adjudication.

## Major changes and their historical basis

### West Germanic rhotacism (SC003)

The medial change of `*z` to `*r` in environments such as [déuzaz]{.recon .iv lang=pgmc sort=deuzaz} 'deer',
[xúrdaz]{.recon .iv lang=pgmc sort=xurdaz} 'hoard', and
[líznōjaną]{.recon .iv lang=pgmc sort=liznojana} 'learn' is historically a
post-Proto-West-Germanic development. Ringe and Taylor argue that rhotacism was
not inherited from Proto-Northwest Germanic and was not uniform within West
Germanic [@RingeTaylor2014, pp. 52, 98, 102]. Crist separates this change
explicitly from the deletion of word-final `*z` and argues that rhotacism must
follow the deletion rules [@Crist2001, pp. 104--106; @Crist2002, pp. 1, 4].
Bammesberger gives the standard Old English–facing summary: `*z` yielded `*r` in
intervocalic position but was generally lost in final position
[@Bammesberger1992, p. 39].

The executable identifier `EAFRhotacism` is retained for stability, not as
independent evidence of historical stage or scope. The preceding source
discussion motivates the post-Proto-West-Germanic account; the chapter's
placement follows the adopted executable sequence.

### Word-final `*z` deletion (SC020) and the three final-`*z` developments

The loss of word-final `*z` is not one process but three historically
distinct developments, and this chapter contains two of them. The central
one, SC020, is the Proto-West Germanic loss of `*z` in unstressed syllables,
seen in forms such as [rástōz]{.recon .iv lang=pgmc sort=rastoz} 'rest
(nom.sg.)' and stated for the whole branch by Ringe and Taylor
[@RingeTaylor2014, pp. 44--45]; Crist's analysis distinguishes it both from
the earlier NWGmc changes and from the later narrower Ingvaeonic deletion
rules [@Crist2002, pp. 1, 4]. Earlier still, the consonant-stem root nouns
had generalized endingless nominatives before Proto-West Germanic (SC096,
Chapter 2). Later, and only in the north, `*z` was lost in stressed
monosyllables with compensatory lengthening (SC097, this chapter); the
southern dialects instead retained and rhotacized it. The standard handbooks
confirm the West Germanic deletion in general terms: Bammesberger gives a clean
statement that Germanic `*z` is generally lost in final position
[@Bammesberger1992, p. 39]; the three-way division refines those summaries rather
than contradicting them.

The CAPR rule for the unstressed loss is still named `EAFFinalZDeletion`,
an identifier that predates the restaging of the change to Proto-West
Germanic; the name is retained as a stable identifier pending a global
renaming pass, and the historical stage recorded in the staging metadata
takes priority over the name prefix. SC020 and rhotacism jointly account for
the fate of the remaining `*z`, but their sections are separated by
intervening executable stages. Their thematic connection does not determine
their publication positions.

### Completed English ai contraction (SC004, treated in Chapter 4)

The English outcome of stressed/root \emph{*ai} is \emph{*ā}. Versloot
distinguishes an early velar-conditioned Frisian contraction from later
non-velar treatment, with mutation and delabialization intervening
[@Versloot2017, pp. 302--309, 316]. His wave account is an author's
interpretation, not CAPR's own genealogy. CAPR now places completed English
contraction on the daughter branch, while preserving the distinct possibility
of a narrower conditioned ancestral onset
[@Campbell1939, pp. 90–91; @Versloot2017, pp. 295–297, 318].
This local decision does not select every component of the ancestral inventory.

The current [SC004 EAFAiMonophthongization](#rule-EAFAiMonophthongization)
models English contraction after
[SC101 EAFLongAFronting](#rule-EAFLongAFronting). The new ai-derived
\emph{*ā} escaped the earlier fronting of inherited oral \emph{*ā};
Campbell states that inference and Ringe and Taylor retain it
[@Campbell1959, pp. 52--53, §132; @RingeTaylor2014, pp. 169--170].
Soul provides another implementation boundary at interstress raising, not
the sole historical argument or proof of inherited contraction.

Fulk offers a materially different reconstruction. He allows fronting of the
nucleus before contraction and prefers a surviving \emph{*æi}, with
back-vowel restoration and subsequent English generalization of an unfronted
paradigmatic alternant yielding \emph{*ā}. Paradigms with consistent
\emph{*j} conditioning need not participate in that restoration
[@Fulk1998, pp. 143--145]. This is not Campbell's completed-contraction
argument in different terminology: it preserves a different intermediate
and invokes paradigmatic levelling. Ringe and Taylor's warning that
diphthong nuclei need not behave like the plain short vowel likewise
qualifies, rather than independently proves, Campbell's ordering
[@RingeTaylor2014, pp. 170--175]. CAPR retains the conventional regular
phonological scaffold; adopting Fulk's alternative would require a separate
assessment of its conditioned alternations and the evidence for levelling.

Fulk's reconstruction demonstrates that several objections to shared
Anglo-Frisian developments are not decisive under his premises, not that
those developments have been proved inherited. His final displayed sequence
is specifically Northumbrian, with qualifications for other English dialects,
and is not a complete West Saxon chronology [@Fulk1998, p. 153]. He
explicitly calls his reconstruction biased toward the Anglo-Frisian
hypothesis, finds no compelling reason for placing palatalization so early
apart from that interpretation, and states that the hypothesis is not proved
[@Fulk1998, p. 154]. Those reservations are part of his conclusion,
not objections supplied only by later critics.

The unstressed development `*ai > *ē` (in final and nonfinal syllables) is a
separate and earlier Proto-Northwest Germanic change (SC014), discussed in
Chapter 2; its corpus witnesses are the dative-singular endings of `span`
([spánnai]{.recon} 'span' > *spanne* 'span') and `meed` ([mízdai]{.recon}
'meed' > *meorde* 'meed').

### Anglo-Frisian brightening (SC043, treated in Chapter 4)

The fronting of low \emph{*a} to \emph{*æ} outside nasal environments is
traditionally called Anglo-Frisian brightening. The name does not establish
one inherited event. It executes later in the cascade than the changes of
this chapter, so its full section appears in Chapter 4; it is introduced here
because it anchors the "Anglo-Frisian" label that names this period. Campbell
gives the classical statement: "By a very early change Prim. Gmc. `a > æ` in
OE and OFris. when not followed by a nasal consonant"
[@Campbell1959, p. 52, §131].
The traditional name also appears in modern comparative treatments; it
does not independently establish a shared event [@Fulk2018, pp. 72–73].

The change is notable for what follows it: OE Breaking presupposes the fronted
input; OE a-Restoration partially undoes it in back-vowel environments. The
three-change sequence is the conventional English working account, but its
components and conditioning remain individually arguable. Versloot proposes
restricted early fronting and late e-breaking; final forms can coincide under
front-and-restore and never-front histories
[@Versloot2025, pp. 123, 125--128, 131--135].

Campbell notes that English and Frisian may not simply reflect one
undifferentiated shared prehistoric event, and Ringe and Taylor leave open
whether the wider spread of fronted outcomes happened mainly on the continent
or in Britain [@RingeTaylor2014, pp. 60--62]. CAPR's implementation treats the
stressed English component separately from the retained unstressed and
final-vowel representations.

The completed ordinary stressed component is now characterized on the
English daughter under Campbell's conventional working chain
[@Campbell1939, pp. 90--91; @Campbell1959, pp. 52--53].
Ringe and Taylor's diphthong-nucleus objection remains explicit
[@RingeTaylor2014, pp. 170--175]; earlier restricted ancestral tendencies
are not excluded. English plain-a/au process identity is distinct from
inherited stem identity, and their current serialization is retained.
The unstressed and final-vowel contributions are not assigned the same
date from this argument. This local adoption does not select the complete
ancestral inventory.

## Cascade vs. historical order in this chapter

The sections follow executable serialization so that derivations are inspectable.
That order is not an independently demonstrated total historical chronology.
The broader final-z loss, later northern loss and rhotacism are distinguished
by their actual environments [@RingeTaylor2014, pp. 44--45;
@Crist2002, pp. 1, 4].

Earlier-stage proxies remain in this editorial corridor. The cluster change
represented by [SC022 PNWGmcMnDissimilation](#rule-PNWGmcMnDissimilation)
and final-n loss represented by
[SC023 PNWGmcNStemNLoss](#rule-PNWGmcNStemNLoss) are classified as
Common Germanic/Proto-Germanic despite retained name prefixes
[@Fulk2018, p. 121; @Ringe2017, pp. 101--103].
The retired unstressed-o raising is not an active member. Book order,
computational position and historical stage must remain separate.


## West Germanic final \emph{*z}-deletion

### Historical discussion

Word-final \emph{*z} in unstressed syllables was lost in Proto-West Germanic. Ringe and Taylor state the change for the whole branch and illustrate it with the nominative plural \emph{*dagōz} > \emph{*dagō} and the consonant-stem nominative \emph{*fadurz} > \emph{*fadur}, noting that the ending is lost after consonants as well as after vowels [@RingeTaylor2014, pp. 44--45, §3.1.1]. Crist's handout formulates the same development and its Ingvaeonic sequels [@Crist2002, p. 2, §§5--6]. The change is pan-West-Germanic, not specifically Ingvaeonic: every West Germanic daughter shows the loss, and the Frienstedt comb inscription \emph{kaba} < \emph{*kambaz} 'comb' (c. 250--300 CE) supplies early epigraphic confirmation [@Fulk2018, p. 25, n. 1].

The conditioning segment is specifically the voiced sibilant \emph{*z}, never \emph{*s}: Ringe and Taylor's near-minimal pair of nominative singular \emph{*dagaz} > \emph{*dag} beside genitive singular \emph{*dagas}, which keeps its sibilant into Old English \emph{dæġes}, shows that the change reads the Verner voicing distinction [@RingeTaylor2014, p. 212, §6.1]. Where the handbooks disagree about whether a given ending had \emph{*-s} or \emph{*-z} — as for the nominative plural \emph{*-ōz} — the disagreement matters directly to whether this rule applies [@RingeTaylor2014, pp. 115--116, §4.2.1].

This is the middle of three historically distinct final-\emph{*z} developments, and Ringe and Taylor explicitly separate it from the later loss in stressed monosyllables, citing Crist's demonstration that they are two changes [@RingeTaylor2014, pp. 44--45, §3.1.1]. Earlier, the consonant-stem (root-noun) nominatives of monosyllables had already generalized endinglessness before Proto-West Germanic ([SC096 RootNounNomZLoss](#rule-RootNounNomZLoss)), so forms like \emph{*bōkz} 'book' never reach this rule with their marker intact. Later, and only in the north, \emph{*z} was lost in stressed monosyllables with compensatory lengthening ([SC097 MonosyllabicFinalZLoss](#rule-MonosyllabicFinalZLoss)); the present rule leaves stressed monosyllables untouched. Older accounts that grouped all of these under one loss of final \emph{*z}, such as Campbell's, are superseded by this three-way division [@Campbell1959, p. 166]. Barrack's cascade stands closer to the older grouping: his rules 404a--e treat rhotacism and the losses and retentions of \emph{*z}/R as one West Germanic family [@Barrack1975, pp. 101--102], with the deletion of R after a vowel as rule 404c [@Barrack1975, p. 102], and he states final \emph{*a} syncope separately as West Germanic rule 331.4b [@Barrack1975, p. 78]. His subdivision thus cuts the material differently from the three-way division adopted here; since his rule numbers are Campbell paragraph anchors and his orderings formal rather than chronological [@Barrack1975, pp. 21, 34], the difference is one of analysis, not of additional evidence against the Ringe--Taylor--Crist sequence.

At the boundary with Chapter 2's Northwest Germanic sequence, the derivation of *ræste* 'rest' shows that final \emph{*ō}-raising ([SC019 PNWGmcFinalLongORaising](#rule-PNWGmcFinalLongORaising)) must precede this rule: raising applies to \emph{*-ō} but not to \emph{*-ōz}, whose final vowel is still sheltered by the sibilant when raising runs [@RingeTaylor2014, pp. 15--16, 24]. On the later side, Ringe and Taylor order the loss of \emph{*z} before the loss of word-final bare \emph{*-a}, since \emph{*dagaz} first becomes \emph{*daga} and only then \emph{*dag} [@RingeTaylor2014, pp. 45--46, §3.1.2].

### SC020. West Germanic final \emph{*z}-deletion (`EAFFinalZDeletion`) {#rule-EAFFinalZDeletion}

```foma
define EAFFinalZDeletion Ctx([
    [{*z} -> 0 ||
    .#. ?* EnglishStarVocalic OEAnyConsonant+ [EnglishStarVocalic | {*ô}] ?* _ .#.,
    .#. OEOnset EnglishStarVocalic+ OEAnyConsonant+ _ .#.]
]);
```

The first alternative looks for two nuclei separated by one or more
consonants anywhere before edge-final \emph{*z}; the second starts at the
left edge and requires an onset, a contiguous vocalic run and a
nonempty coda before \emph{*z}. Here the onset may be empty. Neither
alternative independently scans for a stress label.

The rule deletes word-final \emph{*z} in unstressed syllables, stated through two environments. The first clause covers polysyllables, where the final syllable of these corpus forms is unstressed: this is the ordinary case, with 110 corpus derivations, such as PGmc [bárdaz]{.recon} 'beard' on its way to OE *beard* 'beard' and [rástōz]{.recon} 'rest' on its way to *ræste* 'rest'. The second clause covers post-consonantal \emph{*z} in monosyllables. By the time this rule runs, [SC096 RootNounNomZLoss](#rule-RootNounNomZLoss) has already removed the genuine root-noun nominative endings, so the only form reaching the second clause is [fríjōndz]{.recon} 'friend', contracted to monosyllabic \emph{*fríundz} by [SC009 PWGmcIjContraction](#rule-PWGmcIjContraction); its ending, like that of \emph{*fadurz}, stood in an unstressed syllable when the Proto-West Germanic change applied and so belongs here rather than to the root-noun development [@RingeTaylor2014, pp. 44--45, §3.1.1]. Stressed monosyllables ending in vowel plus \emph{*z} meet neither clause and are left for [SC097 MonosyllabicFinalZLoss](#rule-MonosyllabicFinalZLoss).

The polysyllabic environment counts trimoric vowels as nuclei as well as bimoric vowels. Ringe and Taylor's contrast between the trimoric nominative plural ending in \emph{*gebō̄z} and the bimoric genitive singular ending in \emph{*gebōz} requires loss of \emph{*z} in both, without merging their quantities: the former leads to OE *ġiefa* 'gifts', the latter to *ġiefe* 'of a gift' [@RingeTaylor2014, p. 59]. The extra trimoric symbol in the first environment represents this quantity distinction; it does not extend the rule to stressed monosyllables.

The chronology of word-final \emph{*z}-loss is unusually well delimited: *ræste* 'rest' supplies its early boundary, while later weak syllables supply its late boundary.

Before [SC019 PNWGmcFinalLongORaising](#rule-PNWGmcFinalLongORaising), PGmc [rástōz]{.recon} 'rest' yields [*rast*]{.pred} rather than expected OE *ræste* 'rest'. After [SC040 OEMedUnstressedULowering](#rule-OEMedUnstressedULowering), PGmc [bébruz]{.recon} 'beaver' yields [*befro*]{.pred} rather than expected *befer* 'beaver', PGmc [kwéðuz]{.recon} 'cud' yields [*cwedo*]{.pred} rather than expected *cwedu* 'cud', and PGmc [félθuz]{.recon} 'field' yields [*feldo*]{.pred} rather than expected *feld* 'field', alongside eight other newly failing rows. Final \emph{z}-loss therefore follows [SC019 PNWGmcFinalLongORaising](#rule-PNWGmcFinalLongORaising) and precedes [SC040 OEMedUnstressedULowering](#rule-OEMedUnstressedULowering).

The [rástōz]{.recon} 'rest' derivation fixes the local relation to [SC019 PNWGmcFinalLongORaising](#rule-PNWGmcFinalLongORaising). The distant boundary at [SC040 OEMedUnstressedULowering](#rule-OEMedUnstressedULowering) shows only that word-final \emph{*z}-loss precedes the later weak-syllable sequence; its placement within that wider interval follows the handbook chronology after final \emph{*ō}-raising.

## Final bare-\emph{a} loss

### Historical discussion

The loss of final short low vowels belongs to the erosion of Germanic final syllables, but not every part of that erosion is one event. Campbell distinguishes the early loss of vowels which had already been absolutely final in Indo-European from the later loss of protected \emph{*a}; the latter includes the endings represented by nominative \emph{*stainaz} and accusative \emph{*stainam}. His subsequent reference to final loss introduces a separate discussion of prehistoric English medial syncope, not a new Old English date for the final loss [@Campbell1959, pp. 137--138, §331, especially §331.4 and n. 4; p. 143, §341].

Ringe and Taylor reconstruct West Germanic loss of unstressed short oral \emph{*a} and nasal \emph{*ą}, word-finally or before final \emph{*z}. Fulk likewise distinguishes this loss from subsequent reductions and states that it was independent of the weight of the preceding syllable [@RingeTaylor2014, pp. 44--47, §3.1.2; @Fulk2018, p. 91, §5.6]. The conditioning is phonological and prosodic, not membership in a declension. Retention before final \emph{*s}, contrasted with loss in \emph{*-az}, is particularly important: a rule deleting a vowel before any final consonant would be too broad.

Loss of \emph{*z} before apocope is the economical West Germanic analysis, not a logical consequence of an endingless descendant. Old Norse demonstrates the possibility of the opposite order. The West Germanic survival of vowels before \emph{*s} and \emph{*r} favors the \emph{*z}-first account, while the possible Matronae-name counterexamples have uncertain linguistic affiliation and different syllabic positions [@RingeTaylor2014, p. 46]. The Frienstedt comb inscription \emph{kaba} 'comb', interpreted as \emph{kamba} and dated approximately 250--300 CE, provides a more concrete local witness: on that interpretation, \emph{*z} has gone while \emph{*a} remains. Fulk expressly cautions against extending that date to completed \emph{*z}-loss throughout West Germanic [@Fulk2018, p. 25, n. 1]. Neither observation supplies an exact universal date for apocope; the runic and Latinized evidence remains qualified [@RingeTaylor2014, p. 45, n. 4].

Loss of exposed unstressed short oral \emph{*a} could strand a glide, as in masculine nominative singulars of light ja-stems after final \emph{*z} loss. Both historical models place short oral loss before West Germanic j-gemination ([SC010 PWGmcJGemination](#rule-PWGmcJGemination)); they differ on short nasal loss. This historical distinction cannot be read off the compatibility cascade: its bare-vowel deletion fragment follows gemination and treats only the oral vowel [@RingeTaylor2014, pp. 44--47; @HoggFulk2011, pp. 20--21, §2.23].

### SC041. Loss of final bare \emph{*a} (`PWGmcFinalBareALoss`) {#rule-PWGmcFinalBareALoss}

```foma
define PWGmcFinalBareALoss Ctx([
    {*a} -> 0 || _ .#.
]);
```

This is a narrower proxy than the historical change. It deletes an unaccented, short, oral final \emph{*a}; it does not delete nasal \emph{*ą}, long \emph{*ā}, stressed \emph{*á}, or a vowel still protected by a consonant. Nasal endings have a separate executable treatment, including [SC047 OEHeavySyllableNasalApocope](#rule-OEHeavySyllableNasalApocope); that division of labor does not establish an Old English date for their historical loss.

The compatibility census contains seventy applications, all with selected inputs ending in \emph{*-az}. That agreement is a consequence of the inputs and preceding sound changes, not a grammatical condition on the rule. The inherited oblique used for *fyrhte* 'fright' is among them, so they are not simply seventy nominatives of one declension. The selected \emph{*stáinaz} gives *stān* 'stone'; an accusative discussed in the comparative literature is not silently substituted for this selected nominative. Nasal-final *horn* 'horn', the infinitive *bacan* 'bake', and consonant-protected *bannes* 'ban' do not undergo this particular operation.

[SC020 EAFFinalZDeletion](#rule-EAFFinalZDeletion) exposes the final vowel in \emph{*bárdaz} and \emph{*kámbaz}, giving the immediately pre-loss forms \emph{*bárda} and \emph{*kámba}. The live rule removes their final vowel and eventually gives *beard* 'beard' and *camb* 'comb'. Moving it before the exposing loss instead gives [bearda]{.pred example-input="*bárdaz" example-stage=PGmc example-expected=beard} and [camba]{.pred example-input="*kámbaz" example-stage=PGmc example-expected=camb}. This is feeding across a broad computational interval, not evidence that the two historical changes were adjacent.

The relationship to [SC046 OEARestoration](#rule-OEARestoration) is different. In the live order, apocope removes a potential back-vowel trigger before restoration can use it: loss therefore bleeds restoration. For *cræft* 'craft' and *dæġ* 'day', delaying loss leaves a trigger present and gives [craft]{.pred example-expected=cræft} and [dag]{.pred example-expected=dæġ}. This does not mean that restoration requires an environment created by apocope; it is the environment destroyed by apocope that matters. The source account of restoration independently requires a surviving back vowel after the relevant consonantal material [@RingeTaylor2014, pp. 189--190, §6.3.1].

The selected fright derivation imposes another, explicitly computational requirement: loss exposes final \emph{*n} for [SC064 NWGmcInStemNLoss](#rule-NWGmcInStemNLoss). That visibility dependency is not independent proof of adjacent historical dates. The later position in the compatibility reference is an implementation accommodation retained for replay. In A and B2 the operation runs before gemination, as described above. The compatibility census does not certify the earlier history of nasal endings, stranded glides, or every selected paradigm cell.

## Final Low-Vowel Loss and West Germanic Gemination: CAPR Models A and B2 {#sc047-competing-chronologies .unnumbered}

The main account follows Model A: after oral apocope, it places nasal
apocope and its glide vocalization before gemination. B2 keeps the nasal
vowel through gemination. A is the editorial organizing framework because
its single relative ordering for oral and nasal loss makes the common
account and the resulting paradigm-level obligations explicit. This is
not proof that the two vowels fell together. B2 remains an active
alternative: inherited direct neuter geminates are a stronger argument
for it than any aggregate improvement in the selected catalogue.
Neither order disposes of the evidence for analogy. The appendix and
companion derivations give the exact alternate sequence and show which
forms diagnose it.

CAPR implements two selectable historical reconstructions. Model A follows
Ringe and Taylor's early loss of both short low vowels. Model B2 follows
Dahl, Hogg and Fulk's split chronology and retains palatal conditioning
on an already geminated labial. The original split-loss implementation
with immediate labial glide vocalization is an archived computational
control, not a third historical model.

West Germanic gemination doubled a single consonant other than \emph{*r} between a short vowel and nonsyllabic \emph{*j}. In light ja-stems its application therefore depended on the fate of the vowel following the glide. The masculine nominative singular \emph{*-jaz} exposed oral \emph{*a} when final \emph{*z} fell; the masculine accusative and the neuter nominative and accusative singular had \emph{*-ją}, with short nasal \emph{*a}. A vowel in an ending such as dative \emph{*-jai} could protect the glide. When loss of a final vowel left \emph{*j} after a consonant, the glide could become syllabic; the resulting \emph{*i} no longer conditioned gemination. Later loss of high vowels after heavy syllables makes the distinction between a singleton with a final vowel and an endingless geminate particularly informative [@Fulk2018, pp. 126–130, §§6.15–6.16; @Campbell1959, pp. 229–232, §§576–582; @RingeTaylor2014, pp. 44–47; @HoggFulk2011, pp. 19–24, §§2.20–2.29].

In the early-loss reconstruction adopted by Ringe and Taylor, both short low vowels fell before gemination. The direct singular of \emph{*natją} accordingly passed through \emph{*natj} and \emph{*nati} to reconstructed \emph{*nete}. The surviving vowel of the dative allowed gemination and gives *nette* ‘with a net’, attested in the Paris Psalter at 89.10. The same contrast is expected between the reconstructed direct \emph{*bede} and attested oblique *bedde* ‘in or from a bed’; the Paris Psalter at 40.3 has both accusative *bedd* and oblique *bedde*. On this account the attested direct forms *nett* ‘net’ and *bedd* ‘bed’ continue remodelled stems, not the regular outcomes of their inherited endings. The model has the merit of using one relative ordering for both endings. That economy is purchased at the cost of a substantive claim about the prehistory of the English paradigms [@RingeTaylor2014, pp. 44–47, 173–174; @Campbell1959, pp. 229–230, §576; @BosworthToller1898, s.vv. *nett*, *bedd*].

In the reconstruction argued by Dahl and adopted by Hogg and Fulk, oral apocope preceded gemination but nasal apocope followed it. The masculine nominative \emph{*sagjaz} thus gives \emph{*sagi}, as in the early-loss reconstruction; the accusative \emph{*sagją}, however, passes through \emph{*saggją} and \emph{*saggi}. An inherited geminate accusative provides a model for remodelling the nominative of *seċġ* ‘retainer’. Hogg’s \emph{*hyle}, an earlier nominative of *hyll* ‘hill’, and Dahl’s \emph{*hyss}, an earlier accusative of *hyse* ‘young man’, are reconstructed, not observed stages. In the neuter, both direct cases of the singular retain the nasal vowel through gemination. The resulting \emph{*natti} loses final \emph{*i} after a heavy syllable, giving *nett* regularly; the analysis extends to *bedd*, *wedd* ‘pledge’ and the doubled stem of *cynn* ‘kin’, whose final nasal is subject to subsequent simplification. The split account does not require transfer from the neuter oblique stem. It does require that the short nasal vowel survive the oral vowel; Dahl leaves the geographical relation between this later loss and gemination open rather than inferring a uniform West Germanic schedule [@Dahl1938, pp. 81–86, especially p. 85; @Hogg1979Analogy, pp. 68–73; @HoggFulk2011, pp. 19–22, §2.23].

The oral-ending control *ende* ‘end’ has a heavy stem; the vocalization of \emph{*-ij} yields long \emph{*ī} before subsequent shortening and lowering. Its behaviour must not be equated with that of short \emph{*i*} in a light neuter. It is compatible with both reconstructions. Boutkan instead places gemination before both low-vowel losses. This allows doubled northern masculine nominatives without transfer; for the south he proposes that an exposed final geminate yielded a singleton and a high vowel, with the double subsequently restored in some paradigms. Gemination-first alone does not yield the southern forms: the late development, or a separate transfer involving the high-vowel endings of heavy stems, must be supported independently. Continental and Frisian evidence permits differences in the timing of final-consonant loss and vowel reduction: the retention of a vowel after the disappearance of final \emph{*z}, and the regional interpretation of Frisian runic spellings, cannot by themselves establish English nasal apocope relative to gemination [@HoggFulk2011, pp. 19–22, §§2.20–2.24; @Boutkan1995, pp. 209–213, 435–436; @Versloot2019, pp. 78–92, especially pp. 79, 86–87].

The strongest Continental challenge to a uniform split order is the singleton-plus-vowel evidence for ‘bed’. The gloss in Munich, Bayerische Staatsbibliothek, Clm 18550a, fol. 154v, line 22, reads *p&i* with an *et* ligature, edited *peti*; it glosses accusative Latin *stratum*. The gloss hand is dated to the second quarter of the ninth century. Frankish *bedi* glosses accusative Latin *culcitram* in the apparatus to Paul the Deacon, *Historia Langobardorum* V.2. The two witnesses increase confidence in the form, but they do not constitute evidence from two independent paradigms. Latin case identifies the glossing context, not necessarily a vernacular inflection separately marked in the manuscript. Doubled *betti/bette* in the Tatian tradition establishes the competing stem shape. The geographical reach, inheritance rather than remodelling of the singleton, and the independence of any further example determine the weight of this evidence. The reported *weti* cannot presently carry comparable weight without a located and checked singleton witness [@SteinmeyerSievers1882, p. 221, line 60; @Paulus1878, p. 144, line 4, apparatus p; @Kroonen2013, p. 564; @Boutkan1995, p. 201; @HoggFulk2011, pp. 19–21].

The Old English evidence establishes more about the possibility of restructuring than about its direction. The Vespasian Psalter has accusative plural *mettas* ‘foods’ and prepositional singular *from mete* ‘from food’ on the same line, Hymn 6.37 (Habakkuk 3:17). Independently an inherited i-stem, *mete* does not supply the missing light neuter ja-stem direct witness. In the relevant eligible light i-stem group, Adamczyk finds gemination in 86 per cent of plural forms and 4 per cent of singular forms. The contrast shows that restructuring was productive and that a doubled plural could coexist with a predominantly singleton singular; the figures cannot be applied to a different declension. The *Maldon* tradition supplies nominative *hyse* ‘young man’, genitive *hysses* and plurals *hyssas* and *hysas*, but its manuscript is lost and the inherited classification is uncertain. The Corpus Glossary’s *dili* ‘dill’, fol. 8v, left column, preserves the two letters the early-loss theory would lead one to look for; neither its inherited English class nor the case of the gloss is independently secured by that spelling [@Sweet1885, pp. 247, 282, 409; @Adamczyk2018, p. 150; @Hogg1979Analogy, pp. 68–73; @HoggFulk2011, §3.41; @Lindsay1921, A571].

An early-loss treatment of the neuters can appeal to the extension of an existing stem to both direct cases, rather than to separate replacements of each case in each word. In some paradigms a doubled direct plural may already have provided the appropriate bare form; otherwise transfer must posit a productive doubled stem and account for the loss or absence of the direct vowel. Obliques such as *nette*, *beddes*, *weddes* and *cynnes* establish a source of stem material. They do not date its transfer or demonstrate that it extended into the direct singular. In the split treatment of masculine ja-stems, nominative–accusative syncretism supplies a more specific motivation: the replacement can copy the entire endingless accusative. That motivation does not independently establish that the transfer ran from accusative to nominative. Neither account should treat all analogical replacements as interchangeable or infer direction merely from the resulting uniform paradigm [@Dahl1938, pp. 81–86; @Hogg1979Analogy, pp. 68–73; @HoggFulk2011, pp. 19–22, §2.23; @Adamczyk2018, pp. 148–151].

The regular reflex of a reconstructed cell need not be the surviving citation form, and even a correct citation form may belong to a different formation. The masculine *hege* ‘hedge’ belongs with the masculine \emph{*hagja-} type (compare ON *heggr* ‘bird cherry’); charter datives such as *of þām hege* establish its gender. The feminine *heċġ* ‘hedge’ belongs rather with \emph{*hagjō-}, compare OHG *heckia, heggia* and the accusative *in þā hegce*. The longer feminine ending protects the glide in both orders. The masculine oral nominative gives *hege* regularly in both: pairing that input with the feminine headword does not make its output a failure of nasal apocope [@Orel2003, p. 150; @Kroonen2013, p. 198; @BosworthToller1898, s.vv. *hege*, *hecg*, and Supplement, p. 528].

For feminine *ræst* ‘rest’, *sēo ræst* and *tō ræste* occur in the same *Boethius* passage (ch. 25, Fox 88.29–32). The latter is dative, not evidence of a genitive. The distinct inherited dative \emph{*-ōi} is reconstructed to yield West Germanic \emph{*-ē}; it never requires loss of final \emph{*z*}. The accusative in *þā ēcean ræste* (*Blickling Homilies* 101.26) is independently attested and has a long nasal ending. The active models place raising of unprotected final long \emph{*ō} before final \emph{*z}-loss: reversing that order in the archived experiments wrongly exposed bimoric \emph{*-ōz} to raising. Fulk's trimoric \emph{*-ôz} is an alternative reconstruction and is tested separately. Neither quantity depends on the relative order of short nasal loss and gemination [@Kroonen2013, p. 405; @Ringe2017, p. 225; @RingeTaylor2014, pp. 61, 299–300; @Fulk2018, pp. 155–156; @BosworthToller1898, s.v. *ræst*].

The inherited dative and instrumental plurals in \emph{*-ōmaz} and
\emph{*-ōmiz} converge in the cascade. Both lose their last vowel
and leave \emph{*-ōm}; the executable shortening and fronting give
\emph{*-em}, not the usual Old English dative plural *-um*. This
probe leaves open the respective contributions of phonology and
paradigm restructuring to the plural ending. It does not weaken
the independent contrast between the bimoric genitive and the dative
singular [@Ringe2017, p. 312; @RingeTaylor2014, pp. 57–58, 115].

The two labial stems each require a direct and a protected account. For *hīeġ* ‘hay’, A gives \emph{*hawj → hawi → hæwi}; its later umlaut and labial loss leave short /e/ plus syllabic /i/. Reading *heig* or *heg* as a variant of the resulting \emph{*hei} would require independent evidence for that pronunciation. The familiar long West Saxon nucleus plus /j/ comes from B2's geminated direct stem without transfer; protected stems reach the same nucleus in both orders. The English oblique *mid hig* (*Colloquy* 20.1) has no overt ending. Neither predicted \emph{*hīeġes} nor a case-secure protected plural has been verified. In Old High German Ringe and Taylor specifically identify *hewi* as inherited in the direct singular and *houwi* as levelled from the obliques. This supports the possibility of English transfer under A without identifying its donor or establishing its direction from English attestations alone [@Campbell1959, p. 231, §579(4); @RingeTaylor2014, pp. 53, 173, 246; @HoggGrammar2011, §§2.76, 3.18].

For *hīew* ‘appearance’, the early account produces hiatus after \emph{*w}-loss; fusion of short stressed and unstressed \emph{*i} gives the modelled \emph{*hī}, not *hīew*. B2 retains the conditioning of the doubled labial and gives *hīew* directly. In A the proposed donor is independently attested: *hwites hiewes* in the Cotton text of the *Pastoral Care*, against Hatton *hwites hiwes*, at Sweet 86–87. The witness establishes availability of the *hiew-* stem, not transfer or its date. The i-vocalism used in both models follows Ringe and Taylor’s discussion; earlier e-vocalism and a different derivational history are proposed elsewhere [@Sweet1871, pp. 86–87, 133; @Campbell1959, p. 231, §579(4); @RingeTaylor2014, pp. 53, 250, 257–261; @Orel2003, pp. 171–172; @Kroonen2013, p. 224].

*Searu* ‘device’ gives a less equivocal example of transfer. Loss of the direct ending made \emph{*w} syllabic, so that the direct stem lacked the consonantal \emph{*rw} before which the oblique broke. Attested *searwes* supplies the vowel of *searu*, without supplying its ending. Ringe and Taylor contrast *glīġ* ‘glee’ and *glīowes* ‘of glee’, but the independently located forms include genitive *gliwes* (*Maxims I* 172), dative *glige/gligge* (*Pastoral Care* 183.25), and nominative *gleo* (*Beowulf* 2105). These show competing stem shapes, not a securely paired and subsequently levelled paradigm. The two comparisons establish different amounts of evidence for stem transfer; neither is an instance of nonlabial gemination [@Campbell1959, pp. 230–232, §§579–582; @HoggGrammar1992, §5.32(4); @HoggFulk2011, pp. 22–26; @RingeTaylor2014, p. 53; @Sweet1871, p. 183].

Two shared lexical selections follow from this evidence, not from the scores. The feminine nominative \emph{*xágjō} derives the existing normalized *heġġ* ‘hedge’ directly in both orders. The attested masculine genitive *heges* ‘of a hedge’ and dative *hege* ‘to a hedge’ still require a separate account; extension of the masculine singleton nominative is possible, not demonstrated. The accusative \emph{*rástǭ} gives *ræste* ‘rest’ directly in both orders and matches the case in the *Blickling Homilies*. This does not decide whether the fronted stem of nominative *ræst* ‘rest’ spread from the oblique. Nor does oral loss require final \emph{*z} to precede the earlier raising of final long \emph{*ō*}: the two dependencies must be distinguished [@Ringe2017, pp. 225, 312; @RingeTaylor2014, §§2.1.1, 3.1.1–2].

Both model catalogues select dative *nette* ‘to a net’ and *bedde* ‘to a bed’, genitive *hīewes* ‘of hue’ (Cotton *hiewes*) and *cynnes* ‘of stock’, feminine nominative *heġġ* ‘hedge’, and accusative *ræste* ‘rest’. The inherited direct forms remain separate diagnostics; hay alone retains the direct comparison among these light neuter ja-stems without a verified protected selection. Both models preserve palatal conditioning wherever they independently create a doubled labial. Ringe and Taylor explicitly leave open the phonemic analysis of the still-palatalizing semivowel in ‘hue’; preserving a symbol during computation is not evidence that an independent \emph{*j} segment survived. Campbell and Hogg distinguish the outcomes with a surviving palatal after low-vowel sequences and a surviving labial after high-vowel sequences. Fulk disputes the consonantal-\emph{*w} starting point in cases such as ‘strew’; the attested Anglian palatal does not independently resolve its early structure or date English nasal loss [@Campbell1959, p. 46, §120.2; @HoggGrammar1992, §§3.18–3.19; @RingeTaylor2014, pp. 246–250; @Fulk2018, pp. 71–72, §4.10].

The Continental ‘bed’ forms favour early nasal loss where their singleton is inherited. They are consistent with common early loss, but cannot distinguish it from a Continental innovation; a secondary origin for the singleton would remove their force as evidence for early loss. The English neuter direct forms are more economically derived under split loss if they are inherited. The masculine geminate accusative is a prediction of that chronology, not independent evidence for it. The sources establish neither a securely inherited singleton-plus-vowel direct English neuter nor the proposed direction of neuter stem replacement. A geographical distinction remains possible but cannot simply be inferred from the mismatch between the Continental and English records. CAPR therefore keeps both accounts explicit: neither the compatibility cascade nor the scores on the shared selections settle the historical question.

## Final short nasal low-vowel apocope

### Early low-vowel loss and its nasal fragment

The nasal deletion represented here belongs with
[SC041 PWGmcFinalBareALoss](#rule-PWGmcFinalBareALoss), not with a
separately established heavy-syllable Old English apocope. Ringe and
Taylor treat oral and nasal short-final low-vowel loss together as a
West Germanic development. Their comparative evidence includes *horn*
'horn' and the vocalization of glides stranded by vowel loss. Fulk
explicitly distinguishes this weight-independent loss from later,
quantitatively conditioned high-vowel loss
[@RingeTaylor2014, pp. 44--47, §§3.1.2--3.1.3;
@Fulk2018, pp. 79--81, 91--92, §§5.2, 5.6].

Campbell's discussion of protected endings and Hogg's account of earlier
final-consonant and vowel losses provide the surrounding history
[@Campbell1959, pp. 137--140, §331;
@HoggGrammar2011, pp. 62--64, §§3.27--3.32].
Campbell's separate discussion of nasal loss before fricatives does not
date this apocope or secondary vowel nasalization
[@Campbell1959, p. 166, §403].
The later back-mutation discussion concerns a different interaction
[@Campbell1959, pp. 85--86, §§205--206;
@RingeTaylor2014, pp. 319--327, §6.9.4].

### \CAPRRuleHeading{SC047. Final short nasal low-vowel apocope}{OEHeavySyllableNasalApocope} {#rule-OEHeavySyllableNasalApocope}

```foma
define OEHeavySyllableNasalApocope Ctx([
    {*ą} -> 0 || OEAnyConsonant _ .#.
]);
```

The retained identifier contains an obsolete heavy-syllable description.
The operation has no weight restriction: both the light stem of *þæc*
'roof' and the heavy stem of *horn* undergo loss. Its consonant class
also includes the glides. That does not reconstruct their entire history:
Ringe and Taylor derive \emph{*sarwą > *saru} and
\emph{*rīkiją > *rīkī}, continued by *searu* 'device' and *rīce*
'kingdom'. Their *mettas* 'foods' beside *mete* 'food' and OHG
*beti* 'bed' support low-vowel loss and glide vocalization before
j-gemination; the familiar geminate citation forms often reflect
extension from other paradigm cells
[@RingeTaylor2014, pp. 46--47].

The long final vowel in \emph{*rīkī} matters: the source derives it
from \emph{ij}, not from a single stranded \emph{j}. Staged
nuclearization recovers this form and subsequently *rīċe*, while a
surviving medial j still conditions gemination. It does not complete
every derivation. Early \emph{*sarwą > *saru} loses the consonantal
environment for breaking; the present restoration then gives
\emph{*saru}, not *searu*. An oral-ending parallel likewise recovers
\emph{*gelu} but not the complete history of *ġeolu* 'yellow'.
The isolated direct branches are incomplete, but the history of *searu*
is not unexplained: *searwes* 'of a device' preserves the environment for breaking,
and Campbell, Hogg, and Hogg and Fulk explicitly extend its diphthong
into the direct cases. This is positive evidence for analogy, not a
repair inferred merely from a failed output. Ball and Stiles likewise
derive the broken root of *ġeolu* from w-bearing forms; the direct
\emph{*gelu} branch instead has a different regular continuation.
The model has no paradigm-transfer operation
[@Campbell1959, pp. 230--232, §§579--582;
@HoggGrammar2011, p. 92, §5.32(4);
@HoggFulk2011, pp. 22--26, §§2.27--2.33;
@BallStiles1983, pp. 15--18, §4].

The chronology itself has a published alternative. Hogg and Fulk
prefer oral nominative loss before gemination but nasal accusative
loss afterwards; their alternative, following Campbell and Dal,
loses both early and extends geminates from other cells. Boutkan also
prefers gemination before low apocope. These accounts must be compared
as histories of paradigms, not chosen by the fit of citation forms
[@HoggFulk2011, pp. 20--21, §2.23;
@Boutkan1995, pp. 209--213, 435--436].

The shared fragment deletes short final nasal \emph{*ą} after
a consonant without testing syllable weight. Both models put oral loss
before gemination; A applies nasal loss there too, whereas B2 retains
the nasal ending through gemination. In archived displacement
experiments, moving the nasal fragment alone
removes triggers visible to u-lowering and exposes final consonants
at a different point. These dependencies constrain implementation
rather than date the historical changes. The secondary final
n of *dōn* 'do' must likewise be exposed only after
[SC023 PNWGmcNStemNLoss](#rule-PNWGmcNStemNLoss) has ceased to operate.

Prior lowering is independently compatible with early loss:
Ringe and Taylor contrast the lowering environments of a-stems and
root nouns, and explicitly accommodate lowering before low-vowel
apocope. Fulk's lowering discussion is §4.3; his preceding §4.2
concerns closed-syllable shortening, not this ordering
[@RingeTaylor2014, pp. 27--29, 44--47, §§2.3.1(i), 3.1.2--3.1.3;
@Fulk2018, pp. 55--57, §§4.2--4.3, especially p. 57 n. 1].
Moving [SC017 PNWGmcULowering](#rule-PNWGmcULowering) before the
experimental early loss preserves all forty lowering applications and
recovers the twelve changed root-vowel outputs. Three other endpoint
differences remain: *dēor* 'deer' loses z instead of rhotacizing it,
*dor* 'door' acquires length when final r is exposed too soon, and
straw loses its endingless-diphthong input. Loss after ordinary final-z
deletion still gives predicted \emph{*dōr}; that is a separate
lengthening dependency, not a failure to restore lowering.
Moving unchanged [SC112 PNWGmcMonosyllabicFinalRLengthening](#rule-PNWGmcMonosyllabicFinalRLengthening)
before the experimental loss restores short *dor*, preserving exactly
the two original lengthening applications. This is an executable
prerequisite of that candidate, not an independent historical date.
A thirteenth lost lowering, in *ġeoc* 'yoke', is hidden at the endpoint
by the later palatal-glide treatment. Endpoint agreement alone therefore
does not establish an unchanged derivation.

The old lower-bound test depended on the superseded straw proxy:
moving apocope before the now-retired singleton-\emph{aw} proxy
gave predicted \emph{*stræw} rather than attested OE *strēaw* 'straw'.
The adopted regular endingless branch now reaches reconstructed
\emph{*strēa} through
[SC111 PWGmcEndinglessAw](#rule-PWGmcEndinglessAw), before this apocope.
The attested target retains analogically restored \emph{w} and explicitly
mismatches the regular output. That older failure does not independently
place nasal apocope after a universal singleton long-diphthong law
[@Campbell1959, pp. 46--47, 232--233;
@RingeTaylor2014, pp. 172--173, 387].

For the retained final-n implementation,
[SC048 OESecondaryNasalization](#rule-OESecondaryNasalization) must see
the n exposed by loss. Inverting the two operations gives predicted
\emph{*bacen} for *bacan* 'bake' and \emph{*binden} for *bindan* 'bind'.
This demonstrates a feeding relation between the two representations;
the same reversal recorded from both directions is not two independent
historical dates.

The direct-case *r* of *dēor* 'deer' is likewise not independently established
by the late executable derivation. Under the early-loss account it
comes from inflected cells with internal z. The supplied dictionary
dative resolves to Northumbrian *deare* 'animal' (dative singular), not
a diplomatic West Saxon *dēore* 'animal' token; West Saxon *deora*
'animals', the genitive plural in
Ohthere's account, provides a secure independent oblique. Its
reconstruction \emph{*deuzôⁿ} regularly retains internal z, whereas
the direct cell exposes it to northern final-z loss. The genitive
plural is now the shared scored selection: CAPR represents
\emph{*déuzôⁿ} as \emph{*déuzô}, derives *dēora* 'of deer', and retains *dēor*
as the headword. The direct singular remains an unscored diagnostic
[@KembleHardwick1858, p. 19, capitulum LXXIX;
@Bosworth1859, p. 20, lines 25--27;
@RingeTaylor2014, pp. 86--87, 174; @Fulk2018, pp. 148--149, §7.8].

In the compatibility reference, the original apocope position is
retained. The archived relocation beside oral loss was
endpoint-equivalent; the early package improved the stranded-glide
intermediates but changed direct hay, net and hue. In the active
comparison, A loses the nasal ending before gemination and B2
retains it through gemination. Both select the same protected
cells for net, hue, bed and kin. Hay retains the direct comparison:
B2 gives *hīeġ* 'hay', while A yields short /e/ plus unstressed /i/, not a
spelling of the long nucleus plus /j/. The
same-site endingless-aw companion to
[SC111 PWGmcEndinglessAw](#rule-PWGmcEndinglessAw) separately restores
regular reconstructed \emph{*strēa}; it does not derive attested
*strēaw* 'straw'. That companion experiment does not establish a
relative historical date for apocope.

## West Germanic j-gemination

### Historical discussion

Fulk treats West Germanic consonant gemination before `*j` after a short vowel as a regular development and illustrates it with forms such as OE *settan* 'set' and *lecgan* 'lay' [@Fulk2018, p. 127, §6.15].

The change applies specifically after a short vowel before \emph{*j}, not to geminate consonants generally.

### SC010. West Germanic j-gemination (`PWGmcJGemination`) {#rule-PWGmcJGemination}

```foma
define PWGmcJGemination Ctx([
    {*p} -> {*p} {*p}, {*b} -> {*b} {*b},
    {*t} -> {*t} {*t}, {*d} -> {*d} {*d},
    {*k} -> {*k} {*k}, {*g} -> {*g} {*g},
    {*f} -> {*f} {*f}, {*s} -> {*s} {*s},
    {*m} -> {*m} {*m}, {*n} -> {*n} {*n},
    {*l} -> {*l} {*l}, {*ŋ} -> {*ŋ} {*ŋ},
    {*x} -> {*x} {*x}, {*w} -> {*w} {*w}
        || EnglishStarShortVowel _ {*j}
]);
```

The mappings all share that environment. In particular, \emph{*w} is
an ordinary member of the same law; the geminate it supplies is the input
of [SC029 OEAwwjResolution](#rule-OEAwwjResolution). Fulk dissents on
the labial case [@Campbell1959, pp. 46, 167, §§120.2, 407;
@RingeTaylor2014, p. 53; @Fulk2018, p. 73, §4.10 n. 1].

OE *nett* 'net' separates two predictions for the inherited direct singular. If early nasal loss strands the glide and it vocalizes before gemination, PGmc [nátją]{.recon} ‘net’ yields [*nete*]{.pred}; if the ending protects the glide through gemination, the direct route gives *nett*. The attested geminate constrains the order only if it is inherited in that cell, rather than extended from a protected form such as the dative *nette* [@RingeTaylor2014, pp. 44--47; @HoggFulk2011, pp. 20--21, §2.23].

The chronology is phonologically transparent: the consonant must geminate before \emph{*j} ceases to be consonantal. The witness establishes no earlier boundary.

The same distinction matters with the labials. In both active models the selected genitive \emph{*xíwjas} gives *hīewes* 'of hue'; the ending protects the glide and the stem has inherited \emph{*i}, not \emph{*e}. In the direct singular of hay, B2 retains the short nasal ending through gemination and gives *hīeġ* 'hay', whereas A loses the ending, vocalizes the glide and does not geminate. This contrast depends on the order of nasal apocope, not on a change to the consonants eligible for gemination [@Campbell1959, p. 46, §120.2; @RingeTaylor2014, pp. 53, 246, 250].

## Early labial loss in kwu

### SC123. Early labial loss in \emph{*kwu} (`EarlyDorsalWLossU`) {#rule-EarlyDorsalWLossU}

```foma
define EarlyDorsalWLossU Ctx([
    {*w} -> 0 || EnglishStarVocalic {*k} _ {*u}
]);
```

In [nacod]{.iv lang=oe sort=nacod role=evidence_form} ‘naked’, from
Proto-Germanic [nákwudaz]{.iv .recon lang=pgmc sort=nakwudaz role=source_protoform},
the dorsal stop is single and there is no trace of the following labial. Paul argues that medial
\emph{*w} before \emph{*u} was lost earlier than the general
postconsonantal loss, just as he distinguishes early from later
loss of \emph{*j}. If loss came in time to prevent lengthening,
the original cluster could leave a single consonant. Middle
Franconian [nachet]{.iv lang=mhg sort=nachet role=evidence_form} ‘naked’, which rhymes with
*machet* and *wachet*, and Middle Low German
[naket]{.iv lang=mlg sort=naket role=evidence_form} ‘naked’ agree in that respect, though
agreement does not date a common innovation [@Paul1880, pp. 162--163].

The doubled spellings of High German ‘naked’ and ‘axe’ are
an apparent objection to early loss. Paul invokes an inherited
alternation in the vowel of the suffix: a cluster before an unrounded
syllable could remain available for lengthening. The two formations
are independently motivated in ‘naked’. Gothic [naqaþs]{.iv lang=goth sort=naqaths role=evidence_form} ‘naked’ reflects
the \emph{*-ađa-} formation; the *Etymologisches Wörterbuch des
Althochdeutschen*, s.v. *nackut*, assigns the \emph{*-uđa-}
formation to English, Dutch and Swedish. Ringe and Taylor
discuss the Gothic formation together with the English singleton
and High German forms with single and doubled dorsals. Monsee
[nahhut]{.iv lang=ohg sort=nahhut role=evidence_form} ‘naked’ and [nahhotan]{.iv lang=ohg sort=nahhotan role=evidence_form} ‘naked’ support a singleton before the High German
shift in both a bare and an inflected adjective; Franconian Tatian
[naccot]{.iv lang=ohg sort=naccot role=evidence_form} ‘naked’ and [nackot]{.iv lang=ohg sort=nackot role=evidence_form} ‘naked’ point to a doubled dorsal. The
continental spellings alone cannot assign every token to an
ancestral suffix, and the alternation in ‘axe’ is a separate
etymological problem [@Paul1880, p. 163; @EWANackut, col. 794;
@RingeTaylor2014, p. 49; @Simmler1974, pp. 330--337].

The retained analysis begins with a stop and a following glide,
not with a single labiovelar consonant. In the English branch the
glide is lost after medial \emph{*k} when the next nucleus is short
unstressed \emph{*u}. This leaves \emph{*nákud} from \emph{*nákwud}
and lets the following \emph{*u} condition retention or restoration of
the back root vowel; the unstressed \emph{*u} then lowers. The
Gothic-type \emph{*-ađa-} formation cannot undergo this loss.
Singleton [cwicum]{.iv lang=oe sort=cwicum role=comparison_form} ‘alive’ and [wlacum]{.iv lang=oe sort=wlacum role=comparison_form} ‘lukewarm’ are compatible
with the same loss in inherited \emph{*kwu}, but their attestation
does not prove that the immediate ancestors of the particular
obliques still had a glide. The direct cells also have the
independently available path of word-edge vocalization.

The secure English comparator does not establish a corresponding
law after dorsal fricatives, before long \emph{*ū}, or after all
consonants. The Old Saxon dative [ahu]{.iv lang=os sort=ahu role=comparison_form} ‘river’ cannot supply a
dated English \emph{*xwu} cell. Loss between vowels, where
\emph{*w} is itself the onset of the following syllable, and
vocalization when a lost ending leaves a final labial, have different
conditioning. Nor is this [SC054 OEWLossBeforeI](#rule-OEWLossBeforeI),
the later noninitial loss before \emph{*i/ī}, which follows i-mutation.
Paul's relative argument concerns the opportunity for stop
lengthening, not the order of ordinary gemination before \emph{*j}.
The continental evidence supports comparison, not a uniquely
reconstructible West Germanic date.

## Syllabic j after final-vowel loss

### Historical discussion

Ringe and Taylor state directly that after final unstressed `*a` and `*ą` were lost, postconsonantal `*j` became syllabic `*i`, with outcomes behind OE *here* 'army' and *rice* 'kingdom' [@RingeTaylor2014, p. 46].

The sources establish the development, although the lexical evidence supplies
little independent support for its position. Its scope is postconsonantal j,
not high-vowel vocalization generally.

### SC011. Syllabic \emph{*j} after final-vowel loss (`PWGmcSyllabicJ`) {#rule-PWGmcSyllabicJ}

```foma
define PWGmcSyllabicJ Ctx([
    {*j} [{*a} | {*ą}] -> {*i}
        || EnglishStarShortVowel EnglishStarConsonant _ .#.
]);
```

The compatibility cascade uses this fused ending-loss and vocalization fragment after [SC010 PWGmcJGemination](#rule-PWGmcJGemination). Moving it before gemination yields [*nete*]{.pred} from PGmc [nátją]{.recon} ‘net’; a later displacement changes no endpoint in the compatibility test. Both active orders still compose the fragment, but it does not change any selected form or registered paradigm probe. Those derivations instead use separate apocope and vocalization stages: A gives direct [*nete*]{.pred}, B2 direct *nett*. The compatibility displacement is not independent evidence for dating either separate change.

Comparative evidence establishes postconsonantal \emph{*j} to syllabic \emph{*i} after final unstressed \emph{*a} or \emph{*ą} loss, with *here* 'army' and *rice* 'kingdom' as outcomes. Both historical models allow oral loss to strand a glide before gemination; only A does so with the short nasal ending. A protected vowel, as in the shared dative of 'net', instead keeps the glide consonantal through gemination in both models.

## Simplification of the cluster \emph{*xs} before a consonant

### Historical discussion

The change treated here is narrow. When \emph{*x} stood before \emph{*s} and
that \emph{*s} was itself followed by a further consonant, the \emph{*x} was
lost and the cluster was reduced. Campbell states the rule in exactly these
terms, that when a consonant follows, \emph{*xs} becomes *s*, and he illustrates
it with *wæstm* ‘growth’ and *wæsma* ‘growth’ beside *weaxan* ‘to grow’, and with
Northumbrian *sesta* ‘sixth’ beside West Saxon *siexta*
[@Campbell1959, p. 170, §417]. Brunner gives the same statement and adds that
the following consonant may be *j* as well as a true obstruent, citing
*nēosian* ‘to visit’, *þīsl* ‘pole’, *wæsma* and *wæstm*
[@SieversBrunner1965, p. 184, §221.2]. Bülbring formulates it as a pre-English
change and is careful to say that it held as a rule, with exceptions
[@Bulbring1902, p. 215, §527].

The cluster that the change requires is a specific one, and two neighbouring
clusters show that the restriction is real. Where \emph{*xs} stood with no
consonant after it, the \emph{*x} was not lost at all. It survived long enough
to cause breaking and then hardened to the sound written *x*, that is [ks], as
in *fox* ‘fox’, *siex* ‘six’, *weaxan*, *oxa* ‘ox’ and *fleax* ‘flax’
[@Campbell1959, p. 170, §416]. Where \emph{*x} stood before a single consonant
it was likewise kept. Campbell observes that once \emph{*xs} had become [ks],
the only group in which \emph{*x} still stood before a voiceless consonant in
earliest Old English was \emph{*xt}, and that this group remained, as in
*feohtan* ‘to fight’, *miht* ‘might’, *niht* ‘night’ and *sōhte* ‘sought’
[@Campbell1959, p. 186, §464]. The contrast is attested outside English as
well. Old High German and Old Saxon *lastar* ‘reproach’ comes from
\emph{*laxstra-} with the \emph{*x} lost before \emph{*st}, while Old English
*leahtor* comes from \emph{*laxtra-} with the \emph{*x} kept before \emph{*t}
[@Campbell1959, p. 170, §417].

The change is not Proto-Germanic. Gothic keeps the \emph{*h} of this cluster in
*bi-niuhsjan* ‘to spy out’ and *saihsta* ‘sixth’, so the loss must be later than
the separation of Gothic [@RingeTaylor2014, pp. 157--158]. Campbell reports the
loss from the whole West Germanic area and from North Germanic as well, citing
Old Norse *ísl* ‘axle’ and *nýsa* ‘to investigate’, Old Saxon *weslon* ‘to exchange’, *wastum*
‘growth’ and *niustan*, and Old High German *niusen* ‘to try’
[@Campbell1959, p. 170, §417]. Ringe and Taylor set out the same comparative
material and reach a more guarded conclusion. They derive Proto-Germanic
\emph{*niuhsijaną} through Proto-West Germanic \emph{*niusjan} to Old English
*nēosan* ‘to seek out, to visit’, and \emph{*sehstō} to Northumbrian *sesta*, and they take the Old
Saxon agreement in *wastum*, *thisla* and *niusian* to show a shared northern
West Germanic change. Against that they weigh the competition between *þixl* ‘pole’
and *þīsl* ‘pole’ in early Mercian, the survival of \emph{*x} in *eaxl* ‘shoulder’ from
\emph{*ahslu}, and the retention in Old High German *sehsto* and *dihsala*.
Their conclusion is that the \emph{*h} was lost, possibly variably and possibly
only in some dialects, when two or more consonants followed, and that the loss
may have been in part a parallel development in the diverging Northwest Germanic
dialects [@RingeTaylor2014, pp. 157--158]. The existence of the change is
therefore secure while its exact date and extent are not, and the rating given
here reflects that division.

Two chronological anchors are available. Ringe and Taylor place the loss after
the Proto-West Germanic syncope of \emph{*-CijV-}, since it is that syncope
which brings the \emph{*s} and the \emph{*j} of \emph{*niuhsjan} together
[@RingeTaylor2014, p. 157]. They place it before breaking, observing that the
undiphthongized vowels of *wæstm* ‘growth’ and *þīsl* ‘pole’ can be accounted for only by
supposing that these \emph{*h} were lost before breaking took place
[@RingeTaylor2014, p. 158]. The rule is stated between those two points.

One witness in this collection undergoes the change. Proto-Germanic
\emph{*funxstiz} ‘fist’ reaches the rule as \emph{*fū́xstiz}, the long vowel
having been produced by the Proto-Germanic loss of a nasal before \emph{*x}
described in [SC103 PGmcNasalLossBeforeX](#rule-PGmcNasalLossBeforeX). The
cluster \emph{*xst} is then reduced to \emph{*st}, and the word continues to Old
English *fȳst* ‘fist’. The comparative set for this particular word is West
Germanic throughout, with Old Frisian *fēst* ‘fist’, Old Saxon and Old High German
*fūst* ‘fist’, Dutch *vuist* and German *Faust*
[@Kroonen2013, p. 160; @Orel2003, p. 157]. Neither Gothic nor Old Norse
preserves a reflex of it, so the word bears on the domain of the change rather
than on its date.

The word *thought* is the control. Proto-Germanic \emph{*θánxtē} also passes
through [SC103 PGmcNasalLossBeforeX](#rule-PGmcNasalLossBeforeX), which leaves
\emph{*θą̄xtē}, but the \emph{*x} there stands before a single \emph{*t} and not
before \emph{*s}, so the present rule does not touch it and Old English has
*þōhte* ‘thought’ with its *h* intact. The pair *fist* and *thought* reproduces
within this collection the same contrast that *lastar* and *leahtor* show across
the West Germanic languages.

The relation between the two rules should not be overstated. The earlier rule
does supply the cluster that this one simplifies, but the order of the two is
established by their stages and not by any word in this collection. If the
present rule were stated first, *fist* would still reach *fȳst* ‘fist’, because
removing the \emph{*x} from \emph{*funxstiz} leaves a nasal before *s*, and that
nasal is removed with compensatory lengthening by the North Sea Germanic
nasal-spirant law. The outcome is overdetermined, and the chronology rests on
Gothic *bi-niuhsjan* ‘to spy out’ and *saihsta* instead.

### \CAPRRuleHeading{SC028. Simplification of \emph{*xs} before a consonant}{PNWGmcPreconsonantalXLoss} {#rule-PNWGmcPreconsonantalXLoss}

```foma
define PNWGmcPreconsonantalXLoss Ctx([
    [
    {*x} -> 0 || _ {*s} EnglishStarConsonant
]
]);
```

The \emph{*s} in the structural description carries the whole weight of the
rule. Without it the rule would delete \emph{*x} before any two consonants, and
it would then wrongly remove the first element of a geminate \emph{*xx} before
\emph{*j}, where Old English in fact has *hliehhan* ‘to laugh’ with the geminate
written *hh* [@Campbell1959, p. 186, §464]. The rule fires on *fist* and on no
other word in this collection, and it leaves *fox*, *six*, *wax*, *flax* and
*ox* untouched, as it must, along with *thought*, *fight*, *night*, *light*,
*might*, *knight*, *fright* and *wight*.

The implementation name retains an older description of the rule and will be
brought into line in a separate pass.

## \emph{lþ}-voicing

### Historical discussion

Ringe and Taylor treat word-internal \emph{*lþ} > \emph{*ld} as a regular sound change in northern West Germanic and illustrate it with forms such as *fealdan* 'fold', *beald* 'bold', *wuldor* 'glory', and *gylden* 'golden' [@RingeTaylor2014, pp. 170--171]. Campbell gives a similar West-Germanic-facing formulation with examples such as *fealdan*, *wuldor*, *beald*, *gold* 'gold', and *feld* 'field' [@Campbell1959, p. 169, §414].

The comparative evidence supports \emph{lþ > ld} most clearly in northern West
Germanic, not as an unqualified pan-PWGmc development.

### SC012. Northern West Germanic \emph{lþ}-voicing (`EAFLThVoicing`) {#rule-EAFLThVoicing}

```foma
define EAFLThVoicing Ctx([
    [
    {*θ} -> {*d} || {*l} _
]
]);
```

The `field`, `fold`, `gold`, and `wold` families preserve \emph{*lþ} to \emph{*ld}, but none dates the change against a neighboring rule. Every output remains unchanged when the voicing is moved in either direction.

Comparative reconstruction therefore establishes northern West Germanic \emph{lþ > ld}, but the witness forms fix no date. Neither a pan-PWGmc attribution nor an exact local placement follows from the evidence presented here.

## Dental hardening

### Historical discussion

Ringe and Taylor state directly that in PWGmc voiced dental fricative `*ð` became stop `*d` in all positions [@RingeTaylor2014, p. 43].

The change is systemic across early West Germanic and extends beyond any one
lexical family.

### SC013. Dental hardening (`PWGmcDentalHardening`) {#rule-PWGmcDentalHardening}

```foma
define PWGmcDentalHardening Ctx([
    [
    {*ð} -> {*d}
]
]);
```

Dental hardening has systemic scope: voiced fricative \emph{*ð} became stop \emph{*d} throughout early West Germanic. Moving [SC013 PWGmcDentalHardening](#rule-PWGmcDentalHardening) earlier or later changes no output.

Comparative evidence establishes the sound law; the present lexicon leaves its exact position approximate.

## Vocalization of stranded final \emph{w}

### Historical discussion

The inherited nominative/accusative \emph{*stráwą} loses its final
ending and vocalizes resulting final \emph{w}, giving \emph{*strau}.
Ordinary English diphthong development then produces reconstructed
\emph{*strēa}. Attested *strēaw* 'straw' instead combines that long
diphthong with \emph{w} restored from inflected forms; the long nucleus
also spreads into those forms. The regular free simplex and short
obliques are explicitly unattested. The compound *strēaberige*
'strawberry' preserves the endingless branch, but is not substituted
for an attested free noun
[@Campbell1959, pp. 46--47, 232--233;
@SieversBrunner1965, pp. 49, 110, 204--205;
@RingeTaylor2014, pp. 172--173, 387].

The model keeps attested *strēaw* 'straw' as its comparison and produces
regular reconstructed \emph{*strēa}: this is an explicit mismatch.
The fragment below combines final-vowel loss and ensuing vocalization.
Its narrow matcher does not make general final-vowel loss
\emph{w}-conditioned.

### SC111. Early vocalization of final \emph{w} (`FW`) {#rule-FW}

```foma
define FW PWGmcEndinglessAw .o. Ctx([
    {*w} -> {*u} || [{*a}|{*á}|{*e}|{*é}] _ .#.
]);
```

### SC111. Inherited endingless \emph{aw} fragment (`PWGmcEndinglessAw`) {#rule-PWGmcEndinglessAw}

```foma
define PWGmcEndinglessAw [
    {*w} {*ą} -> {*w} || [{*a}|{*á}] _ .#.
];
```

#### The exposed consonant and the available donor stems

The masculine nominative \emph{*þéwaz} becomes endingless and
vocalizes to \emph{*þé.u}. This accounts for
[þēo]{.iv lang=oe sort=theo role=comparison_form} 'servant',
including the Vespasian singular gloss of *servus*. The
corresponding inherited dative with an overt ending retains
the consonant, furnishing a donor for
[þēow]{.iv lang=oe sort=theow role=comparison_form} 'servant'.
The separate weak masculine *þēowa* 'servant' and feminine
[þēowu]{.iv lang=oe sort=theowu role=comparison_form}
'maidservant' need not continue this same nominative. Gothic strong plurals
retain the \emph{w}-bearing stem and help establish a strong
comparative formation independently of English levelling
[@Sweet1885, pp. 350, 620; @Kroonen2013, p. 541;
@RingeTaylor2014, p. 174].

The endingless neuter singulars ‘knee’ and ‘tree’ have the same
history, but the inherited direct plurals have a syllabic
\emph{*u}: [SC125 LabOpenLoss](#rule-LabOpenLoss) creates
the same split vowels without vocalizing a coda. The dative
\emph{*knéwai} ‘knee’ does not lose its ending here and
preserves the glide in
[cneowe]{.iv lang=oe sort=cneowe role=comparison_form} 'knee'.
Northumbrian *cnewa* ‘knees’ shows how a consonantal stem could
spread into a direct cell. It does not show that the long
vowel of other renewed forms was already present in the
protected donor [@HoggGrammar2011, p. 58, §3.19;
@RingeTaylor2014, pp. 174, 387].

The split products \emph{*a.u} and \emph{*e.u} both feed
[SC126 LabJoin](#rule-LabJoin). Incorporated \emph{*au} feeds
[SC030 OEAuBrightening](#rule-OEAuBrightening) and
[SC032 OEDiphthongLeveling](#rule-OEDiphthongLeveling).
This separation preserves the established
‘straw’ result in both models. It is not evidence that
apocope was conditioned by \emph{w}, or for strict order
against unrelated dental hardening. The comparative
development is compatible with early West Germanic
vocalization, without establishing an identical date for every
daughter [@Campbell1959, pp. 46--47;
@SieversBrunner1965, pp. 109--111; @RingeTaylor2014, pp. 172--174].

## Early intervocalic \emph{w}-loss before short \emph{u}

### SC125. Open labial loss (`LabOpenLoss`) {#rule-LabOpenLoss}

```foma
define LabOpenLoss Ctx([
    {*w} -> 0 || [{*a}|{*á}|{*e}|{*é}] _ {*u} .#.
]);
```

In the inherited neuter direct plural ‘trees’, the short syllabic
\emph{*u} of \emph{*tréwu} comes from final \emph{*-ō} by
[SC019 PNWGmcFinalLongORaising](#rule-PNWGmcFinalLongORaising).
The glide is lost between the stressed root vowel and the
unstressed final vowel, leaving \emph{*tré.u}. The resulting
vowels form a single nucleus and eventually give
[trēo]{.iv lang=oe sort=treo role=comparison_form} 'trees';
the Vespasian Psalter attests written
[treo]{.iv lang=oe variety=merc sort=treo role=evidence_form}
'trees' against Latin *ligna fructifera*. The direct singular
of the same noun loses its ending first and has a different
source for the offglide. The plural, not the mere existence of
the English diphthong, is the evidence for intervocalic loss
[@Sweet1885, p. 399, Ps. 148:9; @RingeTaylor2014, pp. 61--62, 174].

The same history gives [cnēo]{.iv lang=oe sort=cneo role=comparison_form}
'knees' from direct plural \emph{*knéwō} and
[fēa]{.iv lang=oe sort=fea role=comparison_form} 'few'
from the inherited neuter direct plural \emph{*fáwō}. Their
Continental cognates do not show the same pattern with compelling
clarity: for example, an alternative interpretation of the Saxon
and High German forms of 'knee' retains a consonantal stem and
generalizes a plural ending from another class. A common West
Germanic date is plausible because the development precedes the
separate English treatment of the resulting nuclei. The securely
illustrated domain here is the pre-English short-root open
environment, not every West Germanic environment before \emph{*u}
[@HoggGrammar2011, p. 58, §3.19;
@RingeTaylor2014, pp. 61--62; @Fulk2018, pp. 214--215].

#### Direct and protected stems

The reconstructed direct singular \emph{*klawu} yields
\emph{*clēa} 'claw'; this is not the grammatical cell attested
by the Vespasian accusative plural
[clea]{.iv lang=oe variety=merc sort=clea role=evidence_form}
'claws'. The attested inflected [clawe]{.iv lang=oe sort=clawe role=comparison_form}
'claw' has a metrically short first syllable, and renewed
[clawu]{.iv lang=oe sort=clawu role=comparison_form} 'claw'
has a consonant available from protected cells such as
[clawum]{.iv lang=oe sort=clawum role=comparison_form} 'claws (dat. pl.)'.
The early gloss of *arpago* is ‘hook’ and is not unambiguous
evidence for the anatomical nominative.
The English direct endpoint cannot choose between the
short root or Ringe and Taylor's long \emph{*klāwu}.
Kroonen's short grade and the English metre independently
support the former; the continental length and Frisian
fronting support retaining the long comparison. Kroonen assigns
Old Norse [kló]{.iv lang=on sort=klo role=comparison_form} 'claw'
to a distinct rounded grade. Neither the long analysis nor an
early merger of its nucleus with short \emph{*au} is adopted
here [@Luick1914, pp. 118, 234, §§100, 257;
@SieversBrunner1965, pp. 109--110; @Kroonen2013, p. 292;
@RingeTaylor2014, pp. 150, 173; @Sweet1885, pp. 23, 282, 463].

In ‘threat’, short \emph{*þrawu} gives
[þrēa]{.iv lang=oe sort=threa role=comparison_form} 'affliction'.
The early [thrauu]{.iv lang=oe sort=thrauu role=evidence_form}
'affliction' and [thrauuo]{.iv lang=oe sort=thrauuo role=evidence_form}
'affliction' point instead to renewal with the glide from
protected forms. Continental evidence supports a consonantal
accusative comparison; the early English glosses do not
themselves attest that accusative. The open-loss development
and the reintroduction of the consonantal stem have opposite
effects and do not belong in the same sound law
[@Campbell1959, pp. 232--233; @RingeTaylor2014, pp. 61, 173].

Vespasian [feam]{.iv lang=oe variety=merc sort=feam role=evidence_form}
'few (dat. pl.)' supplies a genuine closed-context difficulty.
The reconstruction through \emph{*faum} competes with a
paradigm history in which the diphthong spreads from open
forms; remodeled [feawum]{.iv lang=oe sort=feawum role=comparison_form}
'few (dat. pl.)' shows the consonantal stem was also available.
Northumbrian [trewum]{.iv lang=oe variety=north sort=trewum role=evidence_form}
'trees (dat. pl.)' retains the glide in an apparently similar
closed environment. In the isolated *clām* 'claws (dat. pl.)',
both the reading and the interpretation are uncertain. Original adjective
dative endings must not be
assumed identical to the later replacement in \emph{*-um}.
The closed evidence does not establish a productive extension.
Likewise the possible loss before \emph{*ō} in the direct
plural of ‘claw’ does not license a general change before
nonhigh vowels [@Sweet1885, p. 610, Ps. 16:14;
@SieversBrunner1965, p. 110; @Campbell1959, pp. 270--271;
@RingeTaylor2014, pp. 173--174, 388; @Fulk2018, pp. 214--215].

[SC123 EarlyDorsalWLossU](#rule-EarlyDorsalWLossU)
removes a postconsonantal glide; the cluster evidence is not
the basis for this rule. Nor is the rule an instance of
[SC111 FW](#rule-FW), which
creates \emph{*u} rather than uncovering an existing vowel.

## Early incorporation of short vowel sequences

### SC126. Incorporation of short vowel plus \emph{u} (`LabJoin`) {#rule-LabJoin}

```foma
define LabJoin Ctx([
    {*a} {*u} -> {*au}, {*á} {*u} -> {*áu},
    {*e} {*u} -> {*eu}, {*é} {*u} -> {*éu},
    {*i} {*u} -> {*iu}, {*í} {*u} -> {*íu} || _ .#.
]);
```

When loss or vocalization has left two contiguous vowels,
the second can become the offglide of an existing
diphthongal type. This is a change in syllable structure,
not the later movement of the two targets in vowel space.
Hogg distinguishes \emph{*kla.u} from \emph{*klau} and
separates its creation by glide loss from the final-coda
vocalization underlying singular ‘tree’. In both,
incorporation removes the boundary between the two vowels.
Ringe and Taylor distinguish those diachronic sources and
argue that reintroduction of an intervocalic glide was
no longer regular once the syllable boundary had disappeared
[@HoggGrammar2011, p. 58, §3.19;
@RingeTaylor2014, pp. 150--151, 172--174].

The positive comparisons include plural \emph{*tréwu}
‘trees’, after [SC125 LabOpenLoss](#rule-LabOpenLoss),
and masculine singular \emph{*þéw}, after
[SC111 FW](#rule-FW). Compare
[trēo]{.iv lang=oe sort=treo role=comparison_form} 'trees'
and [þēo]{.iv lang=oe sort=theo role=comparison_form} 'servant',
as against protected consonantal stems. The reanalysis applies
to the short split vowels, not to an intervocalic \emph{w}
that survives before an overt ending. The spelling of a
later \emph{w}-bearing form alone does not measure vowel
quantity or identify the original donor of the stem
[@Sweet1885, pp. 350, 399; @RingeTaylor2014, pp. 174, 387].

The neuter direct plural of ‘three’ supplies a third source of
hiatus: after final-vowel raising and
[SC127 FinalIju](#rule-FinalIju),
\emph{*þri.u} can join as \emph{*þriu}. The comparison with
[þrēo]{.iv lang=oe sort=threo role=comparison_form} 'three'
in the West Saxon Gospel is secured by the neuter plural noun,
not inferred from the later shared feminine and neuter spelling.
The same phonetic description of incorporation applies despite
the different source of the two vowels. The stem-final vowel plus
a renewed ending in ‘she’ is morphologically separate; the
consonantal \emph{w} of ‘your’ is not a vowel waiting to incorporate
[@HoggGrammar2011, p. 58, §3.19;
@RingeTaylor2014, pp. 121, 174--175; @Skeat1874, pp. 138--139].

[SC030 OEAuBrightening](#rule-OEAuBrightening)
and [SC032 OEDiphthongLeveling](#rule-OEDiphthongLeveling)
operate on the resulting nuclei. They account for the English
outcomes \emph{ēa}, \emph{ēo}, and \emph{īo}; neither a later written
diphthong nor its spelling as a single marked nucleus in the cascade is
itself evidence for the date of the West Germanic event.
Continental formations and inherited Germanic diphthongs help
identify the nucleus types, but do not determine the absolute
date of desyllabification or exclude a period of hiatus. The
rule models only the short-root final sequences independently
illustrated here; it does not shorten \emph{*ā}, turn
\emph{*ā.u} and \emph{*a.u} into a single historical quantity,
or address general contraction of unlike vowels
[@HoggGrammar2011, p. 58; @RingeTaylor2014, pp. 170--175].

## Consonant-conditioned lowering of stressed short i

### \CAPRRuleHeading{SC015. Consonant-conditioned lowering of stressed short \emph{*i}}{PNWGmcILowering} {#rule-PNWGmcILowering}

#### A disputed Germanic correspondence

Old English [nest]{.lex lang=oe} 'nest' and [wer]{.lex lang=oe} 'man'
have long occupied a disproportionate place in the history of Germanic
vowels. Their mid vowels appear to continue earlier short \emph{*i},
yet many words with apparently comparable endings retain a high vowel.
The question is not whether lowering occurred somewhere, but which
conditions explain its distribution, and whether the relevant
developments belonged to a common ancestor or separate daughter
histories. Campbell identifies only these nouns and isolated
[spec]{.lex lang=oe} 'bacon', beside [spic]{.lex lang=oe} 'bacon', as clear
English evidence for the traditional formulation
[@Campbell1959, pp. 43--44].

The account adopted here lowers stressed short \emph{*i} immediately
before inherited \emph{*r}, tautosyllabic \emph{*z}, or \emph{*st}.
It follows Hill's consonant-conditioned proposal, not a general
assimilation to the following vowel. This is a working reconstruction
with unequal evidential support for its components: the rhotic
environment is strongest; the sibilant environments are more difficult.
Its value lies in relating positive correspondences to independently
important negative evidence, not in making every inherited formation
unproblematic [@Hill2017, pp. 153--158].

#### The vowel-conditioned tradition

Streitberg states a common-Germanic lowering before a following
\emph{*a} or \emph{*ā}, blocked by intervening \emph{*j} or a nasal
followed by another consonant. The latter qualification matters:
a single nasal is not automatically a blocker. His presentation
already acknowledges extensive analogical disturbance. Hirt likewise
connects lowering with a following low or mid vowel, but qualifies
its geographical unity and admits unknown conditions. Neither author
offers an uncontested exceptionless distribution
[@Streitberg1896, pp. 56--57; @Hirt1931, pp. 45--46].

Luick is more guarded for English: lowering appears in only some
formations and seems dependent on additional conditions not yet
recovered. Campbell preserves the short statement while separating
the much more regular lowering of \emph{*u} in
[SC017 PNWGmcULowering](#rule-PNWGmcULowering).
The apparent parallel between the two vowels is historically
important, but parallel notation does not establish identical
conditions or chronology. Fulk retains a serious role for
vowel-conditioned lowering and subsequent levelling, particularly
the elimination of lowered vowels from paradigms
[@Luick1914, pp. 108--109; @Campbell1959, pp. 43--44;
@Fulk2018, pp. 56--59].

There was consequently no single traditional consensus subsequently
overturned by one discovery. Lloyd's survey distinguishes authors
who accepted a common change, those who restricted it to dialectal
prehistories, and those who merely registered the forms or denied
the law. That history cautions against treating every reconstructed
\emph{*e} as an endorsement of the same vowel-harmony mechanism.
The inference from a correspondence to a particular conditioner
must be argued independently [@Lloyd1966, pp. 738--739].

#### Why the following vowel is insufficient

Class I strong-verb participles supply a major difficulty. Short
\emph{*i} survives before a non-high participial vowel where the
parallel class II formation commonly shows lowered \emph{*u}.
The contrast cannot be removed simply by noting that participles
belong to paradigms: a proposed restoration must identify the
source of the restored vowel and explain its distribution.
Lloyd challenges precisely those morphological premises, rather
than denying that analogy exists
[@Lloyd1966, pp. 739--740; @Hill2017, pp. 150--152].

The uninflected adverbs are harder still. OHG [hina]{.lex lang=ohg}
'hence', [hinana]{.lex lang=ohg} 'from here', and
[nidana]{.lex lang=ohg} 'from below' retain high vowels before
non-high continuations without an ordinary case paradigm from
which \emph{*i} could be restored. Fish vocabulary supplies another
independent class: PGmc \emph{*fiskaz} 'fish' and
\emph{*wiskō} 'wisp' preserve \emph{*i} before \emph{*sk}.
Changing their inflection after the event does not itself explain
the inherited root vocalism
[@Lloyd1966, pp. 741--742; @Hill2017, pp. 152, 154--155].

#### Hock's defence of lowering

Hock's detailed reply must nevertheless be distinguished from a mere
assumption of analogy. He accepts an inherited contrast between
\emph{*e} and \emph{*i} before \emph{*u} in Norse and English, and in
certain monosyllables, while still defending lowering before low vowels.
Complete phonemic merger and conditioned lowering are therefore different
claims: rejecting the former does not refute the latter. His later
raising before \emph{*u} is geographically restricted to the continental
languages, not projected indiscriminately into their common ancestor
[@Hock1973, pp. 328--329, 345--346].

For class I participles, Hock identifies the *i*-timbre of the present,
rather than simply the preterite plural, as the restoring model; he also
appeals to differentiation from other strong classes. Hill directly
challenges this account on quantity: the proposed present model has long
\emph{*ī}, whereas the participles require short \emph{*i}. Selective
restoration of timbre without quantity needs its own historical
justification. Cercignani and Fulk nevertheless continue to allow
present-stem influence, so the dispute is not settled by citing agreement
on phonemic distinctness
[@Hock1973, pp. 340--341; @Hill2017, pp. 151--152;
@Cercignani1980, p. 130; @Fulk2018, pp. 58--59].

Hock also confronts the adverbs, proposing different formative histories
and subsequent levelling, and adducing OE [*heonan*]{.iv lang=oe sort=heonan role=comparison_form} 'hence' and [*neoðan*]{.iv lang=oe sort=neothan role=comparison_form}
'from below' alongside the high-vowel forms. Those are comparative
hypotheses, not evidence that every relevant suffix or restoration has
been established. In particular, Ringe and Taylor note that Old English
*eo* for expected *io* can result from a much later merger; Hill likewise
distinguishes later Norse developments. The surface vowels alone cannot
date a shared ancestral lowering
[@Hock1973, p. 342; @RingeTaylor2014, p. 35, n. 17;
@Hill2017, p. 152, n. 24].

For 'fish', Hock proposes an original i-stem transferred to the a-stems
only after lowered vowels had become phonemic. That is a specific
alternative history, but the stem transfer and its date require
independent support; Cercignani explicitly questions this explanation.
Hock's final appeal to nominative/vocative syncretism likewise supplies
a proposed mechanism for nominal doublets, not an independently fixed
chronology. His own defence and the later objections are part of the
case for evaluating particular histories rather than treating analogy
as either universally available or universally excluded
[@Hock1973, pp. 343--345, p. 349, n. 29;
@Cercignani1979, pp. 77--78; @Cercignani1980, p. 131].

Cercignani's defence of distinct \emph{*i} and \emph{*e} phonemes
addresses a related but different proposition: phonemic opposition
does not exclude a conditioned lowering. His criticism concerns
the extension of one distribution and date across Germanic.
In particular, the Norse restriction after preceding \emph{*k/g}
cannot simply be transferred to West Germanic. Ringe and Taylor
also separate the southern West Germanic lowering before labial
and velar obstruents from the widely shared nest and man
correspondences. An independent continental development therefore
cannot be assumed to establish a general ancestral rule
[@Cercignani1979, pp. 75--76, 82; @Cercignani1980, pp. 129--131;
@RingeTaylor2014, pp. 33--36].

#### Hill's consonantal environments

Hill redirects attention to the immediately following consonant.
Before tautosyllabic \emph{*z}, the principal comparisons include
PGmc \emph{*iz} 'he', \emph{*hiz} 'this here', and
\emph{*mizdōn} 'reward'. The last belongs with OE
[meord]{.lex lang=oe} 'reward' and [mēd]{.lex lang=oe}
'reward', whose consonants and quantities subsequently diverge.
Their mid vowels need not have been induced by a later low vowel:
the monosyllabic pronouns are especially significant because
they remove that presumed determinant
[@Hill2017, p. 153].

Before \emph{*st}, \emph{*nistan} 'nest' supplies the central
example. Its \emph{*e} is compatible with both accounts when a
non-high ending is reconstructed, so it does not by itself choose
the conditioner. The contrast with retained \emph{*sk} is more
informative than nest alone. The comparative formation also
supports an earlier high vowel: Kroonen relates the noun to the
downward particle and the zero grade of 'sit'. Nevertheless,
one exceptionally clear noun is a thin foundation for the full
productivity of an \emph{*st} law
[@Kroonen2013, p. 391; @Hill2017, pp. 153--155].

Before \emph{*r}, early \emph{*wiraz} 'man' is compared with
OE *wer*, ON [verr]{.lex lang=on} 'man', and Gothic *wair*
'man'. Lloyd himself allows a special rhotic influence despite
rejecting general a-umlaut. Howell's account of Gothic breaking
adds phonetic plausibility: rhotics, especially coda rhotics,
commonly lower neighbouring vowels. But recurrence of a natural
phonetic process is not proof of a single inherited event.
Gothic could have lowered independently, and its breaking can
obscure an older distinction between high and mid inputs
[@Lloyd1966, p. 744, n. 9; @Hill2017, p. 156;
@Howell2024, pp. 81--82, 90--91].

Gothic consequently has a double evidential role. Its
distribution can illuminate the phonetic environment
of lowering, while its own breaking makes some
comparisons historically ambiguous. A Gothic mid-vowel
reflex before a rhotic is compatible with an earlier
lowered vowel, but it is also compatible with an
inherited high vowel affected by Gothic breaking.
The correspondence cannot choose between those
histories without additional chronological evidence.
Hill's proposal gains its force from combining the
Gothic facts with West Germanic quantity and
consonantal correspondences, not from treating
Gothic spelling as a transparent record of one
ancestral vowel. Conversely, the possibility of a
Gothic innovation does not compel an independent
innovation in every other daughter. A common
development remains an explanatory hypothesis
where its conditions and relative chronology
can be defended. The inherited rhotic, the
later rhotacized sibilant and the short versus
long vowel must therefore be compared separately,
rather than counted as interchangeable instances
of the same environment
[@Hill2017, pp. 149, 156--158; @Howell2024, pp. 81--82].

Hill further proposes that later i-mutation conceals some earlier
lowering. His lowered Northwest Germanic \emph{*nẹstijana}
'to nest' and \emph{*lẹstiz} 'skill' can return to high vowels
before a following high-front trigger. Here the later raising
has a specific phonological cause; it is not an unspecified
repair assigned separately to every exception. The same account
must nevertheless establish that the trigger existed in the
relevant historical formation. Identical final high vowels
alone cannot demonstrate the two-stage history
[@Hill2017, p. 153].

#### Lowering and the length of 'here'

The most consequential chronological proposal concerns
OE [hēr]{.lex lang=oe} 'here'. Hill begins with early
\emph{*hir}, parallel to the deictic adverbs 'where' and 'there',
and argues for the sequence
\emph{*hir} > \emph{*her} > \emph{*hēr}.
His closer mid-vowel notation distinguishes the lowered result
from an automatic identification with inherited \emph{*ē₁}.
If monosyllabic lengthening had occurred first, an additional
lowering of long \emph{*ī} would be needed, without the same
independent support
[@Hill2017, pp. 148--149, 156--158].

On Hill's interpretation, lowering before \emph{*r} must
therefore precede the lengthening. His broader argument treats
West Germanic monosyllabic lengthening and aspects of Gothic
breaking as potentially partly Proto-Germanic, making an early
shared chronology a serious hypothesis. The conclusion is
conditional, however: the source of the long vowel, the
reconstruction of the short precursor and the identity of the
lengthening must all be accepted. Ringe and Taylor discuss
alternative ablaut and later-development interpretations.
The modern correspondence does not uniquely force Hill's
sequence [@Hill2017, pp. 149, 156--158;
@RingeTaylor2014, pp. 36--37].

Nor does the argument date every consonantal component.
Even if \emph{*hir > her} is established before lengthening,
neither \emph{*z} nor \emph{*st} participates in that derivation.
Their absolute dates require their own evidence. Likewise
inherited \emph{*r} is distinct from \emph{*r} subsequently
created by rhotacism: a later surface rhotic cannot simply
be projected backwards as the conditioner of an earlier law
[@Hill2017, pp. 153--158; @Crist2002, pp. 3--6].

#### Twine: a genuine difficulty for the sibilant condition

OE [twīn]{.lex lang=oe} 'twine' and High German *zwirn-*
present the sharpest difficulty. Orel reconstructs masculine
\emph{*twiznaz}; Kluge--Seebold gives \emph{*twizna-}
and distinguishes the early verbal and nominal attestations.
The modern long vowel is not evidence for inherited long
\emph{*ī}. A short-vowel formation containing \emph{*zn}
is supported independently of the lowering hypothesis
[@Orel2003, p. 414; @KlugeSeebold2011, p. 1021].

Two familiar histories preserve its timbre:
\emph{*twizna- > twirna-} by rhotacism, and
\emph{*twizna- > twīna-} through loss and compensatory
lengthening. De Vaan explicitly connects those treatments
with assimilation as another outcome of \emph{*zn};
Campbell groups *twīn* 'twine' with lengthening after sibilant loss.
If early lowering instead produces \emph{*twezna-},
neither rhotacism nor loss restores the high vowel:
\emph{*twerna-} and \emph{*twēna-} remain different
predictions. The conflict is not merely orthographical
[@Campbell1959, p. 166, §404; @deVaan2016, unpaginated,
paragraphs “Verwante vormen” and “Zowel”].

Kilday offers a specific alternative: the English word may
be borrowed, with a linen-related semantic history and
possible verbal borrowing before nominal back-formation.
That proposal is worth considering because it has an
argument independent of the present rule. It is not thereby
proved. Moreover, removing English from the inherited
evidence would not explain away the High German high vowel.
Crist's lowering-before-loss-before-rhotacism chronology
makes the incompatibility particularly clear when applied
to the same inherited \emph{*izn} sequence
[@Kilday2024, pp. 1, 4--5; @Crist2002, pp. 3--6].

Twine must therefore remain counterevidence, not be assigned
a convenient exceptional exclusion. A syllable-sensitive
account might distinguish some sequences, but the proposed
syllabification would need independent historical support.
The fact that a consonant follows \emph{*z} is not itself
proof that this sibilant had precisely the tautosyllabic
status required by Hill's phonetic generalization
[@Hill2017, p. 153; @Orel2003, p. 414].

#### Numeral adverbs: conditional rather than discharged

OHG [zwiro]{.lex lang=ohg} 'twice',
[zwiror]{.lex lang=ohg} 'twice', and
[driror]{.lex lang=ohg} 'thrice' raise a related question.
Their prehistory is less secure than that of twine.
Kroonen gives \emph{*twis} and alternatives
\emph{*twiswar ~ twizwar}; Orel also preserves different
sibilant formations. Fulk starts from \emph{*twis-wōz}.
These cannot be reduced to one certain bare
\emph{*twiz} simply because a later form contains a rhotic
[@Hirt1931, p. 116; @Kroonen2013, p. 530;
@Orel2003, p. 414; @Fulk2018, p. 275].

The etymological discussion of *driror* explains final
\emph{-or} through comparative-adverbial remodelling and
considers a \emph{*wa}-formation. That explains neither
the root vowel nor automatically the first rhotic;
its own \emph{*þrizwa-/twizwa-} retains a potentially
relevant sibilant. A history with \emph{*sw}, one with
intervocalic \emph{*z}, and one with coda \emph{*z}
before \emph{*w} test different conditions. These adverbs
are thus unresolved conditional controls, not three
independent refutations and not three exceptions already
disposed of by analogy
[@LloydLuhrSpringer1998, col. 784, s.v. driror;
@Noreen1923, p. 309; @Campbell1959, p. 287].

#### The Norse participle and the disputed leather word

The participle of ON [bíða]{.lex lang=on} 'await' is
[beðinn]{.lex lang=on} 'awaited', also cited as
[beðenn]{.lex lang=on} 'awaited', not an attested
\emph{*biðinn} 'awaited'.
Noreen considers a lowered ending and influence from
the participle of 'bid'; Seebold allows regular lowering
but prefers the latter connection. Fulk treats the
lowering interpretation seriously and denies that the
analogy has been demonstrated. This isolated low-vowel
participle is therefore evidence the consonantal account
must confront, but it does not establish a general
inherited vowel-conditioned law for all class I
participles [@Noreen1923, pp. 326, 332;
@Seebold1970, pp. 94--95; @Fulk2018, pp. 58--59, 286].

OHG [irh]{.lex lang=ohg} 'chamois leather' potentially
contradicts lowering before \emph{*r}. Hill favours an
existing loanword interpretation; Kroonen reconstructs
\emph{*irha-} 'he-goat' within a wider comparative
family. The alternatives concern lexical ancestry, not
merely the operation of a vowel law. If the relevant
formation is inherited, its high vowel needs an
explanation. Borrowing cannot be declared certain
solely because it would remove a counterexample
[@Hill2017, p. 156, n. 30; @Kroonen2013, p. 270].

#### Learn and the limits of paradigm reconstruction

OE [leornian]{.lex lang=oe} 'learn' alternates with
[liornian]{.lex lang=oe} 'learn'; OHG [lernēn]{.lex lang=ohg}
'learn' likewise stands beside [lirnēn]{.lex lang=ohg} 'learn'.
The comparative base is \emph{*lizn-}, but a single
uncontroversial inherited paradigm has not been recovered.
Jasanoff reconstructs a class III history and explicitly
considers a lost third-singular \emph{*lizniþ} as a
possible source of high-vowel forms. Hill instead
emphasizes earlier lowering followed by mutation in
appropriately extended stems. Both arguments depend
on morphology not recoverable from the infinitive
alone [@Kroonen2013, p. 340; @Orel2003, p. 247;
@Jasanoff1973, pp. 865, 868; @Hill2017, p. 153, n. 25].

The inherited high vowel and the later *io* spelling
must be distinguished. Breaking can represent the
continuation of a high vowel, but that high vowel
could itself have resulted from mutation after an
earlier lowering. Conversely, the existence of
*leorn-* does not establish every reconstructed
mutation trigger or levelling direction.
Traditional dialect descriptions illuminate the
distribution, not a simple opposition between
conservative Northumbrian and innovative West Saxon:
early West Saxon also has *liorn-*.
Later weak-class remodelling further complicates
the inherited cells [@Campbell1959, pp. 48, 59, 125;
@Jasanoff1973, pp. 865, 868; @TarsiLaker2026, pp. 42--43].

CAPR selects *leornian*, imperative
[leorna]{.lex lang=oe} 'learn!', and third-singular
[leornaþ]{.lex lang=oe} 'learns'. These have independent
textual support: Ælfric's Treatise supplies an
infinitive after *scealt*, Deuteronomy has the singular
command, and Bede has *leornað* 'learns' with a singular
'whoever' subject. The dental spelling in the last
is normalized without changing its vowel or cell.
These are selections among attested forms, not three
independent etymologies or proof that every *liorn-*
history has been explained
[@Crawford1922, pp. 71, 351; @Miller1891, p. 380].

#### Adoption and its chronological limits

The evidential asymmetry is itself informative. A law whose
only argument were the absence of exceptions in a small
English sample would have little comparative force.
Here the positive correspondences belong to several
different formations: pronominal stems, a verbal family,
a reward noun and the inherited nest word. Their
consonantal overlap is more specific than the mere
presence of a non-high vowel somewhere to the right.
Conversely, the class I participles and the uninflected
adverbs test the old following-vowel condition without
automatically entering any of the proposed consonantal
environments. The same examples thus have different
diagnostic value under the two hypotheses
[@Lloyd1966, pp. 739--745; @Hill2017, pp. 153--156].

Later raising must be argued with corresponding precision.
A visible high-front trigger can make a low intermediate
compatible with a later high reflex; it does not prove
that lowering happened. Once the trigger has been lost
or transferred across a paradigm, morphological evidence
must establish its former presence. That is why a
mutation-masked derivative can be a useful compatibility
control while the proposed learn paradigm remains
uncertain. Neither should be treated as an unlimited
mechanism for restoring the high vowel of every
counterexample. The distinction preserves testable
content in the consonantal hypothesis rather than
immunizing it against comparison
[@Hill2017, p. 153; @Jasanoff1973, pp. 865, 868].

The unified rule is adopted because it relates important
positive and negative correspondences without requiring
general vowel-conditioned lowering and unspecified
restoration in each resisting class. Its strongest
historical foundation remains the rhotic component.
The reward and pronoun families support the sibilant
component, but twine remains a real difficulty;
the productivity of the *st* component is less securely
demonstrated beyond nest. Explanatory economy is not
permission to erase those differences
[@Hill2017, pp. 153--158; @Lloyd1966, pp. 739--745].

```foma
define PNWGmcILowering Ctx([
    {*i} -> {*e}, {*í} -> {*é} ||
        .#. EnglishStarConsonant* _ [{*z} [EnglishStarConsonant | .#.] | {*s} {*t} | {*r}]
]);
```

The definition affects the first short-vowel nucleus,
with acute and unmarked forms treated in parallel;
it does not lower long \emph{*ī}. Its following
consonants, not the next vowel or the presence of an
earlier velar, determine application. Preconsonantal
or word-final \emph{*z} is an explicit approximation
to tautosyllabicity. It must not be mistaken for
independent evidence about every \emph{*zn} sequence.
The Northwest Germanic placement is a qualified
working reconstruction; the possible earlier date
of the rhotic component remains separate.

The selected reward dative \emph{*mízdai} is not the
nominative \emph{*mizdōn}; their shared root is the
relevant lowering witness. In *nest*, the inherited
formation and *st* are central. Selected thistle
lowers before *st* and later returns to a high vowel
through mutation, illustrating a concealed intermediate
without proving all proposed concealed histories.
Masculine PGmc \emph{*weþruz} 'wether' already has
\emph{*e} and therefore supplies no *i*-lowering
evidence [@Hill2017, p. 153; @Kroonen2013, pp. 370, 391, 584;
@Orel2003, pp. 459--460].

Finally, *world* contains the inherited 'man' element:
Ringe and Taylor's \emph{*weraldiz} already has
\emph{*e}. An earlier-vowel compound representation
cannot independently prove lowering before
[SC036 OEInterStressRaising](#rule-OEInterStressRaising).
The consonantal account has no following-vowel
trigger for interstress raising to remove.
The compound is compatible with the selected
history, not a unique chronological discriminator.
Neither it nor the conditional *hēr* 'here' argument
establishes a total order for all three lowering
environments [@RingeTaylor2014, p. 326;
@Orel2003, p. 462; @Hill2017, pp. 156--158].

## Stressed monosyllable \emph{*ō}-raising

### Historical discussion

Campbell treats the development of final accented \emph{ō} to \emph{ū} in stressed monosyllables directly, with the familiar outcomes behind *cū* ‘cow’, *hū* ‘how’, *tū* ‘two’, and *bū* ‘both’ [@Campbell1959, p. 47, §122].

The change is historically secure, but the tested forms determine no close relative position for it.
Its input is final \emph{*ō} in a stressed monosyllable.

### \CAPRRuleHeading{SC018. Raising of final stressed monosyllabic \emph{*ō}}{PNWGmcStressedMonosyllableORaising} {#rule-PNWGmcStressedMonosyllableORaising}

```foma
define PNWGmcStressedMonosyllableORaising Ctx(
    MonosyllableRewrite({*ō}:{*ū}, OEOnset, 0)
);
```

Campbell's *cū* 'cow', *hū* 'how', and *tū* 'two' establish final stressed monosyllabic \emph{*ō} > \emph{*ū}.

Reversing [SC018 PNWGmcStressedMonosyllableORaising](#rule-PNWGmcStressedMonosyllableORaising) with neighboring changes leaves every output unchanged. The sound change is secure, but its exact position in the early history of long vowels rests on the handbooks.

## Early apocope in unstressed words

### Historical discussion

Alongside the regular loss of word-final short high vowels in third syllables ([SC006 PWGmcEarlyIApocope](#rule-PWGmcEarlyIApocope)), Ringe and Taylor identify a second, earlier apocope: "Short high vowels were also lost after heavy syllables in unstressed words" [@RingeTaylor2014, pp. 57--58, §3.1.4]. The two laws must not be conflated. Fully stressed disyllables kept their final \emph{*-i} long enough to cause i-umlaut — OE *ġiest* 'guest' < \emph{*gastiz} and *fȳr* 'fire' < \emph{*fūri} require exactly that survival [@RingeTaylor2014, p. 55, §3.1.4] — whereas words that carried no sentence stress lost the vowel already in Proto-West Germanic.

The conditioning is prosodic. Like Verner's law, the change is governed by accent: it applied in words unstressed in the sentence, and its apparent exceptions are systematic, not sporadic. Forms such as OE *ymbe* 'around' and OHG \emph{umbi} kept their final vowel because, as Ringe and Taylor observe, proclitics "were not phonologically word-final" and so stood outside the environment altogether [@RingeTaylor2014, pp. 57--58, §3.1.4]. Sentence-level accent placement therefore decides which sandhi variant each daughter language continues, and doublets across the family reflect the stressed and unstressed sentence forms of the same word — regular sandhi, not lexical diffusion.

The diagnostic witness is the second-person plural pronoun. Ringe and Taylor print the Proto-West Germanic form as a doublet: PGmc \emph{*izwiz} (Gothic \emph{izwis}) → \emph{*iwwi} (by [SC008 PWGmcCoronalWAssimilation](#rule-PWGmcCoronalWAssimilation) and the loss of final \emph{*z}, [SC020 EAFFinalZDeletion](#rule-EAFFinalZDeletion)) → PWGmc \emph{*iuwi} ~ \emph{*iuw} [@RingeTaylor2014, pp. 41--42, §3.1.1]. Old English continues the apocopated, unstressed variant, and Ringe and Taylor's proof is the vocalism itself: "OE iow 'you (dat. pl.)' definitely does [show early apocope] (since it does not exhibit i-umlaut)" [@RingeTaylor2014, pp. 57--58, §3.1.4]. Had the \emph{*-i} survived, i-umlaut ([SC055 OEIUmlaut](#rule-OEIUmlaut)) would have fronted the diphthong; West Saxon *ēow* 'you' beside early West Saxon and Northumbrian *īow* 'you' shows the normal unumlauted development [@Campbell1959, §702, p. 283].

### \CAPRRuleHeading{SC098. Early apocope in unstressed words}{PWGmcUnstressedWordFinalIApocope} {#rule-PWGmcUnstressedWordFinalIApocope}

```foma
define PWGmcUnstressedWordFinalIApocope [
    [ [{*i}|{*u}] -> 0 || .#. {*ᵘ} ?* [
        [EnglishStarLongVowel | EnglishStarLongDiphthong] EnglishStarConsonant*
        | EnglishStarShortVowel EnglishStarConsonant EnglishStarConsonant+
    ] _ .#. ]
    .o. [{*ᵘ} -> 0]
    .o. [
        [{*ᶜ}:0 [EnglishStarAlphabet - {*ᶜ}]* 0:{*ᶜ}]
        | [EnglishStarAlphabet - {*ᶜ}]*
    ]
];
```

Sentence stress and phonological finality are now explicit, independently
selected context. They do not alter the PGmc reconstruction, the selected
segmental input or its historical stage. The computational marks in the
rule distinguish weak-final context from weak-nonfinal context; they are
not reconstructed phonemes and are absent from displayed forms. Ordinary
evaluation explicitly chooses strong-final citation context. You selects
the independently source-discussed weak-final variant, not an unstressed
classification inferred from a pronoun label or missing acute.

The worked history is \emph{*izwiz} → \emph{*iwwiz} by assimilation →
\emph{*iuwiz} by [SC031 OEWWSimplification](#rule-OEWWSimplification) →
\emph{*iuwi} by final \emph{z}-loss → weak-final \emph{*iuw} by this
rule → OE *ēow*. The operation requires a heavy syllable and a
phonologically final short high vowel: long vowel/diphthong weight or a
short vowel followed by a closing consonant cluster, not literal
\emph{ww}. Its condition therefore survives glide reanalysis.
Loss of final \emph{z} still feeds it, and removal of \emph{i} bleeds
[SC055 OEIUmlaut](#rule-OEIUmlaut). Its PWGmc placement precedes the
later northern loss of stressed-monosyllabic final \emph{z}
([SC097 MonosyllabicFinalZLoss](#rule-MonosyllabicFinalZLoss))
([@RingeTaylor2014, pp. 41--42, 55, 57--58]).

The staged strong contexts retain the high vowel in the histories of
*ġiest* 'guest' and *fȳr* 'fire'. The weak-final assay for *and* 'and'
shows loss, whereas the proposed proclitic history of *ymbe* 'around'
requires later retention ([@RingeTaylor2014, pp. 55, 57--58]). The
annotation changes sides here so that it can distinguish those paths
through [SC063 OEHighVowelApocope](#rule-OEHighVowelApocope). That is
the intended use, not a result of the full current cascade: an
intervening segment filter rejects the relocated nonfinal mark before
[SC063 OEHighVowelApocope](#rule-OEHighVowelApocope) can use or remove
it. The weak-final and citation paths do not carry that mark.

The corresponding English realization of \emph{iu+w} belongs to
[SC032 OEDiphthongLeveling](#rule-OEDiphthongLeveling), not a late
vocalization of retained \emph{ww}. The model's retained-i counterfactual
produces an umlauted result after intervening w-loss; its exact terminal
spelling is a computational prediction, not an attested strong OE form.
The attested weak-final target and the source's mutation argument must
not be replaced by that counterfactual
([@RingeTaylor2014, pp. 41--42, 57--58, 173--175;
@Campbell1959, p. 283]).

## Northern monosyllabic final \emph{*z}-loss

### Historical discussion

Long after the Proto-West Germanic loss of final \emph{*z} in unstressed syllables ([SC020 EAFFinalZDeletion](#rule-EAFFinalZDeletion)), the northern West Germanic dialects lost word-final \emph{*z} in stressed monosyllables as well, with compensatory lengthening of a short nucleus. Ringe and Taylor's witness set is OE *mā* 'more' < \emph{*maiz}, the pronouns *wē* 'we', *ġē* 'you', *mē* 'me', *þē* 'thee', *hē* 'he', *hwā* 'who' < \emph{*hwaz}, and — hedged in their own print with question marks — *cū* 'cow' [@RingeTaylor2014, p. 86, §3.3.1]. The southern dialects retained the sibilant and rhotacized it: Old High German \emph{mir}, \emph{wir}, \emph{mēr}, \emph{er} answer the Old English endingless forms, which is why Fulk counts this loss among the diagnostic Ingvaeonic features [@Fulk2018, p. 18, n. 6]. Ringe and Taylor explicitly treat this as a change separate from the Proto-West Germanic unstressed loss, citing Crist's demonstration that the two must be distinguished [@RingeTaylor2014, pp. 44--45, §3.1.1].

The scholarship disagrees about the exact conditioning, and the disagreement is worth recording. An older account, represented by Campbell and going back to Luick, derived the endingless pronouns from unaccented sentence variants rather than from a regular sound change [@Campbell1959, p. 166; @Luick1914, p. 819]. Ringe and Taylor reject that analysis because *mā* 'more' and *cū* 'cow' are not plausibly unaccented words [@RingeTaylor2014, p. 86, §3.3.1]. Crist formulates an Ingvaeonic rule in which \emph{*z} is lost after front vowels, with compensatory lengthening, covering preconsonantal cases as well; his data contain no word-final back-vowel monosyllables, so forms like \emph{*hwaz} and the ancestor of *cū* fall outside what his statement can decide — a documented gap rather than a refutation [@Crist2002, pp. 1, 4, §§1, 10]. Kilday narrows the preconsonantal subcase to Old Saxon and Old Frisian while accepting the word-final monosyllabic loss for Old English, contrasting regular *meord* 'reward' with the loanword-influenced *mēd* 'reward' [@Kilday2024, pp. 1--3]. CAPR adopts Ringe and Taylor's quality-neutral formulation because it alone generates the back-vowel witnesses, while noting that the front-vowel forms are compatible with both analyses.

Apparent counterexamples are analogical, not phonological: OE *dēor* 'deer', *ār* 'bronze', and *gār* 'spear' show final \emph{-r} from levelling out of inflected forms where the sibilant was word-internal and regularly rhotacized, not from retention of word-final \emph{*z} [@RingeTaylor2014, p. 86, §3.3.1, n. 24]. The change precedes rhotacism ([SC003 EAFRhotacism](#rule-EAFRhotacism)), which Ringe and Taylor place last in this sequence of northern developments [@RingeTaylor2014, p. 87, §3.3.1].

The corpus now witnesses this change directly. The interrogative pronoun 'who' is selected in its nominative singular masculine cell, PGmc \emph{*hwaz} (Gothic \emph{hwas}), precisely the form Ringe and Taylor cite for this loss [@RingeTaylor2014, p. 86, §3.3.1]: the rule lengthens the short nucleus and deletes the sibilant, giving \emph{*hwā}, whence OE *hwā* 'who'. The resulting back vowel never undergoes Anglo-Frisian brightening — "\emph{*hwǣ} does not exist", as Campbell puts it [@Campbell1959, §125, p. 49; @SieversBrunner1965, §137 Anm. 1, p. 129] — so the derivation ends with the attested form. Other members of Ringe and Taylor's witness set remain outside the corpus because it selects oblique or plural cells for them — 'cow' and 'meed', for instance, enter the cascade in inflected forms whose \emph{*z}, where present, is word-internal.

### \CAPRRuleHeading{SC097. Northern monosyllabic final \emph{*z}-loss}{MonosyllabicFinalZLoss} {#rule-MonosyllabicFinalZLoss}

```foma
define MonosyllabicFinalZLoss MonosyllableRewrite(
    [
        {*a}:{*ā} | {*á}:{*ā} |
        {*e}:{*ē} | {*é}:{*ḗ} |
        {*i}:{*ī} | {*í}:{*ḯ} |
        {*o}:{*ō} | {*ó}:{*ō} |
        {*u}:{*ū} | {*ú}:{*ū}
    ],
    OEOnset, {*z}
) .o. [
    {*z} -> 0 || .#. OEOnset EnglishStarVocalic+ _ .#.
];
```

The rule first lengthens a short nucleus standing immediately before word-final \emph{*z} in a monosyllable, then deletes the \emph{*z} after any vowel in a monosyllable. The principal synthetic controls run the change on Ringe and Taylor's own witnesses, fed to the rule in their chronologically correct intermediate shapes. Short-nucleus inputs show both halves of the change at once: \emph{*hwaz} yields \emph{*hwā} and \emph{*hiz} yields \emph{*hī}, each with loss of the sibilant and compensatory lengthening [@RingeTaylor2014, p. 86, §3.3.1]. A form whose nucleus is already bimoric skips the lengthening step and simply loses the sibilant: \emph{*maiz} yields \emph{*mai} at this stage, with its diphthong intact; the attested OE *mā* 'more' arises only later, when the stressed monophthongization ([SC004 EAFAiMonophthongization](#rule-EAFAiMonophthongization)) takes \emph{*ai} to \emph{*ā}. The word 'cow', whose history Ringe and Taylor themselves print with question marks and whose analysis remains disputed, is deliberately not used as a principal control; a long-vowel input of that shape (\emph{*kūz} yielding \emph{*kū}) merely repeats what \emph{*maiz} already demonstrates, and the word's evidentiary weight is discussed in the historical dossier rather than leaned on here.

The corpus derivation of *hwā* 'who' now fixes this rule's position empirically as well as philologically. It stands after [SC020 EAFFinalZDeletion](#rule-EAFFinalZDeletion), since the two losses are historically distinct changes with the unstressed loss earlier [@RingeTaylor2014, pp. 44--45, §3.1.1]. Rhotacism ([SC003 EAFRhotacism](#rule-EAFRhotacism)) follows in the executable cascade as in the historical account: Ringe and Taylor place rhotacism after this loss, at the end of the sequence of \emph{*z}-losses [@RingeTaylor2014, p. 87, §3.3.1], and the cascade composes it after this rule and the intervening final-r lengthening, so a sibilant removed here can never surface as \emph{-r} — were the order reversed, \emph{*hwaz} would rhotacize to \emph{*hwar} and 'who' could never be derived; the negative controls below confirm this. Consonant-final monosyllables are untouched: their nominative \emph{*-z}, where it ever existed, was eliminated before Proto-West Germanic under [SC096 RootNounNomZLoss](#rule-RootNounNomZLoss). In the present late-apocope implementation, the z of
\emph{*deuzą} remains internal here and rhotacizes. That successful
trace must not be mistaken for independent evidence of regular
direct-case r retention. Earlier loss instead exposes final z and
produces the expected r-less direct branch; Ringe and Taylor extend
r from the inflected paradigm. A source-based genitive-plural
\emph{*deuzôⁿ} retains internal z in either order and gives *dēora*
'animals', independently attested in the West Saxon Orosius. Gothic
*diuzam* 'animals' (dative plural) provides the comparative internal-z
witness. OHG *mir* 'me' beside OE *mē* 'me' shows why a German
final-r reflex alone cannot establish English retention
[@RingeTaylor2014, pp. 86--87, 174;
@Stiles2013, pp. 15--16; @Fulk2018, pp. 129--130, §6.16;
@Bosworth1859, p. 20, lines 25--27].

## West Germanic rhotacism

### Historical discussion

Bammesberger states that Germanic \emph{*z} yielded \emph{*r} in intervocalic position in Old English, while final \emph{*z} was generally lost [@Bammesberger1992, p. 39]. Ringe and Taylor argue that this merger of \emph{*z} with \emph{*r} was independent in Norse and West Germanic and belongs after the Proto-West-Germanic stage [@RingeTaylor2014, pp. 52, 98, 102]. Crist likewise places rhotacism after earlier West Germanic \emph{*z}-deletion rules and rejects treating it as an inherited Proto-Northwest-Germanic innovation [@Crist2001, pp. 104--106; @Crist2002, pp. 1, 4].

The internal identifier [SC003 EAFRhotacism](#rule-EAFRhotacism) places the change in CAPR's Early Anglo-Frisian corridor, the operational post-Proto-West-Germanic stage on the English line; historically the change is a West Germanic rhotacism, later than Proto-Germanic. It is also distinct from [SC020 EAFFinalZDeletion](#rule-EAFFinalZDeletion), which removes final \emph{*z} before the surviving medial consonant becomes \emph{*r}.

Barrack states the same complex as his 404 family: \emph{*z} becomes a rhotic R as Proto-Germanic rule 404a [@Barrack1975, p. 101], and R becomes \emph{r} as West Germanic rule 404e [@Barrack1975, p. 102], with the deletions of R stated between them. His two-step treatment, in which an intermediate rhotic persists while the deletions apply, is structurally parallel to the ordering argument from Crist adopted here, though he assigns the first step to Proto-Germanic where Ringe and Taylor argue for independent Norse and West Germanic mergers. He also registers the material directly relevant to this rule's \emph{meorde} witness: his rule 404b, which he grades as resting on "very sporadic" evidence, deletes the rhotic before a voiced dental with compensatory lengthening and so derives \emph{mēd} 'reward', while the alternate development that yields \emph{meord} is referred to his rule 139zc [@Barrack1975, pp. 101--102]. His orderings are formal, not chronological [@Barrack1975, p. 34].

### SC003. West Germanic rhotacism (`EAFRhotacism`) {#rule-EAFRhotacism}

```foma
define EAFRhotacism [
    {*z} -> {*r} || EnglishStarVocalic _ ?
];
```

Breaking supplies the decisive upper boundary. If rhotacism is delayed until after [SC044 OEBreaking](#rule-OEBreaking), PGmc [mízdai]{.recon} ‘meed’ yields [*merde*]{.pred} rather than expected OE *meorde* ‘meed’. Moving rhotacism earlier within the tested range changes no output.

The lexical evidence thus supplies a terminus ante quem but no terminus post quem. The lower boundary rests on the historical analyses cited above: Ringe and Taylor put rhotacism at the end of the sequence of \emph{*z}-losses — "first \emph{*z} was lost in a variety of environments ..., then all surviving \emph{*z} became \emph{*r}" [@RingeTaylor2014, p. 87, §3.3.1] — and Crist observes that the deletions distinguish \emph{*z} from \emph{*r} and so must precede the merger [@Crist2002, pp. 2--3]. The rule is accordingly ordered after the three final-\emph{*z} losses ([SC096 RootNounNomZLoss](#rule-RootNounNomZLoss), [SC020 EAFFinalZDeletion](#rule-EAFFinalZDeletion), and [SC097 MonosyllabicFinalZLoss](#rule-MonosyllabicFinalZLoss)) and before breaking, so that the derivation follows the reconstructed chronology.

## \emph{mn}-dissimilation

### Historical discussion

In the inherited \emph{n}-stem paradigm the zero-grade oblique cells brought
\emph{m} and \emph{n} into direct contact, and in that adjacent cluster the
labial nasal dissimilated to a labial spirant: \emph{mn} > \emph{βn} (surfacing
as \emph{fn}). Old Norse preserves the older paradigmatic distribution, with the
labial confined to the oblique cluster (\emph{himinn} 'heaven' beside dative
\emph{hifni}); Old English and Old Saxon generalized it. Fulk treats the cluster
change among developments common to Germanic, while warning that its surface
results are irregular and that reverse \emph{bn} > \emph{mn} is later well
attested in Northwest Germanic [@Fulk2018, p. 121, §6.11]. The relevant
\emph{heofon} 'heaven' and \emph{mōnaþ} 'month' material is discussed by Campbell
[@Campbell1959, pp. 189, 195, §§470, 484].

The underlying cluster change is therefore late Proto-Germanic / Common
Germanic, not securely a pan-Northwest-Germanic innovation; `PNWGmc` remains a
stable executable identifier only. The lexical evidence does not constrain a
positive local cascade position.

### SC022. Dissimilation of adjacent \emph{mn} (`PNWGmcMnDissimilation`) {#rule-PNWGmcMnDissimilation}

```foma
define PNWGmcMnDissimilation [
    {*m} -> {*β}
        || EnglishStarVocalic _ {*n}
];
```

The rule fires only where \emph{m} stands directly before \emph{n}. It supplies
the labial of \emph{stefn} 'stem, trunk' from the \emph{mn}-cluster of the
\emph{stamn}-family, and it is the historical change behind the labial of
\emph{heofon} 'heaven', which was generalized from the oblique cluster into the
vowel-bearing stem before the Old English vocalic changes. (An earlier
cross-syllable formulation that labialized an intervocalic \emph{m} before a
later nasal has been retired: it simulated paradigm levelling rather than a sound
law.)

Moving [SC022 PNWGmcMnDissimilation](#rule-PNWGmcMnDissimilation) earlier or later leaves every output unchanged. Its executable place in this holding zone is therefore editorial/computational, while its historical classification rests on the handbook account of \emph{mn}-dissimilation.

## Nasal-spirant lengthening

### Historical discussion

Germanic lost nasal consonants before voiceless fricatives twice, in two changes
that are easily confused because their outcomes look alike. Both replace a
sequence of vowel, nasal and fricative with a long nasalized vowel and the
fricative. They differ in date, in geography, and in which fricatives they
affect.

The earlier change is common Germanic and is treated in the opening chapter of
this book, on the Proto-Germanic loss of a nasal before [x]{.recon}. Its results
are shared by every daughter language, and only [a]{.recon}, [i]{.recon} and
[u]{.recon} occur in its input
[@Campbell1959, p. 44, §119; @Fulk2018, p. 55, §4.1;
@Ringe2017, pp. 149--150, §3.2.7].

The later change belongs to the dialects bordering the North Sea, that is to Old
English, Old Frisian and Old Saxon, the group traditionally called Ingvaeonic.
Here the
groups [mf]{.recon}, [ns]{.recon} and [nþ]{.recon} likewise reject the nasal with
compensatory lengthening and nasalization
[@Campbell1959, p. 47, §121; @Fulk2018, p. 72, §4.11;
@SieversBrunner1965, p. 176, §186.1; @Luick1914, p. 276, §301.1]. Ringe and Taylor call it the most obvious phonological
innovation of the northern dialects and list some thirty examples, among them
[gans]{.recon} ‘goose’ and [jugunþi]{.recon} ‘youth’
[@RingeTaylor2014, pp. 139--141]. Campbell describes it as a later change similar
to the common Germanic one, and Fulk as comparable to it; neither treats them as
the same law.

The two are told apart by what the languages outside the North Sea area show. The
common Germanic change left no nasal anywhere, so Old High German has *fūht*
‘damp’ and *fūst* ‘fist’ exactly as Old English does. The later change was
confined to the north, so the cognates of its witnesses keep the nasal: Old High
German *fimf*, *gans*, *ander*, *jugund* answer Old English *fīf* ‘five’, *gōs*
‘goose’, *ōþer* ‘other’, *ġeoguþ* ‘youth’. On this test [funhsti-]{.recon}
‘fist’, whose long vowel is shared by Old High German *fūst*, Dutch *vuist* and
German *Faust*, belongs to the earlier change and not to the North Sea law at all
[@Kroonen2013, p. 160].

Where the vowel was [a]{.recon}, the long nasalized vowel that this law produced
was afterwards rounded to *ō* in Anglo-Frisian, which is why Old English has
*gōs* ‘goose’, *tōþ* ‘tooth’ and *ōþer* ‘other’. That rounding is a third change again,
and it is the same rounding that gives *fōn* ‘seize’ and *þōhte* ‘thought’ from
the common Germanic law and *mōna* ‘moon’ and *spōn* ‘chip’ from inherited long
*ā* before a surviving nasal; Campbell states that it reached all three sources
at one and the same time [@Campbell1959, p. 50, §128 n. 1;
@SieversBrunner1965, p. 33, §26; @Fulk2018, p. 72, §4.11]. It is treated in the
chapter on the rounding of the long nasalized low vowel. That the vowel was
rounded and did not simply merge shows that its nasality survived the law that
created it: as Fulk observes, it did not fall together with the *ā* that came
from [ai]{.recon} [@Fulk2018, p. 55, §4.1]. Ringe and Taylor take the
nasalization to have remained subphonemic until it was lost separately in each
daughter [@RingeTaylor2014, p. 141]. Old Saxon shares the loss of the nasal and
the nasalization, and rounds only variably, which is why the law itself is
described as North Sea Germanic and the rounding as Anglo-Frisian
[@Campbell1959, p. 47, §121; @Fulk2018, p. 72, §4.11].

The North Sea Germanic law is a single connected sound change: in every handbook
account the nasal is lost *with* compensatory lengthening, and the lengthening is
the compensation for the loss. It is stated here as two rules only because the
vowel must be adjusted while the conditioning nasal is still present, before the
nasal can be removed. The order of
[SC026 EAFNasalSpirantLengthening](#rule-EAFNasalSpirantLengthening) before
[SC027 EAFNasalSpirantLoss](#rule-EAFNasalSpirantLoss) is a requirement of the
statement, not evidence for two successive historical stages.

Barrack's cascade concurs on both the geography and the two-law distinction.
He states the North Sea development as Ingvaeonic rule 121, locating it in
the Old English and Old Frisian area with Old Saxon retaining free
variation, and cites \emph{ōþer} among his witnesses [@Barrack1975, p. 44];
he orders it explicitly after his Proto-Germanic rule 119, the common
Germanic nasal loss before the velar fricative
[@Barrack1975, pp. 42--44]. Two differences of framework apply: he models
the change as a window of free variation rather than a categorical law
[@Barrack1975, pp. 21--23], and his orderings are formal rather than
chronological [@Barrack1975, p. 34].

### \CAPRRuleHeading{SC026. North Sea Germanic nasal-spirant law, first step}{EAFNasalSpirantLengthening} {#rule-EAFNasalSpirantLengthening}

```foma
define EAFNasalSpirantLengthening [
    {*a} -> {*ã},
    {*i} -> {*ī},
    {*u} -> {*ū},
    # Stressed variants (*á -> *ã: stress absorbed into length, no stressed
    # long low tier exists):
    {*á} -> {*ã},
    {*í} -> {*ī},
    {*ú} -> {*ū}
        || _ EnglishStarNasal EnglishStarNSGmcSpirant
];
```

The environment is nasal plus [f]{.recon}, [þ]{.recon} or [s]{.recon}. The
fricative [x]{.recon} is excluded: nasal loss before [x]{.recon} is the earlier
change stated as
[SC103 PGmcNasalLossBeforeX](#rule-PGmcNasalLossBeforeX). Campbell names the
groups [mf]{.recon}, [ns]{.recon} and [nþ]{.recon}, Fulk says the change affects
[mf]{.recon}, [ns]{.recon} and [nþ]{.recon}, Sievers and Brunner name the
fricatives [f]{.recon}, [þ]{.recon} and [s]{.recon}, and no example in Ringe and
Taylor's list contains [x]{.recon}
[@Campbell1959, p. 47, §121; @Fulk2018, p. 72, §4.11;
@SieversBrunner1965, p. 176, §186.1; @RingeTaylor2014, pp. 139--141]. As in the
earlier change, only [a]{.recon}, [i]{.recon} and [u]{.recon} occur. The outcome
of [a]{.recon} is the long nasalized [ą̄]{.recon}, which
[SC104 EAFNasalizedLowRounding](#rule-EAFNasalizedLowRounding) later rounds; the
outcomes of [i]{.recon} and [u]{.recon} are written [ī]{.recon} and [ū]{.recon},
their nasality having no further consequence [@Campbell1959, p. 47, §121].

Two witnesses apply in the present corpus. PGmc [gánsz]{.recon} ‘goose’ becomes
[gą̄ns]{.recon} ‘goose’, and PGmc [júgunθ]{.recon} ‘youth’ becomes [júgūnθ]{.recon} ‘youth’. In
*ġeoguþ* ‘youth’ the syllable carrying the lengthened vowel is unstressed, and the length
is given up again by the later shortening of unstressed syllables; Sievers and
Brunner note the same course in *beraþ* ‘they carry’ from [beranþi]{.recon} ‘they carry’
through [berōþ]{.recon} ‘they carry’ [@SieversBrunner1965, p. 176, §186.1 Anm. 3;
@Luick1914, p. 276, §301.1].

If lengthening is stated after the loss of the nasal, it can no longer read
its conditioning environment. The vowel must therefore be adjusted before
that nasal is removed. This is an executable dependency within the
statement of one historical change, not a date for either component.
The earlier experiment's youth output also depended on the retired early
glide-insertion architecture; it is not a current historical boundary.

## Nasal-spirant loss

### \CAPRRuleHeading{SC027. North Sea Germanic nasal-spirant law, second step}{EAFNasalSpirantLoss} {#rule-EAFNasalSpirantLoss}

```foma
define EAFNasalSpirantLoss [
    EnglishStarNasal -> 0 || _ EnglishStarNSGmcSpirant
];
```

The nasal is removed in the environment that conditioned the lengthening, giving
[gą̄s]{.recon} ‘goose’ and [júgūθ]{.recon} ‘youth’. The rule completes the statement of the single
change begun in
[SC026 EAFNasalSpirantLengthening](#rule-EAFNasalSpirantLengthening); the two are
not independent sound laws. The converse test, stating the loss first, merely
reproduces the same two wrong forms. Nothing in the material fixes a later
boundary for the loss.

## The hiatus-breaking \emph{w} of the verba pura

### Historical discussion

The small class of Germanic strong verbs whose roots ended in a vowel, the \emph{verba pura}, reached Northwest Germanic with a morphologically expected hiatus. Ringe and Taylor reconstruct Proto-Germanic \emph{*sēaną} 'to sow' (Gothic *saian*), which the Northwest Germanic lowering of \emph{*ē₁} carried to \emph{*sāaną}; the West Germanic languages then "exhibit innovative consonants that eliminated" the hiatus [@RingeTaylor2014, p. 12]. The repair differs by branch, and the difference dates and localizes the change. Old English and Old Frisian inserted \emph{w}, as in Old English *sāwan* 'to sow' and Old Frisian *sāwinge* 'sowing' beside *grōwinge* 'growth', while Old Saxon and Old High German used \emph{j} (*sāian* 'to sow', *sāen* 'to sow', *sājen* 'to sow') [@RingeTaylor2014, pp. 12, 151]. The insertion of \emph{w} is therefore an Anglo-Frisian development and the consonant of *sāwan* is not inherited; it must not be projected back into the protoform.

The origin of that \emph{w} is neither inherited nor morphological. Þórhallsdóttir, in the standard treatment of the problem, rejects in turn the derivation of the West Germanic \emph{w} from a Proto-Indo-European \emph{u}-perfect [@Thorhallsdottir1993, pp. 115--117], from a \emph{*ue/o}-present [@Thorhallsdottir1993, pp. 117--119], and from the transfer of a preterite \emph{w} into the present [@Thorhallsdottir1993, pp. 121--122]. The \emph{w} "rather has an inner-Germanic phonological explanation" [@Thorhallsdottir1993, p. 136]. It began as an ordinary phonetic glide filling the hiatus, and it began in one narrow environment, before \emph{*u}. The cells in question, as Bremer had already seen, are the first singular and first plural of the present indicative together with the plural of the reduplicated preterite in \emph{*-um}, \emph{*-uþ}, \emph{*-un} [@Thorhallsdottir1993, p. 120]. Þórhallsdóttir sets out the pre-Old English present indicative with the hiatus still intact, first singular \emph{*sā'u}, second \emph{*sā'is}, third \emph{*sā'iþ}, first plural \emph{*sā'um}, second plural \emph{*sā'iþ}, third plural \emph{*sā'anþ}, and observes that "the glide \emph{w} was a natural hiatus filler before the \emph{u} of the endings of the 1st person singular and plural" [@Thorhallsdottir1993, p. 127]. The preterite stem \emph{*seuwun} arose by the same insertion before the \emph{*u} of the plural endings [@Thorhallsdottir1993, p. 126].

From those few cells the \emph{w} was carried through the whole paradigm by analogy. Three forces converge. Levelling proceeded out of the \emph{*u}-cells themselves; the preterite stem \emph{*seuw}, \emph{*seuwun} "would have assisted in extending the new \emph{w} to all forms of the present paradigm" and to the preterite participle; and verbs with an etymological \emph{*w}, above all *flōwan* 'to flow' from the root \emph{*pleu-}, exerted their own attraction [@Thorhallsdottir1993, p. 127]. The result, complete already in pre-Old English, is the uniform pattern \emph{*sāwan}, \emph{*seuw}, \emph{*seuwun}, \emph{*sāwan-} [@Thorhallsdottir1993, p. 136]. Old Frisian inherits the same generalized type, so that its \emph{w} and the Old English \emph{w} are one Anglo-Frisian event [@Thorhallsdottir1993, pp. 130, 134]. The scattered \emph{w}-forms of Old High German are a separate and later inner-German development and are not to be identified with it [@Thorhallsdottir1993, pp. 119, 123].

This layering matters for how the rule below should be read. Old English citation forms are infinitives, and the infinitive \emph{*sā'an} is precisely one of the cells that never received \emph{w} by the phonological rule, so the \emph{w} of *sāwan* 'to sow' is analogical. The rule therefore models the outcome of the generalization, and its environment, any vowel after \emph{ā}, is a citation-form proxy for a paradigm-wide result. It is not a reconstruction of the conditioning of the original insertion.

The chronology is fixed on both sides by Ringe and Taylor. The \emph{w} must postdate the West Germanic loss of intervocalic \emph{*w}, or the new glide would itself have been swept away [@RingeTaylor2014, p. 151, n. 9]; and it "must have occurred early enough to prevent fronting of \emph{*ā}" in pre-Old English [@RingeTaylor2014, p. 151]. The whole reason *sāwan* 'to sow', *cnāwan* 'to know', *blāwan* 'to blow', and *māwan* 'to mow' keep their back vowel is that the \emph{w} was already in place when the North Sea Germanic fronting applied. Since it is the generalized \emph{w} that stands in the infinitive, this later boundary constrains the generalization itself. The rule accordingly stands before the fronting in the cascade, even though on the present corpus the two orders happen to produce the same outputs, since the fronting rule as implemented does not touch a prevocalic \emph{ā} in any case; the ordering encodes the historical chronology, and no corpus-internal contrast demonstrates it. That chronology rests on Ringe and Taylor alone, for Þórhallsdóttir's chapter nowhere discusses the fronting of \emph{*ā} and supplies no independent evidence for the order.

### \CAPRRuleHeading{SC102. Generalized hiatus-breaking \emph{w} after long \emph{ā}}{EAFHiatusWInsertion} {#rule-EAFHiatusWInsertion}

```foma
define EAFHiatusWInsertion [
    [..] -> {*w} || {*ā} _ EnglishStarVocalic
];
```

The rule is fed by [SC024 PNWGmcLongELowering](#rule-PNWGmcLongELowering), which creates the \emph{ā}-initial hiatus it repairs; [sḗaną]{.recon} 'to sow' passes through \emph{*sāaną} to \emph{*sāwaną} on its way to *sāwan* 'to sow'. Displaced before the lowering, the rule can never apply, since the root vowel is still \emph{*ē} and no hiatus after \emph{ā} exists, and the derivation loses its consonant altogether.

Historically, the generalized \emph{w} put forms like *sāwan* 'to
sow' in the blocking environment of
[SC101 EAFLongAFronting](#rule-EAFLongAFronting). The current
fronting definition also leaves open hiatus untouched, so the final
output does not independently demonstrate the order of these two
executable rules. The corpus carries *sāwan* as the diagnostic witness
of the class; *cnāwan* 'to know', *blāwan* 'to blow', *māwan* 'to mow',
*wāwan* 'to blow (of wind)', and *þrāwan* 'to turn' instantiate the
same generalized pattern [@RingeTaylor2014, p. 151].

## North Sea Germanic nasalization of long \emph{ā} before a nasal

### Historical discussion

In the dialects along the North Sea coast the long low vowel \emph{*ā} —
centrally the vowel produced from \emph{*ē₁} by the Northwest Germanic lowering
— was nasalized when a nasal consonant followed and survived. The nasalized
vowel was afterwards rounded in Anglo-Frisian, which is why Old English has
*mōna* ‘moon’, *mōnaþ* ‘month’ and *spōn* ‘spoon’ against Old High German
*māno* ‘moon’, *mānōd* ‘month’, *spān* ‘spoon’ and Old Norse *máni* ‘moon’, *mánaðr* ‘month’, *spánn* ‘spoon’. Campbell
describes the split of Germanic \emph{ǣ¹} before nasals in these terms and
identifies the vowel that the rounding operated on as a nasalized and unrounded
[ą̄]{.recon} [@Campbell1959, p. 50, §127; p. 50, §128 n. 1]. Fulk places the
rounded outcome of \emph{*ǣ} before nasals among the Anglo-Frisian changes and
derives it from an earlier nasalized vowel [@Fulk2018, pp. 72--73, §4.12].

The nasalization and the rounding have different geographies, and separating
them resolves an apparent disagreement in the handbooks. Ringe and Taylor state
that stressed low vowels were nasalized in the northern West Germanic dialects,
Old Saxon among them [@RingeTaylor2014, p. 142, §5.1.2]; Old Saxon accordingly
shows *ōdar* ‘other’ and *sōd* ‘true’ beside unrounded *quān* ‘wife’ and *sāno*
‘immediately’ [@RingeTaylor2014, pp. 150--151]. What Old Saxon shares is the
nasalization; what it shares only in part is the rounding, and for the vowel
inherited from Proto-Germanic it does not share the rounding at all
[@Campbell1959, p. 44, §119; @Fulk2018, p. 72, §4.11]. The nasalization stated
here is therefore North Sea Germanic, and the rounding treated in the chapter on
the long nasalized low vowel is Anglo-Frisian.

The nasalization is the conditioned counterpart of the fronting of oral
\emph{*ā} treated in the fronting chapter: a following nasal gives nasalization
and eventual rounding, and its absence gives fronting. Together the two exhaust
the fate of the old low vowel in this area. The comparative material does not
order the two branches against each other, and no such ordering is claimed here.

### \CAPRRuleHeading{SC025. Nasalization of long \emph{ā} before nasals}{EAFLongANasalRounding} {#rule-EAFLongANasalRounding}

```foma
define EAFLongANasalRounding [
    {*ā} -> {*ã} || _ EnglishStarNasal
];
```

The rule consumes the \emph{*ā} created by
[SC024 PNWGmcLongELowering](#rule-PNWGmcLongELowering): displacing the lowering
after this rule leaves the nasalization without an input, and [mḗnōθz]{.recon}
‘month’ surfaces as [*mānaþ*]{.pred} in place of OE *mōnaþ* ‘month’, [spḗnuz]{.recon}
‘spoon’ as [*spān*]{.pred} in place of *spōn* ‘spoon’. Its output is consumed in turn by
[SC104 EAFNasalizedLowRounding](#rule-EAFNasalizedLowRounding), which supplies
the rounded vowel that the two words actually show.

Equally important is what the rule must precede. The monophthongization of
\emph{*ai} in [SC004 EAFAiMonophthongization](#rule-EAFAiMonophthongization)
creates a new long \emph{ā}, and that vowel was never nasalized and never
rounded before nasals: *stān* ‘stone’ and *hām* ‘home’ keep \emph{ā}. Stating
the monophthongization before this rule makes the new vowel eligible for
nasalization and hence for rounding, and the cascade then wrongly yields
[*stōn*]{.pred} and [*hōm*]{.pred}. This is the same chronological inference
Campbell draws for the fronting: the treatments of the old low vowel were
complete, or at least under way, before \emph{ai}-monophthongization supplied a
new one [@Campbell1959, pp. 52--53, §132; @RingeTaylor2014, pp. 169--170].

## Anglo-Frisian rounding of the long nasalized low vowel

### Historical discussion

Three separate developments described in earlier chapters end in the same
sound: a long, nasalized, low vowel. The oldest is the Proto-Germanic loss of a
nasal before [x]{.recon}; the second is the North Sea Germanic nasal-spirant
law; the third is the nasalization of the inherited long *ā* before a nasal that
survived. In Old English and Old Frisian all three surface as *ō*, and Campbell
states the unification without qualification: the nasalized vowel became
identical with the *ō* inherited from Proto-Germanic already in prehistoric Old
English, and the same change affected the nasalized vowel of the Proto-Germanic
law and the nasalized vowel of the Ingvaeonic law at one and the same time
[@Campbell1959, p. 50, §128 n. 1]. One later sound change therefore accounts for
all three, and the appearance of three independent roads to *ō* is an illusion
created by looking only at the Old English surface.

That the intermediate vowel was nasalized and unrounded is shown by a form in
which it was shortened very early. Campbell's example is *samcucu* ‘half alive’,
where the shortened reflex is *a* and never *o*; the vowel that the earlier laws
produced was therefore a nasalized [ą̄]{.recon}, and the rounding is a distinct
and later event [@Campbell1959, p. 50, §128 n. 1]. Sievers and Brunner describe
the same nasalized long vowel and its rounded Old English outcome
[@SieversBrunner1965, p. 33, §26; p. 58, §64].

The geography is Anglo-Frisian. Old Saxon nasalized its stressed low vowels
along with the rest of the northern West Germanic area
[@RingeTaylor2014, p. 142, §5.1.2], and it shares the loss of the nasal in both
of the earlier laws; the categorical, systematic rounding, however, it does not
share. For the
Proto-Germanic nasalized low vowel Old Saxon retains *ā* consistently, and for
the vowel created by the nasal-spirant law it has *ā* or *ō* according to word
and dialect, while Old English and Old Frisian have *ō* throughout
[@Campbell1959, p. 44, §119; @Fulk2018, p. 72, §4.11]. That partial and
lexically variable Old Saxon rounding is comparative evidence bearing on the
innovation rather than participation in it. Ringe treats the rounding
as a parallel development of the diverging northern dialects and locates it in
the northernmost of them, that is in Anglo-Frisian
[@Ringe2017, pp. 149--150, §3.2.7; @RingeTaylor2014, p. 142, §5.1.2]. Luick
groups the whole set of changes among those peculiar to the Anglo-Frisian
dialect group and notes that the nasalized vowel later gave up its nasality
[@Luick1914, p. 276, §301.1]. The rounding is accordingly Anglo-Frisian, and the
nasalization that feeds it is the wider North Sea Germanic property.

Ringe and Taylor confirm that a single rounding covers all the sources: the
rounding affected the nasalized low vowels of the nasal-spirant law, the
nasalized low vowels of the accompanying list, and the reflexes of
Proto-Germanic \emph{*/anh/} alike [@RingeTaylor2014, p. 142, §5.1.2]. The
condition on the input is nasality and nothing else, which is why the long *ā*
that Old English later won from [ai]{.recon} escapes: that vowel was oral, and
it came into being after the rounding had run its course. Fulk makes this the
central argument for the long survival of the nasality, since the nasalized
vowel developed to *ō* and did not fall together with Old English *ā* from
[ai]{.recon} [@Fulk2018, p. 55, §4.1].

### \CAPRRuleHeading{SC104. Rounding of the long nasalized low vowel}{EAFNasalizedLowRounding} {#rule-EAFNasalizedLowRounding}

```foma
define EAFNasalizedLowRounding [
    {*ã} -> {*ō}
];
```

The rule is unconditioned, since the vowel it operates on exists only where one
of the three earlier changes created it. Its inputs arrive from
[SC103 PGmcNasalLossBeforeX](#rule-PGmcNasalLossBeforeX), from
[SC026 EAFNasalSpirantLengthening](#rule-EAFNasalSpirantLengthening) and from
[SC025 EAFLongANasalRounding](#rule-EAFLongANasalRounding), and each of those
three stands in a feeding relation to it: stated before any one of them, the
rule leaves that source's nasalized vowel untouched and the cascade returns no
form at all for its witnesses.

Four lexemes in the present corpus reach Old English through this rule, and
between them they witness all three sources.
[gánsz]{.recon} ‘goose’ arrives as [gą̄s]{.recon} ‘goose’ from the North Sea Germanic
law and gives *gōs* ‘goose’; [mḗnōθz]{.recon} ‘month’ arrives as [mą̄nōþ]{.recon} ‘month’ and
gives *mōnaþ* ‘month’; [spḗnuz]{.recon} ‘spoon’ arrives as [spą̄nu]{.recon} ‘spoon’ and gives
*spōn* ‘spoon’. The Proto-Germanic law contributes [θánxtē]{.recon} ‘thought’, the preterite of
the verb ‘to think’, which arrives as [θą̄xtē]{.recon} ‘thought’ and gives *þōhte*
‘thought’. That is the very form cited for this rounding, beside Old Frisian
*thochte*, and it is the evidence that the vowel did not fall together with the
*ā* of *stān* ‘stone’ [@Fulk2018, p. 55, §4.1; @Campbell1959, p. 44, §119]. The other
firing of the Proto-Germanic law, the high vowel of *fȳst* ‘fist’, does not
reach this rule at all.

The counterpart is what the rule leaves alone. [stáinaz]{.recon} ‘stone’ and
[xáimaz]{.recon} ‘home’ acquire their long *ā* from
[SC004 EAFAiMonophthongization](#rule-EAFAiMonophthongization), which follows
this rule, and their vowel was never nasalized; they surface as *stān* ‘stone’ and
*hām* ‘home’. Placing the monophthongization before the nasalization and the rounding
makes that vowel eligible and the cascade then yields [*stōn*]{.pred} and
[*hōm*]{.pred}, which is the chronological inference Campbell draws for the
treatments of the old low vowel generally
[@Campbell1959, pp. 52--53, §132; @RingeTaylor2014, pp. 169--170].

## North Sea Germanic fronting of long \emph{ā}

### Historical discussion

Long after the Northwest Germanic lowering of \emph{*ē₁} to \emph{*ā}, the dialects of the North Sea coast fronted the surviving oral \emph{*ā} to a low front vowel: West Saxon \emph{ǣ} in *dǣd* 'deed', *slǣpan* 'to sleep', *lǣtan* 'to let', *rǣdan* 'to read', and *mǣl* 'meal', against Anglian, Kentish, and Old Frisian \emph{ē} (*dēd* 'deed', *slēpa* 'to sleep', *jēr* 'year') [@RingeTaylor2014, pp. 146--150; @Campbell1959, pp. 50--51, §128]. Old Saxon and Old High German keep the back vowel (Old Saxon *dād* 'deed', Old High German *tāt* 'deed', *slāfan* 'to sleep', *lāzan* 'to let'), but sporadic Old Saxon spellings in ⟨e⟩ show that the fronting lapped unevenly into Old Saxon territory [@RingeTaylor2014, p. 150]. The change is therefore a North Sea Germanic development rather than an exclusively Anglo-Frisian one, though only Old English and Old Frisian carry it through systematically.

The fronting affected stressed, non-nasalized \emph{*ā}; nasalized \emph{*ą̄} was instead rounded, as treated in the rounding chapter. Ringe and Taylor further establish a conditioning by a following \emph{*w}. Before \emph{*w} plus a back or non-high vowel the \emph{*ā} was retained: the clearest witnesses are the *verba pura* — *sāwan* 'to sow', *cnāwan* 'to know', *blāwan* 'to blow', *māwan* 'to mow', *þrāwan* 'to turn' — together with *clāwu* 'claw' [@RingeTaylor2014, p. 151]; the simplest hypothesis, which Ringe and Taylor adopt from Hogg, is that fronting never occurred in that environment [@RingeTaylor2014, p. 151; @HoggGrammar1992, p. 81]. Before \emph{*w} plus a high front vocalic, by contrast, the fronting did apply: \emph{*lēwijaną} 'to betray' (Gothic *lēwjan* 'to betray', Old High German *gilāen* 'to betray') yields West Saxon *lǣwan* 'to betray', and the same environment appears in *eltǣwe* 'entire' and *brǣw* 'eyelid' [@RingeTaylor2014, p. 150]. Both sides of the condition are encoded in the rule below and witnessed in the corpus. Bennett states the retaining environment independently from the West Saxon evidence alone, and slightly more broadly: West Saxon "shows \emph{ǣ} as a regular isolative development of IE \emph{ē} but has \emph{ā} before \emph{w} or \emph{g} plus a back vowel", with the paradigmatic alternation *wǣg* 'wave' beside plural *wāgas* 'waves' [@Bennett1950, p. 235, n. 6]. The rule below encodes the \emph{w} environment, for which the corpus supplies witnesses on both sides; the parallel \emph{g} environment is left for separate treatment.

Whether this fronting restored a front vowel that had earlier been backed, or whether — as Fulk argues — the North Sea dialects simply retained an old front \emph{*ǣ} that was never backed at all, is the same dispute recorded in the lowering chapter [@Fulk2018, pp. 60--61, §4.6; @Campbell1959, pp. 50--51, §§128--129]. On the retention analysis this chapter's change dissolves into the non-event of staying put; the present model follows Ringe and Taylor's two-step reconstruction, on the strength of the runic evidence for an early [aː] and the place-adverbs *þǣr* 'there' and *hwǣr* 'where' [@RingeTaylor2014, pp. 13--14].

### \CAPRRuleHeading{SC101. Fronting of long \emph{ā} outside nasal and \emph{w} environments}{EAFLongAFronting} {#rule-EAFLongAFronting}

```foma
define EAFLongAFronting [
    {*ā} -> {*ǣ} || _ [EnglishStarConsonant - EnglishStarNasal - {*w}],
    {*ā} -> {*ǣ} || _ {*w} EnglishIUmlautTrigger
];
```

The first clause fronts \emph{*ā} before any oral consonant other than \emph{*w}; the second admits the fronting before \emph{*w} exactly when a high front vocalic follows. The two corpus witnesses of the \emph{w} condition form a minimal contrast. [sḗaną]{.recon} 'to sow', whose hiatus-filling \emph{w} is supplied by [SC102 EAFHiatusWInsertion](#rule-EAFHiatusWInsertion), reaches this rule as \emph{*sāwaną} and is left unfronted, surfacing as *sāwan* 'to sow'; were the \emph{w}-block removed, the cascade would deliver [*sǣwan*]{.pred} instead. [lḗwijaną]{.recon} 'to betray', whose inherited \emph{w} is followed by \emph{*i}, is fronted by the second clause to \emph{*lǣwijaną} at this rule's own stage — before, and independently of, the much later i-umlaut — and surfaces as *lǣwan* 'to betray'.
The rule consumes the \emph{*ā} created by [SC024 PNWGmcLongELowering](#rule-PNWGmcLongELowering); displaced before the lowering, it has nothing to front, and [skḗpą]{.recon} 'sheep' surfaces as [*sċāp*]{.pred} rather than OE *sċēap* 'sheep', [jḗrą]{.recon} 'year' as [*ġār*]{.pred} rather than *ġēar* 'year', [slḗpaną]{.recon} 'to sleep' as [*slāpan*]{.pred} rather than *slǣpan* 'to sleep'.

Two later boundaries carry real historical content. First, the fronting must precede the completion of [SC004 EAFAiMonophthongization](#rule-EAFAiMonophthongization): the \emph{ā} that arose from \emph{*ai} was never fronted — *stān* 'stone', *hām* 'home', *lāþ* 'hostile', *rāp* 'rope', *tācn* 'token', *gāst* 'spirit' all keep the back vowel. Campbell draws exactly this chronological inference [@Campbell1959, pp. 52--53, §132], and Ringe and Taylor endorse it as cogent [@RingeTaylor2014, pp. 169--170]; in the present cascade the inference is enforced by rule order, and displacing the fronting after the monophthongization wrongly yields [*lǣþ*]{.pred}, [*rǣp*]{.pred}, [*tǣcn*]{.pred}, [*sǣwol*]{.pred}, and [*ġēast*]{.pred}. Historically the two changes may well have overlapped in time; the discrete ordering is the grammar's way of stating that inherited \emph{ā} had been fronted before the new \emph{ā} arose.

Second, the fronting must precede [SC056 OEWsPalatalDiphthongization](#rule-OEWsPalatalDiphthongization), which operated on the already-fronted vowel: \emph{ǣ} > \emph{ēa} after the palatals, as in *sċēap* 'sheep' and *ġēar* 'year' [@Campbell1959, pp. 69--70, §185; @RingeTaylor2014, pp. 215--216, §6.5.1]. Displaced after the diphthongization, the cascade yields [*sċǣp*]{.pred} and [*ġǣr*]{.pred} instead.

\newpage

# Chapter 4. From Anglo-Frisian to Old English


## Historical interval

This chapter follows the English daughter from the required Anglo-Frisian
ancestor through prehistoric English to attested Old English. It includes
changes earlier than the manuscript period, not merely changes within it.
West Saxon is the principal target; each comparison still requires its actual
dialect, paradigm cell and evidential status.

## Scope and dialect variation

Not every change in this chapter has pan-Old-English scope. Some changes — most
notably ordinary West Saxon palatal diphthongization and parts of the
back-mutation history — are specifically West Saxon or more broadly southern
Old English phenomena. The diphthong corridor also represents earlier West
Germanic feeders; a West Saxon final outcome does not date every feeder to
West Saxon [@RingeTaylor2014, pp. 41--42, 65--66, 171--173, 215--217].
(The West Saxon palatal-glide
spellings, SC016, belong to the written surface of Old English and are treated
in Chapter 5.)

The ordinary target is West Saxon. The two orders in this book compare
chronologies for that same variety, not histories in different dialects.
An early form from another dialect can preserve an ancestral state of
West Saxon, but its early date does not establish that relationship.
The lexical discussions distinguish attested and reconstructed West Saxon
targets, comparative evidence for a named ancestral state, specifically
regional innovations, and witnesses whose affiliation is uncertain. They
identify older comparative selections explicitly as exceptions.

The distinction between West Saxon and Anglian comparanda requires the
actual text and dialect, not merely a regional label. Hogg discusses the
limits of the traditional divisions and the evidence for the principal
textual varieties [@HoggGrammar1992, pp. 3--8, §§1.5--1.12].

## Chapter structure

The changes in this chapter fall into several natural historical subgroups,
though the boundaries between them are not always sharp:

Prehistoric English contraction and fronting:
Completed stressed \emph{*ai > *ā} is now adopted on the English daughter
in [SC004 EAFAiMonophthongization](#rule-EAFAiMonophthongization).
The new long vowel is distinguished from inherited oral long vowels;
the source milestones allow overlap with their earlier restructuring
[@Campbell1939, pp. 90–91; @RingeTaylor2014, pp. 170–171].
This placement leaves possible conditioned ancestral onset and the
runic interpretation qualifications explicit
[@Versloot2017, pp. 295–297, 318].

Early Old English changes linked to the Anglo-Frisian inheritance:
Changes that feed directly on, or are closely related to, Anglo-Frisian
brightening (SC043), whose section follows the earlier vowel developments
at its adopted executable position in this chapter.
The \emph{*awj} resolution, \emph{*au} fronting and diphthong operations
currently execute before ordinary-a brightening. They cannot be described as
consuming its output. Their histories combine earlier glide reanalysis with
English diphthong realization [@Campbell1959, pp. 44--47;
@RingeTaylor2014, pp. 65--66, 171--173].
The conventional breaking/restoration account instead presupposes fronted
\emph{*æ}. English plain-a/au process identity and inherited stem identity
remain separate questions.

A coordinated formalization of ordinary \emph{*a} fronting and
\emph{*au} fronting with its completion has now been tested over the
selected lexical material. Its twenty au paths wait until the ordinary
fronting corridor and then converge with the current derivations before
breaking. This establishes computational compatibility, not historical
event identity. The production serialization remains unchanged, and the
unstressed and surviving-long-final fronting components are not dated
from this test. The completed ordinary stressed component is now independently
characterized on the English daughter. Its English-episode interpretation remains
explicitly dependent on its contraction and nucleus premises
[@Campbell1939, pp. 90–91; @Campbell1959, p. 52;
@RingeTaylor2014, pp. 170–175].

The earlier unstressed contribution is not the complete unstressed law:
[SC070 OEUnstressedFrontingEarly](#rule-OEUnstressedFrontingEarly) separately
implements fronting before heterosyllabic nasals, whereas the coda-nasal
history protects other endings [@Campbell1959, pp. 140--141].
The retained final-vowel helper connects unrounding's carried quantity to
later shortening and merger; it does not establish an independent historical
long-a fronting [@RingeTaylor2014, pp. 58--59, 299--300].

Old English consonantal changes:
Velar palatalization (SC052), palatalization of `*sk` (SC051), j-cluster
coalescence (SC057), and related changes produce the characteristically
Old English consonant phonemes. Hogg discusses these as OE consonant changes
with class-specific conditions and chronology [@Hogg1979, pp. 90–111].

Old English i-umlaut and its context:
The i-umlaut changes vowels under a following high front vocoid; paradigm
alternations are evidence for that phonological conditioning, not grammatical
conditions on the law [@Campbell1959, pp. 69--72, §§190--197;
@RingeTaylor2014, p. 222]. Ordinary West Saxon palatal diphthongization
precedes mutation in the handbook account, while the later treatment of some
mutation products after *sċ* follows it [@Fulk2018, p. 74;
@Campbell1959, pp. 68--69; @RingeTaylor2014, pp. 215--217, 235].
The adopted cascade now places the ordinary component before mutation and
retains the late approximation afterward. Gift enters with the earlier-raised
vowel, following Ringe's explicitly PGmc reconstruction
[@Ringe2017, p. 135, pp. 151–153]. Its lexical section discusses the
published e-alternatives and the confidence in this choice.

Syncope, apocope and weak-vowel quality:
Mutation precedes the ordinary high-vowel losses: a subsequently lost
\emph{*i} has already fronted the root, as in *fȳlþe* 'filth'.
The former conventional working sequence distinguished ordinary nonhigh
syncope (SC114), high-vowel apocope (SC063) and heavy/open high-vowel
syncope (SC065). The adopted quantitative account instead gives SC063
one final/medial operation, preserving heavy--light--light *hēafudu*
'heads' and distinguishing the following-heavy *nētna* 'of livestock'.
Early medial shortening belongs to SC072 through its separate component
SC117; SC065 remains only a trace anchor
[@Fulk2010, pp. 129--134, 140--142; @Goering2016, pp. 186--188;
@Goering2023, pp. 67--68].
These are prehistoric Old English changes, not simply late literary
reductions toward Middle English. The former dental and heavy pre-\emph{*l}
fragments implement the same high-vowel event and are no longer separate
active deletions. Later light-syllable pre-\emph{*l} loss (SC066) retains
its own consonant and openness conditions
[@HoggGrammar2011, pp. 220--227, §§6.14--6.25;
@SieversBrunner1965, pp. 132--133, §159; @Luick1914, pp. 310--311, §336].

The trisyllabic analysis remains disputed: Fulk's conservative Mercian
evidence, Ringe and Taylor's syncope-before-apocope account, and Hogg's
tentative phonological alternative are discussed with SC063.
Early weak front-vowel unrounding and later lowering are distinct
quality processes (SC074), linked to transmitted mutation under SC055,
not additional syncopes. The early unrounding support component is printed
at SC115; its separately positioned stress decoder is technical.
Ordinary nonhigh loss now also removes compound \emph{*a}; the former
early proxy (SC037) is an identity trace anchor. Positional realization
of inherited \emph{*b} is computed afterward (SC049) without postnasal
hardening of existing fricatives or a newly dated lenition law
[@HoggGrammar2011, pp. 29--30, §§2.53--2.54, p. 219, §6.10;
@Campbell1959, pp. 179--181, §§444--448].

Across this chapter the densest independent parallel is Barrack's West
Saxon cascade, whose focus — West Saxon to the beginning of the eleventh
century [@Barrack1975, p. 19] — coincides with the present target. His
statements most relevant here include velar palatalization as rule 170a
[@Barrack1975, p. 57]; back umlaut as rules 210 and 220
[@Barrack1975, pp. 63--66]; the \emph{weor-} > \emph{wur-} development as
rule 320, his showcase for progressively widening environments
[@Barrack1975, pp. 75--76, 23--25]; high-vowel apocope and syncope of
originally long vowels as rules 345 and 358 [@Barrack1975, pp. 85--91];
and, among the late consonant adjustments, \emph{sk}-metathesis in
\emph{fiscas}/\emph{fixas} 'fishes' as rule 440b [@Barrack1975, p. 113],
the \emph{bringþ}-type dissimilation as 477a [@Barrack1975, p. 123],
stop fortition of the \emph{fint}-type as 481.1
[@Barrack1975, pp. 124--125], and the nasal assimilation of \emph{efn} >
\emph{emn} 'even' as 484d [@Barrack1975, p. 127]. On r-metathesis
(rule 459.1) he records that the relative order of breaking and metathesis
varies by dialect in the \emph{beornan}/\emph{birnan} 'to burn' family
[@Barrack1975, pp. 115--117], a conditioning-relevant observation held for
separate adjudication in the Barrack dossier. His orderings are formal, not
chronological [@Barrack1975, p. 34], and are cited here as corroborating
statements of conditioning, never as dating evidence.

## The English partial chains

The working historical scaffold has several connected chains, not one
uniquely demonstrated total order. Their evidential strength differs.
An explicit handbook derivation, a contrast between original and secondary
vowels, and the survival of a modeled output are not interchangeable
arguments [@RingeTaylor2014, pp. 170–173, 215–237;
@Hogg1979, pp. 100–110].

| Historical relation | Evidence and interpretation | Limitation |
|---|---|---|
| Coronal assimilation before inherited ww reanalysis | Four and the second-person pronoun have assimilated inputs to vocalization | Does not date every j-created geminate |
| Inherited-long restructuring before completed ai contraction | New ai-derived long a escapes inherited-long fronting | Temporal overlap is possible |
| Completed ai contraction before ordinary short fronting | Conventional Campbell chain | Depends on the diphthong-nucleus premise |
| Ordinary fronting before breaking/restoration | Conventional English reconstruction | Never-fronted and restored outputs can coincide |
| Breaking before ordinary palatal diphthongization before mutation | Broken inputs and worked handbook vowel histories | Does not date every consonantal palatal layer |
| Mutation before the later sc treatment | Ai-derived mutation products such as sheath | Exact later conditioner remains unresolved |
| Initial productive palatal cutoff before mutation-created fronts | Unrounded mutation vowels are the stronger controls | Medial fricative merger is a separate problem |

The first three relations are supported and qualified by the earlier
vowel accounts [@RingeTaylor2014, pp. 41–42, 65–66, 170–173;
@Campbell1939, pp. 90–91]. The palatal and mutation relations require
their own evidence [@Luick1914, pp. 162–163; @Fulk2018, p. 74;
@RingeTaylor2014, pp. 215–217, 235; @Hogg1979, pp. 100–110].
The table states the defended historical targets; it does not claim that
every present executable proxy already realizes them faithfully.

## Early glide history and the English outcome

The diphthong corridor includes inherited ww, assimilated ww and geminates
created later before j. These inputs must be distinguished before assigning
one date to their long-vowel outputs. Ringe and Taylor describe inherited
glide reanalysis separately from the English realization of its products
[@RingeTaylor2014, pp. 41–42, 65–66, 171–173].
The model now separates the earlier reanalysis from English realization.

| Witness | Adopted earlier checkpoint | Later English outcome | What it tests |
|---|---|---|---|
| Four | Assimilated ww is reanalyzed as eu plus w | fēower ‘four’ | Assimilation feeder and retained glide |
| Hew | Inherited a plus ww gives au plus w | hēawan ‘hew’ | Reanalysis distinct from English realization |
| You | Vocalized iu plus w with a surviving final i before apocope | ēow ‘you’ | Prosody/apocope compatibility, not merely quantity |
| Hue | Later j-gemination creates a distinct glide input | hīew ‘hue’ | Negative control for the earlier inherited-ww subset |
| Hay | Later awj history remains separate | hīeġ ‘hay’ | Gemination and secondary glide resolution |

These are existing lexical witnesses, not new corpus admissions.
The current spelling differences also require their actual dialectal
interpretation [@Campbell1959, pp. 44–47;
@RingeTaylor2014, pp. 41–42, 57–58, 171–173].
The reconstructed West Saxon strew target is a computational control,
not an additional attested form.

The completed decomposition replaces the old consonantal-ww apocope
proxy with the historical condition: a short final high vowel after a
heavy syllable in a sentence-unstressed, phonologically final word.
You selects that weak-final context independently of its unchanged PGmc
reconstruction. Thus \emph{*iuwi} loses the final vowel to give
\emph{*iuw} before mutation. A proclitic context retains the vowel, as
in *ymbe* 'around'; weak-final *and* 'and' and stressed *ġiest* 'guest' /
*fȳr* 'fire' check the positive and negative conditions
[@RingeTaylor2014, pp. 41--42, 55, 57--58; @Campbell1959, p. 283].

The computational retained-i counterfactual for you yields a predicted
[*īei*]{.pred}, not a source-backed strong Old English spelling: the
existing w-loss before i intervenes before mutation. It tests the
represented alternative context, not an additional attestation.
Unmarked evaluation explicitly selects strong-final citation context;
absence of an acute is never used to infer sentence stress.
All selected final outputs remain unchanged.

The later realization paths are now explicit. Chew, dew, four, hew and
you complete their earlier products through
[SC032 OEDiphthongLeveling](#rule-OEDiphthongLeveling).
[SC033 OEEwLongDiphthong](#rule-OEEwLongDiphthong) supplies the
separate j-created offglide reanalysis for *hīew* 'hue'.
The selected input is inherited PGmc \emph{*xíwją}; its path is
\emph{*xíwwją} to \emph{*xíuwją}, then long \emph{*xīowją}
through [SC110 OEJGlideIO](#rule-OEJGlideIO), before mutation
gives the West Saxon long \emph{īe} reflex. Ringe and Taylor
explicitly give the inherited i and long-io chain while leaving its
phonemic analysis unclear [@RingeTaylor2014, pp. 53, 250].
Orel's and Kroonen's e reconstructions are real alternatives,
and Fulk disputes traditional geminate dismantling; these
qualifications are discussed in the lexical account
[@Orel2003, pp. 171--172; @Kroonen2013, p. 224;
@Fulk2018, pp. 59, 71--72].
Knee instead selects the
regular dative *cneowe* 'knee (dat.sg.)': its short pre-ending
diphthong comes from [SC044 OEBreaking](#rule-OEBreaking), not
singleton lengthening. The long endingless *cnēo* 'knee' and
analogically restored final \emph{w} in *cnēow* 'knee' remain a separate
paradigm comparison; later long obliques must not be confused with
the selected short cell
[@Campbell1959, pp. 232--233; @HoggGrammar2011, pp. 21--22, 86;
@RingeTaylor2014, pp. 187--188, 387].
[SC111 PWGmcEndinglessAw](#rule-PWGmcEndinglessAw) now supplies straw's
regular endingless \emph{*strau}, feeding ordinary English realization
to reconstructed \emph{*strēa}. The comparison remains attested
*strēaw* 'straw': its restored final \emph{w} belongs to paradigm
levelling, so this regular derivation explicitly mismatches the target.
The sources mark the free regular simplex and short obliques as
unattested; the compound *strēaberige* 'strawberry' is not substituted
for the selected noun
[@Campbell1959, pp. 232--233; @SieversBrunner1965, pp. 49, 110;
@RingeTaylor2014, pp. 172--173, 387].
The three ‘show’ cells instead follow the inherited geminate through
[SC031 Inherited short-Vww reanalysis](#rule-OEWWSimplification).
The singleton dictionary stems are separate comparative proposals,
not evidence for the retired singleton-lengthening proxy
[@Orel2003, p. 337; @Kroonen2013, p. 442;
@Campbell1959, p. 45; @SieversBrunner1965, p. 49]. The unchanged
[SC106 OEJWWSimplification](#rule-OEJWWSimplification) remains a
technical compatibility operation, but hue now reaches it with
singleton w and no longer feeds it.
The before-j placement of early reanalysis is a representative
serialization, not a new strict historical chronology claim
[@Campbell1959, pp. 45--47; @RingeTaylor2014, pp. 65--66, 171--175].

## Ordinary fronting, breaking and restoration

The preferred conventional account identifies ordinary non-nasal short-a
fronting and fronting of au's first element as one English episode.
The later offglide development is distinct. Early spellings record the
fronted element, but do not measure the simultaneity of two laws
[@Campbell1939, p. 91; @Campbell1959, pp. 52–53;
@Luick1914, pp. 130–131].
English episode identity is not inherited Anglo-Frisian event identity.
Nor does it identify the stressed-short process with every unstressed
or long-final clause in the present model.

Breaking then has vowel, quantity, consonantal and dialectal conditions.
Restoration in a following back-vowel environment can remove a previously
fronted vowel. A final restored vowel alone cannot distinguish that history
from original blocking of fronting
[@Hogg1979, pp. 90–97; @Versloot2025, pp. 104, 123].
The conventional account is retained as the working baseline because of
the combined argument, not because the more elaborate intermediate path
is inherently preferable.

Versloot's late Anglian alternatives must be compared in their exact domains.
His mutation-created e argument and the unbroken neighboring environments
are relevant to a restricted e-breaking component, not to a wholesale
postmutation relocation of every West Saxon breaking law
[@Versloot2025, pp. 126–128, 131–135].
A different dialectal target cannot be silently substituted for a West
Saxon lexical target. Similarly, Frisian closed-syllable breaking is not
English rC breaking merely because both are called breaking
[@Bremmer2009, pp. 33–35, 37].

Fulk likewise distinguishes the later Frisian process from English breaking.
His Northumbrian restoration-before-breaking account differs from the
usual English ordering illustrated by *slēan* 'slay'; it cannot replace
the West Saxon sequence merely because the final vowels coincide
[@Fulk1998, pp. 150--153]. Chapter 3 compares his broader reconstruction
and its explicit limits on shared inheritance.

## Palatal consonants and the key–day problem

The useful chronological contrast is between original conditioning fronts
and front vowels created by mutation. Rounded mutation products alone
may support a weaker conclusion, a cutoff before later unrounding.
Unrounded mutation-created fronts more directly test whether initial
velar palatalization was still productive
[@Hogg1979, pp. 100–103; @Laker2007, pp. 167–168].
This cutoff does not by itself date assibilation or every earlier
articulatory tendency.

Hogg's key and day paradigms identify the disputed merger premise.
The initial key consonant survives a mutation-created unrounded front
vowel; the day paradigm does not show the mutation that would follow
if its new medial palatal element were already equivalent to inherited j.
These statements concern particular historical cells, not arbitrary
exceptions to a sound law [@Hogg1979, pp. 102–110].

| Diagnostic | Required distinction | What is not established |
|---|---|---|
| Key oblique vowel | Original fronts versus mutation-created fronts | Date of all palatal articulation |
| Day oblique vowel | Inherited j versus a palatal fricative at mutation | Unanimous agreement on merger timing |
| Geminate/postnasal g | Stop-class history versus singleton fricative | One universal g-to-j change |
| h | Breaking trigger versus subsequent palatal/weakening history | Identity with voiced-fricative chronology |
| sk | Own consonantal law versus later sc vowel treatment | A single combined palatalization event |

Hogg considers several resolutions without endorsing one as demonstrated
[@Hogg1979, pp. 103–111]. Ringe and Taylor, however, explicitly adopt
merger after mutation [@RingeTaylor2014, p. 204]. CAPR now implements
that regular working account, preserving Hogg's phonetic objection rather
than claiming consensus. Singleton g is a fricative, including initially;
gg/ng are stops [@Fulk2018, pp. 130–132].

At Hogg's pre-palatal, pre-OE checkpoint, key has \emph{*kājæ} and day
\emph{*dæɣæ}. The inherited j in the former causes mutation, producing
\emph{*kǣjæ} without reactivating initial-k palatalization. In the latter,
the newly palatal fricative remains ʝ and the vowel stays æ:
\emph{*dæʝæ}. Native realization then gives *cǣġe* 'key' and *dæġe*
'day' [@Hogg1979, p. 105; @RingeTaylor2014, p. 204].
Premature merger instead supplies a j trigger and wrongly raises the day
vowel. These oblique cells are non-corpus diagnostics, not new selected
PGmc reconstructions; the existing day nominative cannot substitute for them.

The complete key suffix exposed a second defect: unrestricted inherited-j
normalization would erase its retained glide. The repaired
[SC082 OEIntervocalicJVocalization](#rule-OEIntervocalicJVocalization)
excludes non-high long front monophthongs. Its residual weak-suffix
normalization is a telescoped representation, not a universal historical
VjV vocalization law [@HoggGrammar2011, pp. 283–286;
@RingeTaylor2014, p. 228].

The fricative merger has its own visible
[SC109 OEPalatalFricativeMerger](#rule-OEPalatalFricativeMerger).
Its late execution after suffix raising is a tested computational holding
zone, not a precisely proved historical date. Likewise stop ʧ/ʤ are
eventual-reflex proxies, not early affricate claims. Cluster coalescence
and a dotted written reflex cannot identify all these classes as one
historical sound [@RingeTaylor2014, pp. 203–204;
@Laker2007, pp. 167–168; @Fulk2018, pp. 131–132].

## Three different mutation and diphthongization arguments

Guest, sheath and gift do not establish the same chronological relation.
The guest derivation passes through ordinary palatal diphthongization
before mutation in both the handbook account and the adopted model.
The former model raised a simple vowel before diphthongizing it. Both paths reach
*ġiest* 'guest', so their final agreement does not select the earlier path
[@RingeTaylor2014, p. 216].

The following worked comparison abstracts from consonant notation and
retains the vocalic trigger where it matters. For guest, the source starts
with PGmc \emph{*gastiz} 'guest', continued as PWGmc \emph{*gasti} 'guest'.
The vowel history is \emph{*a > *æ > *ea > *ie}; final loss of the
trigger follows the mutation it caused
[@RingeTaylor2014, pp. 216, 287].

| Checkpoint | Handbook and adopted guest path | Superseded modeled guest path |
|---|---|---|
| Ordinary fronting | Short a becomes æ | Short a becomes æ |
| After palatal conditioning is established | Original front vowel is available to ordinary PD | Original front vowel is available, but PD remains later |
| First disputed vowel operation | æ becomes ea by ordinary PD | æ becomes e at mutation |
| Second disputed vowel operation | ea becomes ie at mutation | e becomes ie in the bundled PD proxy |
| Written result | ġiest ‘guest’ | ġiest ‘guest’ |

The agreement in the last row is precisely why the intermediate rows
must be tested. This table does not treat the implementation's
palatal-consonant symbol as proof of a uniquely dated phonetic merger
[@Hogg1979, pp. 103–110].

| Witness | Source-supported distinction | Present model consequence |
|---|---|---|
| Guest | Ordinary palatal diphthongization feeds mutation | Adopted æ > ea > ie replaces the output-equivalent old path |
| Sheath | Ai-derived ā mutates; a later sc layer can affect its product | Its unchanged late clause is separately retained as an approximation |
| Gift | Earlier inherited e-to-i raising is distinct from English mutation | Selected PGmc i is outside ordinary diphthongization |
| Sheep/year | Ordinary palatal diphthongization without a mutation trigger | Controls for the ordinary component |
| Cow/lung | Mutation changes the productive consonantal environment | Controls for cutoff, not diphthongal mutation |

For sheath, *sċēaþ* 'sheath' beside *sċǣþ* 'sheath' belongs to the
separately described later group. Reporting both outcomes does not
authorize lexical optionality in the law; the exact phonological layer
and conditioner still require a defended specification
[@Campbell1959, pp. 68–69; @RingeTaylor2014, p. 235].
The incremental repair preserves the literal late clause as a visible
approximation, not a lexical exception or a newly established conditioner.

The sheath comparison instead follows the ai-derived long vowel:
\emph{*ai > *ā > *ǣ}, with the final step supplied by mutation.
The separately discussed later sc treatment can then give
\emph{*ēa}. The vowel available to the earlier ordinary process and
the vowel created later by mutation are therefore different historical
inputs, which the adopted model now separates
[@Campbell1959, pp. 68–69; @RingeTaylor2014, p. 235].

For gift, Ringe reconstructs PGmc \emph{*giftiz} 'gift', with the Old
English plural *ġifta* 'wedding', and describes the earlier raising separately
[@Ringe2017, p. 135, pp. 151–153].
Ringe and Taylor explicitly distinguish that early change from the much
later English vowel history [@RingeTaylor2014, p. 220].
The selected input now follows that earlier-raised reconstruction. The
choice is lexical and source-led, not a new raising rule justified by
output fit. Orel and Kluge–Seebold print e-vowel alternatives
[@Orel2003, p. 130; @KlugeSeebold2011, p. 359];
the lexical section compares their evidence with the e-grade presentations
and Ringe's qualified PGmc dating rather than claiming unanimous agreement.

## Quantity, reduction and the written surface

Later apocope and syncope depend on prosody and syllable structure;
earlier input conventions and surviving triggers must be inspected before
their effects are used as dates for other changes. Morphological cells
provide evidence for such environments, not grammatical conditions on
phonological rules [@RingeTaylor2014, pp. 57–59, 299–300].
Inherited quantity, compensatory lengthening, diphthong quantity and
later shortening must likewise remain separate dimensions.

The transition to Chapter 5 is a transition to the written surface, not
proof that an orthographic change is a newly dated sound change.
A single spelling can represent different historical consonant inputs,
and a changed spelling need not change the phonetic derivation.
The source discussions and worked lexical entries distinguish implemented
laws from working reconstructions and localized unresolved components.

## Executable serialization and unresolved interfaces

Sections follow executable order to make derivations inspectable, not because
that serialization proves a unique total history. Final agreement can conceal
different intermediate paths. Some proxies execute here with earlier historical
classifications; renaming identifiers would not resolve that substantive
distinction:

* SC041 (PWGmc Final Bare-`*a` Loss) and SC042 (Surviving Bimoric `*ō`
  Unrounding) carry Proto-West Germanic labels but execute in this stretch of
  the cascade.
* SC064 (NWGmc `*-n` Stem `*n` Loss) carries a Northwest Germanic label but
  executes after OE High-Vowel Apocope (SC063).
* SC049 (PGmc B Allophony) carries a Proto-Germanic label but executes here.

## Sources

Campbell's *Old English Grammar* is the primary source for the dating and
scope of individual changes in this chapter [@Campbell1959, pp. 52–72].
Hogg provides critical reassessments of palatal conditioning and its
relative chronology [@Hogg1979, pp. 90–112]. Ringe and Taylor supply the most
detailed relative-chronology analysis for the earlier portion of the chapter,
through back-mutation [@RingeTaylor2014, pp. 169--173, 215--237]. Fulk's *Comparative
Grammar* provides additional coverage for phonological conditioning
[@Fulk2018, pp. 58–61, 72–74]. For individual changes, source-specific citations appear in the
relevant sound-change sections.

## Awj resolution and the English brightening of au

Two changes stand between the Proto-Germanic diphthong \emph{*au} and its Old
English reflex *ēa*. The earlier one repairs a West Germanic gemination and
restores a diphthong that the gemination had obscured. The later one fronts the
first element of every \emph{*au}, whether inherited or newly created, and
belongs with Anglo-Frisian brightening.

The two are separate developments with separate domains. The first concerns a
handful of words in which \emph{*w} stood before \emph{*j}. The second concerns
the whole Old English history of \emph{*au}, for which *lēaf* ‘leaf’,
*strēam* ‘stream’ and *brēad* ‘bread’ are ordinary witnesses, and to which the
first change merely adds two more inputs.

## Post-velar w-loss and loss of w before final i

The first rule is a narrow loss of \emph{*w} after velars in the \emph{*ngw}
sequence. Ringe and Taylor derive PGmc [singwan]{.recon} ‘sing’ to Old English *singan*
‘sing’ [@RingeTaylor2014, p. 214, §6.4.2]. This comparative evidence establishes
the change, although no lexical evidence fixes its order relative to a neighboring
rule.

The second rule is historically more legible. Campbell notes the recurring loss
of \emph{*w} before \emph{*i} in unstressed position [@Campbell1959, p. 167, §406]. Ringe and Taylor
trace the development of *sǣ* ‘sea’ from earlier \emph{*saiwi-} / \emph{*sawi-}
[@RingeTaylor2014, p. 257, §6.7.1], and Luick gives the same trajectory in his own
historical grammar [@Luick1914, p. 173, §187]. The first rule is restricted to
the \emph{*ngw} sequence; the second has a specific lexical witness and defined
earlier and later limits.

## I-umlaut and West Saxon palatal diphthongization

Luick gives the change its traditional scale:

> Der wichtigste Fall von palataler Beeinflussung … war die Veränderung der
> urenglischen Vokale durch i oder j der Folgesilbe.
>
> [@Luick1914, pp. 166--167, §182]

Campbell gives the most compact classical formulation in English when he writes
that “the process known as i-umlaut or i-mutation operates on practically all
the sounds which it could theoretically affect in OE” [@Campbell1959, p. 69,
§190]. He immediately defines the core conditioning environment as a following
`i` or `j`, and he goes on to trace the consequences across much of the vowel
system, including forms such as *giest* ‘guest’, *giefan* ‘give’, *hierde*
‘shepherd’, and *ieldra* ‘older’ [@Campbell1959, pp. 69--72, §§190--197].

Hogg continues in the same vein: “we come now to a change which is almost as
uncontroversial as it is important” [@HoggPhonology1992, p. 113]. His examples, such as
*bryd* ‘bride’, *trymman* ‘strengthen’, *bedd* ‘bed’, *ciest* ‘chest’, and
*wiersa* ‘worse’, likewise emphasize that the change is a broad redistribution
of vowel quality across the Old English vowel system [@HoggPhonology1992, pp. 113--114].

The narrower palatal-diphthongal material is described differently. Ringe and
Taylor treat West-Saxon diphthongization after initial palatals as a distinct
process [@RingeTaylor2014, p. 215, §6.5.1], and Fulk is even more explicit about
its chronological delicacy when he calls it “diphthongization by initial
palatal consonants (which precedes front umlaut but not breaking)”
[@Fulk2018, p. 74, §4.13]. Ringe and Taylor’s examples such as *gieldan* ‘pay’,
*scield* ‘shield’, and *scieppan* ‘create’ show that this narrower process is
triggered by already palatal consonants and leads to specifically West-Saxon
diphthongal outputs [@RingeTaylor2014, pp. 215--216, §6.5.1].

Luick, Campbell, and Hogg treat i-umlaut as a system-wide change. Ringe and
Taylor and Fulk distinguish from it a narrower West-Saxon process affecting
words after initial palatals. The two changes act in different environments and
produce different lexical consequences.

Two further distinctions are essential to their relative chronology. First,
the raising of inherited Germanic \emph{*e} to \emph{*i} before a following
high front vocoid is much earlier than Old English i-umlaut. Ringe reconstructs
PGmc [giftiz]{.recon .iv lang=pgmc sort=giftiz} 'gift', with OE plural *ġifta*
'wedding', and discusses that earlier raising separately
[@Ringe2017, p. 135, pp. 151--153]. Ringe and Taylor likewise caution that
raising of inherited \emph{*e} occurred hundreds of years before the Old
English changes; a later repetition is rare and doubtful
[@RingeTaylor2014, p. 220]. The selected gift input now has the earlier-raised vowel. Its lack of
ordinary diphthongization therefore does not date the general West Saxon
process. Published e-reconstructions remain genuine alternatives
[@Orel2003, p. 130; @KlugeSeebold2011, p. 359]; the lexical discussion
compares their evidence and explains the attributed working choice.

Second, the ordinary diphthongization of inherited/fronted non-high vowels
must be distinguished from the later treatment of some mutation products
after *sċ*. Campbell separates that small group from his general front-vowel
diphthongization: the group includes *sċēaþ* 'sheath' beside *sċǣþ* 'sheath'
[@Campbell1959, pp. 68--69, §§184--185]. Ringe and Taylor explicitly place
the treatment of the ai-derived mutation product after mutation, giving the
same two sheath outcomes [@RingeTaylor2014, p. 235]. Their ordinary
West Saxon derivations, including *ġiest* 'guest' and *ċytel* 'kettle',
instead pass through palatal diphthongization before mutation
[@RingeTaylor2014, pp. 215--217, 222].

The historically preferred working account therefore has ordinary palatal
diphthongization before Old English mutation, with the separately evidenced
later *sċ* treatment after it. The adopted cascade separates these operations: ordinary diphthongization
precedes mutation, and the unchanged late approximation follows it.
The sources' alternate spellings do not by themselves supply an
exceptionless conditioning law for the later group; its full conditioner
remains unresolved.


## English stressed ai contraction

### Historical discussion

Inherited stressed \emph{*ái} yields \emph{*ā} in English. Ringe and Taylor
discuss this development separately from the earlier unstressed contraction.
The distinction between inherited long vowels and new \emph{*ā} requires
inherited-long fronting to have been well under way before contraction
completed; it does not prove that the two developments could not overlap
[@RingeTaylor2014, pp. 170–171]. Campbell gives the stricter conventional
sequence and places contraction before ordinary short-vowel fronting
[@Campbell1959, pp. 52–53]. Later i-mutation of the new long vowel is a
separate conditioned development, not that ordinary fronting
[@Campbell1959, p. 69].

Versloot proposes a wave account of the regional outcomes, but CAPR does
not adopt diffusion as a solution to the comparative tree problem.
His readings of early English and Frisian inscriptions are relevant
evidence independently of that mechanism, conditional on their provenance,
etymology and phonetic interpretation
[@Versloot2017, pp. 295–297, 318]. The required Anglo-Frisian ancestral node
is retained. CAPR places completed English contraction on the daughter
branch, while leaving a possible earlier conditioned onset on the common
stem distinct. This is the defended working placement under the cited
runic and comparative premises, not proof against every ancestral onset
[@Campbell1939, pp. 90–91; @Versloot2017, pp. 295–297, 318].
The inherited-long relation permits temporal overlap; the retained
executable order does not assert a strict order between entire events.

The live selected-corpus census has twenty-three applications, all carrying
stressed \emph{*ái}. Loam's selected \emph{*láimą} 'loam' is explicitly a
pre-Old-English model input, not an independent Proto-Germanic witness.
The raw corpus's additional roe reconstruction has no attested target and
is excluded from that census. The unstressed development \emph{*ai > *ē}
is the separate earlier change
[SC014 PNWGmcUnstressedAiMonophthongization](#rule-PNWGmcUnstressedAiMonophthongization).

### SC004. English stressed ai contraction (`EAFAiMonophthongization`) {#rule-EAFAiMonophthongization}

```foma
define EAFAiMonophthongization Ctx([
    {*ái} -> {*ā}
]);
```

The soul form fixes the relation to interstress raising. If the monophthongization is delayed until after that change, PGmc [sáiwalō]{.recon} 'soul' yields [*sāwel*]{.pred} rather than expected OE *sāwol* 'soul'. An earlier placement changes no output. This shows that [SC004 EAFAiMonophthongization](#rule-EAFAiMonophthongization) must come before [SC036 OEInterStressRaising](#rule-OEInterStressRaising) in the modeled sequence.

The unstressed development \emph{*ai > *ē} in final and nonfinal syllables is a separate and earlier change; see [SC014 PNWGmcUnstressedAiMonophthongization](#rule-PNWGmcUnstressedAiMonophthongization).

## Resolution of awj

### Historical discussion of the resolution of \emph{*awj}

Old English *hīeġ* ‘hay’ and *strīeġan* ‘strew’ go back to forms in which
\emph{*w} preceded \emph{*j}. West Germanic doubled every consonant except
\emph{*r} before \emph{*j} after a short syllable, and \emph{*w} was an
ordinary member of that law [@Campbell1959, p. 167, §407]. Proto-Germanic
\emph{*hawja-} therefore appears as West Germanic \emph{*hauuj}
[@Campbell1959, p. 46, §120.2]. Campbell writes the sequence as \emph{auj} >
\emph{auuj} > \emph{auj}, with the diphthong restored before the Old English
developments begin.

Ringe and Taylor reach the same result and explain why it is possible
[@RingeTaylor2014, p. 53, §3.1.3]. They find the gemination of \emph{*wj}
clearest where the preceding vowel was \emph{*i}, as in Proto-Germanic
\emph{*niwjaz} ‘new’ and \emph{*siwjaną} ‘sew’, which give Old Saxon and Old
High German *niuwi* and *siuwen*. Gemination was reversible, since it merged
nothing and altered no underlying form, so the sequence Northwest Germanic
\emph{*awj} to West Germanic \emph{*[aw'w']} to pre-Old English \emph{*[auj]}
can have run its course and then undone itself. Their derivations give
Proto-Germanic \emph{*hawja} through \emph{*hauj-} to *hīeġ* ‘hay’, and
Proto-Germanic \emph{*strawjaną} through \emph{*straujan} to Anglian
*strēgan* ‘strew’ [@RingeTaylor2014, p. 173].

The strongest comparative argument for the doubled stage comes from paradigms
in which some cells had \emph{*j} in the ending and others had \emph{*i}. Only
the first group could double, and the two outcomes then sat side by side. Old
High German has *hewi* ‘hay’ beside *houwi*, and Old English itself preserves
both in one word, *glīg* ‘mirth’ from the undoubled nominative beside *glīowes* ‘of mirth’
in the genitive [@RingeTaylor2014, p. 53, §3.1.3]. The continental forms *houwi*
and *gistrouwen* ‘bestrew’, and Old Saxon *hoi* ‘hay’, point to the same West
Germanic stage, which English alone went on to resolve [@RingeTaylor2014,
p. 173].

The resolution did not treat every doubled \emph{*w} alike, and the difference
is what allows the doubling to be seen apart from it. Campbell sets the two
vowel types side by side: \emph{auj} becomes \emph{auuj} and then \emph{auj},
while \emph{iuj} becomes \emph{iuuj} and then \emph{iuj}. Thereafter they part
company, since the \emph{u} of \emph{auuj} is generally lost while the \emph{j}
of \emph{iuuj} is lost [@Campbell1959, p. 46, §120.2]. Old English *hīeġ* ‘hay’
and *hīew* ‘form, hue’ begin from shapes that differ in a single vowel and end
with different survivors. *Hīeġ* keeps its \emph{*j}, written *ġ*, while *hīew*
keeps its \emph{*w}. Campbell’s other examples of the second type are *nīowe* ‘new’,
*nīewe* ‘new’ and *glīow* ‘mirth’, *glīw* ‘mirth’.

One qualification belongs in the record. Fulk holds that \emph{*w} was never
consonantal here, so that Proto-Germanic already had \emph{*straujaną} with
its diphthong in place and there is no gemination to undo [@Fulk2018, p. 73,
§4.10 n. 1]. The account followed here is the handbook one, which the
comparative material supports: the doubled stage that the continental and
paradigm-internal forms point to is precisely the one Fulk denies ever existed.
Both accounts agree that \emph{*auj} is what enters Old English, and the
disagreement concerns whether a discrete change took place.

### SC029. Resolution of \emph{*awj} to \emph{*auj} (`OEAwwjResolution`) {#rule-OEAwwjResolution}

```foma
define OEAwwjResolution Ctx([
    {*á} {*w} {*w} {*j} -> {*áu} {*j},
    {*a} {*w} {*w} {*j} -> {*au} {*j}
]);
```

The change is confined to the \emph{*a} type. PGmc [xáwją]{.recon} ‘hay’ is
doubled to \emph{*xáwwją} by the West Germanic law and then resolved to
\emph{*xáują}, and PGmc [stráwjaną]{.recon} ‘strew’ is doubled to
\emph{*stráwwjaną} and resolved to \emph{*stráujaną}, yielding *hīeġ* ‘hay’ and
*strīeġan* ‘strew’ once the later diphthong changes and \emph{i}-umlaut have applied.
PGmc [xíwją]{.recon} ‘form, hue’ is doubled by the same law, and there the
doubling holds: it passes through this change untouched and surfaces as *hīew* ‘form, hue’.

The resolution has to precede
[SC030 OEAuBrightening](#rule-OEAuBrightening), since the fronting needs a
diphthong to work on. Ringe and Taylor state the same dependence when they
observe that these new instances of \emph{*au} went on to share the ordinary
development [@RingeTaylor2014, p. 173].

## English brightening of au

### Historical discussion of the brightening of \emph{*au}

The fronting of \emph{*au} is the application to a diphthong of the same
process that fronts plain \emph{*a}, the process usually called Anglo-Frisian
brightening. Campbell arrives at the point while establishing the order of the
early vowel changes, remarking
that the normal development of Proto-Germanic \emph{*au} to Old English *ēa*
shows that the change of \emph{a} to \emph{æ} would affect the first element of
a diphthong [@Campbell1959, p. 52, §132]. His ordered list accordingly places
West Germanic \emph{a} > Old English \emph{æ} and West Germanic \emph{*au} >
Old English \emph{*æu} in one and the same step. Fulk puts it in a single
sentence, saying that this fronting of \emph{a} applied also to the diphthong
\emph{au} in Old English [@Fulk2018, p. 73, §4.12].

The intermediate stage is directly attested. Ringe and Taylor describe
\emph{*au} as first tensed and fronted to \emph{*æu}, a spelling still found
occasionally in eighth-century documents, with the offglide unrounded and
lowered only later [@RingeTaylor2014, p. 172]. Early spellings such as
*Eadbald* with an initial \emph{aeo} preserve the rounded offglide, and the
rounding survives in late Northumbrian [@Fulk2018, p. 73, §4.12]. The outcome
of the whole sequence is the *ēa* of *dēaþ* ‘death’, *ēage* ‘eye’ and
*lēaf* ‘leaf’ [@Campbell1959, p. 53, §135].

The geographical reach of the diphthongal fronting is narrower than that of the
plain one. Old Frisian shows no such fronting and has \emph{ā}, so that Old
English *ēac* ‘also’, *ēage* ‘eye’ and *bēam* ‘tree’ stand against Old Frisian
*āk* ‘also’, *āge* ‘eye’ and *bām* ‘tree’ [@Fulk2018, p. 73, §4.12; @RingeTaylor2014, p. 172]. A
later change supplies independent confirmation. Old English *gēac* ‘cuckoo’ has
a palatalized initial, which requires a front vowel to have followed it, while
Old Frisian *gāk* ‘cuckoo’ has none [@Fulk2018, p. 73, §4.12]. Brightening of plain
\emph{*a} is shared with Frisian; brightening of the first element of
\emph{*au} is English.

### SC030. Brightening of \emph{*au} to \emph{*æu} (`OEAuBrightening`) {#rule-OEAuBrightening}

```foma
define OEAuBrightening Ctx([
    {*au} -> {*aeu},
    {*áu} -> {*áeu}
]);
```

Most of the words that pass through the change carry \emph{*au} inherited
straight from Proto-Germanic. PGmc [láubą]{.recon} ‘leaf’ gives *lēaf* ‘leaf’, PGmc
[stráumaz]{.recon} ‘stream’ gives *strēam* ‘stream’, PGmc [bráudą]{.recon} ‘bread’
gives *brēad* ‘bread’, and PGmc [dráugmaz]{.recon} ‘dream’ gives *drēam* ‘dream’. Where a
following \emph{*j} or \emph{*i} survives long enough to cause \emph{i}-umlaut,
the *ēa* appears in West Saxon as *īe*, as in *ġelīefan* ‘believe’ from PGmc
[galáubijaną]{.recon} ‘believe’ and *nīed* ‘need’ from PGmc [náudiz]{.recon} ‘need’
[@Campbell1959, p. 46, §120.2]. The two words supplied by
[SC029 OEAwwjResolution](#rule-OEAwwjResolution), *hīeġ* ‘hay’ and
*strīeġan* ‘strew’, join this second group.

The proportions matter for what the rule is. This is the general Old English
treatment of \emph{*au}, to which the resolution of \emph{*awj} contributes two
further inputs; the history of *hīeġ* ‘hay’ and *strīeġan* ‘strew’ does not define it.

The literals in the two clauses are single symbols for the unaccented
and accented fronted diphthong, not reconstructions of a three-part
nucleus. Both pass through the intervening operations to
[SC032 OEDiphthongLeveling](#rule-OEDiphthongLeveling), which lowers
the offglide and delivers *ēa*.
Ringe and Taylor give that order explicitly when they place the tensing and
fronting first and the unrounding and lowering later [@RingeTaylor2014, p. 172].

## Short pre-w diphthongs and the j-created glide chain

### Historical discussion

Ordinary diphthongization before singleton \emph{w} must be distinguished
from long diphthong formation in endingless forms and from the
independently created \emph{wwj} sequences. Their similar Old English
spellings do not establish one sound law assigning long quantity
before every retained vowel ending.

For *cneowe* 'knee (dat.sg.)', the regular pre-ending stem has short
\emph{eo}. Hogg explicitly identifies the dative as a short-diphthong
example, and Campbell and Luick distinguish its genitive and dative
from the long endingless form
[@HoggGrammar2011, pp. 21--22, 86, §§2.33, 5.22;
@Campbell1959, pp. 232--233, §584; @Luick1914, p. 139, §134].
Ringe and Taylor likewise distinguish short \emph{cneow-} before
syllabic endings from long endingless *cnēo* 'knee'. The final
\emph{w} of *cnēow* 'knee' is generalized from the obliques, not
retained by an unrestricted prevocalic lengthening law
[@RingeTaylor2014, pp. 187--188, 387, §§6.2.4, 7.2.4].

The selected comparison is therefore the dative *cneowe*, from the
constructed PGmc dative \emph{*knéwai}, while citation
\emph{*knéwą} remains the lexeme-level reconstruction. Fulk prefers
the \emph{*-ai} analysis for the West Germanic dative line but
discusses alternatives; the complete selected input is a paradigm
construction, not a quotation of a whole-word reconstruction
[@Fulk2018, p. 147, §7.8].

Its short diphthong is supplied by
[SC044 OEBreaking](#rule-OEBreaking), with the source's exclusion
before a following high front vocalic. Long quantity could later
spread from endingless forms into obliques, but that leveling is
not the selected short dative's sound-law history. Campbell describes
the extension; Ringe and Taylor qualify the knee quantity inference
because decisive verse evidence is elusive
[@Campbell1959, p. 233; @RingeTaylor2014, p. 387].

Earlier inherited-glide reanalysis is independently represented by
[SC031 OEWWSimplification](#rule-OEWWSimplification). Chew, dew,
four, hew and you complete its products through
[SC032 OEDiphthongLeveling](#rule-OEDiphthongLeveling).
The operation below neither repeats that inherited event nor
implements the regular singleton history
[@RingeTaylor2014, pp. 41--42, 65--66, 171--175].

### SC033. J-created palatalized-glide reanalysis (`OEEwLongDiphthong`) {#rule-OEEwLongDiphthong}

```foma
define OEEwLongDiphthong Ctx([
    {*i} {*w} {*w} -> {*iu} {*w}, {*í} {*w} {*w} -> {*íu} {*w} || _ {*j}
]);
```

*Hīew* 'hue' enters with inherited PGmc \emph{*xíwją}, following
Ringe and Taylor's explicit \emph{*hiwją}. Their palatalized geminate
develops through \emph{*iuw} before the separately realized long
diphthong. The conditioner is palatalized \emph{w}, carried here as
\emph{ww+j} and subsequently \emph{w+j}; this does not assert a
second independent phoneme where the authors leave the phonemic
analysis unclear [@RingeTaylor2014, pp. 53, 250].

Orel's \emph{*xewjan} and Kroonen's \emph{*heuja-} remain competing
e reconstructions, not earlier stages invented to reconcile the
authors. Their derivational explanations differ. The realized-i choice
uses the inherited raising account, not a later hue-specific law
[@Orel2003, pp. 171--172; @Kroonen2013, p. 224;
@Ringe2017, pp. 151--153; @Fulk2018, p. 59].
Campbell supports the contrasting \emph{iwj} outcome, but Fulk
questions traditional geminate dismantling and its consonantal
premises. The detailed lexical account preserves those objections
[@Campbell1959, p. 46; @Fulk2018, pp. 71--72, 126].

The stable component now supplies offglide reanalysis, not long
quantity. Singleton \emph{iwj}, nonpalatal \emph{iww}, unraised
\emph{ewwj} and the separate low-vowel \emph{awj} history are excluded.
Knee remains a short singleton-w comparison. No exact historical
date or independent confidence is fabricated for this support encoding.

## Technical support: j-created glide compatibility

### \CAPRRuleHeading{SC106. Retained j-created glide compatibility}{OEJWWSimplification} {#rule-OEJWWSimplification}

```foma
define OEJWWSimplification Ctx([
    {*w} {*w} -> {*w} || _ {*j}
]);
```

The unchanged technical operation remains composed for compatibility.
Hue's reanalysis already leaves a singleton glide, so it no longer
feeds this simplification. Absence of a current application does not
establish universal redundancy or a newly dated historical event.
It neither restores nominative \emph{w} in knee nor duplicates
earlier inherited short-Vww reanalysis.

## Technical support: palatalized-glide long-io realization

### SC110. Palatalized-glide long-io realization (`OEJGlideIO`) {#rule-OEJGlideIO}

```foma
define OEJGlideIO Ctx([
    [{*iu}|{*íu}] -> {*īo} || _ {*w} {*j}
]);
```

The palatalized-glide product realizes long \emph{īo}, not the
ordinary long \emph{ēo} supplied by
[SC032 OEDiphthongLeveling](#rule-OEDiphthongLeveling).
Ringe and Taylor explicitly supply pre-OE long \emph{īow} and early
West Saxon long \emph{īew}; the retained semivowel still conditions
mutation [@RingeTaylor2014, p. 250].
Existing [SC055 OEIUmlaut](#rule-OEIUmlaut) supplies the latter
change. Ordinary inherited \emph{iu} without this palatal
conditioner remains outside the component, as does short
\emph{io}. This distinct realization does not adjudicate all the
inherited singly and separately starred clauses in
[SC032 OEDiphthongLeveling](#rule-OEDiphthongLeveling).

## Quantity-distinct English diphthong realization

### Historical discussion

The English histories of inherited diphthongs and their secondary equivalents
must be distinguished from both smoothing and paradigm leveling. Ringe and
Taylor identify a common tensing or lengthening of the syllabic nuclei,
followed by further developments of the offglides; they place that tensing
before breaking. This does not make all the eventual English spellings
the products of a single simultaneous change
[@RingeTaylor2014, pp. 170--175].

The fronted continuation of \emph{*au} gives long *ēa*, including in
*brēad* 'bread', *dēaw* 'dew' and *hēawan* 'hew'.
First-element fronting is distinct from subsequent offglide unrounding
and lowering. The latter was not universal: some Northumbrian varieties
retained a rounded offglide. Thus this outcome is not exclusively West
Saxon, but neither is it an exceptionless description of every English
dialect [@RingeTaylor2014, pp. 172--173; @Campbell1959, pp. 53--54, 116--118].

The long *ēo* outcomes in *ċēowan* 'chew' and *fēower* 'four' belong to
the \emph{*eu} history. Earlier inherited or assimilation-created
geminate-glide reanalysis supplies the diphthong while retaining the
following consonantal glide. Dew and hew similarly acquire \emph{*au}
through [SC031 OEWWSimplification](#rule-OEWWSimplification), then reach
the fronted-au path. Their early reanalysis is not the later English
realization [@RingeTaylor2014, pp. 41--42, 65--66, 172--174].

The \emph{*iu} history is different again. Early *īo* is not simply
another spelling for the initial \emph{*eu} development. Subsequent
io/eo convergence has dialect-specific histories: Northumbrian retains
io, whereas West Saxon and parts of Mercian show convergence.
The long *ēo* of *frēond* 'friend' and *ēow* 'you' is the selected
endpoint here, not evidence that the merger preceded every intervening
English change. The preconsonantal contraction in 'friend', the
earlier glide reanalysis in 'you', and incorporation after ending
development in neuter 'three' all feed the same early English
realization. Early [friond]{.iv lang=oe sort=friond role=evidence_form}
'friend' and Old Saxon [friund]{.iv lang=os sort=friund role=comparison_form}
'friend' support the high first element after
[SC009 PWGmcIjContraction](#rule-PWGmcIjContraction).
The loan ancestor \emph{*diubul} of 'devil' reaches that
realization without a native contraction. Neither inherited \emph{*eu}
in 'deep' and 'thief' nor secondary \emph{*eu} in 'tree' and 'servant'
goes through \emph{*īo}
[@RingeTaylor2014, pp. 41--42, 62, 135, 173--175;
@Campbell1959, pp. 124--126].

### \CAPRRuleHeading{SC032. Quantity-distinct diphthong realization}{OEDiphthongLeveling} {#rule-OEDiphthongLeveling}

```foma
define OEDiphthongLeveling Ctx([
    {*aeu} -> {*ēa},
    {*áeu} -> {*ēa},
    {*eu} -> {*ēo},
    {*éu} -> {*ēo},
    {*iu} -> {*īo},
    {*íu} -> {*īo},
    # Separately starred sequences (stress preserved where present):
    {*e} {*u} -> {*eo},
    {*é} {*u} -> {*éo},
    {*i} {*u} -> {*eo}
]);
```

The retained definition is a compound realization proxy. Its singly starred
\emph{*aeu}, \emph{*eu} and \emph{*iu} strings belong to the heavy,
long-output tier; an acute mark does not itself indicate length.
The spelling \emph{*aeu} records a fronted-au intermediate, not a claim
that a three-vowel phonetic sequence is demonstrated. The early
\emph{*īo} result of \emph{*iu} remains separate from \emph{*ēo} until
[SC118 OEWsIoMerger](#rule-OEWsIoMerger).
I-mutation can neutralize the distinction earlier by producing
long \emph{*īe}; that is a different conditioned development.
The separately starred e+u, é+u and i+u clauses instead produce short
*eo*, retaining stress only in the é+u clause. Campbell distinguishes
short breaking and back-umlaut diphthongs from their long equivalents,
but his account does not specify this computational marking
[@Campbell1959, pp. 116--118].

All 39 current applications use singly starred long-tier inputs. The unaccented
long-tier alternatives and all three separately starred clauses remain formal
compatibility paths without a selected-word application. Their
retention does not establish an independent palatal-glide origin,
and no additional stressed-i clause is inferred.

The short dative *cneowe* 'knee' remains outside this long-output operation;
its pre-w breaking is supplied by [SC044 OEBreaking](#rule-OEBreaking).
The separately palatalized-glide history of *hīew* 'hue' reaches
long *īo* through [SC110 OEJGlideIO](#rule-OEJGlideIO) before the
ordinary iu matcher. It then receives long *īe* through mutation,
not ordinary *ēo* here. These contrasts preserve quantity and
conditioning within the adopted selected cells
[@Campbell1959, pp. 232--233; @RingeTaylor2014, pp. 187--188, 250, 387].

There is a distinction between the long nucleus and its source: a
short nucleus produced by breaking or back mutation is not lengthened
by the \emph{*iu} clause. A short sequence of two still syllabic vowels
is also distinct from the incorporated input. Ringe and Taylor's
pre-breaking tensing argument draws on the agreement in quantity
between long breaking nuclei and the tensed inherited diphthongs;
Hogg discusses later, possibly gradual assimilation of their second
elements. The representation here does not date all changes in
quantity and second-element quality together
[@RingeTaylor2014, pp. 170--175; @HoggGrammar2011, pp. 99--104,
§§5.41--46].

Fronting must supply its product before its offglide continuation:
[SC030 OEAuBrightening](#rule-OEAuBrightening) feeds this component,
not every clause in the definition. Ringe and Taylor explicitly
distinguish the two developments
[@RingeTaylor2014, p. 172].
Earlier displacement tests that left \emph{*aeu} unrealized produced
\emph{+?}, a computational rejection with no attested linguistic status.
They therefore cannot independently establish
the historical interval.

The input of *hēafod* 'head' must be realized into a recognized vowel
before [SC040 OEMedUnstressedULowering](#rule-OEMedUnstressedULowering)
can lower its remaining medial vowel in the model. That internal
recognition requirement is not proof that historical offglide change
conditioned the lowering. Campbell records both *hēafud* and *hēafod*,
with varying preservation of protected unstressed u
[@Campbell1959, pp. 155--156]. No historical order for the entire
nine-clause bundle follows from that one computational dependency.

## Former compound-syncope trace anchor

The former early deletion is no longer active. Ordinary nonhigh loss
belongs to [SC114 OENonHighSyn](#rule-OENonHighSyn), and weight-conditioned
high-vowel loss to [SC065 OEMedialSyncope](#rule-OEMedialSyncope).
The comparative compound discussion accompanies those later operations.
This identity preserves earlier cross-references without representing an
independently dated early sound law.

### \CAPRRuleHeading{SC037. Former compound-syncope trace anchor}{OECompoundLinkingSyncope} {#rule-OECompoundLinkingSyncope}

```foma
define OECompoundLinkingSyncope ?*;
```

## Weak medial vocalism

### Historical discussion

#### The inherited compound 'age of men'

Old English *weorold* 'world' continues the compound 'age of men'.
Orel's \emph{*wira-alđiz} and Ringe and Taylor's
\emph{*weraldiz} support an inherited i-stem starting point.
CAPR selects the compact nominative \emph{*wír-àldiz}, not an
early ō-stem replacement. Kroonen supports the two components, but
neither their exact junction nor the compound's accentuation follows
automatically from their separate dictionary entries
[@Orel2003, p. 462; @Kroonen2013, pp. 20, 588;
@RingeTaylor2014, pp. 34, 202, 326].

Original \emph{i} beside \emph{e} remains a comparative uncertainty.
The selected \emph{i} undergoes
[SC015 PNWGmcILowering](#rule-PNWGmcILowering) before \emph{r};
an originally \emph{e}-vowelled reconstruction would not need that
step. Early short-\emph{i} apocope removes the final vowel of
\emph{-iz}, and subsequent final-\emph{z} loss leaves
\emph{*wér-àld}. The compact stem presupposes resolution or
reduction of the earlier compound junction. Its formation is not
derived by treating a literal \emph{a+a} sequence as an ordinary
consonant-separated linking vowel
[@Orel2003, p. 462; @RingeTaylor2014, pp. 34, 326].

This nominative does not require early ō-stem analogy. That does not
mean its paradigm never underwent remodelling. Ringe and Taylor's
i-stem versus ō-stem comparison and Kluge--Seebold's
\emph{*wira-aldō} remain relevant; late Norse *verǫld* 'world' is probably
borrowed and is not an independent inherited vote. Campbell's frequent
endingless accusative *weorold* supports survival of conservative
inflection without requiring an entirely unchanged paradigm
[@KlugeSeebold2011, pp. 981--982; @RingeTaylor2014, pp. 202, 326;
@Campbell1959, p. 244, §610(1) n.2].

#### Earlier secondary accent and its weakening

An earlier compound could carry secondary prominence on the second root.
Kaluza's older account, presented in Stanley's *Metricalities*, allows
subsidiary stress in *weorold* and many other disyllables. This is a
metrical theory, not direct written evidence of pronunciation
[@Stanley2022, p. 34]. Goering instead argues that early Old English
*weruld* belonged to a single initial trimoraic foot, not a light initial
foot followed by a separately stressed medial foot. Initial alliteration
and vowel development establish initial stress; apocope alone cannot
choose between the footings. The weak vowel's behaviour and resolution
of *worulde* in *Beowulf* 3068a and 2343a provide the stronger
discriminants [@Goering2023, pp. 79--82, §4.5.1.2].

The adopted relative claim is loss of independent second-element
prominence before the weak-vowel development. Goering's reconstructed
early Old English system, perhaps around 600 and compatible with the
seventh-/eighth-century poetic horizon, provides an approximate upper
horizon for that analysis, not a precisely dated deaccentuation law
[@Goering2023, pp. 84--85, §4.6]. The grave therefore represents an
earlier accent; it does not assert that the vowel still bore independent
stress when it rounded. Hogg's warning against an unexplained “tertiary
stress” remains important: a descriptive label cannot supply the missing
phonological argument [@HoggGrammar2011, pp. 215--218, §§6.4--6.7].

#### Weak rounding and the selected high-vowel path

Campbell describes weak retraction before \emph{l/r} plus consonant,
rounding to \emph{o}, and further \emph{u} in some forms. Hogg
distinguishes weak retraction from breaking under stronger prominence.
Bülbring proposes following-\emph{u} assimilation for *world*.
Luick, however, particularly associates weak rounding with labials and
following \emph{l}, and expressly finds the following-\emph{u}
account insufficient. His uncertainty over the boundary between
\emph{o} and \emph{u} outcomes does not exclude a high-vowel
lineage [@Campbell1959, p. 142, §338;
@Bulbring1902, pp. 147--149, §§366--367;
@Luick1914, pp. 125--126, §113;
@HoggGrammar2011, pp. 215--218, §§6.4--6.7].

CAPR adopts weak \emph{a > u} before \emph{l} plus consonant in
a light-initial domain: an initial primary-stressed short vowel followed
by one consonant and the weak medial vowel. This bounded prosodic
generalization combines Luick's environment with Goering's LH analysis;
neither author supplies this exact formal rule. It excludes heavy-initial
shapes, primary medial accent and vowels outside the specified cluster,
without identifying words or grammatical classes. Retained-prominence
compounds such as *ānfeald* 'onefold' caution against unrestricted
post-accent-stripping raising; weak *twifold* 'twofold' supplies a relevant
rounded comparison. The rule is a qualified reconstruction of the chosen
lineage, not a claim that every historically weak vowel became high
[@Campbell1959, p. 142, §338;
@Bulbring1902, pp. 148--149, §367;
@HoggGrammar2011, pp. 217--218, §§6.6--6.7;
@Goering2023, pp. 79--82].

One rewrite compresses possible gradual rounding and raising; it does
not posit an independently dated intermediate \emph{o} law.
The resulting medial \emph{u} feeds initial back mutation in
[SC059 OEBackMutation](#rule-OEBackMutation).
[SC040 OEMedUnstressedULowering](#rule-OEMedUnstressedULowering)
later supplies medial \emph{o}, giving the selected West Saxon
*weorold*. The inherited nominative has already lost final short
\emph{i}; no later final high vowel needs to be removed.
The initial and medial dialect differences are separate: West Saxon
*weorold/worold*, also with medial \emph{u}, Mercian *weoruld*,
Northumbrian *woruld* and Kentish *wiarald* do not require one universal
\emph{a > u > o} chain. Subsequent syncopated *world* concerns loss
of the medial vowel, not another raising witness
[@RingeTaylor2014, pp. 202, 326;
@Campbell1959, p. 142, §338, p. 160, §391;
@Luick1914, p. 126, §113].

#### Placement and its limits

The selected weak-domain raising precedes early unstressed fronting and
breaking. A post-fronting account, compressing weak \emph{æ}
retraction, rounding and raising, also derives *weorold* and is closer
to Hogg's stated sequence. Output alone cannot choose the dates.
The adopted serialization avoids requiring an otherwise unobserved
fronted intermediate in this weak domain. Versloot's alternative
conditional-fronting/later-breaking chronology challenges compulsory
fronting before \emph{lC}; its main argument concerns other domains,
especially stressed \emph{a}, and is not evidence that he proposed
weak medial \emph{a > u} in *world*
[@HoggGrammar2011, pp. 217--218, §§6.6--6.7;
@Versloot2025, pp. 111--114, 122--123].

The earlier grave survives until
[SC037 OECompoundLinkingSyncope](#rule-OECompoundLinkingSyncope)
has read the relevant accent information; technical grave removal then
precedes weak raising. This represents annotation lifetime and a compatible
relative history, not proof that every linking syncope preceded every
compound's deaccentuation. The chronology of *world*
is independent of the early second-root lowering in *reġnboga* 'rainbow'.
That word still requires the grave through linking syncope, but its
\emph{o} already arose under
[SC017 PNWGmcULowering](#rule-PNWGmcULowering); it does not date grave
loss before late unstressed lowering. *World* retains the distinct
requirement that the weak vowel lack independent prominence before
raising. The back-mutation implementation
also admits lower back-vowel triggers through shared contexts; the selected
high-\emph{u} history succeeds under the narrower intended
\emph{u}-triggered interpretation as well. Neither that separate defect
nor the later vowel-merger laws are changed here.

#### The distinct history of soul

Ringe and Taylor derive \emph{*saiwalō} through
\emph{*saiwalu}, \emph{*sawælu}, \emph{*sawlu} and
*sāwl* 'soul', then *sāwul/sāwol* 'soul'. Contraction of the stressed diphthong,
loss of the medial nonhigh vowel, loss of final \emph{u}, and
epenthesis are separate developments. Their final \emph{u} is
described as restored after earlier regular loss
[@RingeTaylor2014, pp. 265, 330].
Campbell's *sāwl* 'soul' and Luick's epenthetic *sāwul* 'soul' support this
distinction; the oblique *sāwle* 'soul' also matters. The expanded *sāwol* 'soul'
does not license suppressing the unexpanded forms
[@Campbell1959, p. 143, §341; @Luick1914, pp. 287, 294,
§§309, 317; @SieversBrunner1965, p. 132, §159].

Fulk's competing metrical account of the early syllabic history must
be evaluated independently of later spellings
[@Fulk2010, pp. 133--139]. CAPR selects the inherited accusative
\emph{*sáiwalǭ}, yielding *sāwle* by
[SC114 OENonHighSyn](#rule-OENonHighSyn), without medial raising,
epenthesis or analogy inside that span. Luke12:20 provides an
unambiguous accusative; the nearby *eala sawel* is vocative, not
nominative [@Skeat1874, p. 130].
The wider nominative history remains distinct and unresolved.

The former continuous medial-raising proxy is retired. It was never
the source-led syncope/apocope/epenthesis history, and its temporary
success did not demonstrate one common raising event for *world*
and *soul*.

### SC036. Weak medial vocalism (`OEInterStressRaising`) {#rule-OEInterStressRaising}

```foma
define OEInterStressRaising OELHWeakRaising;
```

The primary network now names only the adopted weak-LH operation.
It does not include the distinct nonhigh syncope process.
Confidence C expresses the qualified domain and chronology, independently of
the Old English scope and secure attestations.

### SC036. Light-initial weak raising (`OELHWeakRaising`) {#rule-OELHWeakRaising}

```foma
define OELHWeakRaising Ctx([ [{*a}|{*à}] -> {*u} || .#. EnglishStarConsonant*
    [{*á}|{*é}|{*í}|{*ó}|{*ú}] EnglishStarConsonant _ {*l} EnglishStarConsonant ]);
```

The boundary and short acute nucleus restrict the initial domain; one
intervening consonant distinguishes the light initial syllable. The carried
secondary annotation does not exempt short \emph{a} from this same weight
condition. Its marked and unmarked spellings represent the same input vowel;
the phonological environment is unchanged.

## Combinative u-umlaut in wi-forms

### Historical discussion

The history of *wuduwe* ‘widow’ orders these two changes within the same
low-stress vocalic development. Campbell discusses both the
\emph{w}-conditioned \emph{u} forms and the later *weorold* 'world' / *weoruld* 'world'
alternation, while Ringe and Taylor give the same connection comparatively in
\emph{*widuwon-}, [weraldu]{.recon} 'world', and [jugunþi]{.recon} 'youth'
[@Campbell1959, p. 92, §218; @Campbell1959, p. 140, §332;
@Campbell1959, pp. 141--142, §§338--339; @RingeTaylor2014, p. 267;
@RingeTaylor2014, p. 322, §6.9.4].

[SC039 OEWICombinativeUUmlaut](#rule-OEWICombinativeUUmlaut) feeds the vowel
sequence subsequently reshaped by
[SC040 OEMedUnstressedULowering](#rule-OEMedUnstressedULowering).
Initial \emph{w} conditions the first change.

### SC039. Combinative \emph{*u}-umlaut in \emph{wi}-forms (`OEWICombinativeUUmlaut`) {#rule-OEWICombinativeUUmlaut}

```foma
define OEWICombinativeUUmlaut Ctx([
    {*í} -> {*ú} || .#. {*w} _ EnglishStarConsonant [{*u} | {*o}]
]);
```

The *wuduwe* ‘widow’ derivation answers one narrow question about \emph{wi}-forms. If [SC039 OEWICombinativeUUmlaut](#rule-OEWICombinativeUUmlaut) is delayed until after [SC040 OEMedUnstressedULowering](#rule-OEMedUnstressedULowering), PGmc [wíduwōn]{.recon} ‘widow’ yields [*wudowe*]{.pred} rather than expected OE *wuduwe*. This one-sided witness requires combinative u-umlaut to precede medial lowering and supplies no lower boundary.


### Historical limits of the represented account

The phonetic relevance of preceding *w* and a following back vowel is
independently supported by *wudu* 'wood', *wuduwe* 'widow' and West Saxon
*wucu* 'week'. Unlike ordinary West Saxon back umlaut, this retraction can
occur across a dental or velar. These comparisons do not, however,
establish that every inherited short *i* in that environment acquired *u*
[@Campbell1959, pp. 92--93, §§218--221; @HoggGrammar2011, pp. 158--163,
§§5.108--5.112; @SieversBrunner1965, pp. 93--94, §114;
@RingeTaylor2014, pp. 322--324; @Fulk2018, pp. 68--69, §4.8].

The independently reconstructed \emph{*witun} 'they know' supplies a
substantive limit: the present rule predicts a root *u*, whereas the cited
West Saxon forms *witon* and *wioton* retain *i* or show ordinary back
umlaut. This is a historical comparison, not a rejected artificial word.
The general conditioning is therefore deferred; the selected widow
derivation is retained without claiming a complete account of all these
reflexes. No lexical exception, grammatical condition or optional
sound law is introduced. Brunner's specific optative-based explanation
of *witon* 'let us' cannot simply be transferred to 'they know'.

Barrack distinguishes combinative retraction from ordinary back umlaut
and expressly leaves their relative order in West Saxon uncertain.
His early-glossary argument does not by itself establish an earlier
historical date for the combinative change; Hogg explicitly questions
that inference. Bülbring's account places a two-step development around
700, but the present representation does not establish those separate
steps or a new ordering against ordinary back umlaut
[@Barrack1975, pp. 63--65, rules 210, 212, 218, 220;
@Bulbring1902, pp. 106--107, §264; @HoggGrammar2011, pp. 162--163, §5.112].

## Stem-final n-loss after long i

### Historical discussion

The inherited
feminine \emph{in}-stem represented by Gothic \emph{faurhtei}, OE \emph{fyrhtu},
and oblique OE \emph{fyrhte} supplies the relevant evidence
[@Orel2003, p. 120; @RingeTaylor2014, pp. 380--381; @Campbell1959, p. 236, §589.7].
Final \emph{*n} after unstressed \emph{*ī} was lost after
Proto-West-Germanic differentiation; conservative southern Old High German
prevents treating it as an undifferentiated Northwest Germanic law
[@RingeTaylor2014, pp. 87--88; @Fulk2018, p. 173, §7.34].
This early loss must be distinguished from the later weak-syllable
developments described by Hogg, Ringe and Taylor, and Fulk
[@HoggPhonology1992, p. 121; @RingeTaylor2014, pp. 264--303, §§6.7.3--6.8.4;
@Fulk2018, p. 91, §5.6].

### SC064. Loss of stem-final \emph{*n} after long \emph{*ī} (`NWGmcInStemNLoss`) {#rule-NWGmcInStemNLoss}

```foma
define NWGmcInStemNLoss Ctx([{*n} -> 0 || {*ī} _ .#.]);
```

Only word-final \emph{*n} after unstressed long \emph{*ī} is at issue.
The conditioning is phonological, not membership in the feminine
\emph{īn}-stems. Besides their obliques, Campbell cites *strenge*
'strength', the loanword *pyle* 'pillow' and early past-subjunctive plural
endings [@Campbell1959, p. 189, §473; @SieversBrunner1965, pp. 225--226, §280].

CAPR models the oblique OE form through the Proto-Germanic genitive singular
\emph{*fúrxtīnaz} 'fright', following the project convention of using an appropriate
non-nominative paradigm cell when the nominative does not supply the required
derivation. Final ending loss exposes \emph{*fúrxtīn}; early loss of
\emph{*n}, mutation and later shortening yield *fyrhte* 'fright'.
This selected encoding imposes two implementation boundaries. Before
[SC041 PWGmcFinalBareALoss](#rule-PWGmcFinalBareALoss), PGmc
\emph{*fúrxtīnaz} ‘fright’ yields [*fyrhten*]{.pred} rather than expected OE *fyrhte* ‘fright’.
After [SC072
OEUnstressedLongVowelShortening](#rule-OEUnstressedLongVowelShortening), PGmc
\emph{*fúrxtīnaz} again yields [*fyrhten*]{.pred} rather than expected *fyrhte* 'fright'.
The former boundary exposes the segment; the latter keeps its long-vowel
environment visible. Neither dates the loss to a late post-apocope period.

Campbell attributes retained *n* in *nēten* 'livestock' to the inflected
forms [@Campbell1959, p. 189, §473]. Goering's later \emph{*nētīn}
therefore does not require immunity to the early law: a later paradigmatic
state and uninterrupted inherited retention are different claims.
An exposed early final \emph{*-īn} would regularly lose its consonant;
the later \emph{*nētīn} cannot be presented as an exemption or as
uninterrupted phonological survival. Its complete ancestral derivative
and intervening paradigmatic history are separate questions.
Final \emph{*ī} remains long until later shortening, while medial
\emph{*ī} has already shortened in the inflected forms
[@Goering2016, pp. 186--188; @Goering2023, pp. 67--68].
No word-specific protection or added accent is required. The exact date
of paradigmatic retention or restoration is not fixed by these comparisons.

The selected plural avoids that singular problem. Fulk prints
\emph{*nautīnō}, the ancestor of the Mercian plural, while the
Hatton *Pastoral Care* attests West Saxon *nietenu* 'animals, livestock'
[@Fulk2018, p. 92, §5.6; @Sweet1871, p. 109, lines 8--11;
@RingeTaylor2014, pp. 298--299]. Its medial nasal is followed by the
plural vowel throughout this early loss and therefore survives
regularly. The full plural reaches *nīetenu* 'animals' without either an
exception to this law or a transponent with restored final *n*.

## Surviving bimoric \emph{*ō} unrounding

### Historical discussion

The development has independent comparative support, not merely a successful derivation of one Old English word. Ringe and Taylor explicitly reconstruct surviving bimoric \emph{*ō} as West Germanic \emph{*ā} word-finally and before final \emph{*r}; trimoric vowels instead give \emph{*ō}, while the two quantities merge as \emph{*ō} in other unstressed environments [@RingeTaylor2014, pp. 58--60]. Quantity, finality and the remaining consonants are therefore essential to their account. A phonological law, not membership in a declension, distinguishes the outcomes.

Their comparative examples include the histories of *wæter* 'water' and *fēower* 'four' before final \emph{*r}, and final-vowel histories continued by *ġiefe* 'gift', *tunge* 'tongue' and *heorte* 'heart'. The different quantity underlying *nama* 'name' supplies a contrast, not an exception. They place unrounding before shortening before final \emph{*r} and argue for a West Germanic development partly from the retention of rounded vowels in Early Runic [@RingeTaylor2014, pp. 59--60]. These are the authors' comparative and runic arguments, not additional applications of the operation printed below or new independent readings of inscriptions.

The quantity analysis is not uniform across handbooks. Hogg discusses nasal-associated low-vowel outcomes and the survival and shortening of long vowels, but includes the genitive singular among the endings considered in his trimoric-vowel discussion and explicitly qualifies the security of that classification [@HoggGrammar2011, p. 64, §3.32; pp. 227--228, §§6.26--28, especially §6.27 n. 2]. Ringe and Taylor instead explicitly assign the relevant genitive a bimoric input and reconstruct long \emph{*ā} followed by long \emph{*ǣ} on its way to final *-e* [@RingeTaylor2014, pp. 59, 299--300]. The length is consequently not an invention required only to obtain a particular output, although the detailed prehistoric quantity remains a matter for source criticism.

Campbell's discussion of fronting and restoration, Hogg's separate historical chapter, and Ringe and Taylor's English restoration account explain the surrounding English developments, rather than independently establishing the West Germanic unrounding law [@Campbell1959, pp. 52, 60--61, §§131, 157--158; @HoggPhonology1992, pp. 102, 105; @RingeTaylor2014, pp. 189--190]. The grammar cited for long-vowel quantity above is Hogg's monograph in its 2011 pagination, not that 1992 chapter.

### \CAPRRuleHeading{SC042. Unrounding of the surviving bimoric \emph{*ō}}{PWGmcSurvivingBimoricOUnrounding} {#rule-PWGmcSurvivingBimoricOUnrounding}

```foma
define PWGmcSurvivingBimoricOUnrounding Ctx([
    [{*ō}|{*ǭ}] -> {*ā} || EnglishStarVocalic OEAnyConsonant+ _ .#.
]);
```

The operation merges surviving final oral and nasal bimoric vowels in
\emph{*ā} before English final-vowel fronting. Its preceding-nucleus and
intervening-consonant guard selects a polysyllabic shape; it does not
independently reconstruct historical stress. The restriction to the final
vowel preserves nasalized roots and the separate trimoric quantity.
Before-final-\emph{*r} histories remain distributed: the selected water
and four inputs already contain \emph{*a} there.

The complete current population has twenty-two applications: the oral
ending in *ræste* 'rest', from selected genitive \emph{*rástōz}, and
twenty-one nasal-final histories. These include *mære* 'nightmare',
*tunge* 'tongue', *heorte* 'heart' and *sāwle* 'soul'.
The selected gift input remains \emph{*gíftiz}: the literature's
\emph{*gebōz} is a separate control, not another corpus application.
No lexical list or grammatical condition selects the endings.

After [SC020 EAFFinalZDeletion](#rule-EAFFinalZDeletion) exposes \emph{*rástō}, unrounding gives \emph{*rástā}. [SC043 EAFBrightening](#rule-EAFBrightening) fronts the root, and the final-vowel support [SC108 EAFBrighteningLongFinal](#rule-EAFBrighteningLongFinal) gives \emph{*ræstǣ}; subsequent shortening and merger yield *ræste* 'rest'. The final support carries quantity in the model and is not another independently dated sound law. The West Germanic long-vowel reconstruction has a source basis, but this exact serialized chain remains a computational representation of the selected history.

For *mære* 'nightmare', the final nasal vowel becomes \emph{*ā} here,
then \emph{*ǣ} under [SC108 EAFBrighteningLongFinal](#rule-EAFBrighteningLongFinal).
The front ending no longer conditions root retraction under
[SC046 OEARestoration](#rule-OEARestoration). Subsequent shortening and
merger yield the selected short-vowel nominative. Attested *mare*
'nightmare' instead has independently identified levelling from obliques
such as *maran* 'nightmare' [@Hall2007, pp. 301--302, §2].
The analogous nominative calculation for *flasce* 'flask' produces
\emph{*flæsċe}, not the attested comparator: Campbell and Luick explicitly
identify levelling from inflected forms there
[@Campbell1959, p. 61, §158; @Luick1914, pp. 152--153, §161].

Moving the operation before z-loss still gives
[rasta]{.pred example-input="*rástōz" example-stage=PGmc example-expected=ræste}
instead of *ræste* 'rest'. This trial also crosses nasal-ending exposure;
its changed nominatives are not additional witnesses specifically for
z-loss. Moving it after final support changes twenty-one finals, whereas
moving it after ordinary stressed fronting but before final support
preserves every final. The component dependencies are final-environment
exposure and final-vowel support, not a local feeding requirement before
ordinary stressed fronting. The independently argued West Germanic
development precedes the English history in the adopted account; its late
executable placement does not date it.

## Technical support: retained unstressed fronting

### \CAPRRuleHeading{SC107. Retained unstressed contribution}{EAFBrighteningUnstressed} {#rule-EAFBrighteningUnstressed}

```foma
define EAFBrighteningUnstressed Ctx([
    {*a} -> {*æ} || _ [EnglishStarConsonant - EnglishStarNasal]
]);
```

This earlier contribution is preserved without identifying it with the
entire unstressed history. The later syllabic rule also fronts surviving
unstressed vowels before heterosyllabic nasals; an exception before every
nasal would therefore be too broad [@Campbell1959, pp. 140--141].

## Ordinary English fronting

### Historical discussion

Anglo-Frisian Brightening or First Fronting turns low \emph{*a} into fronted \emph{*æ}-type outcomes outside nasal environments. Later Old English developments presuppose this fronted stage even where they partly conceal it. Campbell gives the classical statement of the change, Hogg supplies the standard modern labels, and Ringe and Taylor establish its local chronology with breaking and restoration [@Campbell1959, p. 52, §131; @HoggPhonology1992, pp. 102, 105; @RingeTaylor2014, pp. 157--158, 189--190; @Fulk2018, pp. 73--74, §§4.12--4.13].

Brightening creates the input to [SC044 OEBreaking](#rule-OEBreaking), while [SC046 OEARestoration](#rule-OEARestoration) later partly reverses its outcome before back vowels.

Wright and Wright (§57) explain the root vowel of *flasce* 'flask' by
retention of Germanic \emph{*a} before \emph{*sk} when the following
syllable originally contained a back vowel. Their formulation also covers
\emph{*st} and most geminates. Two of their examples, *wascan* 'wash' and
*masc/max* 'net, mesh', allow the same root vowel through fronting followed
by restoration. In the infinitive the following \emph{*a} is still present
at restoration. In the reconstructed neuter plural of 'net', \emph{*u}
can trigger restoration before its loss. The front-vowel infinitive
*wæscan* 'wash' remains unexplained by either derivation. Applying the wider
retention condition at first fronting also gives predicted [raste]{.pred}
for the selected input of *ræste* 'rest'. The historical force of that
comparison depends on the reconstruction of the stem. Wright and Wright
discuss *rest* under i-umlaut in §56
[@Wright1908, pp. 37--38, §§56--57;
@HoggGrammar2011, pp. 93--96, §§5.35--5.38].

The model therefore retains first fronting followed by restoration.
A restriction on fronting before final \emph{*skā} gives the back vowel
of *flasce* and *asce* 'ashes', but the comparisons provide no independent
evidence for that restriction. CAPR declines to adopt the retention rule;
the evidence leaves the historical possibility open. The working
explanation of singular *flasce* is extension of the back vowel from
inflected forms such as *flascan*, as proposed by Campbell and Luick.
The selected nominative plural now follows regular restoration and
late ending reduction, without adopting root retention. Its history is discussed in
[Chapter 3](#weak-n-paradigms-after-apocope)
[@Campbell1959, p. 61, §158; @Luick1914, pp. 152--153, §161].

The traditional name does not itself establish one inherited event.
Under Campbell's premise that the daughter contractions precede ordinary
fronting, comparable English and Frisian outcomes require separate
daughter frontings in the strict tree. Chapter 3 develops that conditional
argument without removing the ancestral node
[@Campbell1939, pp. 90–91].
The model adopts the completed ordinary English stressed component on the
English daughter under this conventional working account. This is not a
claim that every author proves contraction before ordinary fronting:
Ringe and Taylor explicitly question whether diphthong nuclei must behave
like the plain short vowel [@RingeTaylor2014, pp. 170--175].
Earlier restricted ancestral fronting remains possible.

Fulk's surviving fronted \emph{*æi} and proposed paradigmatic levelling
provide a competing account, discussed in Chapter 3, rather than direct
confirmation of contraction before ordinary fronting
[@Fulk1998, pp. 143--145]. No shared fronting is demonstrated merely
by making that alternative compatible with the daughter outcomes.

The separately retained unstressed and final-vowel components are not dated
by that argument. The first supplies an earlier nonnasal contribution;
[SC070 OEUnstressedFrontingEarly](#rule-OEUnstressedFrontingEarly) separately
implements the broader unstressed domain, including the contrast between
coda and heterosyllabic nasals [@Campbell1959, pp. 140--141, §§333--334].
The second carries the model's preserved final-vowel quantity into later
shortening and merger. Its long intermediate is a representation choice,
not independent evidence for a historical long-vowel fronting
[@RingeTaylor2014, pp. 58--59, 299--300].

### \CAPRRuleHeading{SC043. Fronting of low \emph{*a} outside nasal environments}{EAFBrightening} {#rule-EAFBrightening}

```foma
define EAFBrightening Ctx([ EAFBrighteningStressed ]);
```

#### Stressed component

The secondary-stressed short vowel is kept distinct until breaking. The
precomposed \emph{ǽ} carries fronted secondary \emph{à}; it is short and
is not a new primary accent or a long vowel. Decoding the annotation is
not a claim about the historical loss of subordinate stress
[@HoggGrammar2011, pp.217--218, §§6.7--8; @Russom2001, pp.39--64].

```foma
define EAFBrighteningStressed [ {*á} -> {*æ} || _ [EnglishStarConsonant -
    EnglishStarNasal | .#.] ]
    .o. [ {*à} -> {*ǽ} || _ [EnglishStarConsonant - EnglishStarNasal | .#.] ];
```

Slay requires breaking to receive the fronted root vowel:
\emph{*sláxan-} → \emph{*slæxan-} → \emph{*sleaxan-}. With the
back-vowel fallback excluded, moving
[SC044 OEBreaking](#rule-OEBreaking) before this stressed contribution
leaves predicted [slæan]{.pred}, rather than *slēan* 'slay'.
The older whole-bundle trial's \emph{sleaan | slēaan} additionally
activated an unsupported quantity shortcut; it was not a clean
measurement of the fronting feeder alone.
Rest involves two different changes, root fronting and the separately
retained final-vowel representation. Its final-vowel dependency must not
be used to date this stressed rule.

## Technical support: retained final-vowel representation

### \CAPRRuleHeading{SC108. Retained final-vowel representation}{EAFBrighteningLongFinal} {#rule-EAFBrighteningLongFinal}

```foma
define EAFBrighteningLongFinal Ctx([
    {*ā} -> {*ǣ} || EnglishStarVocalic OEAnyConsonant+ _ .#.
]);
```

In *ræste* ‘rest’, this helper receives the length-preserved outcome of
[SC042 PWGmcSurvivingBimoricOUnrounding](#rule-PWGmcSurvivingBimoricOUnrounding).
The preceding-nucleus guard excludes stressed monosyllabic *hwā* ‘who’.
Later shortening and merger complete the ending; the carried long vowel
does not establish a separate dated long-a law
[@RingeTaylor2014, pp. 58--59, 299--300; @Campbell1959, p. 49, §125].

## Breaking

### Historical discussion

Breaking is a family of conditioned developments of stressed front
vowels, not one identical environment for every vowel. In the conventional
account short \emph{æ}, \emph{e} and \emph{i} acquire short diphthongs;
inherited long front vowels have a separate long outcome before \emph{h}.
The low-vowel history of *slēan* 'slay' is
\emph{*slæxan-} → \emph{*sleaxan-}, with length arising only in the
subsequent loss-and-contraction history. A following weak ending does not
itself justify making short \emph{a} directly into long \emph{ēa}
[@Campbell1959, pp.54--59, §§139--154; p.98, §234;
@HoggGrammar2011, pp.81--88, §§5.15--25;
@RingeTaylor2014, pp.177--178, 186--188;
@Fulk2018, pp.73--75, §4.13 and n.5].

The southern covered-\emph{l} outcomes, such as *healf* 'half' and
*eall* 'all', must be distinguished from Anglian *half* and *all*.
Hogg permits failure of the first fronting in that environment, whereas
Ringe and Taylor defend fronting followed by retraction. Supplying back
\emph{*a} rather than front \emph{*æ} to a breaking rule does not decide
between those accounts. The palatal \emph{ll} of *hell* 'hell' and
*sellan* 'give, sell' is a different contrast: it does not trigger the
ordinary southern breaking. The earlier gemination retains the following
\emph{j} needed to express that contrast here. Neither gemination in
general nor the mere spelling \emph{ll} is an exclusion
[@Campbell1959, pp.54--56, §§139, 143--145;
@HoggGrammar2011, pp.81--85, §§5.15--20;
@RingeTaylor2014, pp.184--186; @Fulk1998, pp.145--146].

### SC044. Vowel-specific breaking (`OEBreaking`) {#rule-OEBreaking}

```foma
define OEBreaking FootCtx(OEBreakingA
    .o. OEBreakingE
    .o. OEBreakingI
    .o. OEBreakingLong
    );
```

#### Short low front vowel {#rule-OEBreakingA}

```foma
define EnglishBreakingRContext [{*r} EnglishStarConsonantNoJ];
```

```foma
define EnglishBreakingRHW [
    EnglishBreakingRContext | EnglishBreakingHContext | EnglishBreakingWContext
];
```

```foma
define EnglishAEBreakingFollowers [
    EnglishBreakingRContext | EnglishBreakingLContext | EnglishBreakingHContext
];
```

```foma
define OEBreakingA [
    {*æ} -> {*ea} || .#. OEOnset _ EnglishAEBreakingFollowers
] .o. [
    {*ǽ} -> {*ea} || _ EnglishAEBreakingFollowers
];
```

The ordinary stressed fronting in
[SC043 EAFBrightening](#rule-EAFBrightening) supplies the short
\emph{æ}. The right contexts are \emph{h}, covered \emph{r} other than
\emph{rj}, and the nonpalatal covered-\emph{l} environment:

```foma
define EnglishBreakingLContext [ {*l} [EnglishStarConsonant - [{*l}|{*j}]] | {*l} {*l}
    [[ContextSegments - {*j}] | .#.] ];
```

The initial-nucleus restriction is an executable proxy for stress after
the primary accent has been consumed. It excludes genuinely weak medial
vowels. Secondary short front \emph{ǽ} is carried separately from earlier
\emph{à}; it can break in a noninitial root. Surviving low/front annotation
is retained through restoration, mutation and
[SC114 OENonHighSyn](#rule-OENonHighSyn), not decoded at an invented historical date of
general destressing. *erian* 'plough' independently protects the
unbroken \emph{rj} history [@RingeTaylor2014, p.182;
@HoggGrammar2011, pp.217--218, §§6.7--8].

#### Short e and the lateral distinctions {#rule-OEBreakingE}

```foma
define EnglishBreakingLContextE [{*l} [{*x} | {*w}]];
```

*seolh* 'seal' and *eolh* 'elk' support breaking before \emph{lh}.
*āseolcan* 'languish' does not license a general \emph{lk} rule:
*melcan* 'milk' remains unbroken and rules out obligatory breaking in
this environment. Wright and Wright list *meolcan* 'milk' beside Anglian
*melcan*, but give no manuscript locator there; their listing alone does
not verify an attestation or establish its dialectal distribution
[@Wright1908, p.46, §84]. The model keeps only the narrower
preceding-\emph{s} proxy for that exceptional comparison; its ultimate
historical explanation and dialectal reach are less secure than
\emph{lh}. No independently verified \emph{lg} witness supports the old
generalization. Non-West-Saxon *seolf* 'self' is not a reason to change
early West Saxon *self* or *delfan* 'dig'
[@Campbell1959, pp.56--57, §§146--147;
@HoggGrammar2011, pp.85--86, §5.22; @RingeTaylor2014, pp.186--188].

Hogg and Ringe and Taylor defend direct breaking before \emph{lw},
including *ġeolwe* 'yellow' and genitive *meolwes* 'meal, flour'.
The alternative derives the diphthongs in nominative *ġeolu* 'yellow' and *meolu* 'meal, flour'
by back mutation and transfers them into inflected forms. Hogg argues
against treating that transfer as the established explanation, particularly
given the distribution of *ġeolu*. The model adopts the regular
\emph{lw} account while retaining the alternative. A later rule can
already supply these surface diphthongs in the executable cascade;
surface agreement therefore does not independently date the change
[@HoggGrammar2011, p.86, §5.22 n.3;
@RingeTaylor2014, pp.187--188].

The general right environment includes the shared r-, h-, and w-paths. The separate s–vowel–lk path must keep both flanks together.

```foma
define EnglishEBreakingFollowers [EnglishBreakingRHW | EnglishBreakingLContextE];
```

```foma
define OEBreakingE [
    {*e} -> {*eo} || .#. OEOnset _ EnglishEBreakingFollowers,
                    .#. OEOnset {*s} _ {*l} {*k}
] .o. [
    {*é} -> {*éo} || _ EnglishEBreakingFollowers, {*s} _ {*l} {*k}
] .o. [
    {*è} -> {*eo} || _ EnglishEBreakingFollowers, {*s} _ {*l} {*k}
];
```

Short \emph{e} and \emph{i} also break before singleton \emph{w},
except when a high front vowel or \emph{j} follows it. Dative
*cneowe* 'knee' is the short-vowel comparison, not long-diphthong
promotion [@Luick1914, p.139, §134; @HoggGrammar2011, p.86, §5.22;
@RingeTaylor2014, pp.187--188]:

```foma
define EnglishBreakingWContext [ {*w} [[EnglishStarVocalic | EnglishStarConsonant] -
    [{*i} | {*ì} | {*í} | {*ī} | {*ḯ} | {*j}]] | {*w} .#. ];
```

Long endingless *cnēo* 'knee' and the restored \emph{w} of *cnēow*
'knee' have separate histories, discussed under
[SC033 OEEwLongDiphthong](#rule-OEEwLongDiphthong).

#### Short i and stress {#rule-OEBreakingI}

*meox* 'manure' and *Peohtas* 'Picts' independently support short
\emph{i}-breaking before \emph{h}. Their short \emph{io} may develop
later \emph{eo}; it is not born long. The three selected learn forms
already have \emph{e} at breaking and cannot witness this component.
Hogg's \emph{*filhiþ} comparison supplies the narrow \emph{lh}
environment, not every covered lateral. West Saxon and Kentish
breaking before covered \emph{r} must also be distinguished from the
Anglian following-\emph{i/j} exclusions
[@Campbell1959, pp.57--59, §§148--154;
@HoggGrammar2011, pp.87--88, §§5.24--25;
@RingeTaylor2014, pp.177--178, 187--188].

```foma
define EnglishBreakingLContextI [{*l} {*x}];
```

```foma
define EnglishIBreakingFollowers [EnglishBreakingRHW | EnglishBreakingLContextI];
```

```foma
define OEBreakingI [
    {*i} -> {*io} || .#. OEOnset _ EnglishIBreakingFollowers
] .o. [
    {*í} -> {*ío}, {*ì} -> {*io} || _ EnglishIBreakingFollowers
];
```

Breaking is not an ordinary unstressed-vowel development. *fulwiht*
'baptism' and *nawiht* 'nothing' retain weak \emph{i} or undergo the
separately described retraction beside \emph{w}; the existence of
retracted alternatives does not make them stressed breaking positives.
A no-\emph{w} comparison isolates the stress condition. Plain initial
nuclei, explicit primary \emph{í} and preserved subordinate \emph{ì}
are distinguished from plain weak medial \emph{i}. In the conditional
*seleweard* history, medial \emph{i} causes mutation without breaking
and later lowers, while the subordinate root independently breaks to
\emph{weard}. The regular weight-conditioned reduction of a secondary
low vowel remains available in the separate *weorold* 'world' history. The date at which an annotation is removed is not a
date for obligatory historical destressing
[@HoggGrammar2011, pp.217--218, §§6.7--8; @Russom2001, pp.39--64].

#### Inherited long quantity {#rule-OEBreakingLong}

```foma
define OEBreakingLong [
    {*ǣ} -> {*ēa}, {*ē} -> {*ēo}, {*ī} -> {*īo}
        || .#. OEOnset _ EnglishBreakingHContext
] .o. [
    {*ḗ} -> {*ḗo}, {*ḯ} -> {*īo} || _ EnglishBreakingHContext
];
```

West Saxon *nēah* 'near' continues long front \emph{ǣ}; the corresponding
non-West-Saxon input is long \emph{ē}. In *lēoht* 'light in weight', with earlier *līoht* 'light in weight',
the vowel has become long before breaking. These
histories are distinct from short breaking followed by contraction in
*slēan* 'slay'. The long component models the breaking intermediate; it is not
a claim to supply every later dialect-specific merger or loss
[@HoggGrammar2011, pp.85--88, §§5.21, 5.23, 5.25;
@RingeTaylor2014, pp.177--178].

#### What the chronology witnesses establish

Under the conventional account the stressed low-vowel contribution of
[SC043 EAFBrightening](#rule-EAFBrightening) feeds breaking. The older
whole-rule displacement also activated a back-\emph{a} fallback and
therefore was not, by itself, a clean test of that history. The
[26-row front-only intervention](../audits/sc044-adjudication.md#front-only-brightening-displacement)
records each changed endpoint when the fallback-free rule is moved
before stressed brightening. This is not the 29-row ambiguous
whole-bundle intervention.

In *feoh* 'cattle' and *feohtan* 'fight', breaking removes the front-vowel
environment while preserving \emph{x}. They do not undergo a subsequent
live [SC045 OEVelarFricativePalatalization](#rule-OEVelarFricativePalatalization)
change. Premature effective palatalization would instead remove the
velar breaking trigger. *hliehhan* 'laugh' contributes something different:
the second fricative of the geminate remains next to \emph{j} and does
undergo the following rule. The
[12-row fricative-palatalization intervention](../audits/sc044-adjudication.md#breaking-after-fricative-palatalization)
records the separate displacement of breaking after that rule.
Hogg's *feoh* argument concerns effective
\emph{h}-palatalization, while Fulk correctly distinguishes that evidence
from the dating of all \emph{k/g} articulation. Neither argument proves
that English and later Frisian breaking were one inherited event
[@Hogg1979, pp.90--92; @Fulk1998, pp.145--146, 152].

The West Saxon comparison with
[SC055 OEIUmlaut](#rule-OEIUmlaut) concerns a different contrast.
In live *bielġ* 'belly, bag', \emph{*bálgiz} has \emph{æ} after
brightening, \emph{ea} after breaking and \emph{ie} after mutation.
At the same prebreaking state, with consonants and surviving \emph{i}
held constant, reversing the vowel operations gives \emph{æ > e},
not \emph{ea > ie}: revised \emph{e}-breaking leaves \emph{e}
before \emph{lg}. The live remainder gives predicted [*belġ*]{.pred},
not *bielġ*. This supports the conventional West Saxon sequence for
this covered-lateral witness [@RingeTaylor2014, p.243, §6.6.3].

For *hliehhan*, the corresponding local comparison is \emph{æ > ea > ie}
against \emph{æ > e > eo}, with both fricatives and \emph{j} unchanged
inside that comparison. Moving mutation early while retaining breaking
before fricative palatalization gives predicted [*hleohhan*]{.pred}.
Moving the entire breaking rule later also lets both fricatives
palatalize first and instead gives predicted [*hlehhan*]{.pred}.
Neither reversed remainder restores \emph{ie}. Ringe and Taylor's
reconstruction already marks a palatalized geminate before breaking;
CAPR's explicit \emph{j}-adjacent consonantal rewrite follows it.
These are not interchangeable consonantal histories
[@RingeTaylor2014, pp.240--244, §6.6.3]. The
[paired West Saxon intervention record](../audits/sc044-adjudication.md#west-saxon-vowel-order-follow-up)
preserves the exact forms and both displacement definitions. It supports
the two selected West Saxon histories, not a universal date for every
component or dialect.

#### The early Anglian alternative

Versloot's late Anglian \emph{rC} analysis makes a different prediction
for mutation-created \emph{e}. Given \emph{*farmjan-}, an early-breaking
account gives fronting, breaking and mutation, with final short
\emph{e}; post-mutation breaking restricted to \emph{rm} instead gives
\emph{eo}. Épinal *feormat* 'fosters, nourishes', a third-person singular
present, favours the latter only under that reconstruction. Pheifer's
§70 identifies the Old English inflection. The text and apparatus to
no.402 give Latin *fouit* in Épinal and Erfurt, but *fouet* in Corpus;
the Latin variants do not change the Old English parse. Pheifer
separately records Erfurt *caeormad* and the Corpus parallel; one
manuscript's spelling must not be silently substituted for another
[@Pheifer1974, p.lxxxii, §70, p.22, no.402;
@Versloot2025, pp.130--132, §§5.4--5.5].

The input premise is substantive. Lloyd and Lühr also consider an
original-\emph{e} analysis, deriving the verbs from North-West-Germanic
\emph{*ferma(n)-}, while leaving the deeper etymology problematic.
On that alternative either Anglian ordering can yield \emph{eo};
*feormat* is then not an independent date for breaking after mutation.
Their proposal is an alternative, not a verified replacement for every
part of the \emph{*farmjan-} history
[@LloydLuhr2007, cols.492--493, s.v. \emph{formôn}].

An original-front-vowel analysis of *geormantlab* 'mallow' can give
\emph{eo} in both orders; its complete etymology remains qualified by
Pheifer. The \emph{gard}~\emph{geard} comparison concerns the low vowel
supplied to breaking, not by itself the date of mutation-created
\emph{e}. A bounded late \emph{rm} account must also be distinguished
from unrestricted breaking before every \emph{rC}: *uuerci* 'works',
*smeruui* 'fat' and *teru* 'tar' constrain its scope. Published levelling
from *smeru* is a competing explanation of *smeruui*. For *teru* the
presence or prior vocalization of inherited consonantal \emph{w} matters
to whether there was a covered-\emph{r} environment at all
[@Pheifer1974, p.103, no.656; @HoggGrammar2011, p.86, §5.22 n.6;
@Versloot2025, pp.114--116, 130--132, 138--140, §§3.3, 5.4--5.5, 7].

The discriminating result is a reason to retain the late Anglian account
as a substantive alternative, not to replace the West Saxon sequence
globally. Establishing the relevant reconstruction and a wider regular
Anglian distribution would determine its extension. Later Frisian
breaking is a comparative check, not a shared inherited date.

## Velar-fricative palatalization

### \CAPRRuleHeading{SC045. Palatalization of velar fricatives beside front vowels}{OEVelarFricativePalatalization} {#rule-OEVelarFricativePalatalization}

```foma
define OEVelarFricativePalatalization Ctx([
    {*x} -> {*ç} || _ EnglishStarFrontVowel,
                    EnglishStarFrontVowel _,
                    _ {*j}
]
    .o. EnglishStarAlphabet*);
```

The live population concerns voiceless x, as in *hēafod* 'head' and
*heofon* 'heaven', not voiced-fricative merger. In *feoh* 'cattle' and
*feohtan* 'fight', breaking removes the original front-vowel context:
they do not change at this rule in the live derivation. Moving the rule
before [SC044 OEBreaking](#rule-OEBreaking) instead consumes its velar
trigger, yielding [feh]{.pred} from the endingless cattle input and
[fehtan]{.pred} from the fight infinitive. This is
counterbleeding protection, not direct feeding.

*hliehhan* 'laugh' is a distinct live application: after breaking,
\emph{*hleaxxjan-} still has a second fricative adjacent to \emph{j},
which becomes palatal. In the reversed order both fricatives become
palatal before breaking can apply. It must not be counted as another
instance of the nonapplication illustrated by *feoh*. The effective
\emph{h}-palatalization argument does not date every \emph{k/g}
articulation [@Hogg1979, pp.90--92; @Fulk1998, pp.145--146].

The distant *six* 'six' displacement test supplies only a broader
constraint: after [SC060 OEWsPalatalUmlaut](#rule-OEWsPalatalUmlaut),
PGmc [séxs]{.recon} ‘six’ yields [*sihs*]{.pred} rather than expected
OE *six*. Neither test dates voiced g. Its articulation and disputed
merger are separately treated under
[SC052 OEVelarPalatalization](#rule-OEVelarPalatalization) and
[SC109 OEPalatalFricativeMerger](#rule-OEPalatalFricativeMerger)
[@RingeTaylor2014, pp. 203--204; @Fulk2018, pp. 130--132].

## A-restoration

### Historical discussion of A-restoration

Campbell's restoration of \emph{a} before following back vowels and Ringe and Taylor's later retraction describe the same post-brightening development in the adopted southern account [@Campbell1959, pp. 60--61, §§157--159; @RingeTaylor2014, pp. 189--190, §6.3.1; @Fulk2018, p. 74, §4.13]. Some outcomes of Anglo-Frisian fronting survive only in environments where restoration does not return them to back \emph{a}. This does not establish an identical history for every Old English dialect.

The familiar argument starts from West Saxon *slēan* 'slay'. If its diphthong arose by breaking of \emph{*æ}, fronting must have preceded breaking even before a velar fricative and a back vowel. Extending the same phonetic conditioning to *dagum* 'days' then motivates an earlier \emph{*dægum} and subsequent restoration. That is a regularity inference, not an attested intermediate. Versloot instead allows fronting followed by fricative loss and contraction in *slēan*, challenging the extrapolation from hiatus to other breaking environments. Northumbrian *slāa* 'slay' admits an earlier restoration under Hogg's interpretation, which Fulk explicitly treats conditionally; it does not reverse the adopted southern order [@Campbell1959, p. 60, §157; @HoggGrammar2011, pp. 96--97, §5.38; @RingeTaylor2014, pp. 189--190; @Versloot2021Review, pp. 93--95; @Fulk1998, pp. 150--151].

Dresher distinguishes restoration from retraction before back *l*. In his account of Mercian second fronting, loss of a synchronic restoration rule exposes front underlying vowels while independent consonantal retraction preserves forms such as *hwalas* 'whales' and *ald* 'old'. His representations of the nonalternating 'hawk', 'fork' and 'saddle' nouns, and the glossary distributions of *a*, *æ* and *ea*, are important evidence for the representation argument. His differing orders of restoration loss and back mutation in Épinal and Corpus are not direct records of every reconstructed phonetic stage; the glossaries also share a complicated transmission history [@Dresher1985, pp. 205--217, 229--250; @Seiler2019, pp. 527--528,536--538].

The early evidence does not uniformly decide between restoration and blocked fronting. Épinal *spadan* 'spades' is compatible with both; its weak-stem endings must also be assessed against independently documented paradigm remodelling. Épinal *-hebuc* 'hawk' is missed by both simplified accounts and must not be replaced with Erfurt's *-haebuc*. Épinal *fristmearc* 'interval' retains *ea* where an early breaking-plus-smoothing package predicts *æ*, but that contrast involves smoothing and dialect or transmission as well as fronting, not restoration alone. Versloot's quantitative comparison concerns early Anglian, expressly not a replacement West Saxon chronology [@Pheifer1974, pp. 27,29,57,134, nos. 497,547,1087; @RingeTaylor2014, pp. 153--154,376; @Versloot2025, pp. 107,122--129].

### \CAPRRuleHeading{SC046. Restoration of \emph{*a} before following back vowels}{OEARestoration} {#rule-OEARestoration}

The two stress branches share a right context: an eligible consonant
sequence followed by a back-vowel trigger, minus the same consonant
sequence followed by a blocking weak tail. The consonant sequences are
singletons, geminates, and clusters starting with \emph{*s} or \emph{*f}
in the rule's consonant inventory. The weak-tail class already excludes
the stipulated retained long or trimoric patterns.

```foma
define OEARestorationRightContext [
    OEARestorationIntervening OEARestorationTriggerVowel
    - OEARestorationIntervening OEARestorationWeakTailVowel
];
```

```foma
define OEARestoration [FootCtx([
    {*æ} -> {*a} || .#. OEAnyConsonant* _ OEARestorationRightContext
])] .o. [FootCtx([
    {*ǽ} -> {*à} || _ OEARestorationRightContext
])];
```

The working account requires a stressed short front target and a historically back following vowel; stress on the target must not be confused with stress or subsequent changes in the following vowel. Singleton examples are strongest. Geminates include both *crabba* 'crab' and *racca* 'sailyard ring' as positives and *tæppa* 'tap' as a substantive negative. Neither a blanket geminate ban nor a special ban on *pp* is established. Evidence for *sk* and *st* does not equally license every *sC*, and the very limited *fC* evidence is specifically questioned by Hogg. A few consonant-plus-liquid forms do not establish an unrestricted extension to that class [@Campbell1959, p. 61, §§158--159; @HoggGrammar2011, pp. 93--96, §§5.35--37; @RingeTaylor2014, pp. 189--192].

The executable receives fronted \emph{*æ} from [SC043 EAFBrightening](#rule-EAFBrightening). Moving restoration before that stage makes PGmc \emph{*bákaną} 'bake' yield [bæcan]{.pred} rather than OE *bacan*, and PGmc \emph{*fáraną} 'fare' yield [færan]{.pred} rather than *faran*. This demonstrates feeding within the adopted reconstruction, not an independent refutation of blocked fronting. The later boundary with [SC048 OESecondaryNasalization](#rule-OESecondaryNasalization) also depends on exposure of the ending by [SC047 OEHeavySyllableNasalApocope](#rule-OEHeavySyllableNasalApocope). Holding that exposure constant, nasalization before restoration gives [bæcan]{.pred} and [wædan]{.pred} instead of *bacan* 'bake' and *wadan* 'wade'. Exchanging the outer operations while leaving apocope between them instead retains the back roots but yields [bacen]{.pred} and [waden]{.pred}. These are distinct computational interventions, not independent historical dating of all three processes.

The weak-noun plural must be distinguished from its nominative citation
form. A protected secondary nasal leaves \emph{*flæskōn} 'flasks'
with a back-vowel trigger, and restoration gives \emph{*flaskōn}.
The former predicted ending \emph{-en} concerned early shortening
and nasalization, not a failure of root restoration. The adopted
late shortening and lowering now give *flascan* through normal entry
from both the inherited nominative plural and dative singular. The
[weak-paradigm comparison](#weak-n-paradigms-after-apocope) separates
that ending dispute from Campbell's and Luick's analysis of singular
*flasce* 'flask' after inflected *flascan*
[@Campbell1959, p. 61, §158; @Luick1914, pp. 152--153, §161;
@RingeTaylor2014, pp. 163--164, 192].

The executable now restricts restoration and
[SC059 OEBackMutation](#rule-OEBackMutation) jointly to stressed targets.
The unstressed linkers in *reġnboga* 'rainbow' and *eorþcunde* 'earthly'
remain short \emph{æ} until
[SC114 OENonHighSyn](#rule-OENonHighSyn). Restricting restoration alone,
with the former broader back mutation, instead gives predicted
[reġneafoga]{.pred}; that counterfactual is not the adopted derivation.
Secondary low/front annotations survive the two rules and syncope before
being decoded. Later weak-vowel processing still limits the representation
of constructed subordinate-root controls; this does not establish a
historical date of stress loss [@PurnellRaimySalmons2019, pp. e461--e463;
@HoggGrammar2011, pp. 220--222, §§6.14--6.18].
Ringe and Taylor's unstressed-vowel argument from *hegtis* 'witch'
remains relevant, with its explicitly qualified syncope history
[@RingeTaylor2014, p. 192].

## Coda nasalization and the final-n proxy

### Historical conditioning and paradigms

Unstressed short \emph{a} remained back before a nasal in the same
syllable, while a nasal belonging to the next syllable did not prevent
fronting. Ringe and Taylor give
\emph{*bindaną > *bindan > *bindąn} for *bindan* 'bind', but also
\emph{*bindandī > *bindąndī > *bindændi} for *bindende* 'binding'.
The latter contains an internal coda: subsequent i-mutation changes
its nasal low vowel. Final n alone is therefore too narrow as a statement
of the historical phenomenon
[@RingeTaylor2014, pp. 152--154, §5.1.2;
@HoggGrammar2011, pp. 214--217, §§6.1--6.6;
@Campbell1959, pp. 140--141, §§333--334].

The paradigm of *guma* 'man' supplies independent evidence, but not
uniformly inherited \emph{-an} in every cell. Ringe and Taylor take
accusative singular and nominative plural as regular donors for extension
to other cases. Fulk instead reconstructs an older accusative with
\emph{-un}, citing Northumbrian *galgu* 'gallows' on the Ruthwell Cross,
and derives the general \emph{-an} from other cells. The genitive and
dative singulars and the complex history of *gumena* 'of men' must
therefore be kept distinct from regular nasalization
[@RingeTaylor2014, pp. 153--154; @Fulk2018, pp. 168--171, §§7.30--7.31].
Likewise, inflected participial forms supply the proposed source of
\emph{-en} in endingless participles; this is a paradigmatic argument,
not grammatical conditioning of fronting
[@RingeTaylor2014, p. 152; @Campbell1959, pp. 140--141, §§333--334].

### \CAPRRuleHeading{SC048. Unstressed nasalization before final n}{OESecondaryNasalization} {#rule-OESecondaryNasalization}

```foma
define OESecondaryNasalization [Ctx([
    {*a} -> {*ą} || _ {*n} .#.
])] .o. [Ctx([
    {*à} -> {*ą} || _ {*n} .#.
])];
```

The retained relation is an explicit final-n proxy. Its selected
applications affect short unaccented a exposed by
[SC047 OEHeavySyllableNasalApocope](#rule-OEHeavySyllableNasalApocope);
the secondary-stress companion is separately represented. Long \emph{ā}
and accented \emph{á} are not targets; decoded unmarked vowels still
require an independently justified stress history. The spelling evidence
alone does not prove a nasal intermediate: Faulkner's 19,315 infinitives
are written with \emph{-an} 96.1% of the time, including manuscripts
whose conservative spellings cannot directly date the phonetic reduction
[@Faulkner2020, pp. 3--7].

The broad predicted \emph{-en} failure set when this proxy precedes
apocope establishes a computational exposure dependency. The position
of [SC046 OEARestoration](#rule-OEARestoration) matters separately:
when apocope precedes both operations, premature nasalization can remove
the encoded restoration trigger and give predicted \emph{*bæcan}.
Neither comparison independently dates all historical coda nasalization.

Back mutation requires a dialect-specific qualification. West Saxon
\emph{e} is regularly mutated by following \emph{u}, not by the
\emph{a} of the infinitive; Mercian *weofan* 'weave' is not the West
Saxon *wefan*. The previous parallel clauses of
[SC059 OEBackMutation](#rule-OEBackMutation) nevertheless admitted an
a-trigger for e, so delaying nasalization yielded predicted
\emph{*steolan} and \emph{*weofan} computationally. The adopted,
separately composed clauses enforce the stated West Saxon trigger and
remove both differences. The old examples remain observations about
that previous implementation, not independent
historical proof of nasalization before West Saxon back mutation
[@RingeTaylor2014, pp. 319--327, especially p. 325;
@HoggGrammar2011, pp. 149--157, §§5.103--5.106;
@Campbell1959, pp. 85--86, §§205--206].

The [weak-paradigm comparison](#weak-n-paradigms-after-apocope) exposes
the distinction between the adopted and earlier experimental histories.
Long \emph{*ō} in a protected plural \emph{*flaskōn} 'flasks' is not
a target of this short-a rule. In the former unrestricted sequence,
shortening created a too late for nasalization, so unstressed fronting
yielded predicted \emph{*flascen}. Experimental shortening after
restoration but before nasalization instead gives \emph{*flaskąn} and
*flascan*. Neither that experiment nor its output establishes an
independent historical edge. In the adopted history long ō survives
both nasalization and unstressed fronting; later shortening and lowering
give *flascan* without changing this rule
[@RingeTaylor2014, pp. 163--164;
@Fulk2018, pp. 90, 171--172, §§5.6, 7.32--7.33].

Wider early coda nasalization can preserve the selected endpoints when
its i-mutation consumer and nasal restoration trigger are also represented.
Directly blocking fronting before coda nasals can preserve them without
a nasal intermediate under the corrected West Saxon back-mutation condition.
The retained final-n proxy does not choose between otherwise equivalent
observations or claim to implement every reconstructed paradigm cell.

Staged \emph{*bindandī} makes the missing domain visible without
treating a West Germanic participle as a Proto-Germanic input. The
final-n proxy leaves its internal vowel oral, yet ordinary i-mutation
still gives *bindende*. Wider early nasalization instead gives
\emph{*bindąndī}; without a corresponding nasal-vowel i-mutation
consumer it incorrectly preserves \emph{*bindande}. Adding that
consumer recovers the front vowel and *bindende*. The intermediate
nasality is thus a prediction of the wider account, not something
proved by their common spelling. An onset-nasal negative and paired
short/long and accented controls keep these mechanisms separate
[@RingeTaylor2014, p. 153].

The weak-noun tests remain incomplete. Ringe and Taylor's reconstructed
accusative \emph{*gumanų} needs early loss of its final high vowel;
leaving it until quantitative high-vowel deletion lets intervening
syncope give predicted \emph{*gumn}. The alternative accusative based
on Fulk's \emph{-on-um} reaches *guman* in the present cascade, but
without his preceding \emph{-un-} stage: late o-lowering supplies the
same spelling by a different route. The regular nominative plural
supplies *guman*, whereas unrelevelled genitive and dative inputs give
predicted \emph{*gymen}. Those recipient cells require the source's
independently argued paradigm extension, not a grammatical condition
on the sound law
[@RingeTaylor2014, pp. 153--154; @Fulk2018, pp. 169--171, §7.31].

The wider and direct accounts agree on the selected corpus, these
accusative and recipient-cell endpoints, and ordinary-vowel onset
endpoints, but are not identical transducers. A constructed
protected-tail carrier distinguishes their encoded vowel classes.
It is not a literal reconstruction of the genitive-plural ending.
With ordinary long-vowel genitive-plural stages both give predicted
\emph{*gumne}, not *gumena*: syncope and the source's subsequent
paradigm restoration and dissimilation have not all been modelled.
Neither that artificial carrier nor a correct aggregate score settles
the historical nasal intermediate
[@RingeTaylor2014, pp. 153--154].

## Sievers-law syncope

### Historical discussion

Sievers' Law concerns a prosodic and morphological adjustment in heavy stems.
It is a distributional rule distinct from b-allophony ([SC049 PGmcBAllophony](#rule-PGmcBAllophony)). Adamczyk treats
the Old English reflexes of the law as historical evidence from weak verbs and
related formations [@Adamczyk2001, pp. 61--72]. Fulk gives the compact
comparative summary through familiar forms such as *biddan* 'ask', *sellan*
'give', and *nerian* 'save' [@Fulk2018, p. 127, §6.15].

Sievers-law syncope is narrow in scope, but its relation to the following
palatalization is lexically secure. Its earlier limit is less sharply defined
than that of the preceding allophony rule.

### SC050. Sievers-law syncope (`SieversLawSyncope`) {#rule-SieversLawSyncope}

```foma
define SieversLawSyncope Ctx([
    {*i} -> 0 || OEAnyConsonant _ {*j}
]);
```

The Sievers-law reduction \emph{*-CijV-*} > \emph{*-CjV-*}, including loss of \emph{*i} before \emph{*j}, must precede palatalization. If [SC050 SieversLawSyncope](#rule-SieversLawSyncope) follows [SC052 OEVelarPalatalization](#rule-OEVelarPalatalization), PGmc [strákkijaną]{.recon} 'stretch' yields [*strecċan*]{.pred} rather than expected OE *streċċan* 'stretch'; earlier placement creates no comparably precise error. The single cluster witness therefore places syncope before velar palatalization.

## Palatalization of \emph{*sk} to \emph{*sc}

### Historical discussion

The palatalization of \emph{*sk} to Old English \emph{*sc} is one of the recognizable early
cluster changes in the larger palatalization zone. Campbell distinguishes the
cluster from plain velars when he remarks that \emph{*sk} is especially prone to
palatalization and assibilation [@Campbell1959, pp. 177--178, §440]. Barrack
treats the cluster in the same zone as his 440 series: 440a summarizes the
developments [@Barrack1975, pp. 112--113] and 440c states the
palatalization of \emph{*sk} itself [@Barrack1975, p. 113], kept beside, but
distinct from, plain velar palatalization (his rule 170a)
[@Barrack1975, p. 57], in agreement with the structural placement adopted
here. He also registers the typologically separate Late West Saxon
metathesis of the cluster in \emph{fiscas}/\emph{fixas} 'fishes' as rule
440b [@Barrack1975, p. 113], a written-period development that presupposes
the earlier palatalization boundary rather than contradicting it. Hogg gives the
same change a clearer structural place by treating \emph{*sk} beside the palatalization
of plain velars and before the later West Saxon diphthongal developments
[@HoggPhonology1992, pp. 106--108, 113]. Ringe and Taylor make the same sequence
explicit when they distinguish the earlier palatalization of velars and \emph{*sk} from
the later diphthongization after already palatal consonants
[@RingeTaylor2014, pp. 213--216, §§6.4.1, 6.5.1].

Luick places the cluster change within a broader early movement toward palatal
articulation, while still allowing later vowel consequences to form a different
chapter of the history [@Luick1914, p. 157, §168]. Fulk's
summary is the most concise warning against overextension: Old English \emph{*sc} is
palatal except in the well-known back-vowel environments that preserve harder
outcomes [@Fulk2018, p. 28]. The result is a historically clear rule, but not an
identity between the cluster change and the later umlautal developments.

### SC051. Palatalization of \emph{*sk} to \emph{*sc} (`OESkPalatalization`) {#rule-OESkPalatalization}

```foma
define OESkPalatalization Ctx([
    {*s} {*k} -> {*ʃ} || .#. _
] .o. [
    {*s} {*k} -> {*ʃ} || EnglishStarFrontVowel _
] .o. [
    {*s} {*k} -> {*ʃ} || _ EnglishStarFrontVowel
] .o. [
    {*s} {*k} -> {*ʃ} || _ {*j}
] .o. [
    {*s} {*k} -> {*ʃ} || {*j} _
]);
```

The displacement of cluster palatalization before
[SC046 OEARestoration](#rule-OEARestoration) now changes *wascan* 'wash'
to [wæsċan]{.pred}; wash remains the current lower-boundary witness.
The old flask displacement belonged to an implementation that retained
its final nasal vowel through restoration. After the earlier ending
merger, the nominative already has a front root and gives
\emph{*flæsċe} in either order. Attested *flasce* 'flask' has an
explicitly sourced levelling analysis, after inflected *flascan* 'flask'
[@Campbell1959, p. 61, §158; @Luick1914, pp. 152--153, §161].
The selected nominative plural instead gives *flascan* with the
restored back root and hard cluster before its late-reduced ending.
Its plain written *sc* does not independently date palatalization,
and the metathesized *flaxan* remains a separate consonantal question.
The singular must not be used as if its former executable agreement independently
proved a regular back-root nominative history. The consonantal history
of the paradigm remains distinct from that proposed root-vowel levelling.

Regular alternatives remain open, as explained in the
[weak-paradigm comparison](#weak-n-paradigms-after-apocope).
Moving only the following-vowel clause before final \emph{*ā}-fronting,
with retention or early retraction of \emph{*a} before
\emph{*skā}, derives *flasce* without the overextension to *wascan*.
That is a computational result, not independent evidence for the
new order. Wright and Wright's retention account includes other clusters,
and does not establish this narrow condition
[@Wright1908, pp. 37--38, §57].

Campbell specifically requires medial palatalization before all front
vowels, including *wasċe* 'I wash', *þersċe* 'I thresh' and *disċes*
'dish', while retaining the cluster in back-vowel *discas* 'dishes'
[@Campbell1959, pp. 177--178, §§440--441]. A high-front-only
following-vowel trigger loses the first two palatals even though it
fits the selected corpus. Conversely, the present preceding-front-vowel
clause creates a palatal cluster in a structural *discas* control in
both original regular nominative variants. A subsequent controlled
comparison repairs that overgeneration by requiring a consonant or
word boundary after the cluster in the preceding-front-vowel clause.
The repaired relation preserves *fiscas* 'fishes' and *discas* 'dishes'
while retaining *fisċes* 'fish', *disċes* 'dish', *wasċe* 'I wash'
and *þersċe* 'I thresh'. This is independently motivated conditioning,
not evidence for the proposed earlier date of the following-vowel
clause [@Campbell1959, pp. 177--178, §§440--441;
@RingeTaylor2014, p. 204]. Written *sc* does not settle the consonant's
value; *fixas* 'fishes' and *þerxan* 'thresh' additionally attest a
hard, metathesized cluster, whose metathesis is a separate development.
The guarded flask experiments therefore distinguish front-root
[flæsce]{.pred} from back-root [flasċe]{.pred}; only combining the
root hypothesis with the earlier following-vowel clause gives *flasce*
'flask'. Neither successful conditioning controls nor that combined
fit independently dates the proposed order.

Five witnesses establish the upper boundary collectively. The palatal cluster must already underlie *sċeaft* ‘shaft’, *sċēar* ‘shear’, *sċēaþ* ‘sheath’, *sċēap* ‘sheep’, and *sċield* ‘shield’ before [SC056 OEWsPalatalDiphthongization](#rule-OEWsPalatalDiphthongization). The \emph{*sċea-* 'sea'}/\emph{*sċie-*} set therefore places cluster palatalization before the West Saxon vowel change. The cluster change occupies the same palatalization zone as [SC052 OEVelarPalatalization](#rule-OEVelarPalatalization) while remaining distinct from plain-velar palatalization and the later vowel changes.

## Class-distinct velar palatalization and fricative merger

### Historical discussion

Singleton g, including initial g, was a fricative when palatalization
occurred; gg and postnasal g were stops. Palatal articulation, productive
cutoff, merger and later affrication are therefore separate questions
[@Fulk2018, pp. 130--132; @Laker2007, pp. 166--168, 175--184].
The dotted spelling in *dæġ* 'day' cannot establish an early affricate or
identify every palatal consonant with inherited j.

The adopted working account keeps a palatal fricative ʝ distinct from j
during mutation, then merges it with j. Ringe and Taylor explicitly propose
this chronology [@RingeTaylor2014, pp. 203--204]. It is not unanimous:
Hogg objects to the phonetic plausibility of delayed merger and leaves the
key/day contradiction unresolved [@Hogg1979, pp. 102--111].
We prefer the regular class-distinct account because it explains the
contrasting mutation triggers without lexical or grammatical conditions.
The objection remains substantive, not silently superseded by a matching
final spelling.

Fulk's earlier comparison treats reversible palatal articulation and later
assibilation separately, but does not establish the particular delayed
singleton-fricative merger used here [@Fulk1998, pp. 145--149].
That merger remains the attributed Ringe--Taylor working account, with
Hogg's objection retained.

Eligibility also requires attribution. Ringe and Taylor's medial-g table
is narrower than Fulk's before-front-vowel description
[@RingeTaylor2014, pp. 203--204; @Fulk2018, pp. 130--132].
The present fricative implementation retains its broader domain; this
merger decision is not a covert adoption of the narrower table.

Barrack's cascade distributes the velar material over several rules:
palatalization proper as rule 170a [@Barrack1975, p. 57], the
palatal/velar alternations of the written period as rule 428, with
\emph{streccan} 'stretch' among the cited forms [@Barrack1975, p. 109], and
the back-and-forth adjustments between palatals and velars as rules
432--435, including the \emph{hwilic} 'which' type and
\emph{ortgeard}/\emph{feccan} [@Barrack1975, pp. 110--112]. His
decomposition is finer than the class-distinct account adopted here and is
keyed to Campbell's paragraphs rather than to the fricative/stop class
distinction; it corroborates the breadth of the palatalization zone without
bearing on the disputed merger chronology, since his orderings are formal,
not chronological [@Barrack1975, p. 34].

### SC052. Singleton-fricative articulation (`OEGFricativePalatal`) {#rule-OEGFricativePalatal}

```foma
define OEGFricativePalatal [
    [{*g}|{*ɣ}] -> {*ʝ} ||
        [.#.|[EnglishStarAlphabet - [{*g}|{*n}|{*ŋ}]]]
        _ EnglishStarFrontVowel,
    [{*g}|{*ɣ}] -> {*ʝ} || EnglishStarFrontVowel _ .#.,
    [{*g}|{*ɣ}] -> {*ʝ} || EnglishStarFrontVowel
        _ [EnglishStarConsonant - [{*j}|{*g}]]
] .o. [
    [{*g}|{*ɣ}] -> {*ʝ} ||
        [.#.|[EnglishStarAlphabet - [{*g}|{*n}|{*ŋ}]]] _ {*j}
];
```

The forward-looking contexts require an edge or a preceding symbol
other than \emph{*g}, \emph{*n}, or \emph{*ŋ}. The context after a
front vowel instead tests the following edge or an inherited-class
consonant other than \emph{*j} or \emph{*g}. The guards keep gg/ng
in their stop paths. The value ʝ is a real phonetic
class, not a tag recording a consonant's ancestry. It is transparent to a
following mutation trigger, but is not itself j at that date.
The source comparison normalizes older fricative notation to modern ɣ/ʝ,
never to the digit 3 [@Hogg1979, p. 105; @RingeTaylor2014, p. 204].

### \CAPRRuleHeading{SC052. K articulation and eventual reflex}{OEVelarPalatalizationKFront} {#rule-OEVelarPalatalizationKFront}

```foma
define OEVelarPalatalizationKFront [
    {*k} -> {*ʧ} || .#. _ EnglishStarFrontVowel,
    {*k} -> {*ʧ} || _ [{*i} | {*ī}],
    {*k} -> {*ʧ} || _ {*ḯ},
    {*k} -> {*ʧ} || [{*i} | {*ī}] _ EnglishStarFrontVowel,
    {*k} -> {*ʧ} || {*ḯ} _ EnglishStarFrontVowel,
    {*k} -> {*ʧ} || [{*i} | {*ī}] _ .#.,
    {*k} -> {*ʧ} || {*ḯ} _ .#.
] .o. [
    {*k} {*k} -> {*ʧ} {*ʧ} || _ {*j}
] .o. [
    {*k} -> {*ʧ} || _ {*j}
];
```

Initial \emph{*k} takes the full front-vowel class on its right.
The narrower set \emph{*i}, \emph{*ī}, \emph{*ḯ} can trigger from the
right without the edge, or from the left before a front vowel or
the final edge. The two before-\emph{*j} operations are successive,
not additional alternatives in that vowel-conditioned block.

Here ʧ is a telescoped eventual-reflex proxy, not a claim that early
palatal stops were already affricates. Ringe and Taylor explicitly separate
the initial palatal stop from subsequent affrication and its syncope
dependencies [@RingeTaylor2014, pp. 203--204].
The *weccan* 'wake', *licgan* 'lie' and *lecgan* 'lay' examples concern
inherited j-clusters, not independent proof of every plain-velar conditioner
[@RingeTaylor2014, pp. 213--214].

The deterministic kk-before-j path protects *streċċan* 'stretch'.
The original-front versus secondary-front distinction is more directly
tested by unrounded key than by rounded *cȳ* 'cow'; rounding alone can
give only a cutoff before later unrounding
[@Hogg1979, pp. 100--105; @Laker2007, pp. 167--168].

### SC052. Retained stop paths (`OEVelarPalatalizationStops`) {#rule-OEVelarPalatalizationStops}

```foma
define OEVelarPalatalizationStops [
    OEVelarPalatalizationKFront
] .o. [
    {*g} -> {*ʤ} || _ [{*i}|{*í}|{*ì}|{*ī}],
    {*g} -> {*ʤ} || EnglishStarFrontVowel _ .#.,
    {*g} -> {*ʤ} || EnglishStarFrontVowel _ EnglishStarFrontVowel,
    {*g} -> {*ʤ} || EnglishStarFrontVowel _ [EnglishStarConsonant - {*j}],,
    {*g} {*g} -> {*ʤ} {*ʤ} || _ {*j}
] .o. [
    {*g} -> {*ʤ} || _ {*j}
];
```

The following-vowel clause now requires immediately following original
\emph{i} or \emph{ī}, including the transducer's stress spellings, rather
than any front vowel [@RingeTaylor2014, p. 203]. This does not narrow the
separate singleton-fricative rule. The earlier final-vowel merger makes
the ending of *tunge* 'tongue' front before palatalization, but secondary
\emph{ǣ} does not meet this stop condition. The corrected calculation
retains the stop rather than producing a spurious affricate.
Possible effects of preceding \emph{i} through a nasal remain a separate
question; no additional such clause is introduced here.

Singleton fricatives have already left this domain. The remaining gg/ng
paths use ʤ as an eventual-reflex proxy; the initial singleton fricative
is no longer represented as an early affricate. *Wicg* 'horse' is a
geminate-class illustration, *senġan* 'singe' a postnasal control, and
*lungen* 'lung' the unchanged back-vowel negative
[@RingeTaylor2014, pp. 203--204, 213--214; @Fulk2018, pp. 131--132].

The double comma separates the geminate-before-\emph{j} rule's context
from the singleton rules' front-vowel contexts. It corrects rewrite-rule
scoping, not the proposed historical environment, date or consonant-class
distinction. The separate geminate rule must replace the whole cluster,
not permit a competing singleton covering.

### SC052. Combined articulation (`OEVelarPalatalization`) {#rule-OEVelarPalatalization}

```foma
define OEVelarPalatalization Ctx([
    OEGFricativePalatal .o. OEVelarPalatalizationStops
]);
```

The combined operation does not give every class one sharply dated
palatalization/affrication/merger event. It supplies the class distinctions
needed by ordinary palatal diphthongization and mutation.
The common-stem onset remains a separate question
[@Luick1914, pp. 835--841; @Fulk2018, pp. 130--132].

#### Key and day at the mutation checkpoint

Hogg's oblique comparison starts here from pre-palatal, pre-OE
\emph{*kājæ} and \emph{*dæɣæ}; neither is silently fed through a PGmc
prefix [@Hogg1979, p. 105]. The source target is *cǣġe* 'key',
with velar initial k, versus *dæġe* 'day'.

| Checkpoint | Key | Day under the adopted account |
|---|---|---|
| Before palatalization | \emph{*kājæ} | \emph{*dæɣæ} |
| Before mutation | Inherited j remains | Palatal ʝ is distinct from j |
| After mutation | \emph{*kǣjæ}, without new initial palatalization | \emph{*dæʝæ}, without æ-raising |
| After merger and native realization | *cǣġe* | *dæġe* |

Premature merger instead predicts pre-OE [dejæ]{.pred} under
these premises. The experiment tests that source-based contrast; the
existing day nominative is not the oblique discriminator
[@Hogg1979, pp. 105--110; @RingeTaylor2014, p. 204].

The complete key suffix additionally requires
[SC082 OEIntervocalicJVocalization](#rule-OEIntervocalicJVocalization)
to retain j after its non-high long front vowel. A correct mutation
checkpoint followed by model-only [*cǣie*]{.pred} would not constitute a
correct native derivation [@Hogg1979, p. 105].

## Pretonic front-vowel raising

### Inheritance and accentuation

Old English *ġelīefan* 'believe' continues a formation with inherited
\emph{*ga-}. Gothic *ga-* preserves the older vowel, while Old Saxon and
Old High German *gi-* and Old English *ge-* have reduced reflexes.
Ringe and Taylor reconstruct \emph{*ga-} for Proto-Germanic and
Proto-West-Germanic; similar reduced forms do not establish a single
shared reduction event. Continental *gasokun* on the Pforzen buckle,
externally dated 585--610, supplies neither an English palatal trigger
nor a date for English raising
[@RingeTaylor2014, p. 206; @RuneSPforzen, find 201, inscription and
external dating; @Berg2014, pp. 60--61].

The inherited accent is disputed. Bammesberger distinguishes verbal
constructions from genuine compounds with nominal second members,
reconstructing initial stress for the latter, not for every nominal
formation. His strongest phonological argument uses the dental
contrast between Gothic *gabaurþs* 'birth' and West Germanic cognates:
starting from a voiced dental, Thurneysen's Law would require an
unstressed root and hence a stressed prefix. His account also requires
particular reconstructions of the formation and inherited accent.
Quinlin instead analyses inherited \emph{*ga-} as a clitic without
primary word stress and contests those premises. An alternative account
of inherited dental alternation further prevents the Gothic consonant
from uniquely determining prefix stress. These are competing historical
arguments, not observations of Old English metrical stress
[@Bammesberger1981, pp. 377--382, 384, especially p. 381 and nn. 9--10;
@Quinlin1991, pp. 150--157; @Ringe2017, pp. 305--306].

The often-cited *ġeatwe* 'equipment' is not a secure exception with
accented inherited \emph{*ga-}. The traditional prefixed analysis
connects Old Norse *gǫtvar* 'equipment'; Bammesberger retains it.
Quinlin separates *ġeatwe* from *getāwe* 'deeds' and proposes an
unprefixed stem related to Gothic *gatwō* 'street'. That alternative
requires a semantic bridge which is not independently proved.
Campbell himself qualifies the relationship of the associated forms,
and Orel retains the equipment word under a different reconstructed
base of unknown origin. The disagreement remains unresolved:
neither prefixed category membership nor exceptional inherited accent
can be assumed. Accordingly this word cannot securely date the
prefix's reduction relative to palatal diphthongization
[@Campbell1959, p. 31, §74 n. 5, and p. 149, §358 n. 6;
@Bammesberger1981, p. 384 n. 17; @Quinlin1991, pp. 155--156;
@Orel2003, p. 403].

Ordinary Old English *ge-* and *be-* are weak, with the following root
independently stressable. Alliteration and metrical analysis support
this distinction; they do not prove an identical accentual system at
every prehistoric stage. Grammatical structure can help reconstruct
stress without itself conditioning a sound law
[@HoggPhonology1992, pp. 99--100; @Minkova2008, pp. 22--23;
@MinkovaZhou2022, pp. 535--536].

### Manuscript distribution

Pheifer's Épinal--Erfurt edition provides the central aggregate evidence.
His initial-prefix counts are:

| Witness | *gi-* | *ge-* | Total *gi-/ge-* | *bi-* with *i* |
|---|---:|---:|---:|---:|
| Épinal | 40 | 13 | 53 | 11 |
| Erfurt | 31 | 34 | 65 | 11 |

The proportions of *gi-* are 75.47% and 47.69%, respectively.
These are descriptive proportions in related transmitted texts,
not independent samples measuring the rate of a sound change.
The denominators differ, and the edition does not enumerate the
complete token lists or explicitly state how every corrected prefix
enters the totals. Its separate medial/final-vowel exclusions cannot
simply be transferred to this sample
[@Pheifer1974, p. lxxv, §63].

The larger distribution complements, rather than replaces, the paired
readings. Nine Épinal--Erfurt alignments identified by Toller include
differences in both directions; their corresponding Corpus readings
have *ge-*. Corpus nevertheless also has *gibrec* 'phlegm',
glossing Latin *umecta*.
A written correction from *i* to *e* does not itself date phonological
lowering. These readings overlap the larger edition's material and
must not be counted again as independent confirmations
[@Toller1921, p. 284, s.v. ge-; @Sweet1885, pp. 48--49, 107, 602].

Difficult forms require lexical and editorial discrimination.
Épinal *gybyrdid*, beside Erfurt *gebyrdid*, means 'striped(?)' in
Pheifer's interpretation, not 'born'; it cannot witness the accent
of *ġebyrd* 'birth'. Sweet and Pheifer both print Épinal *gihiodum*,
beside Erfurt *gaeadun* and Corpus *geeodun*. The manuscript
confirms *h*; Pheifer interprets it as a possible hiatus marker.
Pheifer also compares Épinal *saegesetu* with Erfurt *saegaesetu*
'maritime regions', where the disputed vowel is internal.
Neither exceptional *ga-* spelling establishes by itself an
unraised short vowel after an independently established palatal
fricative: early prosody, vowel value and transmission remain material
questions
[@Pheifer1974, pp. xxiii, lxxv, lxxxiii, §§4, 63, 72,
and pp. 6, 13, 39, 74, 108; @Sweet1885, pp. 27--28, 40, 50].

The revised critical edition confirms the *h* in *gi hiodum* and
distinguishes manuscript readings from its reconstructed archetype.
It also prints Corpus *saegeseotu*, rather than Pheifer's *saegesetu*:
real editorial differences must remain distinct from modern transcription
errors. Neither this root-vowel difference nor editorial word division
decides the prefix's early phonetic history
[@HerrenEtAl2026, letter A, PDF p. 20, Ep A192, and letter P, PDF p. 3, Cp P599].

The dates of manuscripts are not the dates of all their linguistic
material. Épinal is placed around 700. Herren and Sauer date the
continental Erfurt copy to the second or third decade of the ninth
century; Pheifer argues for a common ancestor with Épinal and an
intervening English copying layer. Corpus is a related expanded
recension, not an unrelated later sample; ninth-century dating does
not give every gloss a new phonological date. Dialect, exemplar,
English revision and continental copying must remain distinct
[@LucasLucas2012, p. 67; @Lucas2016, p. 11;
@HerrenSauer2016, pp. 129--132; @Pheifer1974, p. xli, §24;
@Pheifer1987, pp. 34--37].

Seiler's analysis of inherited spelling systems and source batches
reinforces this caution: an aggregate need not represent one scribal
phonology. Her evidence chiefly concerns wyn and thorn, not a new
*gi-/ge-* census or a reclassification of Pheifer's tokens
[@Seiler2017, pp. 159--164, 167--168].

Seiler's direct comparison further distinguishes independent copying from
independent linguistic evidence. Épinal and Erfurt descend from a shared
textual ancestor, with an English intermediary in Erfurt's transmission;
the continental copy can preserve inherited orthography as well as revise
it. Positional spelling conventions and source batches therefore need not
express the phonology of one copyist [@Seiler2019, pp. 527--528,
535--537]. Her analysis chiefly concerns the representation of /w/ and
/þ/, not prefix vowels. It neither supplies a new *gi-/ge-* census nor
corrects Pheifer's figures or the individually checked readings
[@Seiler2019, pp. 529--531, 537--538]. Erfurt's independent act of
copying must not be counted as an independent origin for every spelling.

Early Northumbrian *gistiga* 'climb into/onto' and later Northumbrian
*giher* 'hear' and *gitrivadon* 'we trust' prevent a universal
early-*gi-*/late-*ge-* spelling calendar. Samuels's Lindisfarne--Rushworth
comparison likewise documents late *gi-* forms, but its principal
contrast concerns the presence or absence of the whole prefix,
not a vowel-frequency census or proof of influence from *bi-*.
Hogg explicitly allows spelling confusion and, in late Northumbrian,
a raised allophone. The attested spellings are more secure than
a unique phonemic interpretation of each vowel
[@Sweet1885, p. 125; @Sweet1871, p. 3;
@Stevenson1840, p. 7, collects 2--3; @Samuels1949, pp. 109--111;
@HoggGrammar2011, pp. 238--239, §§6.53--6.54].

### Regular reconstruction and prosodic domain

The preferred reconstruction remains ordinary unstressed fronting,
palatalization, raising and later lowering:
\emph{*ga- > *gæ- > *gi- > *ge-}. Ringe and Taylor consider
regular raising of short pretonic \emph{*æ} after a palatal fricative
as one possibility, alongside influence from *bi-*.
The preceding high front articulation supplies a plausible phonetic
motivation, not direct measurement of the intermediate vowel.
Fronting and later weak-vowel merger are independently supported
[@Campbell1959, pp. 140--141, §§333--334, and pp. 153--155, §§369--370;
@RingeTaylor2014, pp. 334--335].

Fronting and merger alone give late *ge-* but do not explain genuine
early *gi-* without an additional account. A raised realization
rather than an obligatory separate high-vowel stage remains possible;
Hogg's posttonic raising before following palatals and late Northumbrian
allophony, however, do not independently establish that early pathway
after a preceding fricative. Influence from *bi-* is another published
possibility, not a demonstrated replacement. Pheifer's uniform *bi-*
and variable *gi-* are not matched for stress or lexical distribution;
he considers stressed *bi-* and an ablaut variant corresponding to
continental *ga-* as possible explanations. No positive redistribution
or substitution has been established. Equally, spelling alone does not
demonstrate an obligatory separate high-vowel phonemic stage.
Regular raising is the more economical working reconstruction within
the adopted regular account, not an experimentally observed mechanism
[@RingeTaylor2014, p. 335; @Berg2014, pp. 60--61;
@Pheifer1974, p. lxxv, §63;
@HoggGrammar1992, §§6.51--6.54 (held 2011 reprint, pp. 238--239)].

Weakness does not require word-initial position. Minkova's
*mísgewìeld* 'error' has the grouping *(mís-ge)-(wìeld)*, with weak
internal *ge-* incorporated into the first prosodic word.
In *geédnìwad* 'restored', *ge-(éd)-(nì.wad)* has a weak outer prefix
before an independently stressed inner element and hiatus.
The form *únforcùð* 'dishonest' supplies a comparable multi-domain structure,
not the same palatal raising environment. These analyses are grounded
in Old English evidence; they cannot simply be projected back as
Proto-Germanic accent. Minkova also notes the lack of equivalent evidence
for extending the analysis to finite double-prefixed verbs
[@Minkova2008, pp. 38--41].

Manuscript grouping can similarly join weak material to a preceding
unit. Prosodic words, stress feet and written words therefore need not
coincide. The present derivations cover one initial short weak syllable
before an independently headed domain, not every attested compound
structure. Internal *modgidanc* 'thought' and *saegaesetu* deserve
historical domain analysis; they are not irrelevant because the formula
is word-initial, but neither yet supplies a securely reconstructed early
same-environment test. No independent non-\emph{*ga-} positive or genuine
same-environment unraised negative has been established
[@Sweet1885, p. 149; @Pheifer1974, pp. lxxv, 39;
@RieggerBogelWalkden2024, pp. 2065--2068].

The lexical concentration of the evidence is consequential: a rule
without a prefix label is not thereby independently demonstrated across
the vocabulary. Its regular phonological conditioning remains a
testable reconstruction of this prefix family's history, rather than
a securely established generalization from several unrelated families.

### \CAPRRuleHeading{SC035. Raising of pretonic \emph{*æ} after a palatal fricative}{OEPrefixAReduction} {#rule-OEPrefixAReduction}

```foma
define OEPrefixAReduction SentenceCtx([
    {*æ} -> {*i} || .#. {*ᶠ} OEAnyConsonant* {*ʝ} _
]);
```

The conditioning is shortness, pretonic weakness and an immediately
preceding palatal fricative, not prefix identity. The superscript `*ᶠ`
is supplied by an earlier stress-foot-context operation: it marks one
initial short unaccented vowel separated by one or more consonants from
an explicitly acute-accented following vowel in the reconstructed input.
It preserves that positively encoded headed structure when later rules
remove the input accents. This is nonsegmental notation for reconstructed
prosody, not a manuscript sign, a sound or an unrestricted parser of
Old English stress.
Hiatus, long weak vowels, multiple pretonics and internal weak syllables
require their own historical analysis; the annotation does not parse them.

The complementary lack of weak-vowel diphthongization follows from
[SC056 OEWsPalatalDiphthongization](#rule-OEWsPalatalDiphthongization):
the ordinary process requires a stressed vowel at the beginning of a
headed foot. Both *sċeaft* 'shaft' and *ġesċeaft* 'creation'
diphthongize the stressed root after the sh-sound, but the latter's
weak first vowel does not diphthongize. The model also derives
*ġestīgan* 'climb into/onto'. These comparisons support the stress
distinction without making contested *ġeatwe* 'equipment' its sole diagnostic
[@HoggGrammar1992, §5.48 n. 1 (held 2011 reprint, p. 104);
@RingeTaylor2014, p. 335].

For *ġelīefan* 'believe', [SC107 EAFBrighteningUnstressed](#rule-EAFBrighteningUnstressed)
supplies the front vowel and [SC052 OEVelarPalatalization](#rule-OEVelarPalatalization)
the fricative trigger. The rule raises the weak vowel;
[SC073 OEUnstressedAEMerger](#rule-OEUnstressedAEMerger) leaves that
high vowel intact; [SC076 OEPrefixIReduction](#rule-OEPrefixIReduction)
later lowers it to *e*. These are feeding requirements of the adopted
reconstruction, not independently dated events inferred from a final
match. Hogg places weak *i* lowering marginally after the earlier
front-vowel merger; Pheifer's transmitted spelling counts alone do not
date that interval
[@RingeTaylor2014, pp. 245, 267, 335;
@HoggGrammar1992, §§6.50--6.54 (held 2011 reprint, pp. 237--239)].

The staged account is retained with qualified confidence: it explains
early high-vowel evidence through regular phonology, while the bounded
implementation neither claims universal compound coverage nor treats
one successful derivation as independent proof of historical generality.

## Postvelar labial loss

### SC053. Postvelar labial loss (`OEPostVelarWLoss`) {#rule-OEPostVelarWLoss}

```foma
define OEPostVelarWLoss Ctx([
    {*w} -> 0 || {*n} {*g} _,
                EnglishStarVocalic [{*x}|{*ç}] _ EnglishStarVocalic,
                EnglishStarVocalic [{*x}|{*ç}] [{*x}|{*ç}] _ EnglishStarVocalic
]);
```

West Germanic resolved inherited unit labiovelars into a dorsal plus a glide. The later English loss of the glide after a noninitial dorsal accounts both for \emph{*singwan} > [singan]{.iv lang=oe sort=singan role=evidence_form} 'sing' and for the labial-less stage of \emph{*sehwan} > \emph{*seohan} > [sēon]{.iv lang=oe sort=seon role=evidence_form} 'see'. In ‘see’, the first loss leaves a dorsal, whose subsequent intervocalic deletion belongs to [SC085 OEHLoss](#rule-OEHLoss). The final contraction is another operation. The voiced comparison [sewen]{.iv lang=oe sort=sewen role=comparison_form} 'seen' lacks a voiceless dorsal before *w* and is not an exception [@RingeTaylor2014, pp. 48–50, 178, 214–215, 315–317, 344–345; @Campbell1959, pp. 186–187].

The hard stop of [þicce]{.iv lang=oe sort=thicce role=comparison_form} 'thick' supplies the independent argument for retaining the labial during [SC052 OEVelarPalatalization](#rule-OEVelarPalatalization); the written geminate in this word is a stop, not a witness to the exact date of loss after a fricative. The implementation uses the same post-palatalization slot for
the stop and fricative environments. Between vowels it removes the labial
after either a singleton or a geminate voiceless dorsal, but not after a
voiced consonant or at a word edge. The common implementation does not
date the singleton and geminate losses to the same moment
[@RingeTaylor2014, pp. 49--50, 214--215].

In both models the simplex infinitive of ‘see’ reaches
\texttt{*s*éo*x*w*ą*n}; this rule yields \texttt{*s*éo*x*ą*n}.
Dorsal loss then leaves hiatus, and [SC086 OEContraction](#rule-OEContraction)
gives *sēon* 'see'. The endingless imperative [sēoh]{.iv lang=oe sort=seoh role=comparison_form} 'strain!' is a
nonapplication: it has a final dorsal and no labial for this rule
to remove. Breaking gives \emph{*sīox}; [SC118 OEWsIoMerger](#rule-OEWsIoMerger)
changes the nucleus without changing the dorsal.

The derived [seohhe]{.iv lang=oe sort=seohhe role=evidence_form} 'strainer' supplies the geminate comparison. In the
reconstructed West Germanic [sihhwā]{.iv .recon lang=pwgmc sort=sihhwa role=comparison_form}, the glide left by the
resolution of the labiovelar has already doubled the dorsal. Loss of
the glide leaves both dorsal positions. They survive
[SC085 OEHLoss](#rule-OEHLoss), which targets the singleton, and the
short diphthong subsequently lowers under
[SC118 OEWsIoMerger](#rule-OEWsIoMerger). Wright's vocabulary gloss and
the inflected [seohhan]{.iv lang=oe sort=seohhan role=evidence_form} 'strainer' in the estate equipment list are two
cells of the same noun, not two independent examples of this
gemination. The direct form tests the later changes; a full
Proto-Germanic nominative is not established
[@RingeTaylor2014, pp. 49, 178--179; @Seebold1970, pp. 389--390;
@Wright1857, p. 24, l. 52; @Liebermann1886, p. 264, l. 18].

## West Saxon palatal diphthongization

### \CAPRRuleHeading{SC056. West Saxon palatal diphthongization}{OEWsPalatalDiphthongization} {#rule-OEWsPalatalDiphthongization}

```foma
define OEWsPalatalDiphthongization FootCtx([
    {*æ} -> {*ea},
    {*ǣ} -> {*ēa},
    {*e} -> {*ie},
    {*ē} -> {*īe},
    {*é} -> {*íe},
    {*ḗ} -> {*īe}
        || .#. OEWsDiphthongPalatal _ [OEAnyConsonant | .#.]
]);
```

West Saxon *gieldan* ‘pay’, *scield* ‘shield’, and *scieppan* ‘create’ show diphthongization after an already palatal consonant [@RingeTaylor2014, pp. 215--216, §6.5.1]. Their dialectal and phonological restriction separates this development from system-wide i-umlaut.

Hogg's *giefan* ‘give’ and *sceap* ‘sheep’ belong to the same palatal-consonant environment [@HoggPhonology1992, p. 112]. Fulk likewise assigns this diphthongization a place before front mutation and distinguishes the two processes [@Fulk2018, p. 74, §4.13].

The relevant beginning is that of a headed stress foot, not necessarily
the word. Hogg's *sċeaft* 'shaft' and *ġesċeaft* 'creation' both have
diphthongization in the stressed root after the sh-sound. The weak first
vowel of *ġesċeaft* 'creation' does not diphthongize after the initial
j-sound. The context operation in the printed rule preserves an explicitly
identified pretonic syllable and applies the ordinary rule to the following
headed domain. It does not suppress diphthongization throughout a prefixed
word or infer weakness from a missing late accent
[@HoggGrammar1992, §5.48 n. 1 (held 2011 reprint, p. 104)].

This foot-based reformulation retains ordinary diphthongization before
mutation; it does not reopen the separate later treatment of mutation
products. Its complementary pretonic vocalism is discussed under
[SC035 OEPrefixAReduction](#rule-OEPrefixAReduction).

The ordinary live applications comprise *ġiefan* 'give', *ġiest* 'guest',
*sċeaft* 'shaft', *sċieran* 'shear', *sċēap* 'sheep',
*sċield* 'shield' and *ġēar* 'year'. Gift is unchanged at this rule because
its selected vowel already reflects earlier raising. Sheath changes from the mutation product
\emph{*ǣ} to \emph{*ēa}; it supplies evidence for the later *sċ* layer, not
the date of the ordinary treatment represented by the other examples.

The adopted ordinary process precedes mutation and preserves the split-
diphthong and high-i negative controls. The reported absence of a later
displacement failure supplies no positive historical terminus.

## Old English i-umlaut

### SC055. Fronting under i-umlaut (`OEIUmlautFronting`) {#rule-OEIUmlautFronting}

```foma
define OEIUmlautFronting [
    {*a} -> {*æ}, {*e} -> {*i}, {*o} -> {*e}, {*u} -> {*y},
    {*ā} -> {*ǣ}, {*ō} -> {*ē}, {*ū} -> {*ȳ},
    {*à} -> {*ǽ}, {*è} -> {*i}, {*ù} -> {*ỳ},
    {*á} -> {*æ}, {*é} -> {*i}, {*ó} -> {*e}, {*ú} -> {*y}
        || _ EnglishIUmlautThroughU EnglishIUmlautTrigger
];
```

The breadth of i-umlaut appears in lexical classes that share only a following high front vocoid. The forms *fylgan* ‘follow’, *gylden* ‘golden’, *wyrm* ‘worm’, and *giest* ‘guest’ exemplify the same `i`- or `j`-conditioned fronting across different vowels [@RingeTaylor2014, p. 222, §6.6.1; @Campbell1959, pp. 69--72, §§190--191].

The selected cow and lung inputs are negative controls on the present
palatalization rule. Moving the composite umlaut rule before that rule yields
[*ċȳ*]{.pred} and [*lunġen*]{.pred} instead of *cȳ* 'cow' and *lungen* 'lung'. This
constrains the current rule's productive domain; it does not assign every
consonantal layer the same date. In particular the selected *cȳ* is a
dative-singular input, not evidence from an assumed generic plural.

The stored gift and sheath displacement failures constrain the current
serialization, not a universal historical upper boundary. The former gift input
left an earlier raising to this late rule; sheath represents the later
*sċ* treatment of a mutation product. Moving the entire palatal-diphthongization
bundle earlier strands sheath and diphthongizes the model's still-unraised
gift vowel. Neither failure overturns the independently supported ordinary
palatal-diphthongization-before-mutation account.

Short medial *u* can undergo mutation while transmitting it to the
preceding stressed monophthong. Hogg explicitly describes this iterative
development, and Campbell calls it double umlaut. The fronting context
therefore includes intervening plain medial *u*, not a secondary-stressed
*ù*. The latter keeps its stress as the internal carrier *ỳ* through
both high-syncope components and weak-vowel unrounding. The ordinary raising and diphthong components keep
their existing contexts; newly fronted *æ* across a mutation-produced
*y* is not indiscriminately raised again
[@HoggGrammar2011, pp. 120--121, §5.76, p. 219, §6.10;
@Campbell1959, pp. 80--81, §203].

```foma
define EnglishIUmlautThroughU [EnglishIUmlautIntervening
    [{*u} EnglishIUmlautIntervening]*];
```

The independent outmost/furthest reconstruction and the separate
nonhigh-vowel and subordinate-stress controls are discussed with
[SC065 OEMedialSyncope](#rule-OEMedialSyncope); retained weak-vowel
unrounding is the separate early component
[SC115 OEHighLinkSyncope](#rule-OEHighLinkSyncope). This coupled correction
preserves the previously selected mutation and breaking histories.

### SC055. Raising under i-umlaut (`OEIUmlautRaising`) {#rule-OEIUmlautRaising}

```foma
define OEIUmlautRaising [[
    {*æ} -> {*e} || _ EnglishIUmlautIntervening EnglishIUmlautTrigger
]] .o. [[
    {*ǽ} -> {*è} || _ EnglishIUmlautIntervening EnglishIUmlautTrigger
]];
```

Raising of umlauted `æ` to `e` continues the same assimilatory event as fronting and therefore shares the chronology of general i-umlaut.

The four displacement controls concern the composite rule. They are not
independent tests of this raising component: for example, the cow vowel
changes in the fronting component, not in this \emph{*æ}-raising clause.
Component chronology must follow the source-supported assimilatory event,
with ordinary palatal diphthongization and the later *sċ* extension kept
distinct.

The sources do not describe umlaut as simple fronting alone. Campbell notes that
the low front vowel
changes again before `m` and `n` in most dialects [@Campbell1959, p. 69, §190],
and Hogg likewise treats short front vowels as part of the same assimilatory
system [@HoggPhonology1992, p. 113].

### SC055. Diphthongal outcomes under i-umlaut (`OEIUmlautDiphthong`) {#rule-OEIUmlautDiphthong}

```foma
define OEIUmlautDiphthong [
    {*ea} -> {*ie}, {*io} -> {*ie}, {*eo} -> {*ie},
    {*ēa} -> {*īe}, {*īo} -> {*īe}, {*ēo} -> {*īe},
    {*éa} -> {*íe}, {*éo} -> {*íe}, {*ío} -> {*íe}
        || _ EnglishIUmlautIntervening EnglishIUmlautTrigger
];
```

Diphthongal outcomes belong to the same system-wide assimilation as simple-vowel fronting and raising. All three therefore belong to a single historical event.

The relevant examples are the recurring West-Saxon `ie` forms cited in the
handbooks, including *giest* ‘guest’, *giefan* ‘give’, and *hierde*
‘shepherd’ in Campbell and *ciest* ‘chest’ in Hogg
[@Campbell1959, pp. 69--72, 78--80, §§190--191, 248--251; @HoggPhonology1992, pp. 113--114]. These diphthongal outcomes form a distinct part of the general
umlautal development alongside simple fronting.

Those composite displacement controls do not isolate diphthongal mutation:
neither the cow input nor the gift input has a diphthong here. In the
conventional history, diphthongs produced by ordinary palatal diphthongization
can be mutated, as in the source derivation of *ġiest* 'guest'
[@RingeTaylor2014, p. 216]. The adopted derivation now follows that ea-to-ie source path. The former
simple-vowel route converged on the same final form, showing why final
agreement alone could not establish the relative chronology.

The paired West Saxon test under
[SC044 OEBreaking](#rule-OEBreaking) supplies two more direct controls.
Live *bielġ* 'belly, bag' has \emph{æ > ea > ie}; mutation first gives
\emph{e}, which revised breaking leaves unbroken before \emph{lg}.
Both tested reversed remainders end in predicted [*belġ*]{.pred}.
For *hliehhan* 'laugh', holding consonants and \emph{j} fixed gives
\emph{æ > ea > ie} against \emph{æ > e > eo}. Moving mutation early
gives predicted [*hleohhan*]{.pred}; delaying the whole breaking rule
also changes fricative palatalization and gives predicted [*hlehhan*]{.pred}.
Neither remainder restores \emph{ie}. These live comparisons support
the conventional West Saxon vowel history in Ringe and Taylor,
without identifying their reconstructed palatalized geminate with
CAPR's differently serialized consonantal rewrite
[@RingeTaylor2014, pp.240--244, §6.6.3].
[SC044 OEBreaking](#rule-OEBreaking) preserves the
[exact paired intervention](../audits/sc044-adjudication.md#west-saxon-vowel-order-follow-up);
the older 26-row brightening and 12-row fricative-palatalization
displacements test different interventions, not additional mutation-order
experiments.

### SC055. The composite i-umlaut rule (`OEIUmlaut`) {#rule-OEIUmlaut}

```foma
define OEIUmlaut FootCtx(OEIUmlautFronting
    .o. OEIUmlautRaising
    .o. OEIUmlautDiphthong);
```

The literature presents fronting, raising, and diphthongal mutation as effects of one historical development. They consequently occupy a single place in the Old English chronology.

The cow/lung displacement results require the present productive
palatalization rule not to consume those mutation-created environments.
The historical interpretation still depends on the relevant consonantal
layer and inherited versus secondary front-vowel conditions.

There is no single source-supported upper boundary at the entire West
Saxon bundle. Ordinary palatal diphthongization precedes mutation in the
handbook account; the later *sċ* treatment of some mutation products follows
it. The former gift input and sheath's later layer explained the old bundled
serialization, not a date for every historical palatal process.

## Noninitial w-loss before unstressed i

### SC054. Noninitial \emph{*w}-loss before unstressed \emph{*i/ī} (`OEWLossBeforeI`) {#rule-OEWLossBeforeI}

```foma
define OEWLossBeforeI Ctx([
    {*w} -> 0 || EnglishStarVocalic EnglishStarConsonant* _ [{*i}|{*ī}]
]);
```

The history of [sǣ]{.iv lang=oe sort=sae role=evidence_form} ‘sea’ exemplifies noninitial \emph{*w}-loss before
unstressed \emph{*i}. Campbell describes the loss, Ringe and Taylor derive
the form from \emph{*saiwi-}/\emph{*sawi-}, and Luick gives the parallel
trajectory [@Campbell1959, pp. 166--167, §406;
@RingeTaylor2014, pp. 258--260, §6.7.1; @Luick1914, p. 173, §187].
The environment is neither exclusively postvocalic nor exclusively final:
Ringe and Taylor also give weak-verb forms in \emph{*-Cwi-} and
\emph{*pulwīn > *pylwī > *pylī}, yielding *pyle* 'pillow'.
The preceding nucleus distinguishes noninitial *w* from an initial cluster;
the unaccented target excludes stressed high vowels. No lexical exemption
or loanword-specific clause is used.

Ringe and Taylor independently place this loss after i-umlaut and before
general syncope: the histories of *eowu* 'ewe' and *gierede* 'prepared'
supply the chronology, rather than successful output alone
[@RingeTaylor2014, pp. 258--260]. The early final-n loss in
[SC064 NWGmcInStemNLoss](#rule-NWGmcInStemNLoss) and this distinct
glide loss together explain *pyle*.

The ‘prepare’ paradigm shows why the loss is not simply contraction of
two vowels. Early syncope in \emph{*-CijV-} protects the *w* of [ġierwan]{.iv lang=oe sort=gierwan role=comparison_form}
‘prepare’; syllabic \emph{*i} in the finite stem instead permits loss
after a consonant. In the past this opens the preceding syllable,
and the medial vowel survives the later general syncope after a light
syllable. The Exeter Book directly attests the simplex preterite
[ġierede]{.iv lang=oe sort=gierede role=evidence_form} ‘adorned’ in Riddle 26. The inherited third singular
\emph{*gárwidē} gives this outcome in both models
[@KrappDobbie1936, pp. 193--194, l. 13;
@RingeTaylor2014, pp. 258--260, 299]. Hatton [ġeġierede]{.iv lang=oe sort=gegierede role=evidence_form} and Cotton
[ġeġirede]{.iv lang=oe sort=gegirede role=evidence_form} ‘clad’, agreeing with plural *sacerdas* ‘priests’, directly
attest the labial-less stem in a participle, not the simplex finite
preterite [@Sweet1871, pp. 92--93; @RingeTaylor2014, pp. 258--260,
299]. The nearby [ġeġearwað]{.iv lang=oe sort=gegearwad role=comparison_form} ‘prepares’ shows the competing *w*-bearing
stem; Campbell distinguishes retention in the protected environment
from paradigm levelling [@Campbell1959, pp. 327--328]. The attested
participle is not selected here: the fully prefixed ancestral input
is less secure than the stage-local account of the labial loss.

The former sea-only displacement supplied two distant implementation
limits: before [SC020 EAFFinalZDeletion](#rule-EAFFinalZDeletion)
or after [SC063 OEHighVowelApocope](#rule-OEHighVowelApocope),
that older final-only rule yielded [*sǣw*]{.pred} rather than expected
OE *sǣ* 'sea'. Those receipts remain historical evidence for the former
implementation, not current tests of the adopted noninitial environment.
In particular, they do not independently demonstrate that the present
rule requires final \emph{z}-deletion to expose its target. Its placement
after mutation and before general syncope rests on the cited histories,
not on promoting the former rule's displacement bounds.

## Technical support: late palatal diphthongization

### \CAPRRuleHeading{SC105. Retained late palatal-diphthongization approximation}{OELatePalatalDiphthong} {#rule-OELatePalatalDiphthong}

```foma
define OELatePalatalDiphthong Ctx([
    {*ǣ} -> {*ēa} || .#. OEWsDiphthongPalatal _ [OEAnyConsonant | .#.]
]);
```

This support operation retains exactly the former postmutation long-vowel
clause. Its sole current application is *sċēaþ* 'sheath'. The four initial
triggers are an unchanged approximation, not a source-proven complete
historical conditioner. Campbell and Ringe–Taylor distinguish the later
class [@Campbell1959, pp. 68–69; @RingeTaylor2014, p. 235];
the incremental implementation does not claim to have resolved it.

## J-cluster coalescence

### Historical discussion

Only a small lexical group reveals the coalescence of velars with \emph{*j}.
Plain-velar and \emph{*sk} palatalization must already have run before
\emph{*gj} and \emph{*kj} acquire their later outcomes.
Campbell, Ringe and Taylor, and Fulk discuss the palatalized and fronted
outcomes in *bīeġan* ‘bend’ and *sēċan* ‘seek’ without assigning this later
cluster adjustment the status of a major sound law [@Campbell1959, pp. 89,
107--108, §§170, 248--251; @RingeTaylor2014, pp. 213--251, §§6.4.1, 6.5.1,
6.6.1--6.6.4; @Fulk2018, pp. 65, 75, §§4.7, 4.13].

### SC057. Coalescence of velar + \emph{*j} clusters (`OEJClusterCoalescence`) {#rule-OEJClusterCoalescence}

```foma
define OEJClusterCoalescence Ctx([

    [{*g} {*j} -> {*ʤ}]
    .o. [{*k} {*j} -> {*ʧ}]
]);
```

The forms *bīeġan* ‘bend’ and *sēċan* ‘seek’ determine the earlier boundary.
If coalescence precedes [SC052
OEVelarPalatalization](#rule-OEVelarPalatalization),
the developments behind *bīeġan* ‘bend’ and *sēċan* ‘seek’ are lost. Related
forms such as *fylġan* ‘follow’,
*heċġ* ‘hedge’, and *sengan* ‘singe’ fail in the same broader palatalization
zone. PGmc [báugijaną]{.recon} 'bow' yields [*bēaġan*]{.pred} rather than expected OE *bīeġan*,
and PGmc [sōkijaną]{.recon} 'seek' yields [*sōċan*]{.pred} rather than expected *sēċan*. This
constrains this computational cluster consumer. It does not independently
date all singleton-fricative articulation or merger: the latter is distinct
from this rule and is now explicit under
[SC109 OEPalatalFricativeMerger](#rule-OEPalatalFricativeMerger)
[@RingeTaylor2014, p. 204; @Laker2007, pp. 167--168].
Nothing in the present lexicon supplies a terminus ante quem for the
cluster consumer.

## Back mutation

### Historical discussion

West Saxon *giefan* ‘give’ and *wefan* ‘weave’ stand against non-West-Saxon
*geofad* 'gave' and *weofan* 'weave'. Ringe and Taylor use this contrast to define the
dialectal profile of back mutation [@RingeTaylor2014, p. 319, §6.9.4].
Campbell's treatment of diphthongization before following back vowels includes
*heofon* ‘heaven’ [@Campbell1959, p. 86, §207], while Hogg draws the instructive
comparison with breaking [@HoggPhonology1992, p. 113]. Fulk accordingly separates back
mutation from the earlier umlautal changes [@Fulk2018, p. 69, §4.8].
Barrack likewise states back mutation apart from the earlier mutations, as
his rules 210 and 212 with a continuation at 220
[@Barrack1975, pp. 63--66]; his residual-ordering discussion uses a back
umlaut form, \emph{heolap}, as the worked example of a rule pair whose
formal order must be reversed for a residue (210 against his rule 355.5)
[@Barrack1975, p. 36], which illustrates his insistence that such orderings
are logical rather than chronological relations [@Barrack1975, p. 34].

### SC059. Back mutation before labials and liquids (`OEBackMutation`) {#rule-OEBackMutation}

All branches share one intervening labial or liquid; the following
trigger is not shared. The e-branches require \emph{*u}; the æ-branches
use their own back-mutation trigger class.

```foma
define EnglishStarLabialOrLiquid [EnglishStarLabial | EnglishStarLiquid];
```

```foma
define OEBackMutation FootCtx([
    {*e} -> {*eo} || .#. OEAnyConsonant* _ EnglishStarLabialOrLiquid {*u}
]) .o. FootCtx([
    {*æ} -> {*ea} || .#. OEAnyConsonant* _
        EnglishStarLabialOrLiquid EnglishBackMutationTrigger
]) .o. Ctx([
    {*é} -> {*éo}, {*è} -> {*eo} || _ EnglishStarLabialOrLiquid {*u}
]) .o. Ctx([
    {*ǽ} -> {*ea} || _ EnglishStarLabialOrLiquid EnglishBackMutationTrigger
]);
```

The older displacement tests produce predicted \emph{*ġeofan},
\emph{*steolan} and \emph{*weofan} when mutation precedes
[SC048 OESecondaryNasalization](#rule-OESecondaryNasalization).
These remain observations about the previous parallel-clause
implementation, not independent West Saxon chronology. Its shared
replacement contexts admitted an a-trigger for e despite the written
u-only condition. The separately composed clauses above enforce each
stated environment: eligible e mutates before u but retains e before a.
The corrected reversal removes the steal/weave difference while
preserving all selected outputs. West Saxon e/u mutation must be distinguished from non-West-
Saxon e/a mutation [@RingeTaylor2014, pp.319--327, especially p.325;
@HoggGrammar2011, pp.149--157, §§5.103--5.106].
The recorded later displacement across
[SC078 OEWeakTailReduction](#rule-OEWeakTailReduction), yielding predicted
\emph{*weofan}, likewise belongs to the previous implementation.
With the corrected relation, that late placement instead loses mutation
in *heofon*, *meoloc* 'milk', *seofon* 'seven' and *weorold* 'world':
their medial u triggers have already become o, whereas final u still
licenses mutation in *speoru* 'spear'. This is a dependency of the
serialized cascade, not proof that weak-tail reduction itself was the
historical boundary. The source's broader mutation chronology is not
decided by either displacement.

### Stress and the compound linker

Restoration and back mutation must distinguish the stressed target from
the following vowel that conditions it. Purnell, Raimy and Salmons
explicitly state a stressed front-vowel target, including short
\emph{æ} [@PurnellRaimySalmons2019, pp. e461--e463].
West Saxon *ealu* 'ale' supplies a relevant short-\emph{æ} comparison
within a liquid environment: Hogg explains its earlier \emph{*ælu}
through mutation in the inflected paradigm, not Mercian second fronting
[@HoggGrammar2011, pp. 156--157, §5.106 and n.6].

Under the inherited analysis of *reġnboga* 'rainbow', the unstressed
linker need undergo neither [SC046 OEARestoration](#rule-OEARestoration)
nor [SC059 OEBackMutation](#rule-OEBackMutation). It can remain short \emph{æ} until
[SC114 OENonHighSyn](#rule-OENonHighSyn), while the subordinate root's
\emph{o} has already arisen by
[SC017 PNWGmcULowering](#rule-PNWGmcULowering). This joint restriction
reaches the selected endpoint; restricting restoration alone instead
exposes the linker to back mutation.
The adopted joint implementation preserves the relevant secondary
low/front annotation through syncope rather than infer stress from an
unmarked medial vowel. Later weak-vowel processing remains a limitation
for constructed subordinate-root controls, not a dated stress-loss law.
The compound's spelling does not distinguish this inherited history from
later composition of the developed rain and bow words.

## West Saxon palatal umlaut

### Historical discussion

The reflexes *miht* ‘might’ and *niht* ‘night’ place West Saxon palatal umlaut
after the principal umlautal developments. Campbell and Ringe and Taylor
describe the forms themselves; Fulk supplies the broader chronology of
palatal-vowel change [@Campbell1959, pp. 107--108, §§248--251;
@RingeTaylor2014, pp. 215--251, §§6.5.1, 6.6.1--6.6.4; @Fulk2018, pp. 65, 75,
§§4.7, 4.13].

### \CAPRRuleHeading{SC060. West Saxon palatal umlaut before \emph{*h}-clusters}{OEWsPalatalUmlaut} {#rule-OEWsPalatalUmlaut}

```foma
define OEHCluster [{*x} [{*t} | {*p} | {*s}]];
```

```foma
define OEWsPalatalUmlaut Ctx([
    [{*eo}|{*io}|{*ie}|{*éo}|{*ío}|{*íe}] -> {*i}
        || _ OEHCluster [.#. | EnglishStarFrontVowel]
]);
```

The change to \emph{*i} before \emph{*h}-clusters can be ordered only on its
earlier side. If palatal umlaut precedes
[SC055 OEIUmlaut](#rule-OEIUmlaut),
the forms behind *miht* ‘might’ and *niht* ‘night’ remain at the overdeveloped
stage [*mieht*]{.pred} and [*nieht*]{.pred} rather than expected OE *miht* and *niht*.
Consequently, i-umlaut precedes palatal umlaut. Reordering the latter against
any tested later change leaves both witness forms unchanged.

## Weak-tail nasal loss

### Historical discussion

The pathway from [dōną]{.recon} ‘do’ to *dōn* ‘do’ supplies the sole lexical thread
through this reduction. Campbell, Hogg, and Fulk place such weak-tail losses
among apocope and related late reductions [@Campbell1959, pp. 144--145,
§§345--349; @HoggPhonology1992, p. 121; @Fulk2018, p. 91, §5.6]. The witness,
however, ties the change to a much older development. Its immediate neighbors
remain untested.

### \CAPRRuleHeading{SC061. Reduction of final nasal weak-tail endings}{OEWeakTailNasalLoss} {#rule-OEWeakTailNasalLoss}

```foma
define OEWeakTailNasalLoss Ctx([
    {*n} {*ą} -> {*n} || _ .#.,
    {*m} {*ą} -> {*m} || _ .#.
]);
```

Final weak-tail \emph{*-ną} and \emph{*-mą} accordingly yield plain
\emph{*-n} and \emph{*-m}.

Only *dōn* ‘do’ constrains the relative order. Placing this loss before
the older n-stem loss makes the derivation record no output instead of expected
OE *dōn* ‘do’. The older loss must therefore precede weak-tail nasal loss.
Nothing in the current lexicon distinguishes among its possible later
positions, and one witness cannot establish a wider historical development.

## Ordinary nonhigh-vowel syncope

### Historical discussion

Old English nonhigh-vowel syncope must be distinguished from the later
high-vowel losses. Hogg describes loss of a short nonhigh vowel in an
open medial syllable, after both light and heavy roots, with restoration
and paradigm interactions considered separately. His account places
the process after umlaut and before unstressed \emph{i} lowers
[@HoggGrammar1992, pp. 220--222, §§6.14--6.18].
Luick's longer-word cases warn against reducing the domain to exactly
three syllables [@Luick1914, pp. 279--280, §303].
These are phonological and prosodic conditions, not permissions for
particular words or grammatical classes.

The implemented core deletes plain short \emph{a, æ, e} from an
open posttonic syllable. Primary-root weight and final-syllable weight
are not additional deletion conditions. A following singleton consonant
and vowel identify the bounded open-medial domain; this does not silently
claim complete syllabification of arbitrary consonant clusters.
A positively identified primary
root protects its own vowel, and the existing stress-domain machinery
admits the supported single pretonic syllable. Wider multiprefix
histories are not inferred from this restricted account.

#### Selected applications and contrasting forms

The strong masculine nominative plural participle
\emph{*fúnðanai} gives *fundne* 'found', attested in *Juliana*335.
The inherited ending becomes long \emph{ē}; medial \emph{a}
then disappears before its still-heavy final syllable, and later
shortening gives final \emph{e}. The cell is supported independently
by the edition's syntax and glossary, while the reconstructed whole
word combines participial formation and adjectival inflection
[@Strunk1904, pp. 15, 82; @Fulk2018, p. 209, §9.2, p. 284, §12.30].
The genuine longer *fundene* 'found' and competing inherited
participial suffixes remain evidence for the wider paradigm, not
exceptions manufactured by changing the sound law.

The inherited accusative \emph{*sáiwalǭ} gives *sāwle* 'soul'.
After stressed-diphthong monophthongization, medial \emph{a}
is lost before the quantity-bearing inherited ending; its later
decoding and shortening supply final \emph{e}. The ending notation
does not imply unchanged late phonetic nasal rounding.
Luke12:20 establishes the accusative, distinct from the neighbouring
dative and vocative [@Skeat1874, p. 130].
No raising proxy or epenthesis is required in this selected span.
Fulk's competing metrical account and the syncope/apocope/epenthesis
history proposed for nominatives remain independent questions
[@Fulk2010, pp. 133--139; @RingeTaylor2014, pp. 265, 330].

Citation *hamer* 'hammer' is a nonapplication: earlier final-vowel
loss leaves the nonhigh vowel in the last syllable. By contrast, the
longer genitive input predicts *hamres*, not attested *hameres*
'of a hammer'; that wider history remains unresolved
[@WrightWuelcker1884, vol. 1, p. 272, line 36; @Toller1921, p. 505].
The inherited neuter base \emph{*wéstą} gives *west* 'westwards'
through existing nasal-vowel apocope, with no medial syncope target
[@Orel2003, p. 459; @Fulk2018, p. 146, §7.8].

#### Relative chronology and limits

The executable position immediately before
[SC063 OEHighVowelApocope](#rule-OEHighVowelApocope) preserves
visibility of the inherited final quantity. That serialization is a
model-local representation choice, not a new independently demonstrated
historical ordering inferred from output success.
The source-supported chronology and the notation's lifetime must be
kept separate. The rules
[SC065 OEMedialSyncope](#rule-OEMedialSyncope) and
[SC066 OELAdjacentSyncope](#rule-OELAdjacentSyncope) now distinguish
ordinary heavy/open high-vowel loss from later light pre-\emph{*l}
loss. *Weorold* 'world' retains its established selected history.
*Eorþcunde* 'earthly' and *reġnboga* 'rainbow' now lose their short
fronted linker \emph{æ} here rather than through the former early proxy.

### Compound formation and comparative linking-vowel evidence


Compound members with weakened force often lose or reshape their linking vowels, and Campbell treats that broad pattern through reduced second elements, connecting vowels, and obscured compounds [@Campbell1959, pp. 148--149, §§356--357; @Campbell1959, p. 153, §367; @Campbell1959, p. 159, §§386--387].

Those discussions concern several distinct developments: modification and
shortening within obscured second roots, connecting-vowel insertion, and
weak-vowel quality changes do not by themselves demonstrate deletion of a
linking vowel. For syncope, the relevant distinction is between short
nonhigh vowels, whose loss does not require a heavy first syllable, and
high linking *i/u*, whose regular heavy-root loss supplies the weight
condition modelled under [SC065 OEMedialSyncope](#rule-OEMedialSyncope). That condition is not an exhaustive account of
all historical compound losses. The handbooks compare retention in
light-root *Winifrið/Winefrið* and *duruweard* 'doorkeeper'
with loss in *dælnimend* 'partaker' and *handclāð* 'towel'
[@Campbell1959, p. 143, §341; @Campbell1959, pp. 145--146, §§348--353;
@HoggGrammar2011, pp. 220--223, §§6.14--6.19;
@RingeTaylor2014, pp. 266--267; @SieversBrunner1965, pp. 137--138, §§167--168].
These are comparison forms, not additional selected
derivations. Variant first stems and the *hild-/hilde-* material require
source-critical analysis rather than an automatic rule conditioned by the
identity or weight of the second member [@RingeTaylor2014, p. 303].

The handbook comparisons do not yet provide a selected complete history
testing the newly restricted high-vowel clause. In particular, Orel
reconstructs Proto-Germanic [đura-warđaz]{.recon .iv lang=pgmc sort=durawardaz role=source_protoform} 'doorkeeper', with an *a*-linker,
and compares Gothic [*daura-wards*]{.iv lang=goth sort=daurawards role=comparison_form} 'doorkeeper'; Kroonen derives the
Old English simplex [*duru*]{.iv lang=oe sort=duru role=comparison_form} 'door' from [durō-]{.recon .iv lang=pgmc sort=duro role=source_protoform}. Neither fact
establishes an inherited short linking *u* in [*duruweard*]{.iv lang=oe sort=duruweard role=comparison_form} 'doorkeeper', nor an
independently demonstrated change supplying it before syncope.
Its attested vowel cannot simply be substituted into the earlier
compound reconstruction. The retained name vowels also need their own
formation histories [@Orel2003, p. 79; @Kroonen2013, p. 110;
@SieversBrunner1965, pp. 137--138, §168].

The older names cannot simply be dismissed as exceptions to a universal
heavy-root requirement. Sievers and Brunner, Campbell, Luick and Hogg
explicitly recognize high-vowel loss after light first roots, including
[*Sigfrið*]{.iv lang=oe sort=sigfrith role=comparison_form} and
[*Hyglāc*]{.iv lang=oe sort=hyglac role=comparison_form}.
Luick distinguishes chronological layers and says that the circumstances
of the change are not yet understood. Hogg also discusses the second
member's weight. These observations require a bounded reconsideration
of an exhaustive weight-only account; they do not license lexical
optionality, a rule restricted to personal names, or an unsupported
appeal to analogy. Nor does the manuscript date of a name independently
date its formation or syncope [@SieversBrunner1965, pp. 137--138, §168;
@Campbell1959, pp. 145--146, §§348--349;
@Luick1914, pp. 283--284, §305; @HoggGrammar2011, pp. 224--225, §6.21].

[*seleweard*]{.iv lang=oe sort=seleweard role=comparison_form} 'hall-warden'
provides a stronger retained-vowel candidate. Orel prints
[sali-warđaz]{.recon .iv lang=pgmc sort=saliwardaz role=source_protoform}
and [sali-warđuz]{.recon .iv lang=pgmc sort=saliwarduz role=source_protoform},
with Old Norse [*sal-vǫrðr*]{.iv lang=on sort=salvordr role=comparison_form}
'hall-warden'. Both reconstructions have first-member *i*; their
alternatives concern the second member's inflection, not an *a/i*
linker choice. The first member's secondary i-stem history is independently
supported. Nevertheless, these transparent formations do not discriminate
inheritance of this particular compound from later independent formation:
Orel expressly reports Carr's parallel-formation assessment. Beowulf
attests the Old English accusative singular, but does not independently
place the compound before the relevant syncope. Neither an ending nor a
high linker has to be invented; the unresolved premise is formation
chronology [@Orel2003, pp. 315, 448; @Kroonen2013, p. 424;
@ClarkHall1960, p. 260, Beowulf 667].

The canonical grammar now recognizes inherited high-vowel first members
and the second member's dental cluster without sacrificing older accepted
analyses. Both printed hypotheses, and the ordinary a-stem accusative
\emph{*sáli-wàrðą}, regularly produce *seleweard*. Previously the
retained plain medial *i* incorrectly underwent breaking, producing
[seleoweard]{.pred}. Restoring the former early high-vowel deletion instead
produces [sealweard]{.pred}; removing the later weight condition produces
[selweard]{.pred}. These are three distinct wrong analyses, not three
attestations. Correct output establishes a conditional derivation, not the
date or inheritance of the compound.

No new lexical selection is made without that independent formation
premise. Complete selected weight controls and independently reconstructed
later-stage controls now test the high-vowel core described under
[SC065 OEMedialSyncope](#rule-OEMedialSyncope); they do not supply a
complete inherited-compound discriminator for the former early rule. [*reġnboga*]{.iv lang=oe sort=regnboga} 'rainbow' and [*eorþcunde*]{.iv lang=oe sort=eorthcunde} 'earthly'
remain genuine selected nonhigh-vowel deletion witnesses, not evidence for the
new high-vowel restriction. The source-proposed *ūtumist* history supplies a
distinct transmitted-mutation and weak-vowel-loss control; its final root
alone does not independently order mutation against loss of *u*
[@RingeTaylor2014, p. 267].

Barrack's weak-vowel fronting and quality rules 333a/b and his rounding
rule 335 belong to this wider discussion, but are not equivalent
linking-vowel deletion laws. Their formal ordering is not independent
evidence for dating syncope or removal of secondary stress
[@Barrack1975, pp. 82--84].

The former [SC037 OECompoundLinkingSyncope](#rule-OECompoundLinkingSyncope)
proxy captured this pattern in *reġnboga* 'rainbow'. Its second-root vowel
has already lowered under subordinate stress:
\emph{*régna-bùgô > *régna-bògô}. The grave survives that early
change and formerly licensed early deletion of the linking vowel, giving
\emph{*régnbògô}; ordinary accent stripping formerly gave
\emph{*régnbogô}. The full account and its reconstruction qualifications
belong to [SC017 PNWGmcULowering](#rule-PNWGmcULowering), not to late
unstressed lowering. Its immediate annotation dependency does not date historical nonhigh
syncope. The handbooks place ordinary nonhigh syncope after breaking, and
high-vowel loss normally after mutation. The early *a* fragment is retained
as a selected-input holding proxy in the earlier model. It is now an
identity: ordinary nonhigh deletion applies here, independently of a
surviving grave, and inherited \emph{*b} receives positional realization
afterward under [SC049 PGmcBAllophony](#rule-PGmcBAllophony).
The high-vowel component follows mutation
[@SieversBrunner1965, pp. 137--138, §167 and notes;
@HoggGrammar2011, pp. 220--224, §§6.14--6.20;
@RingeTaylor2014, pp. 266--267].

The earlier proxy's apparent dependency on grave removal did not date a universal loss of compound secondary stress. The relevant junctures also relate to [SC035 OEPrefixAReduction](#rule-OEPrefixAReduction) and [SC036 OEInterStressRaising](#rule-OEInterStressRaising). Russom's metrical review challenges obligatory positional destressing; modern stress marks are annotations, not independent prosodic evidence for every historical name [@Russom2001, pp. 39--64].

### SC114. Ordinary nonhigh syncope (`OENonHighSyn`) {#rule-OENonHighSyn}

```foma
define OENonHighSyn [FootCtx([
    [{*a}|{*æ}|{*e}] -> 0 ||
        .#. OEOnset [EnglishStarVocalic OEAnyConsonant+]+
        _ OEAnyConsonant EnglishStarVocalic
        [OEAnyConsonant|EnglishStarVocalic|{*ô}]* .#.
])] .o. OESecondaryFrontDecode;
```

Inside the applicable foot, the left test starts at its edge: an optional
onset, one or more consonant-separated nuclei, and finally a nonempty
consonant run. On the right there must be exactly one consonant before
the first following nucleus, then an admitted tail to the edge. Trimoric
\emph{*ô} is admitted in that tail, but is not in the class used for
the required first following nucleus.

Surviving secondary low/front labels are decoded only after this deletion,
so a marked subordinate-root vowel is not mistaken for an unstressed
medial vowel. This is notation management, not a new historical destressing
law. Later weak-vowel processing remains a limitation of constructed
subordinate-root controls.

```foma
define OESecondaryFrontDecode Ctx([{*ǽ} -> {*æ}, {*à} -> {*a}, {*è} -> {*e}]);
```

## B allophony

### Historical discussion

The positional alternation of Germanic \emph{*b} is a Proto-Germanic distributional feature. Hogg
states the Old English distribution clearly: /b/ is a stop initially, after
nasals, and in gemination, while the same segment is otherwise realized as a
voiced bilabial fricative [@HoggGrammar2011, pp. 29--30, §§2.53--2.54]. Ringe and Taylor support
the broader West Germanic background by treating Proto-West-Germanic \emph{*b} as a
segment whose stop and fricative values depend on position
[@RingeTaylor2014, p. 121], and Luick's spelling evidence shows the same labial
fricative pattern in Old English [@Luick1914, p. 107].

The distribution is narrow, but later changes presuppose the stop-fricative
alternation. CAPR implements the rule at a late cascade position for computational
reasons: the alternation must interact with consonant environments shaped by
intermediate rule applications. The inherited distribution is Proto-Germanic;
the position at which CAPR realizes it is not a new Proto-Germanic event.

Hogg distinguishes the early bilabial fricative, still an allophone of
inherited /b/, from its later split and merger with /f/. Campbell's spelling
discussion likewise distinguishes inherited labial realization from
secondary voicing of /f/ [@HoggGrammar2011, pp. 29--30, §§2.53--2.54;
@Campbell1959, pp. 179--181, §§444--448]. CAPR retains underlying
\emph{*b} until ordinary nonhigh syncope has established its conditioning
environment. This removes the need for early compound deletion; it does
not insert a later \emph{*β > *b} sound law.

The distinction matters: already represented \emph{*β} and inherited
\emph{*f} remain fricatives after nasals, whereas underlying \emph{*b}
has stop realization there. Initial, postnasal and geminate stops are
preserved; intervocalic \emph{*b} receives fricative realization.
Syncope-created velar clusters do not license analogous hardening:
Ringe and Taylor contrast *syngian* 'sin' with inherited stop clusters
[@RingeTaylor2014, p. 4]. The chosen serialization precedes the labial
split in the model, not a newly demonstrated strict historical boundary.

### \CAPRRuleHeading{SC049. Distribution of \emph{*b} after vowels and liquids}{PGmcBAllophony} {#rule-PGmcBAllophony}

```foma
define PGmcBAllophony Ctx([
    {*b} -> {*β} || PGmcStarVocalic _,
    {*b} -> {*β} || EnglishStarLiquid _
] .o. [
    {*β} -> {*b} || _ {*b}
]);
```

Realization before [SC114 OENonHighSyn](#rule-OENonHighSyn) gives
[*reġnfoga*]{.pred} instead of *reġnboga* 'rainbow'; realization afterward
preserves the selected output. This discriminates the representations,
not an independently dated new lenition law or compound-specific exemption.

## Early medial realization of unstressed shortening

### \CAPRRuleHeading{SC117. Medial component of SC072 unstressed shortening}{OEMedLongShort} {#rule-OEMedLongShort}

```foma
define OEMedLongShort FootCtx([
    {*ī} -> {*i}, {*ū} -> {*u}, {*ȳ} -> {*y},
    {*ā} -> {*a}, {*ē} -> {*e}, {*ǣ} -> {*æ}, {*ō} -> {*o}
        || EnglishStarVocalic OEAnyConsonant+ _
            OEAnyConsonant+ [EnglishStarVocalic | {*ô}]
]);
```

This separately visible component belongs to
[SC072 OEUnstressedLongVowelShortening](#rule-OEUnstressedLongVowelShortening).
It realizes the medial quantity required before
[SC063 OEHighVowelApocope](#rule-OEHighVowelApocope),
without prematurely shortening final long vowels.
The left test is a nucleus followed by one or more consonants; the
right test is one or more consonants followed by a nucleus, explicitly
including trimoric \emph{*ô}. The tests are adjacent to the target, but
not anchored to the word edges.
Goering distinguishes later \emph{*nētīn}, yielding *nēten* 'livestock',
from the medially shortened inflected forms that yield *nētenu*
'livestock' and *nētna* 'of livestock'
[@Goering2016, pp. 186--188; @Goering2023, pp. 67--68].
The same quantity distinction is required in the earlier comparison of
unstressed vowels [@Fulk2018, pp. 90--96, §§5.6--5.7].
The later singular's final consonant is paradigmatically preserved or
restored, not a survival through early final-n loss; the source does not
fix the restoration's date [@Campbell1959, p. 189, §473].

The root and transmitted prominence are protected. Final long vowels
remain for the later component of shortening; this early component is
not an extra high-vowel deletion or a morphological condition.
The separately traced identifier records implementation ownership, not
a new independently dated historical sound change.

The selected oblique *fyrhte* 'fright' supplies a final-quantity control.
Its inherited \emph{*fúrxtīnaz} exposes final \emph{*ī} after early
ending and final-\emph{*n} loss; that vowel remains long here
[@RingeTaylor2014, pp. 87--88, 380--381]. Premature shortening makes it
a target of [SC063 OEHighVowelApocope](#rule-OEHighVowelApocope), wrongly
giving [*fyrht*]{.pred}. The later component, not this medial realization,
licenses the regular final vowel of *fyrhte*.

The inherited neuter plural \emph{*nautīnō} provides the complementary
positive dependency: West Saxon *nīetenu* 'animals, livestock' requires
medial shortening before quantitative deletion
[@Fulk2018, p. 92, §5.6; @Sweet1871, p. 109, lines 8--11;
@Goering2016, pp. 186--188]. Shortening produces HLL
\emph{*nīetinu}, retaining both high vowels; omission wrongly gives
[*nīeten*]{.pred}. The selected *lȳtelu* 'little' already has a short
medial vowel and is unchanged by the same omission. This full inherited
plural protects the dependency without relying on a singular with
restored final *n* or inventing another sound law.

## Quantitative high-vowel deletion

### Historical discussion

Final and medial short high vowels undergo one quantitative deletion.
Campbell, Hogg, Ringe and Taylor, and Fulk agree that the relevant loss
follows mutation, but disagree over trisyllables and surrounding syncope
[@Campbell1959, pp. 144--146, §§345--353; @HoggPhonology1992, p. 121;
@RingeTaylor2014, pp. 264--293, §§6.7.3, 6.8.1; @Fulk2018, p. 91, §5.6].
Barrack separately presents final deletion as rule 345 and medial
syncope as rule 351, with progressive simplification of the former
environment [@Barrack1975, pp. 23--25, 85--87].
Those descriptions remain comparative evidence, not proof of one
particular prehistoric serialization.

The adopted account follows Fulk's conservative Mercian evidence and
Goering's quantitative analysis. A heavy first syllable followed by two
light syllables preserves both high vowels: *hēafudu* 'heads', *lȳtelu*
'little' and *īdelu* 'idle'. A heavy following syllable instead licenses
medial loss, as in *nētna* 'of livestock'. The distinction is independently
motivated by quantity and metrical grouping, not inferred from the
selected corpus's match count [@Fulk2010, pp. 129--134, 140--142;
@Goering2016, pp. 186--188; @Goering2023, pp. 67--68].
Early medial shortening, realized in
[SC117 OEMedLongShort](#rule-OEMedLongShort), gives short medial
\emph{*i} in the inflected livestock forms while final \emph{*ī}
remains long in the later compared state \emph{*nētīn}.
Its final consonant is not an uninterrupted survival through early
final-n loss: Campbell attributes it to the inflected forms, without
fixing the restoration's precise date [@Campbell1959, p. 189, §473].
Later shortening yields *nēten* 'livestock'; the earlier final-n law
does not restart here.

The alternatives remain substantive. Conventional apocope followed by
syncope gives \emph{*hēafdu}, whereas Ringe and Taylor's
syncope-before-apocope account gives \emph{*hēafd}, with restored
attested plurals attributed to analogy. Hogg also discusses a tentative
one-syllable-reduction account [@HoggGrammar2011, pp. 225--227, §§6.22--6.25;
@RingeTaylor2014, pp. 289--293]. Output equivalence on selected words
does not erase these contrasting histories.

The conservative neuter plural *lȳtelu* is particularly discriminating.
The Vespasian Psalter has *netenu lytelu 7 micel* 'small and great animals',
glossing Latin *animalia pusilla et magna*; agreement fixes the neuter
plural, while Fulk independently establishes the West Mercian quantity
[@Sweet1885, p. 336, Psalm 103:25; @Fulk2010, pp. 133--134;
@Goering2016, pp. 176--177]. Orel's comparative \emph{*lūtilaz}
and the inherited strong neuter plural ending \emph{*-ō} support
\emph{*lūtilō}; Fulk also prints this complete ancestral plural explicitly
[@Orel2003, p. 248; @Fulk2018, p. 92, §5.6; p. 209, §9.2]. This selected plural
preserves both weak high vowels: indiscriminate heavy-root syncope gives
[*lȳtlu*]{.pred}, and final apocope in HLL gives [*lȳtel*]{.pred}.
Neither error is exposed by the selected singular *hēafod* 'head'.
The comparative root alternation remains unexplained; retention is
not a grammatical exception [@Kroonen2013, p. 339].

The selected West Saxon *nīetenu* 'animals, livestock' supplies a
complementary test. The Hatton *Pastoral Care* has plural *nietenu*;
Fulk prints the complete ancestral \emph{*nautīnō}, and the dialectal
comparison distinguishes West Saxon *nīetenu* from Mercian *nētenu* 'animals'
[@Sweet1871, p. 109, lines 8--11; @Fulk2018, p. 92, §5.6;
@RingeTaylor2014, pp. 298--299; @Goering2016, p. 186].
The medial nasal is never final in this plural and needs no restoration
or exception. After mutation, early medial shortening makes
\emph{*nīetinu} HLL: both high vowels survive. Omitting that shortening
instead gives [*nīeten*]{.pred}, while the short-medial *lȳtelu*
is unaffected. Indiscriminate heavy-root medial deletion gives
[*nīetnu*]{.pred}. These independently reconstructed plurals protect
different aspects of the quantitative account.

This loss is distinct from West Germanic weak-word deletion in
[SC098 PWGmcUnstressedWordFinalIApocope](#rule-PWGmcUnstressedWordFinalIApocope).
The separately selected sentence context remains effective; its boundary
annotation is not a segment of the reconstruction
[@RingeTaylor2014, pp. 57--58].
Later light-syllable pre-l loss in
[SC066 OELAdjacentSyncope](#rule-OELAdjacentSyncope), weak-vowel unrounding,
and technical stress decoding remain separate operations.

### \CAPRRuleHeading{SC063. Quantitative deletion of short unstressed high vowels}{OEHighVowelApocope} {#rule-OEHighVowelApocope}

```foma
define HvdShortNucleus EnglishStarShortNucleus;
```

```foma
define HvdLongNucleus [EnglishStarLongVowel|EnglishStarLongDiphthong|{*ô}];
```

```foma
define HvdNucleus [HvdShortNucleus|HvdLongNucleus];
```

```foma
define HvdHeavyGroup [
    HvdLongNucleus OEAnyConsonant* | HvdShortNucleus OEAnyConsonant OEAnyConsonant+
];
```

```foma
define HvdInitialGroup [
    HvdHeavyGroup | HvdShortNucleus OEAnyConsonant HvdNucleus OEAnyConsonant+
];
```

```foma
define HvdLaterGroup [
    HvdHeavyGroup |
    HvdShortNucleus OEAnyConsonant HvdShortNucleus OEAnyConsonant |
    HvdShortNucleus OEAnyConsonant HvdHeavyGroup
];
```

```foma
define OEHighVowelApocope FootCtx([
    [{*i}|{*u}|{*y}|{*ų}] -> 0 ||
        .#. OEOnset HvdInitialGroup HvdLaterGroup* _
        [.#. | OEAnyConsonant
            [HvdLongNucleus | HvdShortNucleus OEAnyConsonant [.#.|OEAnyConsonant]]]
] .o. [{*ᶜ} -> 0]);
```

`HvdShortNucleus` includes the short diphthong class;
`HvdLongNucleus` includes long vowels, long diphthongs, and trimoric
\emph{*ô}. `HvdNucleus` means either.
`HvdHeavyGroup` recognizes a single heavy configuration:
a long nucleus with any number of following consonants (including none),
or a short nucleus followed by at least two consonants.

`HvdInitialGroup` admits an initial heavy configuration or a short nucleus,
one consonant, either kind of nucleus, and at least one consonant.
`HvdLaterGroup` admits each later group: a heavy configuration by itself, or a
short nucleus and one consonant followed by either a short nucleus
and one consonant or a heavy configuration. Thus the initial and later groups
can span two nuclei; neither denotes a class of syllable nuclei.

After those groups, the target may stand at the edge, or before a
singleton onset and a long nucleus or a short nucleus closed by a
consonant which itself precedes the edge or another consonant.
This tests weight using strings of labels; it is not a general
syllabification algorithm. The plain target set, rather than a separate
stress test at the target, excludes marked stressed vowels.
The printed cleanup is serial and inside `FootCtx`: it cannot act on a
leading marker carried outside the rule. A trailing marker by itself
does not pass the wrapper's segmental input filter. This is a limit of
the executable interface, not a claim about nonfinal speech.

Mutation must precede loss: *cȳ* 'cow' and *brȳd* 'bride' require the
high vowel to perform its umlautal work. The selected *fȳlþe* 'filth'
and *spinle* 'spindle' retain their independently supported accusative
cells; their nonhigh final vowels produce the regular medial deletion.
The comparative nominatives \emph{*fȳleþu} and \emph{*spinnelu}
retain their light medial syllables in this account. Their attested
alternatives and the genuine comparative gemination problem remain
separate from the selected accusatives
[@Fulk2010, pp. 140--142; @Goering2016, pp. 186--188;
@RingeTaylor2014, pp. 289--293].

No special final-u loss after \emph{*h} is retained. *Feoh* 'cattle, wealth'
continues an independently supported, already-endingless a-stem
transponent \emph{*feh}, not an inherited u-stem forced through an
additional deletion [@RingeTaylor2014, p. 177, n. 4].

## Former syncope anchor and comparative evidence

### Historical discussion

The conventional heavy/open account discussed below is retained as
comparative evidence. The adopted quantitative operation now belongs to
[SC063 OEHighVowelApocope](#rule-OEHighVowelApocope), which preserves
heavy--light--light forms such as *hēafudu* 'heads'. This former medial
component is an identity trace anchor, not a second productive deletion
[@Fulk2010, pp. 129--134; @Goering2016, pp. 186--188].

Old English lost unstressed medial high vowels in open syllables after
heavy syllables. The handbooks state the law generally, as part of the
prehistoric reduction of unstressed vowels: Ringe and Taylor describe a
weight-conditioned loss of medial \emph{*i} and \emph{*u}, and Campbell
surveys related later developments. Hogg explicitly distinguishes
prehistoric losses from changes after the earliest texts
[@RingeTaylor2014, pp. 264--267, §6.7.3;
@Campbell1959, pp. 157--159, §§388--393; @HoggPhonology1992, p. 121;
@Fulk2018, p. 91, §5.6]. The loss is English, not common West Germanic:
the continental cognates cited below keep their medial vowels.

The clearest witnesses are the feminine abstracts in \emph{*-iþō}, which
uniformly show syncope: \emph{strengþu} 'strength', \emph{hǣlþ} 'health',
\emph{fȳlþ} 'filth', \emph{þīefþ} 'theft', \emph{wiermþu} 'warmth'
[@Campbell1959, p. 236, §589.6; @Bammesberger1990, pp. 117--118, §4.5].
The corpus now tests the type through accusative \emph{fȳlþe}, from
\emph{*fūliþǭ}, a
composite of Kroonen's base \emph{*fūla-} with the abstract suffix
[@Kroonen2013, p. 158]. The medial vowel survives in Old Saxon
[fulitha]{.iv lang=os sort=fulitha role=evidence_form} 'filth' and in
Old High German [fülida]{.iv lang=ohg sort=fulida role=evidence_form}
'filth' [@Toller1921, p. 276].

The same word fixes a relative chronology. Had syncope preceded i-umlaut
([SC055 OEIUmlaut](#rule-OEIUmlaut)), the deleted \emph{*i} could not have fronted the
root vowel, and the selected result would have been \emph{*fūlþe} rather
than attested *fȳlþe*; umlaut must therefore precede this syncope.
Campbell derives the endingless nominative singular of these abstracts
analogically after the \emph{lār} type [@Campbell1959, p. 236, §589.6],
whereas the former cascade reached the same form through excess apocope.
Corrected heavy--light retention no longer licenses that endingless
regular nominative. Fulk independently supplies paradigm evidence for
analogical syncope in the nominatives of the abstract class
[@Fulk2010, pp. 140--142]. The selected accusative *fȳlþe* is attested as
the object in *Ðā fylde ādōn of þām Godes temple*; ordinary feminine
accusative inflection supplies \emph{*-ǭ}, and its nonhigh ending avoids
the disputed nominative history [@Toller1921, p. 276, Hml.S25, 378].
The earlier selection and the competing accounts remain comparison
history, not a second selected cell.

In Barrack's cascade the corresponding territory is covered by his
syncope rule 351 [@Barrack1975, p. 87], with further medial
losses at rules 388 and 390, the latter citing \emph{meolc} 'milk'
[@Barrack1975, p. 96]; his rules are broader than the dental-conditioned
statement formerly used here and are not coextensive with it.
Rule 347 concerns final verbal territory, not an equivalent general
medial-syncope law [@Barrack1975, p. 86].

### Independent historical stage controls


The regular high-vowel core loses a short unstressed high vowel in an open
medial syllable after a heavy syllable. Light-root retention and the
earlier light-root contractions must remain distinguished; the latter
are not explained away as optionality, grammatical conditioning or
unsupported analogy [@SieversBrunner1965, pp. 137--138, §§167--168;
@Campbell1959, pp. 145--146, §§348--349;
@HoggGrammar2011, pp. 222--225, §§6.18--6.21].

Ringe and Taylor reconstruct pre-Old-English
[ūtumist]{.recon .iv lang=preoe sort=utumist role=source_protoform},
then [ȳtymist]{.recon .iv lang=preoe sort=ytymist role=source_protoform},
and attested [*ȳtmest*]{.iv lang=oe sort=ytmest role=evidence_form}
'furthest'. In their proposed history, mutation precedes the loss of the
medial high vowel; the final root alone does not establish that ordering,
since earlier loss of *u* would leave suffixal *i* as a direct trigger.
Skipping that loss, while preserving subsequent unrounding and lowering,
gives [ȳtemest]{.pred}. That variant is also attested: Ringe and Taylor
explicitly analyse it by analogy with *yfemest* and similar forms.
It fails the specified regular history to *ȳtmest*, not the entire Old
English lexicon [@RingeTaylor2014, p. 267].
The transmitted mutation is independently described by Hogg and Campbell;
it is not inferred from the need to make this derivation succeed
[@HoggGrammar2011, pp. 120--121, §5.76, p. 219, §6.10;
@Campbell1959, pp. 80--81, §203].

Hogg's [gaduling]{.recon .iv lang=preoe sort=gaduling role=source_protoform}
gives [*gædeling*]{.iv lang=oe sort=gaedeling role=evidence_form}
'companion'. Its light first syllable preserves the medial high vowel
through syncope; mutation-produced *y* then unrounds and lowers.
Unrestricted deletion predicts [gædling]{.pred}; omitting weak unrounding
leaves [gædyling]{.pred}. This supplies an independent later-stage
light-root retention control without presuming a new inherited compound
[@HoggGrammar2011, pp. 120--121, §5.76, p. 219, §6.10].

The bailiff reconstruction provides a second, strictly stage-level
control: [skuldihātijā]{.recon .iv lang=preoe sort=skuldihatija role=source_protoform}
becomes [sċyldihǣtjā]{.recon .iv lang=preoe sort=scyldihatja role=source_protoform},
with medial *i* lost in [*sċyldhǣta*]{.iv lang=oe sort=scyldhaeta role=comparison_form}
'bailiff' [@RingeTaylor2014, p. 267].
The syncope component correctly deletes that *i*. Its complete suffix
derivation is not certified: subordinate prominence on the long second
root is not fully represented, and the current model shortens its vowel.
This limitation must not be concealed by substituting a convenient short
reconstruction or adding a lexical repair.

The inherited [wiđuwōn]{.recon .iv lang=pgmc sort=widuwon role=source_protoform}
and Old English [*widuwe*]{.iv lang=oe sort=widuwe role=comparison_form}
'widow' independently corroborate the retained medial vowel
[@Orel2003, p. 462].
The selected root-vowel variant
[*wuduwe*]{.iv lang=oe sort=wuduwe role=evidence_form} retains that same *u*.
Removing the weight restriction predicts [wudwe]{.pred}. This is a complete
selected negative control for the general high-vowel component, not a
complete discriminator of the former early compound-only formulation.
Its root-vowel history remains with
[SC039 OEWICombinativeUUmlaut](#rule-OEWICombinativeUUmlaut).

### SC065. Former general-syncope trace anchor (`OEMedialSyncope`) {#rule-OEMedialSyncope}

```foma
define OEMedialSyncope ?*;
```

The preceding consolidation replaced the dental enumeration and the heavy part of
[SC066 OELAdjacentSyncope](#rule-OELAdjacentSyncope) with a single
conventional general operation. Under that account,
short unstressed \emph{*i/u/y} disappears
after a heavy first syllable when a following singleton consonant and
vowel establish an open medial syllable. The retained quantity carrier
\emph{*ô} is included locally as a following vowel; it was omitted from
the shared ordinary-vowel class. This is a bounded onset domain, not a
claim to complete historical syllabification of arbitrary clusters.
Light-root *wuduwe* 'widow', final-closed *cetel* 'kettle' and
*engel* 'angel' environments do not meet the deletion condition.

Earlier controlled experiments found that an unrestricted extension to
\emph{*u} syncopated \emph{hēafod} 'head', dropping the dental restriction destroyed
\emph{hierfest} 'harvest' and \emph{sċilling} 'shilling', and the
open-syllable formulation was vacuous after the old excess apocope, while
moving it earlier reduced the former \emph{sāwol} 'soul' selection.
These measurements remain the history of the narrow proxy, not arguments
against the corrected general law. Independently selected vocalic
accusatives now give *fȳlþe* 'filth' and *spinle* 'spindle'; the
corrected apocope also gives conventional *hēafdu* 'heads'.
The adopted quantitative operation likewise requires neither dental nor lateral identity,
but does not repeat the conventional heavy/open loss here.
Mutation must still precede deletion; syncope feeds the subsequent
preconsonantal degemination in *spinle*.

The selected *spinle* 'spindle' is the strong feminine accusative
\emph{*spénnilǭ}, not the former endingless nominative.
Clark Hall gives *spinel*, feminine, with genitive *spinle*;
Orel reconstructs \emph{*spennilō(n)} [@ClarkHall1960, p. 272;
@Orel2003, p. 364]. Toller's tool enumeration reads
*He sceal habban fela towtōla spinle, reól, gearnwindan*
[@Toller1921, p. 288, s.v. gearn-winde, Angl. ix 263, 11].
The quantifier *fela* governs genitive *towtōla*; the subsequently
enumerated implements are interpreted as objects of *habban*,
with singular strong feminine *spinle*. This is a syntactic
interpretation of the quotation, not a dictionary's explicit case label.
Ordinary accusative \emph{*-ǭ} supplies a complete reconstructed cell.
The nominative and the competing syncope-before-apocope history remain
comparison evidence rather than another selected derivation.

## Early weak front-vowel unrounding

### Historical discussion

Mutation-produced weak \emph{*y} unrounds to \emph{*i}; retained
\emph{*i} later lowers to \emph{*e}. These are quality changes, not
syncope. Hogg places the unrounding at a very early prehistoric stage
and illustrates transmitted mutation with \emph{*gaduling > gædeling}
[@HoggGrammar2011, p. 219, §6.10 and note 1].
The early component belongs to the same weak-front-vowel history whose
later lowering is [SC074 OEMedUnstressedILowering1](#rule-OEMedUnstressedILowering1).
Its stable identifier is retained for scholarly cross-references; it no
longer implements high-vowel deletion.

### \CAPRRuleHeading{SC115. Early weak-front-vowel unrounding component}{OEHighLinkSyncope} {#rule-OEHighLinkSyncope}

```foma
define OEHighLinkSyncope FootCtx([
    {*y} -> {*i} || EnglishStarVocalic OEAnyConsonant+ _
]);
```

The component excludes initial-root \emph{*y} and still-marked
subordinate \emph{*ỳ}. It is computed after
[SC065 OEMedialSyncope](#rule-OEMedialSyncope) and before
[SC066 OELAdjacentSyncope](#rule-OELAdjacentSyncope).
Unrounding preserves height and commutes with the bounded general
high-vowel loss; the serialization does not date unrounding after
syncope. The \emph{d/l} protection in the later light component permits
*gædeling* 'companion' on either side of that component, but this
particular comparison does not establish universal commutation.

The separate [SC116 OEHighStressDecode](#rule-OEHighStressDecode) helper
runs after the light pre-\emph{*l} component, not at this unrounding
position. It preserves secondary-vowel protection until both deletion
components have finished. Neither technical decoding nor this component's
serialized location dates disappearance of historical secondary stress.

## L-adjacent syncope

### Historical discussion

Vowel loss creates the clusters upon which later assimilation and degemination
operate. Hogg and Ringe and Taylor describe this dependence, while Brunner's
*netle* 'nettle' beside later *netele* 'nettle' supplies a concrete lexical type
[@HoggPhonology1992, p. 121; @RingeTaylor2014, pp. 264--296, §§6.7.3--6.8.2;
@SieversBrunner1965, pp. 131--133, §§158--159]. Fulk places this syncope after
i-umlaut [@Fulk2018, p. 91, §5.6].

The three relations are not equally secure. Lexical evidence orders syncope
and degemination; the intervening dental assimilation has no independent
ordering witness.

### SC066. Later light-syllable pre-\emph{*l} syncope (`OELAdjacentSyncope`) {#rule-OELAdjacentSyncope}

```foma
define OELAdjacentSyncope Ctx([
    {*i} -> 0 ||
        EnglishStarShortNucleus
        [OEAnyConsonant - [{*d}|{*θ}|{*f}]] _ {*l} EnglishStarVocalic
]);
```

The loss of medial \emph{*i} before \emph{*l} is late enough to preserve
earlier umlaut, as *netle* ‘nettle’ demonstrates.

The former statement combined two historically distinct strata. Its heavy
part now belongs to the single quantitative deletion in
[SC063 OEHighVowelApocope](#rule-OEHighVowelApocope), not an independently
productive second syncope. The selected accusative
\emph{*spénnilǭ} ‘spindle’ and the genitive
\emph{*θístilas} ‘thistle’ lose their \emph{*i} after the heavy sequences
\emph{-nn-} and \emph{-st-} [@RingeTaylor2014, pp. 270--272, §6.7.3;
@Campbell1959, p. 158, §392]. The nonhigh, quantity-bearing endings
distinguish these selected histories from the HLL nominative comparisons;
[SC065 OEMedialSyncope](#rule-OEMedialSyncope) remains an identity anchor.
After a light syllable, however, the handbooks
describe a later and more particular development: unstressed \emph{*i} next to
\emph{l} is lost even where the preceding syllable is light, as in *netle*
‘nettle’ from the diminutive [nátilōn]{.recon} ‘nettle’ [@Kroonen2013, p. 384;
@RingeTaylor2014, p. 272, §6.7.4]. Luick, following Weyhe, restricts this
light-syllable deletion to trisyllabic forms whose middle syllable was open,
dating it before the literary period after dentals and to the eighth century
after gutturals [@Luick1914, §336]; Brunner likewise treats it as regular in
the oldest sources after light syllables [@SieversBrunner1965, pp. 132--133,
§159c]; Campbell describes medial vowels as dropped after short syllables when
a group of consonant plus \emph{l} or \emph{r} would result [@Campbell1959,
pp. 157--158, §§388--390].

The open-syllable condition carries the explanatory weight. *Cetel* ‘kettle’,
an early Latin loan ([katilaz]{.recon} ‘kettle’, from \emph{catillus}), famously fails
to syncopate [@Orel2003, p. 211; @RingeTaylor2014, p. 272]. It is not a
lexical exception. Its nominative \emph{*i} stands, after apocope, in a
word-final closed syllable with a short nucleus, but heavy by closure —
a position the adopted light/open formulation does not reach.
The same structural point explains the
nominative--oblique split that Campbell records for the *netel*/*spinel*
class, where the nominative retains its vowel while the syllabically open
oblique cases syncopate [@Campbell1959, pp. 235--236, §589].
The current component contains only the later light-syllable loss.

The selected *sċytel* 'dart' supplies a complete inherited closed-final
control. Orel reconstructs \emph{*skutilaz}, beside Old Norse *skutill*;
the Corpus Glossary prints *scytel*, with retained medial *e*
[@Orel2003, pp. 346--347; @Sweet1885, p. 79, Corpus 1325].
The corresponding Épinal and Erfurt glosses have *scytil*. Their Latin
*momentum* denotes the moving beam or lever of a balance, not an
unqualified dart or a balance pointer [@Pheifer1974, p. 34, gloss 632;
p. 101, commentary 632]. The palatal dot is editorial, and the Corpus
form is not relabelled West Saxon. After apocope and mutation,
\emph{*sċytil} has the closed final syllable \emph{-til}. Its vowel
survives this law and later lowers to *e*. Removing the following-vowel
restriction from the adopted operation wrongly gives [*sċytl*]{.pred}.
This tests the open-medial domain, without forcing an unverified
West Saxon spelling of *cetel* into the selected population.

Brunner's original passage excludes the environments between
\emph{d} and \emph{l}, and between inherited Germanic \emph{þ/f} and
\emph{l}; the \emph{f} descended from earlier \emph{bh} is explicitly
distinguished [@SieversBrunner1965, p. 132, §159c, §192.2].
CAPR excludes the corresponding still-distinct \emph{*d/θ/f}
segments, not words or grammatical classes. Source-supported
\emph{*gaduling > gædeling} remains a retention control even when
mutation-produced weak \emph{*y} has already unrounded to \emph{*i}.

The sources disagree about the residue of variation. Weyhe, Luick, and
Brunner treat the law as categorical within its consonant-class and dialect
conditions, explaining late West Saxon *netele* as anaptyxis, a secondary
vowel reinserted in the cluster [@Luick1914, §336; @SieversBrunner1965,
p. 133, §159 Anm. 3]. Ringe and Taylor instead read pairs such as *crypel*
beside dative *cryple* as a change arrested before completion, leaving stable
variation [@RingeTaylor2014, p. 272]. The selected positive *netle* does not discriminate between these
readings of open-medial variation; both accounts are therefore recorded
without a forced choice. The closed-final *sċytel* control protects
the distinct open-versus-closed domain of the adopted categorical law.

Barrack reaches the same material through his framework of progressive
environment simplification. His rule for medial high-vowel deletion in open
syllables after long accented syllables corresponds to the heavy-syllable
stratum, and in West Saxon he drops the length condition, generalizing the
deletion to light syllables [@Barrack1975, p. 87]. A separate rule deletes an
unstressed vowel before a liquid or nasal followed by a vowel, and he reports
that West Saxon simplified the environment further by dropping the
following-vowel condition entirely [@Barrack1975, p. 96]. The present law
retains the following-vowel condition for the light stratum: dropping it, as
Barrack's West Saxon formulation would, predicts syncope in the *cetel*
nominative. His neighbouring rule deleting a vowel after a liquid, which
derives *meolc* ‘milk’ from [meluk]{.recon} ‘milk’ [@Barrack1975, p. 96], is likewise
not adopted: West Saxon *meoloc* retains the vowel, and medial \emph{*u} next
to \emph{l} is in general kept far longer than \emph{*i} [@Luick1914, §336.2;
@RingeTaylor2014, p. 273].

In the preserved experiments on the former combined statement,
placement before i-umlaut makes PGmc [nátilōn]{.recon} ‘nettle’ yield [*nætle*]{.pred} rather than
expected OE *netle* ‘nettle’, and PGmc [spénnilō]{.recon} ‘spindle’ yields [*spenl*]{.pred} rather
than expected *spinl* ‘spindle’. Placed after preconsonantal degemination, PGmc
[spénnilō]{.recon} yields [*spinnl*]{.pred} rather than expected *spinl*. Those earlier experiments remain evidence for the former combined
statement. The spindle feeding relation now belongs to quantitative
[SC063 OEHighVowelApocope](#rule-OEHighVowelApocope), not to this light-only
component. The nettle mutation relation remains with
[SC066 OELAdjacentSyncope](#rule-OELAdjacentSyncope); no independent
chronology is invented for the intervening dental assimilation.

## Secondary high-vowel annotation decoding

This independently traced support operation decodes retained subordinate
high-vowel marks only after their phonological consumers have finished.
It is a computational identity, not an additional historical sound change.

### \CAPRRuleHeading{SC116. Technical secondary high-marker decoding}{OEHighStressDecode} {#rule-OEHighStressDecode}

```foma
define OEHighStressDecode Ctx([{*ì} -> {*i}, {*ù} -> {*u}, {*ỳ} -> {*y}]);
```

The decoder follows [SC066 OELAdjacentSyncope](#rule-OELAdjacentSyncope)
and precedes later weak-vowel lowering. Marked subordinate vowels are
protected from [SC065 OEMedialSyncope](#rule-OEMedialSyncope), early
weak-vowel unrounding at [SC115 OEHighLinkSyncope](#rule-OEHighLinkSyncope),
and the light-syllable deletion component before these marks are removed.
No historical date for obligatory loss of subordinate stress follows
from this serialization.

## Dental assimilation

### \CAPRRuleHeading{SC067. Dental assimilation in newly formed clusters}{OEDentalAssimilation} {#rule-OEDentalAssimilation}

```foma
define OEDentalAssimilation Ctx([
    {*θ} -> 0 || {*t} _
]);
```

Loss of \emph{*θ} after \emph{*t} resolves a dental cluster produced by syncope
[@HoggPhonology1992, p. 121; @RingeTaylor2014, pp. 279--296, §§6.7.5, 6.8.2].
No witness distinguishes its position: moving dental assimilation across every
tested neighbor leaves the outputs unchanged. I nevertheless place it after
syncope, which supplies its input, and before the more general cluster
simplification described in the handbooks. This order is phonologically
motivated, not established by a lexical contrast.

## Preconsonantal degemination

### \CAPRRuleHeading{SC068. Preconsonantal degemination before sonorants}{OEPreconsonantalDegemination} {#rule-OEPreconsonantalDegemination}

```foma
define OEPreconsonantalDegemination Ctx(OEPreconsonantalDegemTT
    .o. OEPreconsonantalDegemNN);
```

Preconsonantal \emph{*tt} and \emph{*nn} simplify only after syncope has
created a following sonorant cluster, as in *spinle* ‘spindle’
[@RingeTaylor2014, pp. 279--296, §§6.7.5, 6.8.2].

The historical change is a general one: Ringe and Taylor state simply that
geminates were degeminated next to another consonant [@RingeTaylor2014,
p. 296, §6.8.2]. Barrack describes the same territory twice over, once as a
degemination of long consonants after a vowel before another consonant, and
once as a late and general simplification of triple clusters in both
directions, which he orders after his syncope rules [@Barrack1975, pp. 115,
122]. The present law states the narrower slice of this process that the
witnesses attest: \emph{*tt} before a nasal in *botm* ‘bottom’ and \emph{*nn}
before \emph{l} in *spinle* ‘spindle’. The two clauses are segmental cases of
one change, not two historical developments, and no witness in the corpus
licenses the broader formulation.

The two witnesses reach the law by different routes. For *spinle* the geminate
cluster exists only because SC065 Medial high-vowel syncope has created it;
SC066 Light-syllable syncope before *l* does not delete this heavy-root vowel.
For *botm*
the cluster \emph{*ttm} is already present in the stem. Kroonen reconstructs
the word with an inherited geminate, [buttman-]{.recon} beside
[budman-]{.recon}, deriving OE *botm* directly from the geminated variant
[@Kroonen2013, p. 82]. Ringe and Taylor instead derive *botm* from
[buþm-]{.recon} with a later West Saxon development of \emph{þm} to \emph{tm},
while observing that the prehistory of this word cannot be recovered in detail
[@RingeTaylor2014, pp. 332, 354]. The derivation here follows the geminate
reconstruction; the alternative route is recorded as an open question of
reconstruction selection, not of the sound law itself.

Placed before SC065 Medial high-vowel syncope, the selected accusative
\emph{*spénnilǭ} ‘spindle’ yields [*spinnle*]{.pred} rather than expected OE
*spinle*. Syncope must therefore create the cluster before degemination
simplifies it. The earlier nominative comparison \emph{*spénnilō} gave
[*spinnl*]{.pred} against *spinl* under the former narrower syncope clauses;
that comparison does not establish a separate heavy-root *l*-adjacent law.
*Botm* does not order the pair, since its
cluster does not depend on syncope. Reordering degemination against any tested
later change leaves the witness unchanged, so no terminus ante quem is known.

## Early o-shortening

### Historical discussion

After the principal palatal and umlautal changes, unstressed vowels undergo
shortening, fronting, merger, and sometimes complete loss. Campbell describes
the early shortening of unaccented long vowels, while Hogg, Ringe and Taylor,
and Fulk relate it to apocope, syncope, and the later reductions
[@Campbell1959, p. 148, §355; @HoggPhonology1992, p. 121;
@RingeTaylor2014, pp. 298--314, §§6.8.3--6.9.3;
@Fulk2018, pp. 90--96, §§5.6--5.7].

Earlier displacement tests concerned the unrestricted nasal environment;
they are not current constraints on the restricted rule. The rules that follow,
especially [SC070 OEUnstressedFrontingEarly](#rule-OEUnstressedFrontingEarly)
and [SC072 OEUnstressedLongVowelShortening](#rule-OEUnstressedLongVowelShortening),
have more closely defined relations.

### \CAPRRuleHeading{SC069. Early shortening of unstressed \emph{*ō} before m and nonfinal n}{OEEarlyOShortening} {#rule-OEEarlyOShortening}

```foma
define OEEarlyOShortening Ctx([
    # Final *ōn survives to SC071/SC100, after unstressed fronting.
    # Adopted northern ending route: Ringe/Taylor 2014:164, scenario 3.
    {*ō} -> {*a} || EnglishStarVocalic OEAnyConsonant+ _
    [{*m} | {*n} ContextSegments]
]);
```

The rule shortens unstressed long \emph{*ō} before \emph{m}, and before
\emph{n} when another segment follows. Its product can undergo later
unstressed fronting. It does not shorten \emph{*ō} before word-final
\emph{n}; this is a phonological condition, not a declension restriction.

The distinction admits the regular northern ending history discussed by
Ringe and Taylor. In nominative plural \emph{*fláskōniz} and dative
singular \emph{*fláskōni}, early apocope exposes secondary final
\emph{*n}, protected by the earlier completion of
[SC023 PNWGmcNStemNLoss](#rule-PNWGmcNStemNLoss).
Restoration gives \emph{*flaskōn}; the long vowel survives this rule
and fronting, then
[SC071 OELateOShortening](#rule-OELateOShortening) and
[SC100 OEFinalUnstressedOLowering](#rule-OEFinalUnstressedOLowering)
give attested *flascan* 'flasks' and 'flask', respectively.
The [weak-paradigm discussion](#weak-n-paradigms-after-apocope)
sets out the adopted history and Hill's raising-and-redistribution
alternative [@RingeTaylor2014, pp. 163--164;
@Hill2010, pp. 433--443].

The older unrestricted rule, applied to a protected secondary nasal,
gave predicted [flascen]{.pred}. Earlier shortening before nasalization
and early unrounding also reproduced \emph{-an} in experiments, but are
not adopted. Likewise, the old broad displacement failures for
*nǣdre* 'adder', *eorþe* 'earth', *flasce* 'flask',
*heorte* 'heart' and *līne* 'line' measured that unrestricted rule,
not the final-n exemption now implemented. They establish no new
local boundary for the restricted rule.

## Early unstressed fronting

### Historical discussion

Campbell distinguishes the shortening of unaccented long vowels, while Hogg,
Ringe and Taylor, and Fulk place fronting and shortening within a later history
of syncope and final-vowel adjustment [@Campbell1959, p. 148, §355;
@HoggPhonology1992, p. 121; @RingeTaylor2014, pp. 298--314, §§6.8.3--6.9.3;
@Fulk2018, pp. 90--96, §§5.6--5.7]. Earlier unstressed fronting precedes later
o-shortening.

[SC070 OEUnstressedFrontingEarly](#rule-OEUnstressedFrontingEarly) has both an
earlier and a later lexical breakpoint.
[SC071 OELateOShortening](#rule-OELateOShortening) confirms their reciprocal
order, but no lexical evidence fixes its later boundary.

### \CAPRRuleHeading{SC070. Early fronting of unstressed \emph{*a}}{OEUnstressedFrontingEarly} {#rule-OEUnstressedFrontingEarly}

```foma
define OEUnstressedFrontingEarly FootCtx(OEUnstressedAFronting);
```

The rule fronts unstressed \emph{*a} to \emph{*æ} after the earlier shortening
has created a frontable vowel but before the later shortening of unstressed
\emph{*ō}. It produces endings such as OE \emph{-en} in *lungen* ‘lungs’.

If the rule is moved before [SC052 OEVelarPalatalization](#rule-OEVelarPalatalization), PGmc [lúnganjō]{.recon} ‘lungs’ yields [*lunġen*]{.pred} rather than expected OE *lungen* ‘lungs’. If the rule is delayed until after [SC071 OELateOShortening](#rule-OELateOShortening), PGmc [búrōθi]{.recon} ‘bears’ yields [*boreþ*]{.pred} rather than expected OE *boraþ* ‘bears’, and PGmc [mḗnōθz]{.recon} ‘month’ yields [*mōneþ*]{.pred} rather than expected *mōnaþ* ‘month’. The witness forms require [SC070 OEUnstressedFrontingEarly](#rule-OEUnstressedFrontingEarly) to follow [SC052 OEVelarPalatalization](#rule-OEVelarPalatalization) and precede [SC071 OELateOShortening](#rule-OELateOShortening).

The relation to [SC071 OELateOShortening](#rule-OELateOShortening) is local.
The earlier boundary at
[SC052 OEVelarPalatalization](#rule-OEVelarPalatalization) places fronting after
the older palatal developments.

Whether a weak plural reaches this rule with oral \emph{*a} or
nasalized \emph{*ą} depends on the earlier ending history. The
[weak-paradigm comparison](#weak-n-paradigms-after-apocope) explains
why a protected secondary nasal with the former unrestricted early
shortening gave predicted
[flascen]{.pred}, while experimental shortening-before-nasalization also gave
*flascan* 'flasks'. The adopted route instead retains long
\emph{*ō} through this rule and reaches \emph{-an} by late shortening
and lowering. The difference tests the source of the vowel presented
to fronting; it does not justify conditioning the
sound law by declension [@RingeTaylor2014, pp. 163--164;
@Fulk2018, pp. 171--172, §§7.32--7.33].

## Late o-shortening

### SC071. Later shortening of unstressed \emph{*ō} (`OELateOShortening`) {#rule-OELateOShortening}

The following rule handles the later shortening stage.

```foma
define OELateOShortening Ctx([
    {*ō} -> {*o} || EnglishStarVocalic OEAnyConsonant+ _ OEAnyConsonant*
]);
```

The rule shortens the remaining unstressed long \emph{*ō} after fronting
and after loss of short unstressed vowels. The resulting \emph{*o} is an
intermediate, distinct from the later lowering in
[SC040 OEMedUnstressedULowering](#rule-OEMedUnstressedULowering).
[SC099 OEMedUnstressedORaising](#rule-OEMedUnstressedORaising) gives
\emph{*u} medially; [SC100 OEFinalUnstressedOLowering](#rule-OEFinalUnstressedOLowering)
gives \emph{*a} finally. Shortening straight to \emph{*a} would therefore
give the wrong medial vowel in *wundode* 'wounded'
[@StauslandJohnsen2015, pp. 21, 28--31; @Campbell1959, pp. 148--149, §355].

The adopted weak-noun history supplies another final-syllable witness:
nominative plural \emph{*fláskōniz} and dative singular
\emph{*fláskōni} both reach \emph{*flaskōn}, with restored root
\emph{a} and a secondary nasal. Their ending escapes early shortening
and fronting; this rule gives \emph{*flaskon}, and
[SC100 OEFinalUnstressedOLowering](#rule-OEFinalUnstressedOLowering)
gives attested *flascan* 'flasks' and 'flask'. The
[weak-paradigm discussion](#weak-n-paradigms-after-apocope) distinguishes
this adopted noun-ending history from the independently tested
verb mechanism and Hill's raising-and-redistribution alternative.

Moving the rule before [SC070 OEUnstressedFrontingEarly](#rule-OEUnstressedFrontingEarly) makes PGmc [búrōθi]{.recon} ‘bears’ yield [*boreþ*]{.pred} rather than expected OE *boraþ* 'bears'. The contrast requires [SC071 OELateOShortening](#rule-OELateOShortening) to follow [SC070 OEUnstressedFrontingEarly](#rule-OEUnstressedFrontingEarly).

## Medial raising of shortened unstressed o

### \CAPRRuleHeading{SC099. Medial raising of shortened unstressed \emph{*o}}{OEMedUnstressedORaising} {#rule-OEMedUnstressedORaising}

```foma
define OEMedUnstressedORaising Ctx([
    {*o} -> {*u} || EnglishStarVocalic OEAnyConsonant+ _
        OEAnyConsonant* EnglishStarVocalic
]);
```

After [SC071 OELateOShortening](#rule-OELateOShortening), the shortened vowel gives \emph{u} in an unstressed medial
syllable. The rule encodes Stausland Johnsen's statistically supported account
of West Saxon ō-verb pasts, not a general rule for inherited short \emph{*o}
or for nominal morphology [@StauslandJohnsen2015, pp. 28--31, 36]. His
diagnostic derivation is PGmc [wúndōdē]{.recon} ‘wounded’ > [wundode]{.pred}
> OE [wundude]{.iv lang=oe sort=wundude role=evidence_form} ‘wounded’ [@StauslandJohnsen2015, pp. 28--29].

## Final lowering of shortened unstressed o

### \CAPRRuleHeading{SC100. Final lowering of shortened unstressed \emph{*o}}{OEFinalUnstressedOLowering} {#rule-OEFinalUnstressedOLowering}

```foma
define OEFinalUnstressedOLowering Ctx([
    {*o} -> {*a} || EnglishStarVocalic OEAnyConsonant+ _ OEAnyConsonant* .#.
]);
```

In a final syllable the same shortened vowel gives \emph{a}. Thus the existing
month control continues PGmc [mḗnōθz]{.recon} ‘month’ through shortened
\emph{*o} to OE [mōnaþ]{.iv lang=oe sort=monath role=evidence_form} ‘month’, while [wúndōdē]{.recon} ‘wounded’ takes
[SC099 OEMedUnstressedORaising](#rule-OEMedUnstressedORaising)
instead. The medial/final contrast and its chronology after long-vowel
shortening are Stausland Johnsen's analysis [@StauslandJohnsen2015,
pp. 28--31].

In the adopted weak-noun history, newly final \emph{*-ōn} also reaches
this late route. Nominative plural \emph{*fláskōniz} and dative
singular \emph{*fláskōni} share \emph{*flaskōn > *flaskon > *flaskan},
giving attested *flascan* 'flasks' and 'flask'. The long vowel has
survived early shortening and fronting; this rule supplies only the
last lowering, not the earlier nasal survival or root restoration.
The inherited singular still gives predicted [flæsċe]{.pred},
not attested *flasce* 'flask'; its root-vowel problem is separate.

## Unstressed long-vowel shortening

### Historical discussion

Campbell describes the shortening of unaccented long vowels, and Ringe and
Taylor place the later component among the last prehistoric Old English changes before the
merger of unstressed \emph{*æ} with \emph{*e}
[@Campbell1959, p. 148, §355; @HoggPhonology1992, p. 121;
@RingeTaylor2014, pp. 298--314, §§6.8.3--6.9.3;
@Fulk2018, pp. 90--96, §§5.6--5.7].

[SC072 OEUnstressedLongVowelShortening](#rule-OEUnstressedLongVowelShortening)
and [SC073 OEUnstressedAEMerger](#rule-OEUnstressedAEMerger) have a reciprocal
ordering relation. [SC064 NWGmcInStemNLoss](#rule-NWGmcInStemNLoss) supplies
the earlier boundary of shortening, and [SC085 OEHLoss](#rule-OEHLoss) the
later boundary of the merger.

### \CAPRRuleHeading{SC072. Shortening of unstressed long vowels}{OEUnstressedLongVowelShortening} {#rule-OEUnstressedLongVowelShortening}

Read the four operations in order. The middle two guard against matching a long monophthong spelling inside a marked diphthong. The last states four exact correspondences under one preceding nucleus and consonant run. It does not include plain long o.

```foma
define OEShortenLongA [{*ā} -> {*a} || EnglishStarVocalic OEAnyConsonant+ _];
```

```foma
define OEShortenLongE [
    {*ē} -> {*e} || EnglishStarVocalic OEAnyConsonant+ _ [[? - [a | o]] | .#.]
];
```

```foma
define OEShortenLongI [
    {*ī} -> {*i} || EnglishStarVocalic OEAnyConsonant+ _ [[? - [e | o]] | .#.]
];
```

```foma
define OEShortenWithoutOffglideGuard [
    {*ū} -> {*u}, {*ǣ} -> {*æ}, {*ǭ} -> {*æ}, {*ô} -> {*a}
        || EnglishStarVocalic OEAnyConsonant+ _
];
```

```foma
define OEUnstressedLongVowelShortening FootCtx(
    OEShortenLongA .o. OEShortenLongE .o. OEShortenLongI .o. OEShortenWithoutOffglideGuard
);
```

An earlier medial component is separately realized in
[SC117 OEMedLongShort](#rule-OEMedLongShort), before
[SC063 OEHighVowelApocope](#rule-OEHighVowelApocope).
Goering's contrast between final \emph{*nētīn} and medially shortened
inflected forms requires that distinction
[@Goering2016, pp. 186--188; @Goering2023, pp. 67--68].
The rule below shortens the remaining unstressed long vowels before weak final
syllables reach their later forms. A small group of lexical witnesses fixes its
chronology.

The long high-front monophthong clause does not shorten the first
element of \emph{*īe} or \emph{*īo} in isolation. Its offglide check
enforces that distinction in the transcription; an offglide is not
a following syllable. Early \emph{*īo} from
[SC032 OEDiphthongLeveling](#rule-OEDiphthongLeveling)
therefore remains available to the later merger. This does not
establish a separate historical rule for unstressed diphthongs
[@RingeTaylor2014, pp. 170--175, 338--339].

If the rule is moved before [SC064 NWGmcInStemNLoss](#rule-NWGmcInStemNLoss), PGmc [fúrxtīnaz]{.recon} ‘fright’ yields [*fyrhten*]{.pred} rather than expected OE *fyrhte* ‘fright’. If the rule is delayed until after [SC073 OEUnstressedAEMerger](#rule-OEUnstressedAEMerger), PGmc [nḗdrōn]{.recon} ‘adder’ yields [*nǣdræ*]{.pred} rather than expected OE *nǣdre* ‘adder’, and PGmc [fádēr]{.recon} ‘father’ yields [*fædær*]{.pred} rather than expected *fæder* ‘father’. These outputs require [SC072 OEUnstressedLongVowelShortening](#rule-OEUnstressedLongVowelShortening) to follow [SC064 NWGmcInStemNLoss](#rule-NWGmcInStemNLoss) and precede [SC073 OEUnstressedAEMerger](#rule-OEUnstressedAEMerger).

The late component therefore follows the earlier weak-tail preparation and
immediately precedes the merger. The old fright displacement records loss
of the long-i environment in the executable; it does not independently
date the early final-n law to this late corridor.

## Unstressed ae-merger

### SC073. Merger of unstressed \emph{*æ} with \emph{*e} (`OEUnstressedAEMerger`) {#rule-OEUnstressedAEMerger}

The following rule handles the merger stage.

```foma
define OEMergeMedialAEWithE [
    {*æ} -> {*e} || EnglishStarVocalic OEAnyConsonant+ _
];
```

```foma
define OEUnstressedAEMerger SentenceCtx([
    [{*æ} -> {*e} || .#. {*ᶠ} OEAnyConsonant* _]
    .o. FootCtx(OEMergeMedialAEWithE)
]);
```

The rule merges unstressed \emph{*æ} with \emph{*e} after shortening has
produced the weak final vowels, yielding the ordinary OE \emph{-e} spellings.

Pretonic vowels also participate. A positively identified weak initial
syllable is eligible without the preceding-vowel condition appropriate
to post-tonic endings. The superscript `*ᶠ` records this prosodic
information, not a segment or a grammatical prefix. Stressed roots are
not thereby included in the merger. Later lowering of pretonic
\emph{*i}, including the early *gi-* of *gistīga* 'climb into/onto',
belongs to [SC076 OEPrefixIReduction](#rule-OEPrefixIReduction);
Hogg places it marginally after the earlier merger
[@Campbell1959, pp. 153--155, §§369--370;
@HoggGrammar1992, §§6.50--6.54 (held 2011 reprint, pp. 237--239);
@RingeTaylor2014, pp. 334--335].

The earlier displacement tests expose implementation dependencies. If the rule is moved before [SC072 OEUnstressedLongVowelShortening](#rule-OEUnstressedLongVowelShortening), PGmc [nḗdrōn]{.recon} ‘adder’ yields [*nǣdræ*]{.pred} rather than expected OE *nǣdre* 'adder', and PGmc [fádēr]{.recon} ‘father’ yields [*fædær*]{.pred} rather than expected *fæder* 'father'. That experiment requires shortening before merger in its tested implementation; it is not newly remeasured here.

The toe boundary has also been rechecked on the
[reviewed final-nasal candidate](https://github.com/nh36/caprWIP/commit/4b232d22ad3d55ecf0eb2111b736dcf4349a4bde).
Its unperturbed derivation has a palatal fricative and unstressed
\emph{æ}, then merger supplies \emph{e} before loss creates hiatus.
Contraction yields OE *tā* 'toe'. Two separately executed displacements,
moving [SC085 OEHLoss](#rule-OEHLoss) before merger and moving merger after
loss, both instead leave \emph{ā + æ}: the merger's consonantal context is
gone, and contraction does not resolve that sequence. Both yield
[*tāæ*]{.pred} rather than *tā* 'toe'. This reproduces the endpoint in the
[earlier merger-displacement record](https://github.com/nh36/caprWIP/commit/25ca025f5b065671092fc8c7a4107611588cdcf9),
but now with the candidate's actual intermediate forms. It remains a
computational boundary observation, not independently demonstrated
historical merger-before-loss chronology.

Clay makes the distinction important. Corpus 207 *thoae* 'clay', beside
Épinal 3 *thohae* 'clay', is read as hiatus *thōæ* 'clay' beside
h-bearing *thōhæ* 'clay' [@Sweet1885, pp. 36, 41;
@RingeTaylor2014, p. 314, §6.9.3].
If written \emph{ae} preserves distinct unstressed \emph{æ}, this form
instead places loss before merger. If the spelling does not distinguish
\emph{æ} from \emph{e} here, it cannot decide their relative order.
The spelling question remains open: the current stage trial has
\emph{e}, not \emph{æ}, in hiatus, and its successful contraction is
not a philological argument for identifying the two.
The parallel account under [SC085 OEHLoss](#rule-OEHLoss) keeps this
conditional historical interpretation separate from the toe displacement.

## Medial weak front-vowel quality changes

### Historical discussion

Hogg and Ringe and Taylor treat the late weakening and merger of unstressed
vowels as a continuing history [@HoggPhonology1992, p. 121;
@RingeTaylor2014, pp. 327--332, §§6.9.5--6.9.6].
[SC074 OEMedUnstressedILowering1](#rule-OEMedUnstressedILowering1) lowers
medial unstressed \emph{i}; [SC075 OEMedUnstressedILowering](#rule-OEMedUnstressedILowering)
preserves \emph{i} before \emph{*ng} in words of the *sċilling* ‘shilling’
type.

Two stages must be distinguished. Mutation-produced weak \emph{*y}
unrounds to \emph{*i}; retained \emph{*i} later lowers to \emph{*e}.
Hogg dates the unrounding to a very early prehistoric stage and gives
\emph{*gaduling > gædeling}, with root mutation transmitted through the
weak vowel. Initial-root \emph{*y} and still marked subordinate
\emph{*ỳ} are not weak-vowel applications
[@HoggGrammar2011, p. 219, §6.10 and note 1].

Épinal–Erfurt *scytil* 'balance beam', glossing Latin *momentum*, retains
medial unstressed *i*; Corpus *scytel* 'balance beam' has *e*
[@Pheifer1974, pp. 34, 101, item 632; @Sweet1885, p. 79, Corpus 1325;
@Christiansen2018, p. 583, note 3, and pp. 599--600, note 52].
After ending loss and the appropriate earlier changes, inherited
\emph{*skútilaz} retains its *i* in final closed \emph{*-til}:
[SC066 OELAdjacentSyncope](#rule-OELAdjacentSyncope) does not delete
that vowel. It subsequently lowers to *e* under
[SC074 OEMedUnstressedILowering1](#rule-OEMedUnstressedILowering1),
giving normalized *sċytel* 'dart; balance beam'.
Pheifer's discussion already recognizes both retained *i* and *e*
spellings in the early glossaries and variation attributable to their
common exemplar [@Pheifer1974, p. lxxv, §63]. The contrast illustrates
retained and lowered vowel qualities, not a precisely dated interval
between surviving manuscripts; their exemplars need not have the same
dates or orthographic histories. Nor does the Corpus form by itself
establish a specifically West Saxon reflex. This medial *i/e* evidence
is separate from Christiansen's etymological argument about stressed
root *y* against an alleged connection with the *scit-* 'excrement'
family [@Christiansen2018, pp. 593--598].

The unrounding component is computed after general high-vowel syncope
and before the later light pre-\emph{*l} loss. It is separate from both
deletion and later lowering. Unrounding preserves vowel height and
commutes with the bounded general high-vowel deletion; this adjacency
does not prove an unrounding-after-syncope chronology. With the
source-supported \emph{d/l} retention condition, *gædeling* 'companion'
also survives on either side of the light pre-\emph{*l} component.
That particular result does not establish universal commutation.

The early component is printed at its actual executable location under
[SC115 OEHighLinkSyncope](#rule-OEHighLinkSyncope), a support component
of this vowel-quality history, not a second historical syncope law.
The separate technical decoder runs after the light pre-\emph{*l}
component and before ordinary lowering. It does not turn protected
subordinate \emph{*ỳ} into an application of weak unrounding.

General lowering precedes the restricted restoration before \emph{*ng}. The
evidence is narrower than that for
[SC072 OEUnstressedLongVowelShortening](#rule-OEUnstressedLongVowelShortening)
and [SC073 OEUnstressedAEMerger](#rule-OEUnstressedAEMerger).

### \CAPRRuleHeading{SC074. First medial unstressed-\emph{i} lowering}{OEMedUnstressedILowering1} {#rule-OEMedUnstressedILowering1}

The named operation lowers short medial i; the legacy stage name is retained for cross-references.

```foma
define OELowerUnstressedMedialI FootCtx([
    {*i} -> {*e} || EnglishStarVocalic OEAnyConsonant+ _
]);
```

```foma
define OEMedUnstressedILowering1 OELowerUnstressedMedialI;
```

The rule lowers medial unstressed \emph{*i} to \emph{*e} after a preceding
vocalic syllable. The resulting \emph{e}-outcome is reversed before
\emph{*ng}.

If the rule is moved before [SC072 OEUnstressedLongVowelShortening](#rule-OEUnstressedLongVowelShortening), PGmc [fúrxtīnaz]{.recon} ‘fright’ yields [*fyrhti*]{.pred} rather than expected OE *fyrhte* ‘fright’. If it is delayed until after [SC075 OEMedUnstressedILowering](#rule-OEMedUnstressedILowering), PGmc [skíllingaz]{.recon} ‘shilling’ yields [*sċilleng*]{.pred} rather than expected *sċilling* ‘shilling’. The derivations require [SC074 OEMedUnstressedILowering1](#rule-OEMedUnstressedILowering1) to follow [SC072 OEUnstressedLongVowelShortening](#rule-OEUnstressedLongVowelShortening) and precede [SC075 OEMedUnstressedILowering](#rule-OEMedUnstressedILowering).

The evidence is narrow on each side. The rule follows unstressed long-vowel
shortening and precedes the more specific \emph{*ng} preservation.

## Preservation of i before ng

### \CAPRRuleHeading{SC075. Preservation of medial unstressed \emph{*i} before \emph{*ng}}{OEMedUnstressedILowering} {#rule-OEMedUnstressedILowering}

The following rule reverses the lowering before \emph{*ng}.

Here the operation raises e to i before ng. The legacy stage name is retained for cross-references; it does not describe the direction of the mapping.

```foma
define OERaiseEBeforeNg Ctx([
    {*e} -> {*i} || _ {*n} {*g}
]);
```

```foma
define OEMedUnstressedILowering OERaiseEBeforeNg;
```

The rule restores \emph{*i} before \emph{*ng}, preventing the broader lowering from producing the wrong medial vowel in forms such as *sċilling* ‘shilling’.

Moving the rule before [SC074 OEMedUnstressedILowering1](#rule-OEMedUnstressedILowering1) makes PGmc [skíllingaz]{.recon} ‘shilling’ yield [*sċilleng*]{.pred} rather than expected OE *sċilling* 'shilling'. On this evidence, I take [SC075 OEMedUnstressedILowering](#rule-OEMedUnstressedILowering) to follow [SC074 OEMedUnstressedILowering1](#rule-OEMedUnstressedILowering1). Moving it later within the tested range creates no equally sharp failure.

## Medial unstressed-u lowering

### \CAPRRuleHeading{SC040. Lowering of medial unstressed \emph{*u}}{OEMedUnstressedULowering} {#rule-OEMedUnstressedULowering}

The unit marker `ᵇ` is temporary. `MarkMedialUnits` first inserts it
before a recognized nucleus onset spelling, then moves it leftward
across onset clusters and single consonants in a fixed order. It does
not change any segment or reconstruct lexical stress.

```foma
define MedialOtherNucleus [EnglishStarVocalic - EnglishStarShortNucleus];
```

```foma
define MedialMarkedLight [{ᵇ} OEAnyConsonant* EnglishStarShortNucleus];
```

```foma
define MedialMarkedHeavy [
    {ᵇ} OEAnyConsonant*
    [MedialOtherNucleus OEAnyConsonant* | EnglishStarShortNucleus OEAnyConsonant+]
];
```

```foma
define MedialMarkedUnit [MedialMarkedLight | MedialMarkedHeavy];
```

```foma
define MedialInitialFoot [
    MedialMarkedHeavy [0 | MedialMarkedLight] | MedialMarkedLight MedialMarkedUnit
];
```

```foma
define MedialFollowingFoot [MedialMarkedHeavy [0 | MedialMarkedLight] | MedialMarkedLight];
```

The heavy test admits a recognized vocalic string outside the short
nucleus inventory, or a short nucleus closed by at least one consonant.
It is a test on the marked representation, not a claim that everything
in the complement is inherently long. An initial light unit must group
with another unit, while a later light unit may stand alone. A positively
marked pretonic span is outside the initial-foot calculation.

```foma
define MedialPretonicSpan [{*ᶠ} {ᵇ} OEAnyConsonant* EnglishStarVocalic OEAnyConsonant* | 0];
```

After the initial and intervening groups, a short vowel followed by
one or more consonants and another unit marker receives a temporary grave.

```foma
define MarkClosedMedialHeads [
    {*a} -> {*à}, {*e} -> {*è}, {*i} -> {*ì}, {*o} -> {*ò}, {*u} -> {*ù}
        || .#. MedialPretonicSpan OEAnyConsonant* MedialInitialFoot
            MedialFollowingFoot* {ᵇ} OEAnyConsonant* _ OEAnyConsonant+ {ᵇ}
];
```

```foma
define ClearMedialUnitMarkers [{ᵇ} -> 0];
```

```foma
define OEMarkMedialProminence SentenceCtx([
    MarkMedialUnits .o. MarkClosedMedialHeads .o. ClearMedialUnitMarkers
]);
```

```foma
define OELowerUnmarkedMedialU FootCtx([
    {*u} -> {*o} || [EnglishStarVocalic - [{*u}|{*ū}|{*ú}|{*ù}]]
        OEAnyConsonant+ _ [OEAnyConsonant - {*m}]
]);
```

```foma
define OEClearMedialProminence Ctx([
    {*à}->{*a}, {*è}->{*e}, {*ì}->{*i}, {*ò}->{*o}, {*ù}->{*u}
]);
```

```foma
define OEMedUnstressedULowering [
    OEMarkMedialProminence .o. OELowerUnmarkedMedialU .o. OEClearMedialProminence
];
```

Medial unstressed \emph{*u} lowers to \emph{*o} in the later Old
English period, while accented \emph{*u} preserves the following unstressed
vowel [@Campbell1959, pp. 155--156, §373]. This lowering follows the earlier shortening
and resolution of unstressed long vowels, rather than preceding that
history. The eighth-century unstressed back-vowel system and its later
development distinguish the two periods
[@StauslandJohnsen2015, pp. 21--22, 28--31].

The inherited ordering evidence from *wuduwe* 'widow' remains relevant:
delaying
[SC039 OEWICombinativeUUmlaut](#rule-OEWICombinativeUUmlaut) until after lowering yields
[*wudowe*]{.pred} rather than the expected form. In the adopted sequence,
*wuduwe* retains its medial vowel after accented \emph{*u}, whereas
*weorold* 'world' undergoes lowering.

#### Medial prominence and the initial foot

The retained \emph{u} of *eorþcunde* 'earthly' is not an exemption
for a suffix or an inflection. Its heavy first syllable is followed
by a nonfinal heavy syllable which can head a medial foot. In contrast,
an initial light syllable is accommodated with a following syllable,
including a heavy one, in the initial foot. These distinct configurations
are supported by the quantity-sensitive analyses of
McCully and Hogg and Goering
[@McCullyHogg1990, pp. 323--333, especially pp. 330--333;
@Goering2023, pp. 79--84, §§4.5.1.1--4.5.2].

The relevant short diphthong \emph{*éo} counts as one short nucleus,
not as two separate vowels. In the inflected control
\emph{*wéoruldes}, syllabification gives light \emph{*weo}, heavy
\emph{*rul} and final \emph{*des}. The first two belong to the
initial light–heavy foot; the medial \emph{u} is not a separate
head and lowers. The shorter selected *weorold* has the same initial
accommodation. In *eorþ.cun.de*, the initial \emph{*eorþ} is heavy
and the subsequent nonfinal \emph{*cun} is independently heavy:
its \emph{u} is protected. The genitive control *eorþcundes* has
the same contrast. This explanation depends on the phonological
representation at lowering, not on the spelling of a comparative
citation form.

The independent comparisons *æþelingas* 'princes' versus *cyningas*
'kings', and *rīdende* 'riding' versus *wesende* 'being', test
initial-foot accommodation with different vowel classes. Inflected
*godcundne* 'divine' and *godcundre* 'divine' supply medial retention
comparisons, not permission to exempt the whole formation
[@McCullyHogg1990, pp. 330--333; @HoggGrammar2011, pp. 49--50,
§2.89]. Final uninflected *godcund* remains outside this nonfinal
medial-foot computation; the complete paradigm is not thereby derived.

#### Temporary computation, not another inherited-accent loss

The implementation syllabifies the current string, accommodates the
initial foot and marks eligible later closed short-vowel heads.
It uses the existing short-vowel and short-diphthong inventories.
Temporary graves on \emph{a e i o u} distinguish computed prominence
from the inherited compound accent, already removed by
inherited secondary-accent deletion.
They are decoded immediately after this lowering. The existing
pretonic-prefix representation is accommodated without inserting a
new initial boundary or relocating inherited accent deletion.

Segmental conditioning is retained: the preceding \emph{u}-class
nuclei and following \emph{m} block lowering, with the same consonant
classes. A temporarily marked \emph{ù} also belongs to that preceding
exclusion; changing its technical marking must not make it license
lowering of a subsequent \emph{u}. This is preservation of the original
condition, not a new harmony law.

Hogg cautions against using “tertiary stress” merely to rename a desired
retention, and distinguishes labial-nasal preservation from ordinary
\emph{-un > -on} [@Hogg1996, pp. 8--11, especially p. 11 n. 7;
@HoggGrammar2011, pp. 239--241, §§6.55--6.58]. The computation consequently
uses weight and domain rather than lexical identity or a blanket
dental-nasal exception. Nor does metrical prominence by itself certify
speech-stress history [@MinkovaZhou2023, pp. 86--90]. This is a bounded
prosodic projection for the present sound law, not a complete cyclic
Old English stress grammar.

#### Existing chronological distinctions

*Reġnboga* 'rainbow' is not a further live example: its second-root
\emph{o} arose while subordinate stress was still represented, under
[SC017 PNWGmcULowering](#rule-PNWGmcULowering).
Its linking-vowel history therefore does not require secondary-accent
loss before the present late lowering.

The reciprocal early-lowering experiment is no longer equivalent: the
intervening vowel-resolution history restores medial \emph{*u}, so that
movement does not now produce the same *widow* failure.

The formerly reported *ġeoguþ* 'youth' boundary does not establish that
lowering preceded
[SC072 OEUnstressedLongVowelShortening](#rule-OEUnstressedLongVowelShortening).
That experiment inserted a front glide vowel early in the derivation;
delayed lowering then encountered an altered preceding nucleus and
produced [ġeogoþ]{.pred}. With the adopted late
[SC016 OEWsPalatalGlide](#rule-OEWsPalatalGlide) spelling, the root retains
phonological \emph{*u} through lowering and preserves the medial vowel.
Moving lowering across shortening in this current architecture leaves
*ġeoguþ* unchanged. The spelling evidence is therefore not an independent
date for the lowering; the later placement rests on the historical
vowel chronology, not a reversal of that obsolete experiment.

## Pretonic i-lowering

### Historical discussion

Late weak-tail reduction affects unstressed prefixes as well as inflectional
endings and medial vowels. Fulk's discussion of prefix vowels accounts for OE
\emph{*be-} and \emph{*ne-} [@Fulk2018, p. 97, §5.7]. Hogg explicitly includes *be-* and *ge-* in the lowering of unstressed
\emph{*i}, marginally later than the earlier front-vowel merger. Ringe and
Taylor supply early *gistīga* 'climb into/onto' beside later *gestīga*
'climb into/onto', and place *bi-* and *ni* alongside this development
[@HoggGrammar1992, §§6.50--6.54 (held 2011 reprint, pp. 237--239);
@RingeTaylor2014, pp. 334--335].

The limited relative chronology follows the handbook reconstruction,
not the older proxy's displacement results or a simple count of
manuscript spellings. Pheifer reports Épinal *gi-/ge-* as 40/13 and
Erfurt as 31/34; both related witnesses already mix the spellings.
Their different denominators and transmitted linguistic layers do not
independently date a universal merger. The Durham Ritual still writes
*gi-* in the tenth century. Different varieties, possible raised
allophony and transmitted orthography must be distinguished from
successive reconstructed vowels; the accentual status of contested
*ġeatwe* 'equipment' cannot supply a secure prefix-specific date either
[@Pheifer1974, p. lxxv, §63; @Toller1921, p. 284;
@Stevenson1840, p. 7; @HoggGrammar2011, pp. 238--239, §§6.53--6.54;
@Quinlin1991, pp. 155--156].

### SC076. Pretonic i-lowering (`OEPrefixIReduction`) {#rule-OEPrefixIReduction}

```foma
define OEPrefixIReduction SentenceCtx([
    [{*i} -> {*e} || .#. {*ᶠ} OEAnyConsonant* _]
]);
```

The rule lowers short \emph{*i} in a positively identified weak pretonic
syllable, not specifically in morphemes beginning with a particular
consonant. Thus the same conditioning treats inherited weak \emph{*bi-}
and the raised vowel in \emph{*gi-}; stressed roots remain outside its
domain. The superscript `*ᶠ` is a nonsegmental prosodic annotation,
retained for pretonic protection at
[SC085 OEHLoss](#rule-OEHLoss) and removed after that operation.
The rule therefore produces
\emph{*e} directly, not a protected intermediate breve-e.

This bounded implementation requires a following headed syllable.
The separately unstressed negative particle *ni* 'not' > *ne* 'not'
supports the wider history of weak-vowel lowering, but is not made into
a newly encoded selected input or a claim that the present pretonic
condition covers every weak particle
[@RingeTaylor2014, p. 335].

The earlier displacement experiment found no final-output boundary for
the old consonant-identity proxy. That negative result is not a test of
the reformulated prosodic rule and does not date it. The relative placement
after the earlier merger follows the handbook account; its precise
interval remains approximate.

## Weak-tail reduction

### Historical discussion

Campbell, Hogg, Ringe and Taylor, and Fulk describe a late history in which
apocope, shortening, contraction, and further weak-tail reductions reshape
final syllables [@Campbell1959, p. 148, §355; @HoggPhonology1992, p. 121;
@RingeTaylor2014, pp. 298--314, §§6.8.3--6.9.3;
@Fulk2018, pp. 90--91, §5.6]. Lexical failures place the remaining weak-tail
reduction after unstressed fronting and before contraction.

### \CAPRRuleHeading{SC078. Reduction of remaining weak-tail vowels}{OEWeakTailReduction} {#rule-OEWeakTailReduction}

```foma
define OEDenasalizeABeforeNasal [{*ą} -> {*a} || _ EnglishStarNasal];
```

```foma
define OEBackRoundedNasalA [{*ą} -> {*ɔ̆}];
```

```foma
define OEWeakTailReduction OEDenasalizeABeforeNasal .o. OEBackRoundedNasalA;
```

The rule reduces the remaining weak-tail vowels, preventing a broad class of
\emph{-en} and extra-vowel outcomes.

I place the change after [SC070 OEUnstressedFrontingEarly](#rule-OEUnstressedFrontingEarly)
and before [SC086 OEContraction](#rule-OEContraction). Moving it before
[SC070 OEUnstressedFrontingEarly](#rule-OEUnstressedFrontingEarly), PGmc
[bákaną]{.recon} ‘bake’ yields [*bacen*]{.pred} rather than expected OE *bacan* ‘bake’, and PGmc
[bíndaną]{.recon} ‘bind’ yields [*binden*]{.pred} rather than expected *bindan* ‘bind’, alongside
a much wider set of comparable \emph{-en} failures. If the rule is delayed until
after [SC086 OEContraction](#rule-OEContraction), PGmc [fléuxaną]{.recon} ‘flee’ yields
[*flēoan*]{.pred} rather than expected OE *flēon* ‘flee’, and PGmc [sláxaną]{.recon} ‘slay’
yields [*sleaan*]{.pred} rather than expected *slēan* ‘slay’.

The earlier boundary spans a wide interval and does not establish a close
neighboring relation. The later boundary is narrower:
[SC078 OEWeakTailReduction](#rule-OEWeakTailReduction) precedes
[SC086 OEContraction](#rule-OEContraction).

## J-loss after heavy syllables

### Historical discussion

Brunner discusses loss before a vocalic ending after consonants other
than \emph{r}. He distinguishes inherited \emph{j} after West Germanic
gemination from the corresponding \emph{i} after a long nucleus
[@SieversBrunner1965, pp. 145--146, §177.3]. If the ending had already
fallen, the now-final \emph{i} was subject to final-vowel loss rather
than medial syncope. Campbell likewise distinguishes loss of the
consonantal glide after gemination from syncope of syllabic \emph{i}
[@Campbell1959, p. 164, §398.4].

### SC079. Loss of \emph{*j} after heavy syllables (`OEJLossAfterHeavy`) {#rule-OEJLossAfterHeavy}

```foma
define OEJLossAfterHeavy [
    {*j} -> 0 || [EnglishStarConsonantNoR | EnglishPalatalConsonant] _
];
```

The executable operation tests the consonant immediately before
\emph{*j}. It excludes \emph{*r} there, not earlier in a cluster.
In the earlier formalization the first nucleus was optional, so any
occurrence licensed by either weight branch already met the shorter
consonantal test. Making that test explicit preserves the operation;
it does not assert that every environment admitted by it is
historically heavy. Nor does the rule itself require a following
vocalic ending. In the derivation of *lungen* ‘lungs’, for example,
[SC063 OEHighVowelApocope](#rule-OEHighVowelApocope) removes the
following vowel first. Glide loss then exposes the final geminate
to [SC080 OEFinalGeminateSimplification](#rule-OEFinalGeminateSimplification).
The resulting order describes how this derivation works in the
model, not a demonstration that historical loss generally followed
apocope. A weight-sensitive trial retained the selected Old English
results but changed other predictions; requiring a following vowel
at this position changed selected results as well. Neither trial is
part of the maintained model.

If the rule is moved before [SC055 OEIUmlaut](#rule-OEIUmlaut), PGmc [galáubijaną]{.recon} ‘believe’ yields [*ġelēafan*]{.pred} rather than expected OE *ġelīefan* ‘believe’, PGmc [báugijaną]{.recon} ‘bow’ yields [*bēaġan*]{.pred} rather than expected *bīeġan* ‘bow’, and PGmc [fúlgijaną]{.recon} ‘follow’ yields [*fulġan*]{.pred} rather than expected *fylġan* ‘follow’. If it is delayed until after [SC080 OEFinalGeminateSimplification](#rule-OEFinalGeminateSimplification), PGmc [lúnganjō]{.recon} ‘lungs’ yields [*lungenn*]{.pred} rather than expected OE *lungen* ‘lungs’.

These trials establish a broad earlier bound for the present proxy
and a local later bound in the nasal example. They do not establish
where an operation that distinguishes inherited \emph{i} and \emph{j}
should be placed.

## Final geminate simplification

### \CAPRRuleHeading{SC080. Simplification of final geminates}{OEFinalGeminateSimplification} {#rule-OEFinalGeminateSimplification}

The following rule handles the final simplification directly.

```foma
define OEFinalGeminateSimplification [
    {*n} -> 0 || {*n} _ .#.
];
```

The rule removes the extra final nasal in forms where the preceding derivation has already created a final geminate.

Moving the rule before [SC079 OEJLossAfterHeavy](#rule-OEJLossAfterHeavy) makes PGmc [lúnganjō]{.recon} ‘lungs’ yield [*lungenn*]{.pred} rather than expected OE *lungen* 'lungs'. These failures require [SC080 OEFinalGeminateSimplification](#rule-OEFinalGeminateSimplification) to follow [SC079 OEJLossAfterHeavy](#rule-OEJLossAfterHeavy). Moving it later within the tested range before [SC087 OERMetathesis](#rule-OERMetathesis) creates no new failure.

## J-strengthening after front diphthongs

### Historical discussion

[SC081 OEJStrengtheningAfterFrontDiphthong](#rule-OEJStrengtheningAfterFrontDiphthong)
preserves a consonantal outcome after front diphthongs.
[SC082 OEIntervocalicJVocalization](#rule-OEIntervocalicJVocalization) then
normalizes part of the inherited intervocalic \emph{*j} domain, and
[SC083 OEUnstressedEIContraction](#rule-OEUnstressedEIContraction) removes the
resulting \emph{ei}-like sequence in weak verbal endings.

The output of each rule conditions the next.
[SC082 OEIntervocalicJVocalization](#rule-OEIntervocalicJVocalization) has local
lexical evidence on both sides;
[SC081 OEJStrengtheningAfterFrontDiphthong](#rule-OEJStrengtheningAfterFrontDiphthong)
has a distant earlier boundary, and
[SC083 OEUnstressedEIContraction](#rule-OEUnstressedEIContraction) has no
tested later boundary.

### \CAPRRuleHeading{SC081. Strengthening of \emph{*j} after front diphthongs}{OEJStrengtheningAfterFrontDiphthong} {#rule-OEJStrengtheningAfterFrontDiphthong}

```foma
define OEJStrengtheningAfterFrontDiphthong [
    {*j} -> {*ʒ} || [{*ēa}|{*ḗa}|{*íe}|{*īe}|{*éa}] _ EnglishStarVocalic
];
```

After the relevant front diphthongs, \emph{*j} first strengthened to a consonantal outcome; otherwise it would have vocalized too early.

If the rule is moved before [SC055 OEIUmlaut](#rule-OEIUmlaut), PGmc [stráwjaną]{.recon} ‘strew’ yields [*strēaġan*]{.pred} rather than expected OE *strīeġan* ‘strew’. If it is delayed until after [SC082 OEIntervocalicJVocalization](#rule-OEIntervocalicJVocalization), the same PGmc form yields [*strīeian*]{.pred} rather than *strīeġan*. The order test requires [SC081 OEJStrengtheningAfterFrontDiphthong](#rule-OEJStrengtheningAfterFrontDiphthong) to follow [SC055 OEIUmlaut](#rule-OEIUmlaut) and precede [SC082 OEIntervocalicJVocalization](#rule-OEIntervocalicJVocalization).

The earlier constraint reaches back to [SC055 OEIUmlaut](#rule-OEIUmlaut) and
therefore defines a wide interval. The *strīeġan* 'strew' derivation fixes the local
relation to [SC082 OEIntervocalicJVocalization](#rule-OEIntervocalicJVocalization).

## Intervocalic j-vocalization

### \CAPRRuleHeading{SC082. Bounded inherited-j normalization}{OEIntervocalicJVocalization} {#rule-OEIntervocalicJVocalization}

```foma
define OEIntervocalicJVocalization [
    {*j} -> {*i} ||
        [EnglishStarVocalic - [{*ǣ}|{*ē}|{*ḗ}]] _ EnglishStarVocalic
];
```

The former unrestricted VjV matcher wrongly gave model-only
[*cǣie*]{.pred} instead of *cǣġe* 'key'. Hogg's pre-OE
\emph{*kǣjæ} retains the glide [@Hogg1979, p. 105]. The bounded rule
therefore excludes preceding non-high long front monophthongs.

This is not a generic physical vocalization law. Hogg distinguishes
high-vowel coalescence from spellings that merely represent a consonantal
glide and from unstressed alternations
[@HoggGrammar2011, pp. 283--286, §§7.69--7.76].
The remaining weak-suffix e+j to e+i to i path telescopes later
raising/contraction, rather than asserting that its e+i intermediate is a
source reconstruction [@RingeTaylor2014, p. 228].
[SC083 OEUnstressedEIContraction](#rule-OEUnstressedEIContraction)
consumes that modeled sequence. The full residual proxy domain is not
claimed to be one independently established historical event.

The separately represented fricative ʝ passes through this zone without
being treated as inherited j. Its later merger belongs to
[SC109 OEPalatalFricativeMerger](#rule-OEPalatalFricativeMerger).

Moving the rule before [SC081 OEJStrengtheningAfterFrontDiphthong](#rule-OEJStrengtheningAfterFrontDiphthong) makes PGmc [stráwjaną]{.recon} ‘strew’ yield [*strīeian*]{.pred} rather than expected OE *strīeġan* ‘strew’. Delaying it until after [SC083 OEUnstressedEIContraction](#rule-OEUnstressedEIContraction) makes PGmc [búrōjaną]{.recon} ‘bore’ yield [*boreian*]{.pred} rather than expected OE *borian* ‘bore’, PGmc [xándlōjaną]{.recon} ‘handle’ yield [*handleian*]{.pred} rather than expected *handlian* ‘handle’, and PGmc [mákōjaną]{.recon} ‘make’ yield [*maceian*]{.pred} rather than expected *macian* ‘make’. The witness forms require [SC082 OEIntervocalicJVocalization](#rule-OEIntervocalicJVocalization) to follow [SC081 OEJStrengtheningAfterFrontDiphthong](#rule-OEJStrengtheningAfterFrontDiphthong) and precede [SC083 OEUnstressedEIContraction](#rule-OEUnstressedEIContraction).

[SC082 OEIntervocalicJVocalization](#rule-OEIntervocalicJVocalization) is
therefore ordered between strengthening and contraction.

## Unstressed ei-contraction

### SC083. Contraction of unstressed \emph{ei} (`OEUnstressedEIContraction`) {#rule-OEUnstressedEIContraction}

In the weak suffix of verbs such as [macian]{.iv lang=oe sort=macian role=evidence_form} ‘make’, earlier rounded
vocalism was shortened and unrounded. Unstressed \emph{*-ej-} >
\emph{-ij-}; further loss of the vowel was restricted to forms with a
following heavy syllable. Early spellings with \emph{i} or \emph{iġ}
reflect the distinction [@RingeTaylor2014, p. 228].

```foma
define OEUnstressedEIContraction FootCtx([
    {*e} -> 0 || EnglishStarVocalic OEAnyConsonant+ _ {*i}
]);
```

The preceding rule represents the weak sequence as \emph{e.i}. Removing
\emph{e} in that representation approximates the historical weak-vowel
development in [borian]{.iv lang=oe sort=borian role=evidence_form} ‘bore’ and [liccian]{.iv lang=oe sort=liccian role=evidence_form} ‘lick’; the finite Vespasian
gloss [liciað]{.iv lang=oe variety=merc sort=liciad role=evidence_form} ‘lick’ independently attests the suffix
[@RingeTaylor2014, pp. 32, 35, 228; @Sweet1885, p. 286 (Ps. 71:9)].
The foot restriction keeps one annotated pretonic syllable outside the
context that licenses deletion. This prevents its vowel from licensing
loss of \emph{e} in the stressed root after earlier rules remove the
root's overt accent. In Mercian [ġeċēð]{.iv lang=oe variety=merc sort=geced role=comparison_form} ‘calls’, the sequence arose
inside the stressed root after loss of \emph{w} and developed a long
vowel, not the weak outcome [@Campbell1959, §237.1b;
@RingeTaylor2014, pp. 260, 318]. The foot marker does not itself model
that contraction or diagnose stress after an unmarked longer prefix.
The West Saxon third singular [ġeċīġð]{.iv lang=oe sort=gecigd role=comparison_form} ‘calls down’ in the *Pastoral
Care* instead carries the long nucleus and stem-final palatal associated
with the fuller stem. Model A and B2 leave the inherited singleton inputs
of the present and participle unchanged at this boundary. The finite
comparison remains a control on stress, not a selected derivation of the
levelled West Saxon form [@Sweet1871, pp. 38--39; @Campbell1959, pp. 100, 328].
The simplex infinitive [ċīeġan]{.iv lang=oe sort=ciegan role=comparison_form} ‘call’ illustrates the donor: labial
gemination gives rise to a diphthong and a palatal glide, whereas
the inherited finite stem has singleton \emph{*w}. The constructed
prefixed infinitive does not independently palatalize the root onset
in either model. The observed prefixed spelling cannot distinguish
transmission of the onset with the fuller stem from an independently
conditioned palatalization [@RingeTaylor2014, pp. 203--206, 247, 260].

The Mercian result does not license a West Saxon stressed medial
contraction. The early glosses assigned to ‘strew’ may instead reflect
vocalization of *g*; neither the gloss tradition nor the later meter
settles the ancestry and quantity of a West Saxon finite cell
[@Pheifer1974, p. lxxii, §59.2 n. 1; @HoggGrammar1992, pp. 174--175, §5.133 n. 2].
The Anglian ‘strike’ form supports length-producing contraction after
loss of \emph{*h}, but its West Saxon counterpart retains the consonant.
In ‘flock’, the vowel after the dental was already long, so it is
not evidence for the relative timing of contraction and loss of short
high vowels [@RingeTaylor2014, pp. 259, 317--318].

Moving this rule before [SC082 OEIntervocalicJVocalization](#rule-OEIntervocalicJVocalization)
makes the reconstructed inputs [búrōjaną]{.recon} ‘bore’ and
[líkkōjaną]{.recon} ‘lick’
yield [*boreian*]{.pred} and [*licceian*]{.pred} instead of the attested
forms. This establishes that the two executable steps must be ordered in
that way for these weak forms, not that the consonant became a separate
vowel historically. No new failure was found towards
[SC087 OERMetathesis](#rule-OERMetathesis) within the tested range.

## Intervocalic h-loss

### Historical discussion

When [SC085 OEHLoss](#rule-OEHLoss) removes intervocalic \emph{*h}, it creates
hiatus. [SC086 OEContraction](#rule-OEContraction) is the next operation in
the executable cascade, but loss and contraction are distinguishable
historical developments: the glossaries preserve forms still in hiatus.

Ringe and Taylor describe this late sequence of \emph{h}-loss and contraction
[@RingeTaylor2014, pp. 305--314, §§6.9.1--6.9.3]. Fulk places the contracted
verbs in a broader Germanic context [@Fulk2018, p. 270, §12.21], and Luick
describes the corresponding West Germanic contractions [@Luick1914, p. 165].

For clay, Épinal 3 has *thohae* 'clay' under Latin argillus (-a), while
Corpus 207 has *thoae* 'clay' under argilla [@Sweet1885, pp. 36, 41].
Ringe and Taylor read these as *thōhæ* 'clay' and *thōæ* 'clay', followed
by contracted *þō* 'clay' [@RingeTaylor2014, p. 314, §6.9.3].
On that reading a front ending was already present with the fricative;
loss then left the vowels in hiatus, before contraction.

Fringe supplies the contrasting environment. Épinal 1066 and the aligned
Erfurt parallel have *uulohum* 'fringe', whereas Corpus 2122 has *uuloum*
'fringe', all under Latin villis [@Sweet1885, pp. 104, 107].
The normalized dative plural *wlōhum* 'fringe' thus gives *wlōum* 'fringe':
both flanking vowels are back, and both the vowel and consonant of the
ending \emph{-um} survive loss. A front vowel was therefore unnecessary
for intervocalic loss [@RingeTaylor2014, p. 314, §6.9.3].

These related early Mercian glossary witnesses preserve different states
of the forms. Their textual relationship permits comparison without
assigning absolute dates to the changes from the dates of the surviving
copies. Nor does written \emph{h} by itself settle the fricative's phonetic
value: CAPR's assignment of [ç] before a following front vowel at
palatalization is a model analysis, not a transcription of that letter.

In the current stage trial for *þō* 'clay', the early final-vowel merger
and subsequent fronting supply \emph{ǣ} before palatalization, where
CAPR assigns [ç]. Shortening and merger then supply \emph{e}
while the fricative is still present; loss leaves
\emph{ō + e}, and contraction produces the contracted form. This verifies
the front-ending/fricative/hiatus sequence without equating the trial's
\emph{e} with the glossary spelling \emph{ae}. The historical interpretation
of that distinction is discussed with
[SC073 OEUnstressedAEMerger](#rule-OEUnstressedAEMerger).

### SC085. Loss of intervocalic \emph{*h} (`OEHLoss`) {#rule-OEHLoss}

```foma
define OEHLoss FootCtx([
    [{*x}|{*ç}] -> 0 || EnglishStarVocalic _ EnglishStarVocalic
]) .o. [{*ᶠ} -> 0];
```

The rule removes singleton intervocalic \emph{*h} in either model
allophone. It must not depend on a front neighbour: *wlōhum* 'fringe'
loses the fricative between back vowels while retaining \emph{-um}.
Geminates do not meet the singleton environment. The existing foot
wrapper protects pretonic material: Campbell explicitly retains
intervocalic \emph{h} between an unaccented and an accented vowel in
*behindan* 'behind', *behealdan* 'hold', *gehelpan* 'help' and
*toheald* 'inclined' [@Campbell1959, pp. 186--187, §§461, 464--465].
Thus the prosodic guard has independent support; it is not a lexical
exception introduced to protect matching outputs.
The pretonic annotation survives the preceding vowel reduction and is
removed only after this protection has been applied.
Contraction can subsequently resolve the hiatus, but the hiatus is itself attested.

The [reviewed final-nasal candidate](https://github.com/nh36/caprWIP/commit/4b232d22ad3d55ecf0eb2111b736dcf4349a4bde)
reproduces the toe boundary in two separately executed trials. Moving
loss before [SC073 OEUnstressedAEMerger](#rule-OEUnstressedAEMerger), or
moving merger after loss, removes the palatal fricative while the ending
is still \emph{æ}. The resulting \emph{ā + æ} neither meets the merger's
consonantal context nor contracts, yielding [*tāæ*]{.pred} rather than
OE *tā* 'toe'. Unperturbed, merger first supplies \emph{e}; loss leaves
\emph{ā + e}, and contraction gives *tā* 'toe'.
The [earlier loss-displacement record](https://github.com/nh36/caprWIP/commit/196b8f6b73d825d86830bb8612834f50f865b9e4)
has the same final failure, but is a distinct, dated measurement, not the
source of these candidate intermediates. The result remains a computational
boundary observation, not independent historical proof that merger preceded
loss. If Corpus *thoae* 'clay' preserves distinct unstressed \emph{æ},
the clay witness instead puts loss before merger in that form. Whether this
spelling distinguishes \emph{æ} from \emph{e} remains open; a successful
contracted endpoint cannot decide it.

If loss is delayed until after [SC086 OEContraction](#rule-OEContraction), PGmc [fléuxaną]{.recon} ‘flee’ yields [*flēoan*]{.pred} rather than expected OE *flēon* ‘flee’, PGmc [sláxaną]{.recon} ‘slay’ yields [*sleaan*]{.pred} rather than expected *slēan* ‘slay’, PGmc [téxun]{.recon} ‘draw’ yields [*teoon*]{.pred} rather than expected *tēon* ‘draw’, and PGmc [táixōn]{.recon} ‘toe’ yields [*tāe*]{.pred} rather than expected *tā* ‘toe’. These outputs require loss before contraction in the current cascade. The four displacement witnesses agree with the glossary evidence for that sequence; neither their executable adjacency nor the copy dates establish an immediate historical succession.

## Contraction of adjacent vowels

### SC086. Contraction of the resulting hiatus (`OEContraction`) {#rule-OEContraction}

The rule contracts selected vowel pairs, including those left by
[SC085 OEHLoss](#rule-OEHLoss).

The first five lines pair coalescence of identical short vowels with absorption by the corresponding long monophthong. The acute long vowels have their own absorbing correspondences. The final five lines show the restricted pairings with broken nuclei.

```foma
define OEContraction [

    [{*a} {*a} | {*ā} [{*a}|{*e}]] -> {*ā},
    [{*e} {*e} | {*ē} [{*a}|{*e}]] -> {*ē},
    [{*i} {*i} | {*ī} [{*a}|{*e}]] -> {*ī},
    [{*o} {*o} | {*ō} [{*a}|{*e}]] -> {*ō},
    [{*u} {*u} | {*ū} [{*a}|{*e}]] -> {*ū},
    {*ḗ} [{*a}|{*e}] -> {*ḗ},
    {*ḯ} [{*a}|{*e}] -> {*ḯ},


    [{*eo}|{*ēo}] [{*a}|{*æ}|{*o}] -> {*ēo},
    [{*éo}|{*ḗo}] [{*a}|{*æ}|{*o}] -> {*ḗo},
    [{*ea}|{*ēa}] {*a} -> {*ēa},
    [{*éa}|{*ḗa}] {*a} -> {*ḗa},
    {*īo} [{*a}|{*æ}] -> {*īo}
];
```

#### Dorsal loss and the quantity of the result

The disappearance of the dorsal and the contraction of the vowels
are separate. The earlier vowel may already be long, as in the
infinitive [flēon]{.iv lang=oe sort=fleon role=evidence_form} ‘flee’, or newly broken and short, as in [sēon]{.iv lang=oe sort=seon role=evidence_form}
‘see’. In *sēon*, breaking gives the short nucleus of \emph{*seohan};
loss gives \emph{*seoan}, still with hiatus; contraction makes the
first nucleus long. In *flēon*, the long diphthong was present before
the dorsal fell. [slēan]{.iv lang=oe sort=slean role=comparison_form} ‘strike, slay’ and [tēon]{.iv lang=oe sort=teon role=comparison_form} ‘pull, draw’ give
further comparisons with different first vowels. The acute in the
formal rule records supplied accent, not a historically distinct
contraction or a second set of witnesses. It is carried from the
short or already long first element onto the long result
[@Campbell1959, pp. 98--100, §§234--235;
@RingeTaylor2014, pp. 314--316].

#### Front and back weak vowels

The West Saxon third singular subjunctives [flēo]{.iv lang=oe sort=fleo role=evidence_form} ‘may flee’
and [sēo]{.iv lang=oe sort=seo role=evidence_form} ‘may see’, and the direct form *sēo* ‘pupil of the
eye’, support a broken nucleus before the reconstructed front
weak vowel as well as a back weak vowel in the infinitives.
The early Mercian ‘see’ forms need not share that immediate
input: smoothing had already replaced the diphthong before
the dorsal fell. Compare [fēo]{.iv lang=oe sort=feo role=comparison_form} ‘wealth, dative’, supported by
West Saxon and a likely Surrey witness, with the disputed
exact weak-vowel reconstruction. The contracted vowel is much
better supported than every executable spelling of its tail.
These comparisons do not license a rule for every front
vowel sequence [@HoggGrammar1992, pp. 170--174, §§5.131--135;
@RingeTaylor2014, pp. 315--317].

#### The broken long high diphthong

The infinitive of ‘thrive’ and the plural subjunctive both
gave \emph{*þīon} in West Saxon, but not from the same weak vowel.
Ringe and Taylor reconstruct \emph{*þīohan} for the infinitive and
\emph{*þīohæn} for the subjunctive. After dorsal loss, short *a*
and short *æ* each contracted with the preceding long \emph{*īo}.
For the participle, the Hatton text of the *Pastoral Care* gives
[ðionde]{.iv lang=oe sort=dionde role=evidence_form} 'thriving', and the Cotton text gives [ðeonde]{.iv lang=oe sort=deonde role=evidence_form} 'thriving'.
The plural indicative
[þeoþ]{.iv lang=oe sort=theoth role=evidence_form} 'they thrive' is the gloss on *pollent* in the *Liber Scintillarum*.
Neither is an attestation of the simplex infinitive [@Sweet1871, pp.
86--87, l. 25; @Rhodes1889, p. 221, l. 1].
The infinitive [onwrīon]{.iv lang=oe sort=onwrion role=evidence_form} ‘uncover’, also recorded in Kentish, gives
an independent back-vowel comparison. The comparative forms place
the long vowel before breaking; the spellings alone do not measure
quantity. In West Saxon the resulting \emph{*īo} later merged with
\emph{*ēo}, giving *þēon* ‘thrive’ and *onwrēon* ‘uncover’; see
[SC118 OEWsIoMerger](#rule-OEWsIoMerger)
[@RingeTaylor2014, pp. 315--316; @BosworthToller1898, p. 762].

The reconstructed simplex of ‘lend’ gives the same back-vowel
development: \emph{*līohan}, \emph{*līoan}, \emph{*līon}, and
\emph{*lēon}. This does not derive a prefixed Old English witness.
The reconstructed short-*æ* comparison for ‘thrive’ tests contraction
at this stage. The input grammar does not yet admit the full plural
subjunctive reconstruction, and plain *e* is not a substitute for its
short *æ*. The rule does not absorb short high vowels
[@RingeTaylor2014, pp. 178--179, 315].

#### Other sources of hiatus

The source of the hiatus is not an input symbol in this rule.
In *þrīe* ‘three’, for example, the model starts the rule with
two identical *i* vowels after the preceding handling of a
palatal glide. Other historical cases of contraction do follow
loss of \emph{*w} before a high front vowel, but a common date
with contraction after dorsal loss is not established, and
some examples are also compatible with syncope or apocope.
Compare Mercian *geceð* ‘calls’ with West Saxon *gecigð*
‘calls down’: the latter has a stem consonant from its
paradigm, not the same hiatus pending contraction. An
additional replacement for such unlike front vowels would
require its own evidence [@Campbell1959, pp. 98--100, 328;
@RingeTaylor2014, pp. 259--260, 318].

#### Retained hiatus and the ordering evidence

Clay exposes the separate states. Épinal 3 [thohae]{.iv lang=oe sort=thohae role=evidence_form} 'clay' and Corpus 207
[thoae]{.iv lang=oe sort=thoae role=evidence_form} 'clay' are the diplomatic spellings [@Sweet1885, pp. 36, 41].
Ringe and Taylor's normalized *thōhæ* 'clay' passes through attested
hiatus *thōæ* 'clay' before contracted [þō]{.iv lang=oe sort=tho role=evidence_form} 'clay'
[@RingeTaylor2014, p. 314, §6.9.3].
The front ending is present before loss; contraction follows the hiatus
state, rather than being inseparable from the disappearance of the
fricative. In the current executable trial, the hiatus vowels are
\emph{ō + e}, and this rule contracts them to the long back vowel.
This models the sequence, not a proof that written \emph{ae} equals
unstressed \emph{e}; see
[SC073 OEUnstressedAEMerger](#rule-OEUnstressedAEMerger).

The dative plural [wlōum]{.iv lang=oe sort=wloum role=comparison_form} 'fringe' is an attested hiatus comparison,
discussed with its h-bearing counterpart under
[SC085 OEHLoss](#rule-OEHLoss). Ringe and Taylor's contracted
\emph{*wlōm} 'fringe' is reconstructed, not an attested endpoint in the
cited texts [@RingeTaylor2014, p. 314, §6.9.3].
The evidence to preserve here is the hiatus with both segments of
\emph{-um} retained, not an additional contraction target.

Moving contraction before [SC085 OEHLoss](#rule-OEHLoss) makes PGmc [fléuxaną]{.recon} ‘flee’ yield [*flēoan*]{.pred} rather than expected OE *flēon* 'flee', PGmc [sláxaną]{.recon} ‘slay’ yield [*sleaan*]{.pred} rather than expected *slēan* 'slay', PGmc [téxun]{.recon} ‘draw’ yield [*teoon*]{.pred} rather than expected *tēon* 'draw', and PGmc [táixōn]{.recon} ‘toe’ yield [*tāe*]{.pred} rather than expected *tā* 'toe'. The derivations require [SC086 OEContraction](#rule-OEContraction) to follow [SC085 OEHLoss](#rule-OEHLoss). Moving it later within the tested range before [SC087 OERMetathesis](#rule-OERMetathesis) creates no new failure.
The more distant [SC078 OEWeakTailReduction](#rule-OEWeakTailReduction)
relation establishes only that weak-tail reduction precedes contraction.

## R-metathesis

### Historical discussion

Sievers-Brunner describes r-metathesis in forms such as *berstan* ‘burst’,
*forst* ‘frost’, and *cærse* ‘cress’
[@SieversBrunner1965, pp. 146--147, §179]. Luick likewise treats it as a later
rearrangement whose interaction with breaking remains variable
[@Luick1914, p. 201].

For the selected West Saxon *berstan*, the evidence places breaking before
metathesis; this is not a chronology for every dialectal metathesis. It does not
establish an ordering relation between
[SC086 OEContraction](#rule-OEContraction) and
[SC087 OERMetathesis](#rule-OERMetathesis).

Barrack devotes his longest metathesis discussion to this change as rule
459.1, whose feature matrix moves \emph{*r} across a short vowel before
\emph{s} or \emph{n} and whose worked examples include the
\emph{cyrps} and \emph{-firiþ}/\emph{-ferþ} types; a companion rule 459.3
treats the regressive movement of \emph{r} back across an accented short
vowel before \emph{ht}, as in late West Saxon \emph{worhte} beside
\emph{wrohte} [@Barrack1975, pp. 115--118]. His account agrees that in
West Saxon the
\emph{beornan}/\emph{birnan} 'to burn' family shows metathesis operating on
the output of earlier developments, which he schematizes as 157 followed by
170a followed by 459.1; but he records that the relative order of breaking
and metathesis varies by dialect, separating the West Saxon from the Anglian
treatment [@Barrack1975, pp. 115--117]. Because his orderings are formal
rather than chronological [@Barrack1975, p. 34], that dialect-order
observation is conditioning evidence to be weighed in its own right, not a
dating, and does not alter the West Saxon ordering adopted here.

Barrack describes generalized environments of 459.1 as "a late stage
of free variation" [@Barrack1975, p. 116], while grading the evidence
for 459.3 as meagre [@Barrack1975, p. 118]. These are descriptions of
the distribution of forms, not an explanation by optional sound change.
Campbell records byforms such as *forst* beside
*frost*, *gærs* 'grass' beside *græs*, *cerse* beside *cresse*, and *rinnan*
beside *iernan*, *eornan* [@Campbell1959, p. 184, §459].
Regular sound change remains exceptionless within its phonological,
chronological and dialectal domain. Distinct dialect histories, transmission
of earlier and later forms, borrowing or independently evidenced analogy
could account for coexistence; the byforms alone do not decide among them.

The categorical operation below correctly handles the selected *berstan*
and *forst*. Controlled comparisons extending only the vowel inventory
to include \emph{*æ} and \emph{*y}, while retaining \emph{st}, alter no
selected output. With that same inventory, removing the \emph{t}
requirement changes *græs* 'grass' to attested *gærs*. Thus the selected
forms discriminate these implementations, although neither spelling
establishes which conditioning was historically productive. The earlier
zero-difference comparison before \emph{s} versus \emph{st} depended on
an enumeration excluding \emph{*æ}. A further extension to nasal
environments also alters selected *brandes* 'firebrand (gen.)',
*drenċ* 'drink' and *strenġ* 'string'; a regressive pre-\emph{ht}
operation changes selected *fyrhte* 'fright'. These are reasons not to
adopt those operations unchanged across the present selections, not proof
that broader regular metathesis was historically impossible.

The cress family supplies independent evidence beyond \emph{st}:
Campbell and Hogg describe *cresse* through reconstructed
\emph{*cersse} to *cerse*, with simplification of the geminate
[@Campbell1959, p. 190, §476; @HoggGrammar2011, p. 288, §7.80].
Ringe and Taylor give *cærse* from reconstructed \emph{*cræsse}
[@RingeTaylor2014, p. 263]. Campbell's Middle English *kers* evidence
also places the metathesis after assibilation
[@Campbell1959, p. 184, §459 n. 1]. These forms merit discussion even
without selecting a new corpus target: their inherited stem and exact
attested cell and dialect must be established separately. The retained
operation represents the changes presently required by the selected forms;
it does not delimit the whole historical phenomenon.

### \CAPRRuleHeading{SC087. Metathesis of \emph{*r} with a following short vowel}{OERMetathesis} {#rule-OERMetathesis}

```foma
define OERMetathesis [
    {*r} {*e} -> {*e} {*r}, {*r} {*u} -> {*u} {*r}, {*r} {*i} -> {*i} {*r},
    {*r} {*o} -> {*o} {*r}, {*r} {*a} -> {*a} {*r},
    {*r} {*é} -> {*é} {*r}, {*r} {*ó} -> {*ó} {*r}, {*r} {*á} -> {*á} {*r}
        || EnglishStarConsonant _ {*s} {*t}
];
```

The rule moves \emph{*r} across a following short vowel in the relevant late clusters, producing forms such as *berstan* ‘burst’ where an earlier order would still show a broken vowel sequence.

Moving the rule before [SC044 OEBreaking](#rule-OEBreaking) makes PGmc [bréstaną]{.recon} ‘burst’ yield [*beorstan*]{.pred} rather than expected OE *berstan* ‘burst’. On this evidence, I take [SC087 OERMetathesis](#rule-OERMetathesis) to follow [SC044 OEBreaking](#rule-OEBreaking). Moving it later within the tested sequence alters no output.

The lexical evidence fixes the earlier relation but does not identify a corresponding
later constraint. For the selected West Saxon history, the sources support a late
rearrangement after breaking without placing it immediately beside contraction.

## Vowel insertion before a final resonant

### SC088. Old English epenthetic vowel (`OEEpentheticVowel`) {#rule-OEEpentheticVowel}

```foma
define OEEpentheticInsertion [
    {*r} -> {*E} {*r} || OEAnyConsonant+ _ .#.
];
```

```foma
define OEEpentheticVowel OEEpentheticInsertion
    .o. OEEpentheticBackShift
    .o. OEEpentheticFront
    .o. OEGLInsertion;
```

Loss of final vowels left clusters that could acquire a new weak syllable.
In final obstruent plus \emph{r}, early Mercian *otr* ‘otter’ stands
beside West Saxon *otor* and *oter*. The latter variants distinguish
insertion from the quality of the inserted vowel. West Saxon *fodor*
‘sheath’ and *winter* ‘winter’ illustrate the tendency for the vowel
before \emph{r} to agree in frontness with the preceding vowel. In
*fugol* ‘bird’ beside genitive *fugles* ‘of a bird’, the following case
ending keeps the cluster out of word-final position. Early verse often
ignores the intrusive vowel in scansion, and the earliest spellings
do not establish a single date for every cluster [@Campbell1959,
pp. 151--152; @HoggGrammar1992, pp. 237--238, §§6.36--42;
@RingeTaylor2014, pp. 327--332].

The implementation first inserts a neutral symbol before final
\emph{r} after its defined consonant sequence, then spells that vowel
as \emph{o} in the back-vowel environment and \emph{e} otherwise.
The final \emph{gl} operation directly inserts \emph{o} before
\emph{l}; it does not use or date the same intermediate. Thus the
model gives *winter*, *wundor* ‘wonder’ and *fogol* ‘bird’ at this
stage, before the final spelling operations. The four named operations
are components of the printed rule, not four historical events. The
rule captures a bounded subset: it does not implement the broader
variation before \emph{l}, \emph{n}, or \emph{m}, and the unconditional
final-\emph{gl} clause is a computational approximation, not a claim
that every such cluster acquired a vowel. Attested *negl* ‘nail’ and
*segl* ‘sail’ make that limitation explicit at the level of spelling.
The spelling alone does not identify a velar in either form; a
palatal consonant is outside the velar clause
[@RingeTaylor2014, pp. 212--213, 329--332].

## Late unstressed suffix raising

### Historical discussion

The late history of unstressed \emph{*-ag-} differs from prehistoric
i-mutation. Ringe and Taylor give the sequence through fronting and
raising to \emph{-ig-}, explicitly placing its final stage long after
mutation. Their examples include *huniġ* 'honey'; a velar intermediate
can survive before a back vowel [@RingeTaylor2014, pp. 334--335, §6.9.6].
These are the printed pages, not the PDF sheet labels.

### SC089. Late suffix consumer (`OELateUnstressedAgSuffix`) {#rule-OELateUnstressedAgSuffix}

```foma
define OELateUnstressedAgSuffix [
    [{*a} -> {*e} || EnglishStarVocalic OEAnyConsonant+ _ {*g}]
    .o.
    [{*g} -> {*ʝ} || EnglishStarVocalic OEAnyConsonant+ {*e} _ .#.]
    .o.
    [{*e} -> {*i} || EnglishStarVocalic OEAnyConsonant+ _ [{*ʝ}|{*ʤ}]]
];
```

The singleton consonant is a palatal fricative, not an early affricate
[@Fulk2018, pp. 130--132]. The raising consumer therefore recognizes ʝ
alongside retained stop-reflex compatibility. This does not make ʝ a
prehistoric mutation trigger: later raising and earlier i-mutation have
different conditioning histories.

The present late applications are *huniġ* 'honey' and *wīþiġ* 'withy'.
The word-final guard remains narrow; this implementation is not an
exhaustive model of every inflected suffix form.
[SC109 OEPalatalFricativeMerger](#rule-OEPalatalFricativeMerger) follows
here as a disclosed serialization, not proof of a uniquely dated historical
merger immediately after this raising
[@RingeTaylor2014, p. 204, pp. 334--335].

## Technical support: postmutation fricative merger

### \CAPRRuleHeading{SC109. Postmutation merger serialization}{OEPalatalFricativeMerger} {#rule-OEPalatalFricativeMerger}

```foma
define OEPalatalFricativeMerger [
    {*ʝ} -> {*j}
];
```

The historical commitment is merger after mutation
[@RingeTaylor2014, p. 204]. Its execution after
[SC089 OELateUnstressedAgSuffix](#rule-OELateUnstressedAgSuffix)
is a computational holding zone, not proof of an exact historical date.
It keeps the fricative out of inherited-j normalization while preserving
late palatal raising, syllable weight, reduction and native rendering.
[SC057 OEJClusterCoalescence](#rule-OEJClusterCoalescence) remains a
different cluster process. Stop affrication dates and the precise
disputed eligibility domain are not settled by this merger.

## West Saxon lowering of the high nonlow diphthong

### SC118. West Saxon merger of \emph{io} with \emph{eo} (`OEWsIoMerger`) {#rule-OEWsIoMerger}

```foma
define OEWsIoMerger [
    {*io} -> {*eo},
    {*ío} -> {*éo},
    {*īo} -> {*ēo}
];
```

By the time the English diphthongs had developed their mid back offglide,
West Saxon still had long and short nuclei distinguished by the height
of their first element. The change lowered that first element and kept
quantity: \emph{*īo} fell together with \emph{*ēo}, and short
\emph{*io} with \emph{*eo}. Early West Saxon spellings vary both ways;
the merger is clearer in late West Saxon. It was also extensive in
Mercian, but not generally in Northumbrian, and Kentish evidence
does not support projecting the West Saxon direction of merger onto
the long series there [@HoggGrammar1992, pp. 185--190, §§5.155--162;
@RingeTaylor2014, pp. 338--339].

Hogg's examples include earlier West Saxon [līoht]{.iv lang=oe sort=lioht role=evidence_form} ‘light’ beside
[lēoht]{.iv lang=oe sort=leoht role=evidence_form} ‘light’, the *Pastoral Care* variants [dīofol]{.iv lang=oe sort=diofol role=evidence_form} ‘devil’ and
[dēofol]{.iv lang=oe sort=deofol role=evidence_form} ‘devil’, and the pronouns [hīo]{.iv lang=oe sort=hio role=evidence_form} ‘she’ and [hēo]{.iv lang=oe sort=heo role=evidence_form} ‘she’. His short examples
include [hiora]{.iv lang=oe sort=hiora role=evidence_form} and [heora]{.iv lang=oe sort=heora role=evidence_form} ‘their’, where the earlier diphthong is
due to back mutation. The alternation in [ēower]{.iv lang=oe sort=eower role=comparison_form} ‘your’ includes
spellings written against the merger's direction; it cannot alone
determine an earlier phoneme. Earlier \emph{*frīond} ‘friend’ and
\emph{*īower} have different sources from one another and from
inherited \emph{*eu} in *þēof* ‘thief’. Their later spelling does
not make those histories identical [@HoggGrammar1992, pp. 185--187,
§§5.155--156; @RingeTaylor2014, pp. 173--175, 338--339].

In ‘thrive’ and ‘uncover’, [SC086 OEContraction](#rule-OEContraction)
had already removed the weak vowel left in hiatus after dorsal loss.
Earlier West Saxon [onwrīon]{.iv lang=oe variety=ews sort=onwrion role=evidence_form} ‘uncover’ and later [onwrēon]{.iv lang=oe sort=onwreon role=evidence_form} ‘uncover’
therefore compare two contracted forms. The merger lowers the
long diphthong; it does not remove a syllable
[@RingeTaylor2014, pp. 315--316, 338--339].

In the derived noun [seohhe]{.iv lang=oe sort=seohhe role=evidence_form} 'strainer', the labial disappears but the
geminate survives. Here the same merger lowers short \emph{*io} in
\emph{*siohhæ}, not a sequence of vowels left by dorsal loss
[@RingeTaylor2014, pp. 178--179, 338--339].

In the singular imperative [sēoh]{.iv lang=oe sort=seoh role=evidence_form} ‘strain!’, breaking first gives
\emph{*sīox}; the final fricative is not lost. The long clause gives
\emph{*sēox}, and spelling gives *sēoh*. An i-mutated nucleus
\emph{*īe} is outside the operation. The executable rule acts late
and does not touch either separate vowels in hiatus or an earlier
\emph{*iu} nucleus. After
[SC032 OEDiphthongLeveling](#rule-OEDiphthongLeveling),
the long merger is visible in 'friend', 'you', and neuter 'three'.
Their early sources differ. The endpoint does not imply a common
formation, and the merger is not the earlier lowering of the
offglide that yields the second element of \emph{*īo}
[@Campbell1959, pp. 53--54,
101--102; @HoggGrammar1992, pp. 185--187, §§5.155--156].

\newpage

# Chapter 5. Old English orthography and the written surface


## Historical interval

This short chapter stands apart from the derivational chapters that precede
it. The earlier chapters primarily discuss changes to the spoken language,
alongside explicitly identified technical support operations. The material
treated here belongs instead to the
written surface of Old English — scribal conventions that determined how the
results of the completed phonological history were committed to parchment.

In the executable model these conventions apply after every phonological
rule, in the final written-surface block. That serialization renders the
results of the phonological reconstruction; it does not independently date
the origin of each spelling practice relative to every phonological change.

## Scope

The one rule treated here is the West Saxon palatal-glide spelling (SC016),
by which back vowels following word-initial [j] — spelled *g* — came to be
written with a preceding front glide letter, as in *geoc* 'yoke' for spoken
[jok] and *geoguþ* 'youth' for a form whose root vowel remained [u]. Ringe and Taylor state the modern assessment
directly: the *eo* of *geoc* is a spelling convention, and the word was
pronounced [jok] [@RingeTaylor2014, p. 5]. Hogg reaches the same verdict for
the back-vowel cases generally [@HoggPhonology1992, p. 113]. The older handbooks —
Campbell, Brunner, Bülbring, Luick — analysed the same spellings as rising
diphthongs; the section below presents both views
[@Campbell1959, p. 17, § 44; @SieversBrunner1965, pp. 64--65, § 92].

## Sources

Ringe and Taylor provide the modern phonological interpretation
[@RingeTaylor2014, p. 5]. Campbell [@Campbell1959, pp. 17, 64--67, §§ 44, 170--176], Brunner
[@SieversBrunner1965, pp. 64--65, § 92], and Bülbring
[@Bulbring1902, p. 120, §§ 298--299] document the
distribution of the spellings; Hogg supplies the critical reassessment
[@HoggPhonology1992, p. 113].

Barrack's West Saxon cascade registers the same written-surface facts at two
points: the \emph{iung}/\emph{giong}/\emph{geong} 'young' spellings under
his rule 171b [@Barrack1975, p. 58], and an Early West Saxon spelling
variation, with \emph{Geoworpa} and \emph{Iugurtha} among the cited forms,
as a Campbell-footnote rule 430n3 [@Barrack1975, p. 110]. He treats these
within his free-variation framework rather than as a single orthographic
convention; that framing is a rival description of the same evidence, not
support for a spoken rising diphthong.


## West Saxon palatal-glide spelling before back vowels

### Historical discussion

West Saxon spellings such as *ġeoc* 'yoke', *ġeong* 'young', and *ġeoguþ*
'youth' write a front glide letter between a word-initial palatal and a
following back vowel. Campbell describes the phenomenon as the development
of rising diphthongs when "palatal glides developed before back vowels"
and cites *ġeoc* directly [@Campbell1959, p. 17, §44]; Brunner separates
the \emph{u}-cases (*ġeong*, *ġeoguþ*) from the \emph{o}-cases (*ġioc* 'yoke',
*ġeoc*) [@SieversBrunner1965, pp. 64--65, §92.1]; Bülbring likewise treats
*iuguð* 'youth' and *iuc* under \emph{ju} but derives *ġioc*, *ġeoc* from West
Germanic \emph{*jok} [@Bulbring1902, p. 120, §§298--299]; and Luick groups
all of these under his "schwebende Diphthonge" after palatal onsets
[@Luick1914, pp. 158--159, §169].

The phonological interpretation of these spellings is disputed. The older
handbook tradition — Campbell, Brunner, Bülbring, Luick — reads them as
genuine rising diphthongs. The modern assessment is orthographic: Ringe and
Taylor state flatly that *ġeoc* "is /jok/", the digraph being a spelling
convention that became universal after word-initial /j/
[@RingeTaylor2014, p. 5], and Hogg concludes that the back-vowel cases were
"never anything more than an orthographic variation", judging Campbell's
arguments to the contrary "insubstantial" [@HoggPhonology1992, p. 113;
@Campbell1959, pp. 66--67, §176]. This model follows Ringe and Taylor and
Hogg: the rule is a spelling convention applied to the finished phonology,
and it therefore stands at the end of the derivation, in the written-surface
stage of the cascade.

Its position also settles a relative chronology. The \emph{o} of *ġeoc* 'yoke'
is itself the product of Northwest Germanic u-lowering
([SC017 PNWGmcULowering](#rule-PNWGmcULowering)): Fulk lists *ġeoc* as a
regular lowering example beside OIcel *ok* and OHG *joh*
[@Fulk2018, p. 56, §4.3], and Campbell gives *ġeoc* among the regular
\emph{u} > \emph{o} words [@Campbell1959, p. 43, §115]. The lowering
therefore feeds the spelling: first \emph{*juk-} became \emph{*jok-} in
Northwest Germanic, and only much later did West Saxon scribes write the
result as *ġeoc*. Where lowering did not apply, as in *ġeoguþ* 'youth',
whose root \emph{u} was protected by the high vowel of the following
syllable, the same convention wrote the retained \emph{u} with the same
digraph [@SieversBrunner1965, pp. 64--65, §92.1].

Barrack registers the same spellings at two points of his cascade: the
\emph{iung}/\emph{giong}/\emph{geong} 'young' alternation under his rule
171b [@Barrack1975, p. 58], and an Early West Saxon variation, with
\emph{Geoworpa} and \emph{Iugurtha} among the cited forms, as the
Campbell-footnote rule 430n3 [@Barrack1975, p. 110]. Writing before Hogg's
reassessment, he handles the alternation inside his free-variation
framework rather than as a convention of the written surface
[@Barrack1975, pp. 21--23]; his treatment is thus a formal restatement of
the older rising-diphthong reading, and the orthographic interpretation
adopted here follows Ringe and Taylor and Hogg against it.

### \CAPRRuleHeading{SC016. West Saxon palatal-glide spelling before back vowels}{OEWsPalatalGlide} {#rule-OEWsPalatalGlide}

```foma
define OEWsPalatalGlide [
    {*ó} -> {*éo} || .#. ġ _ ,
    {*ú} -> {*éo} || .#. ġ _ ,
    {*o} -> {*eo} || .#. ġ _ ,
    {*u} -> {*eo} || .#. ġ _
];
```

The rule rewrites a back vowel after word-initial \emph{ġ} as the digraph
spelling, covering both the lowered \emph{o}-cases (*ġeoc* 'yoke') and the
retained \emph{u}-cases (*ġeoguþ* 'youth'). Because it is a convention of the
written language, it applies after every phonological change; in
particular it follows [SC017 PNWGmcULowering](#rule-PNWGmcULowering),
which supplies the \emph{o} of *ġeoc*. If the spelling rule were placed
before u-lowering, the derivation would have to treat an Old English
scribal practice as a Northwest Germanic sound change, an ordering that
no source supports. The witnesses *ġeoc* and *ġeoguþ* between them fix
both faces of the rule: one shows the convention applied to lowered
\emph{o}, the other to unlowered \emph{u}. The handbook domain is broader
(it also includes \emph{a}/\emph{ā}/\emph{ō} contexts after word-initial
palatals), but this executable rule is intentionally complete for the
currently selected corpus witnesses rather than a maximal dialectal
enumeration.

\newpage

# References

::: {#refs}
:::
