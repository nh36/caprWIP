# Quantitative high-vowel deletion

## Historical discussion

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

## SC063. Quantitative deletion of short unstressed high vowels (`OEHighVowelApocope`) {#rule-OEHighVowelApocope}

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
