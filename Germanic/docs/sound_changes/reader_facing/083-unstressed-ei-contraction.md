# Unstressed ei-contraction

## SC083. Contraction of unstressed \emph{ei} (`OEUnstressedEIContraction`) {#rule-OEUnstressedEIContraction}

In the weak suffix of verbs such as [macian]{.iv lang=oe sort=macian role=evidence_form} ‘make’, earlier rounded
vocalism was shortened and unrounded. Unstressed \emph{*-ej-} >
\emph{-ij-}; further loss of the vowel was restricted to forms with a
following heavy syllable. Early spellings with \emph{i} or \emph{iġ}
reflect the distinction [@RingeTaylor2014, p. 228].

```foma
define OEUnstressedEIContraction FootCtx([
    {*e} -> 0 || EnglishStarVocalic [EnglishStarConsonant | EnglishPalatalConsonant]+ _ {*i}
]);
```

The preceding rule represents the weak sequence as \emph{e.i}. Removing
\emph{e} in that representation approximates the historical weak-vowel
development in [borian]{.iv lang=oe sort=borian role=evidence_form} ‘bore’ and [liccian]{.iv lang=oe sort=liccian role=evidence_form} ‘lick’; the finite Vespasian
gloss [liciað]{.iv lang=oe variety=merc sort=liciad role=evidence_form} ‘lick’ independently attests the suffix
[@RingeTaylor2014, pp. 32, 35, 228; @Sweet1885, p. 286 (Ps. 71:9)].
The foot restriction keeps one annotated pretonic syllable outside the
context that licenses deletion. This prevents its vowel from licensing
loss of \emph{e} in the stressed root after earlier rules remove the
root's overt accent. In Mercian [ġeċēð]{.iv lang=oe variety=merc sort=geced role=comparison_form} ‘calls’, the sequence arose
inside the stressed root after loss of \emph{w} and developed a long
vowel, not the weak outcome [@Campbell1959, §237.1b;
@RingeTaylor2014, pp. 260, 318]. The foot marker does not itself model
that contraction or diagnose stress after an unmarked longer prefix.
The West Saxon third singular [ġeċīġð]{.iv lang=oe sort=gecigd role=comparison_form} ‘calls down’ in the *Pastoral
Care* instead carries the long nucleus and stem-final palatal associated
with the fuller stem. Model A and B2 leave the inherited singleton inputs
of the present and participle unchanged at this boundary. The finite
comparison remains a control on stress, not a selected derivation of the
levelled West Saxon form [@Sweet1871, pp. 38--39; @Campbell1959, pp. 100, 328].
The simplex infinitive [ċīeġan]{.iv lang=oe sort=ciegan role=comparison_form} ‘call’ illustrates the donor: labial
gemination gives rise to a diphthong and a palatal glide, whereas
the inherited finite stem has singleton \emph{*w}. The constructed
prefixed infinitive does not independently palatalize the root onset
in either model. The observed prefixed spelling cannot distinguish
transmission of the onset with the fuller stem from an independently
conditioned palatalization [@RingeTaylor2014, pp. 203--206, 247, 260].

The Mercian result does not license a West Saxon stressed medial
contraction. The early glosses assigned to ‘strew’ may instead reflect
vocalization of *g*; neither the gloss tradition nor the later meter
settles the ancestry and quantity of a West Saxon finite cell
[@Pheifer1974, p. lxxii, §59.2 n. 1; @HoggGrammar1992, pp. 174--175, §5.133 n. 2].
The Anglian ‘strike’ form supports length-producing contraction after
loss of \emph{*h}, but its West Saxon counterpart retains the consonant.
In ‘flock’, the vowel after the dental was already long, so it is
not evidence for the relative timing of contraction and loss of short
high vowels [@RingeTaylor2014, pp. 259, 317--318].

Moving this rule before [SC082 OEIntervocalicJVocalization](#rule-OEIntervocalicJVocalization)
makes the reconstructed inputs [búrōjaną]{.recon} ‘bore’ and
[líkkōjaną]{.recon} ‘lick’
yield [*boreian*]{.pred} and [*licceian*]{.pred} instead of the attested
forms. This establishes that the two executable steps must be ordered in
that way for these weak forms, not that the consonant became a separate
vowel historically. No new failure was found towards
[SC087 OERMetathesis](#rule-OERMetathesis) within the tested range.
