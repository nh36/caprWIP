# J-loss after heavy syllables

## Historical discussion

Brunner discusses loss before a vocalic ending after consonants other
than \emph{r}. He distinguishes inherited \emph{j} after West Germanic
gemination from the corresponding \emph{i} after a long nucleus
[@SieversBrunner1965, pp. 145--146, §177.3]. If the ending had already
fallen, the now-final \emph{i} was subject to final-vowel loss rather
than medial syncope. Campbell likewise distinguishes loss of the
consonantal glide after gemination from syncope of syllabic \emph{i}
[@Campbell1959, p. 164, §398.4].

## SC079. Loss of \emph{*j} after heavy syllables (`OEJLossAfterHeavy`) {#rule-OEJLossAfterHeavy}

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
