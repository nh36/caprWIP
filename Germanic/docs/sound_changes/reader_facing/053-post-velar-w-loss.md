# Postvelar labial loss

## SC053. Postvelar labial loss (`OEPostVelarWLoss`) {#rule-OEPostVelarWLoss}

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
