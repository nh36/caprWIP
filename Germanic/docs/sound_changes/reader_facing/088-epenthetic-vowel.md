# Vowel insertion before a final resonant

## SC088. Old English epenthetic vowel (`OEEpentheticVowel`) {#rule-OEEpentheticVowel}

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
