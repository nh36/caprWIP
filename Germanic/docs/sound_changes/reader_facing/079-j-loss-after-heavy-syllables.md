# J-loss after heavy syllables

## Historical discussion

After [SC079 OEJLossAfterHeavy](#rule-OEJLossAfterHeavy) removes \emph{*j} in
heavy environments, forms such as *lungen* ‘lungs’ acquire a final geminate.
[SC080 OEFinalGeminateSimplification](#rule-OEFinalGeminateSimplification)
then removes the second nasal.

Brunner discusses loss before a vocalic ending after consonants other
than \emph{r}. He distinguishes inherited \emph{j} after West Germanic
gemination from the corresponding \emph{i} after a long nucleus
[@SieversBrunner1965, pp. 145--146, §177.3].

[SC079 OEJLossAfterHeavy](#rule-OEJLossAfterHeavy) has a broad earlier boundary
at [SC055 OEIUmlaut](#rule-OEIUmlaut).
[SC080 OEFinalGeminateSimplification](#rule-OEFinalGeminateSimplification) is
fixed only by the final \emph{nn} outcome in the following derivation.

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
vocalic ending. The condition differs from the quantitative
grouping in [SC063 OEHighVowelApocope](#rule-OEHighVowelApocope).

If the rule is moved before [SC055 OEIUmlaut](#rule-OEIUmlaut), PGmc [galáubijaną]{.recon} ‘believe’ yields [*ġelēafan*]{.pred} rather than expected OE *ġelīefan* ‘believe’, PGmc [báugijaną]{.recon} ‘bow’ yields [*bēaġan*]{.pred} rather than expected *bīeġan* ‘bow’, and PGmc [fúlgijaną]{.recon} ‘follow’ yields [*fulġan*]{.pred} rather than expected *fylġan* ‘follow’. If it is delayed until after [SC080 OEFinalGeminateSimplification](#rule-OEFinalGeminateSimplification), PGmc [lúnganjō]{.recon} ‘lungs’ yields [*lungenn*]{.pred} rather than expected OE *lungen* ‘lungs’. I accordingly take [SC079 OEJLossAfterHeavy](#rule-OEJLossAfterHeavy) to follow [SC055 OEIUmlaut](#rule-OEIUmlaut) and precede [SC080 OEFinalGeminateSimplification](#rule-OEFinalGeminateSimplification).

The earlier boundary is broad, but the relation to final geminate
simplification is local.
