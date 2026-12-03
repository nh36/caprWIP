# Early final high-vowel shortening

## SC124. Early final high-vowel shortening (`PNWGmcFinalHighShort`) {#rule-PNWGmcFinalHighShort}

```foma
define PNWGmcFinalHighShort Ctx([
    {*ī} -> {*i} || EnglishStarVocalic EnglishStarConsonant+ _ .#.,
    {*ū} -> {*u} || EnglishStarVocalic EnglishStarConsonant+ _ .#.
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
