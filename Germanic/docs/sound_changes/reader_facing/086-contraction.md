# Contraction of adjacent vowels

## SC086. Contraction of the resulting hiatus (`OEContraction`) {#rule-OEContraction}

The rule contracts selected vowel pairs, including those left by
[SC085 OEHLoss](#rule-OEHLoss).

```foma
define OEContraction [
    {*īo} {*a} -> {*īo},
    {*īo} {*æ} -> {*īo},
    {*éo} {*a} -> {*ḗo},
    {*ḗo} {*a} -> {*ḗo},
    {*éa} {*a} -> {*ḗa},
    {*ḗa} {*a} -> {*ḗa},
    {*eo} {*æ} -> {*ēo},
    {*ēo} {*æ} -> {*ēo},
    {*éo} {*æ} -> {*ḗo},
    {*ḗo} {*æ} -> {*ḗo},
    {*a} {*a} -> {*ā},
    {*e} {*e} -> {*ē},
    {*i} {*i} -> {*ī},
    {*o} {*o} -> {*ō},
    {*u} {*u} -> {*ū},
    {*ea} {*a} -> {*ēa},
    {*ēa} {*a} -> {*ēa},
    {*eo} {*a} -> {*ēo},
    {*ēo} {*a} -> {*ēo},
    {*eo} {*o} -> {*ēo},
    {*ēo} {*o} -> {*ēo},
    {*éo} {*o} -> {*ḗo},
    {*ḗo} {*o} -> {*ḗo},
    {*ā} {*a} -> {*ā},
    {*ā} {*e} -> {*ā},
    {*ē} {*a} -> {*ē},
    {*ē} {*e} -> {*ē},
    {*ḗ} {*a} -> {*ḗ},
    {*ḗ} {*e} -> {*ḗ},
    {*ī} {*a} -> {*ī},
    {*ī} {*e} -> {*ī},
    {*ḯ} {*a} -> {*ḯ},
    {*ḯ} {*e} -> {*ḯ},
    {*ō} {*a} -> {*ō},
    {*ō} {*e} -> {*ō},
    {*ū} {*a} -> {*ū},
    {*ū} {*e} -> {*ū}
];
```

### Dorsal loss and the quantity of the result

The disappearance of the dorsal and the contraction of the vowels
are separate. The earlier vowel may already be long, as in the
infinitive [flēon]{.iv lang=oe sort=fleon role=evidence_form} ‘flee’, or newly broken and short, as in [sēon]{.iv lang=oe sort=seon role=evidence_form}
‘see’. In *sēon*, breaking gives the short nucleus of \emph{*seohan};
loss gives \emph{*seoan}, still with hiatus; contraction makes the
first nucleus long. In *flēon*, the long diphthong was present before
the dorsal fell. [slēan]{.iv lang=oe sort=slean role=comparison_form} ‘strike, slay’ and [tēon]{.iv lang=oe sort=teon role=comparison_form} ‘pull, draw’ give
further comparisons with different first vowels. The acute in the
formal rule records supplied accent, not a historically distinct
contraction or a second set of witnesses. It is carried from the
short or already long first element onto the long result
[@Campbell1959, pp. 98--100, §§234--235;
@RingeTaylor2014, pp. 314--316].

### Front and back weak vowels

The West Saxon third singular subjunctives [flēo]{.iv lang=oe sort=fleo role=evidence_form} ‘may flee’
and [sēo]{.iv lang=oe sort=seo role=evidence_form} ‘may see’, and the direct form *sēo* ‘pupil of the
eye’, support a broken nucleus before the reconstructed front
weak vowel as well as a back weak vowel in the infinitives.
The early Mercian ‘see’ forms need not share that immediate
input: smoothing had already replaced the diphthong before
the dorsal fell. Compare [fēo]{.iv lang=oe sort=feo role=comparison_form} ‘wealth, dative’, supported by
West Saxon and a likely Surrey witness, with the disputed
exact weak-vowel reconstruction. The contracted vowel is much
better supported than every executable spelling of its tail.
These comparisons do not license a rule for every front
vowel sequence [@HoggGrammar1992, pp. 170--174, §§5.131--135;
@RingeTaylor2014, pp. 315--317].

### The broken long high diphthong

The infinitive of ‘thrive’ and the plural subjunctive both
gave \emph{*þīon} in West Saxon, but not from the same weak vowel.
Ringe and Taylor reconstruct \emph{*þīohan} for the infinitive and
\emph{*þīohæn} for the subjunctive. After dorsal loss, short *a*
and short *æ* each contracted with the preceding long \emph{*īo}.
For the participle, the Hatton text of the *Pastoral Care* gives
[ðionde]{.iv lang=oe sort=dionde role=evidence_form} 'thriving', and the Cotton text gives [ðeonde]{.iv lang=oe sort=deonde role=evidence_form} 'thriving'.
The plural indicative
[þeoþ]{.iv lang=oe sort=theoth role=evidence_form} 'they thrive' is the gloss on *pollent* in the *Liber Scintillarum*.
Neither is an attestation of the simplex infinitive [@Sweet1871, pp.
86--87, l. 25; @Rhodes1889, p. 221, l. 1].
The infinitive [onwrīon]{.iv lang=oe sort=onwrion role=evidence_form} ‘uncover’, also recorded in Kentish, gives
an independent back-vowel comparison. The comparative forms place
the long vowel before breaking; the spellings alone do not measure
quantity. In West Saxon the resulting \emph{*īo} later merged with
\emph{*ēo}, giving *þēon* ‘thrive’ and *onwrēon* ‘uncover’; see
[SC118 OEWsIoMerger](#rule-OEWsIoMerger)
[@RingeTaylor2014, pp. 315--316; @BosworthToller1898, p. 762].

The reconstructed simplex of ‘lend’ gives the same back-vowel
development: \emph{*līohan}, \emph{*līoan}, \emph{*līon}, and
\emph{*lēon}. This does not derive a prefixed Old English witness.
The reconstructed short-*æ* comparison for ‘thrive’ tests contraction
at this stage. The input grammar does not yet admit the full plural
subjunctive reconstruction, and plain *e* is not a substitute for its
short *æ*. The rule does not absorb short high vowels
[@RingeTaylor2014, pp. 178--179, 315].

### Other sources of hiatus

The source of the hiatus is not an input symbol in this rule.
In *þrīe* ‘three’, for example, the model starts the rule with
two identical *i* vowels after the preceding handling of a
palatal glide. Other historical cases of contraction do follow
loss of \emph{*w} before a high front vowel, but a common date
with contraction after dorsal loss is not established, and
some examples are also compatible with syncope or apocope.
Compare Mercian *geceð* ‘calls’ with West Saxon *gecigð*
‘calls down’: the latter has a stem consonant from its
paradigm, not the same hiatus pending contraction. An
additional replacement for such unlike front vowels would
require its own evidence [@Campbell1959, pp. 98--100, 328;
@RingeTaylor2014, pp. 259--260, 318].

### Retained hiatus and the ordering evidence

Clay exposes the separate states. Épinal 3 [thohae]{.iv lang=oe sort=thohae role=evidence_form} 'clay' and Corpus 207
[thoae]{.iv lang=oe sort=thoae role=evidence_form} 'clay' are the diplomatic spellings [@Sweet1885, pp. 36, 41].
Ringe and Taylor's normalized *thōhæ* 'clay' passes through attested
hiatus *thōæ* 'clay' before contracted [þō]{.iv lang=oe sort=tho role=evidence_form} 'clay'
[@RingeTaylor2014, p. 314, §6.9.3].
The front ending is present before loss; contraction follows the hiatus
state, rather than being inseparable from the disappearance of the
fricative. In the current executable trial, the hiatus vowels are
\emph{ō + e}, and this rule contracts them to the long back vowel.
This models the sequence, not a proof that written \emph{ae} equals
unstressed \emph{e}; see
[SC073 OEUnstressedAEMerger](#rule-OEUnstressedAEMerger).

The dative plural [wlōum]{.iv lang=oe sort=wloum role=comparison_form} 'fringe' is an attested hiatus comparison,
discussed with its h-bearing counterpart under
[SC085 OEHLoss](#rule-OEHLoss). Ringe and Taylor's contracted
\emph{*wlōm} 'fringe' is reconstructed, not an attested endpoint in the
cited texts [@RingeTaylor2014, p. 314, §6.9.3].
The evidence to preserve here is the hiatus with both segments of
\emph{-um} retained, not an additional contraction target.

Moving contraction before [SC085 OEHLoss](#rule-OEHLoss) makes PGmc [fléuxaną]{.recon} ‘flee’ yield [*flēoan*]{.pred} rather than expected OE *flēon* 'flee', PGmc [sláxaną]{.recon} ‘slay’ yield [*sleaan*]{.pred} rather than expected *slēan* 'slay', PGmc [téxun]{.recon} ‘draw’ yield [*teoon*]{.pred} rather than expected *tēon* 'draw', and PGmc [táixōn]{.recon} ‘toe’ yield [*tāe*]{.pred} rather than expected *tā* 'toe'. The derivations require [SC086 OEContraction](#rule-OEContraction) to follow [SC085 OEHLoss](#rule-OEHLoss). Moving it later within the tested range before [SC087 OERMetathesis](#rule-OERMetathesis) creates no new failure.
The more distant [SC078 OEWeakTailReduction](#rule-OEWeakTailReduction)
relation establishes only that weak-tail reduction precedes contraction.
