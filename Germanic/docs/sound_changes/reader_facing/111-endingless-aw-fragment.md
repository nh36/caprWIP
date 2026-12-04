# Vocalization of stranded final \emph{w}

## Historical discussion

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

## SC111. Early vocalization of final \emph{w} (`FW`) {#rule-FW}

```foma
define FW PWGmcEndinglessAw .o. [
    {*a} {*w} -> {*au} || _ .#.,
    {*á} {*w} -> {*áu} || _ .#.
] .o. Ctx([
    {*w} -> {*u} || [{*e}|{*é}] _ .#.
]);
```

## SC111. Inherited endingless \emph{aw} fragment (`PWGmcEndinglessAw`) {#rule-PWGmcEndinglessAw}

```foma
define PWGmcEndinglessAw [
    {*a} {*w} {*ą} -> {*au} || _ .#. ,
    {*á} {*w} {*ą} -> {*áu} || _ .#.
];
```

### The exposed consonant and the available donor stems

The masculine nominative \emph{*þéwaz} becomes endingless and
vocalizes to \emph{*þé.u}. This accounts for
[þēo]{.iv lang=oe sort=theo role=comparison_form} 'servant',
including the Vespasian singular gloss of *servus*. The
corresponding inherited dative with an overt ending retains
the consonant, furnishing a donor for
[þēow]{.iv lang=oe sort=theow role=comparison_form} 'servant'.
The separate weak masculine *þēowa* 'servant' and feminine *þēowu*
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

The new \emph{*e.u} product feeds
[SC126 LabJoin](#rule-LabJoin) explicitly.
The older treatment of the low-vowel branch represents both
vocalization and incorporation together: \emph{*au} feeds
[SC030 OEAuBrightening](#rule-OEAuBrightening) and
[SC032 OEDiphthongLeveling](#rule-OEDiphthongLeveling),
not the retained ‘show’ proxy [SC034 OEAwLongDiphthong](#rule-OEAwLongDiphthong).
This narrower representation preserves the established
‘straw’ result in both models. It is not evidence that
apocope was conditioned by \emph{w}, or for strict order
against unrelated dental hardening. The comparative
development is compatible with early West Germanic
vocalization, without establishing an identical date for every
daughter [@Campbell1959, pp. 46--47;
@SieversBrunner1965, pp. 109--111; @RingeTaylor2014, pp. 172--174].
