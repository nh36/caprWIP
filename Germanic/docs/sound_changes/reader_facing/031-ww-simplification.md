# Inherited short-vowel-plus-geminate-glide reanalysis

## Historical discussion

Inherited geminate glides after short vowels underwent reanalysis in
Proto-West Germanic: the first glide became the offglide of a diphthong,
while the second remained consonantal. This is not simply deletion of one
\emph{w}, and it is not the later English realization of the new diphthong.
Ringe and Taylor distinguish those histories explicitly; Fulk specifies
the short-vowel environment ([@RingeTaylor2014, pp. 41--42, 65--66,
171--175; @Fulk2018, p. 117]).

Coronal assimilation feeds the change in *fēower* 'four' and *ēow* 'you':
[SC008 PWGmcCoronalWAssimilation](#rule-PWGmcCoronalWAssimilation) supplies
the geminate that becomes \emph{eu+w} or \emph{iu+w}. Inherited geminates
also supply the histories of *ċēowan* 'chew', *dēaw* 'dew' and *hēawan*
'hew'. The resulting diphthongs enter the separate English realization
described under [SC032 OEDiphthongLeveling](#rule-OEDiphthongLeveling)
([@RingeTaylor2014, pp. 41--42, 65--66, 172--175;
@Campbell1959, pp. 45--47]).

Homorganic \emph{uww} requires a separate quantity decision. We adopt
Ringe and Taylor's preferred long-\emph{u} account for *sċūwa* 'shadow',
but retain their qualification of its evidence rather than treating the
quantity as independently certain. Hypothetical inherited long-vowel-plus-
\emph{ww} sequences are not additional reconstructed witnesses: the held
description specifies inherited geminates after short vowels. The
parallel inherited \emph{jj} development is independently governed and
is not changed here ([@RingeTaylor2014, pp. 65--66; @Fulk2018, p. 117]).

### The inherited stem of ‘show’

The infinitive [sċēawian]{.iv lang=oe sort=sceawian role=comparison_form}
'show' belongs with the retained-glide examples in Campbell and
Brunner. Old Saxon [skauwon]{.iv lang=os sort=skauwon role=comparison_form}
'show' in Luick's comparison and Old High German
[scouwōn]{.iv lang=ohg sort=scouwon role=comparison_form} 'show'
preserve evidence for an offglide followed by consonantal \emph{w}
outside English. The variant Old Saxon spelling *skawon* 'show'
does not independently measure the duration of the ancestral glide.
Orel and Kroonen prefer a singleton derivative alongside Gothic
*us-skaws* 'sober'; the adjective establishes neither that the
verb had the same consonant quantity nor when its geminate arose.
The relevant class-II vowel separates the root from \emph{j} in the
infinitive, and the two finite forms have no \emph{j} to trigger
gemination. The geminate account explains all three through the
existing reanalysis; there is no general lengthening of short
prevocalic \emph{aw}
[@Campbell1959, p. 45; @SieversBrunner1965, p. 49;
@Luick1914, pp. 115--116; @Orel2003, p. 337; @Kroonen2013, p. 442].

## SC031. Inherited short-Vww reanalysis (`OEWWSimplification`) {#rule-OEWWSimplification}

```foma
define OEWWSimplification Ctx([
    [
    {*a} {*w} {*w} -> {*au} {*w},
    {*á} {*w} {*w} -> {*áu} {*w},
    {*e} {*w} {*w} -> {*eu} {*w},
    {*é} {*w} {*w} -> {*éu} {*w},
    {*i} {*w} {*w} -> {*iu} {*w},
    {*í} {*w} {*w} -> {*íu} {*w},
    {*u} {*w} {*w} -> {*ū} {*w},
    {*ú} {*w} {*w} -> {*ū} {*w}
]
]);
```

The transport wrapper carries an independently selected sentence context
outside the segmental rewrite; it adds no reconstructed sound and does not
condition the reanalysis. Acute and unmarked spellings are notation
variants, not alternatives in sentence stress. The retained executable
name likewise does not determine the historical stage.

The modeled position after coronal assimilation and before j-gemination
is a representative serialization that keeps inherited/coronal-created
geminates distinct from the subsequently created j-path. It is not a
newly proved strict chronology between the whole events. *Hīeġ* 'hay'
and reconstructed West Saxon strew retain the separately adjudicated
[SC029 OEAwwjResolution](#rule-OEAwwjResolution) path. *Hīew* 'hue'
has distinct j-created reanalysis at
[SC033 OEEwLongDiphthong](#rule-OEEwLongDiphthong) and long-io
realization at [SC110 OEJGlideIO](#rule-OEJGlideIO).
The retained [SC106 OEJWWSimplification](#rule-OEJWWSimplification)
compatibility operation is no longer fed by hue
([@Campbell1959, pp. 45--47; @RingeTaylor2014, pp. 173, 250]).

For you, early \emph{iu+w} now reaches
[SC098 PWGmcUnstressedWordFinalIApocope](#rule-PWGmcUnstressedWordFinalIApocope).
Its weak-final context, not the former presence of literal \emph{ww},
licenses apocope before mutation. Earlier source-backed reanalysis thus
coexists with genuine prosodic conditioning rather than an output-restoring
segment proxy ([@RingeTaylor2014, pp. 41--42, 55, 57--58]).
