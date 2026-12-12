# Early i-apocope

## Historical discussion

Old English [geoguþ]{.iv lang=oe sort=geoguth role=evidence_form} ‘youth’ and [duguþ]{.iv lang=oe sort=duguth role=evidence_form} ‘troop’ have no trace of the i-mutation expected from their inherited final *i*. In ‘youth’, the sequence \emph{*jugunþi} lost the last vowel before medial nasal loss. The case is evidence from the unchanged vowels, not merely from the absence of an ending. Sievers and Brunner infer early loss of *i* in the third and fourth syllables, whether originally final or followed by *z*, but note Anglian reflexes of \emph{*miluki} ‘milk’ and \emph{*aluþi} ‘ale’ with evidence of a surviving trigger. They find the date of comparable *u*-loss less secure because it cannot be diagnosed by front mutation [@SieversBrunner1965, pp. 123--124; @Campbell1959, p. 140; @RingeTaylor2014, p. 141].

## SC006. Early i-apocope (`PWGmcEarlyIApocope`) {#rule-PWGmcEarlyIApocope}

The protected penultimate sequence is plain short \emph{*i} or \emph{*u}
followed by exactly one consonant. Subtract that sequence from the more
general nucleus-plus-consonants environment:

```foma
define PGmcStarShortHighVowel [{*i}|{*u}];
```

```foma
define PWGmcUnprotectedPenult [
    [PGmcStarVocalic PGmcStarConsonant+]
    - [PGmcStarShortHighVowel PGmcStarConsonant]
];
```

```foma
define PWGmcEarlyIApocope Ctx([
    {*i} -> 0 || PGmcStarStressedVowel PGmcStarConsonant+
        PWGmcUnprotectedPenult
        _ [0|{*z}] .#.
]);
```

The earlier stressed nucleus and its following consonant sequence remain
required, but need not start the word. The target is plain \emph{*i},
at the edge or immediately before edge-final \emph{*z}.

### The protected sequences

Ringe and Taylor propose that in Proto-West Germanic, word-final short high vowels in the third and later syllables escaped loss when a single nonsyllabic intervened between two short high vowels. Their four protected sequences are \emph{*-iCi}, \emph{*-iCu}, \emph{*-uCi}, and \emph{*-uCu}. A consonantal glide counts as one nonsyllabic: \emph{*-iju} is protected, and in the unremodeled oblique of ‘son’ the continental evidence supports \emph{*-iwi}. The northern West Germanic replacement \emph{*-awi} permits loss instead. A group of two consonants, including two glides if both survive, is not a singleton. The *nþ* of ‘youth’ therefore permits loss even after short *u*. Present plural \emph{*-anþi} and weak class-II singular \emph{*-ōsi, *-ōþi} likewise permit it; the latter have a long preceding vowel rather than a short high one. The early loss in [skáwwōθi]{.recon} ‘shows’ concerns the ending, independently of the inherited root history in [SC031 OEWWSimplification](#rule-OEWWSimplification). Displacement against the former singleton proxy does not establish a lower chronology bound [@RingeTaylor2014, pp. 55--58].

The old analysis treated early loss as more general, including the final *i* of plural instrumental endings. Ringe and Taylor distinguish instrumental \emph{*-umi, *-imi} from \emph{*-ōmi}, and the inherited instrumental from dative \emph{*-um}. Old English *twǣm* ‘two’ and *þǣm* ‘those’ attest mutation in the instrumental family, although neither is trisyllabic. In ‘shoulder’, the retained instrumental vowel can mutate the root. The inherited dative instead supplies the unmutated stem and ending of [sculdrum]{.iv lang=oe sort=sculdrum role=evidence_form} ‘shoulders’. Northumbrian [scyldrum]{.iv lang=oe variety=north sort=scyldrum role=evidence_form} ‘shoulders’ is not decisive: Sievers and Brunner and Luick treat it under fronting after palatal *sc*, a competing explanation that does not require the former instrumental trigger. The case merger could spread a dative ending to an instrumental cell, but the English spellings do not establish that the two sources were actually combined in this word [@RingeTaylor2014, p. 58; @SieversBrunner1965, p. 66; @Luick1914, pp. 229--230].

### Early survival and later loss

The regular dative of ‘shoulder’ is now selected; the instrumental
remains an independent test of protection. The same distinction holds
for ‘net’ and ‘bed’: the inherited instrumental plural retains *i*,
whereas the inherited dative supplies the attested ending without that
trigger. See [SC005 PNWGmcAToUBeforeM](#rule-PNWGmcAToUBeforeM).

Inherited strong present \emph{*-isi, *-iþi} and the endings in \emph{*-iju} (including the heavy-root class-I weak first singular and certain nominal cells) are retention comparisons, not exceptions based on word class. The later retention or deletion of both weak vowels in a particular English dialect poses a different problem. Ringe and Taylor derive the syncopated strong forms by medial syncope and quantitative apocope, followed where needed by analogical renewal; Fulk argues that pronoun-conditioned erosion and dialect-specific leveling explain important parts of that distribution. The early-retention hypothesis can be tested independently of adopting one universal later order. The nominal suffix in \emph{*strangiþu} ‘strength’ supplies a corresponding \emph{*-iCu} comparison. Conversely an inferred late restoration of final *u*, such as the model of short nominatives supplying the ending in ‘soul’, is not evidence that the earlier vowel actually survived [@RingeTaylor2014, pp. 55--57, 292--293; @Fulk2010, pp. 132--136; @Fulk2018, pp. 91--94].

Historically, final *z*-loss and loss of nasalization had already exposed or merged endings before this change, as in Proto-West Germanic \emph{*gasti} ‘guest’ and \emph{*sunu} ‘son’. These disyllables do not undergo early deletion. The executable rule still sees *z* on some forms and treats it as an edge proxy; it does not assert that early loss happened before historical *z*-loss. The adopted restriction implements the independently supported short-high protection against early *i*-loss in the represented third-syllable environment. The broader loss of unprotected *u* and the exact behavior in longer or compound prosodic domains are not implemented. [SC124 PNWGmcFinalHighShort](#rule-PNWGmcFinalHighShort) can supply short *i* before this point. In [bend]{.iv lang=oe sort=bend role=evidence_form} ‘fetter’ its disyllabic position protects it here, but it still triggers mutation and is lost by [SC063 OEHighVowelApocope](#rule-OEHighVowelApocope). The inherited formation of ‘bliss’ reaches early retention too, but requires additional later syncope and cluster history; it is not a selected application [@RingeTaylor2014, pp. 14--15, 55--58, 285--286, 292--293].
