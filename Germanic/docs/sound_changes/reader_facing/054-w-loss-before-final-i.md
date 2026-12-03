# Noninitial w-loss before unstressed i

## SC054. Noninitial \emph{*w}-loss before unstressed \emph{*i/ī} (`OEWLossBeforeI`) {#rule-OEWLossBeforeI}

```foma
define OEWLossBeforeI Ctx([
    {*w} -> 0 || EnglishStarVocalic EnglishStarConsonant* _ [{*i}|{*ī}]
]);
```

The history of [sǣ]{.iv lang=oe sort=sae role=evidence_form} ‘sea’ exemplifies noninitial \emph{*w}-loss before
unstressed \emph{*i}. Campbell describes the loss, Ringe and Taylor derive
the form from \emph{*saiwi-}/\emph{*sawi-}, and Luick gives the parallel
trajectory [@Campbell1959, pp. 166--167, §406;
@RingeTaylor2014, pp. 258--260, §6.7.1; @Luick1914, p. 173, §187].
The environment is neither exclusively postvocalic nor exclusively final:
Ringe and Taylor also give weak-verb forms in \emph{*-Cwi-} and
\emph{*pulwīn > *pylwī > *pylī}, yielding *pyle* 'pillow'.
The preceding nucleus distinguishes noninitial *w* from an initial cluster;
the unaccented target excludes stressed high vowels. No lexical exemption
or loanword-specific clause is used.

Ringe and Taylor independently place this loss after i-umlaut and before
general syncope: the histories of *eowu* 'ewe' and *gierede* 'prepared'
supply the chronology, rather than successful output alone
[@RingeTaylor2014, pp. 258--260]. The early final-n loss in
[SC064 NWGmcInStemNLoss](#rule-NWGmcInStemNLoss) and this distinct
glide loss together explain *pyle*.

The ‘prepare’ paradigm shows why the loss is not simply contraction of
two vowels. Early syncope in \emph{*-CijV-} protects the *w* of [ġierwan]{.iv lang=oe sort=gierwan role=comparison_form}
‘prepare’; syllabic \emph{*i} in the finite stem instead permits loss
after a consonant. In the past this opens the preceding syllable,
and the medial vowel survives the later general syncope after a light
syllable. The Exeter Book directly attests the simplex preterite
[ġierede]{.iv lang=oe sort=gierede role=evidence_form} ‘adorned’ in Riddle 26. The inherited third singular
\emph{*gárwidē} gives this outcome in both models
[@KrappDobbie1936, pp. 193--194, l. 13;
@RingeTaylor2014, pp. 258--260, 299]. Hatton [ġeġierede]{.iv lang=oe sort=gegierede role=evidence_form} and Cotton
[ġeġirede]{.iv lang=oe sort=gegirede role=evidence_form} ‘clad’, agreeing with plural *sacerdas* ‘priests’, directly
attest the labial-less stem in a participle, not the simplex finite
preterite [@Sweet1871, pp. 92--93; @RingeTaylor2014, pp. 258--260,
299]. The nearby [ġeġearwað]{.iv lang=oe sort=gegearwad role=comparison_form} ‘prepares’ shows the competing *w*-bearing
stem; Campbell distinguishes retention in the protected environment
from paradigm levelling [@Campbell1959, pp. 327--328]. The attested
participle is not selected here: the fully prefixed ancestral input
is less secure than the stage-local account of the labial loss.

The former sea-only displacement supplied two distant implementation
limits: before [SC020 EAFFinalZDeletion](#rule-EAFFinalZDeletion)
or after [SC063 OEHighVowelApocope](#rule-OEHighVowelApocope),
that older final-only rule yielded [*sǣw*]{.pred} rather than expected
OE *sǣ* 'sea'. Those receipts remain historical evidence for the former
implementation, not current tests of the adopted noninitial environment.
In particular, they do not independently demonstrate that the present
rule requires final \emph{z}-deletion to expose its target. Its placement
after mutation and before general syncope rests on the cited histories,
not on promoting the former rule's displacement bounds.
