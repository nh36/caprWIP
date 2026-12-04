# \emph{ij}-contraction in \emph{friend}

## Historical discussion

Ringe and Taylor describe a change of \emph{*ijō} to \emph{*iu} in the ancestor of \emph{friend}. The Proto-Germanic \emph{*frijōnd-} has a Gothic comparison in *frijonds* 'friend'; the contracted West Germanic \emph{*friund-} accounts for early Old English *friond* 'friend', Old Frisian *friūnd* 'friend', Old Saxon *friund* 'friend', and Old High German *friunt* 'friend'. The same source warns that the preconsonantal sequence is unusual enough that wider generalization is inadvisable [@RingeTaylor2014, pp. 62, 174--175]. Luick notes that \emph{iu} was generalized within several \emph{j}-stem paradigms, but does not supply a second example of this preconsonantal sequence [@Luick1914, p. 118].

The change concerns a rare sequence attested only in the \emph{*frijōnd-} etymon and cannot safely be generalized into a broadly productive rule.

## SC009. \emph{ij}-contraction in \emph{friend} (`PWGmcIjContraction`) {#rule-PWGmcIjContraction}

```foma
define PWGmcIjContraction Ctx([
    [
    {*i} {*j} {*ō} -> {*iu} || _ EnglishStarConsonant,
    # Stressed variant (stress preserved):
    {*í} {*j} {*ō} -> {*íu} || _ EnglishStarConsonant
]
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
