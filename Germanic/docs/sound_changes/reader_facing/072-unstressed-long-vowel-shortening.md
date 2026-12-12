# Unstressed long-vowel shortening

## Historical discussion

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

## SC072. Shortening of unstressed long vowels (`OEUnstressedLongVowelShortening`) {#rule-OEUnstressedLongVowelShortening}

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
