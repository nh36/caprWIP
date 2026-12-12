# Late o-shortening

## SC071. Later shortening of unstressed \emph{*ō} (`OELateOShortening`) {#rule-OELateOShortening}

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
