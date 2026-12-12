# Unstressed \emph{*a}-raising before \emph{*m}

## Historical discussion

North and West Germanic agree in raising the short unstressed vowel immediately before \emph{*m}. I follow Ringe and Taylor in identifying the input as \emph{*a} after the merger of short \emph{*a} and \emph{*o}. Fulk instead describes early unstressed \emph{*o} as the input; the comparative reflexes establish raising more securely than they date it against the earlier vowel merger. Gothic normally preserves the lower vowel. Its exceptional [*ainummehun*]{.iv lang=goth sort=ainummehun role=evidence_form} ‘anyone’ beside [*ainamma*]{.iv lang=goth sort=ainamma role=evidence_form} ‘one’ could reflect separate raising or a more limited precursor in a weakly stressed position [@RingeTaylor2014, pp. 17--18; @Fulk2018, pp. 16, 81--82].

The best controls are independently reconstructed a-stem dative plural [dágamaz]{.recon .iv lang=pgmc sort=dagamaz role=comparison_form} 'days' and instrumental plural [dágamiz]{.recon .iv lang=pgmc sort=dagamiz role=comparison_form} 'days'. In Northwest Germanic they had \emph{*-umaz} and \emph{*-umiz}; after West Germanic loss of final \emph{*z}, the dative lost final \emph{*a} and the instrumental initially retained final \emph{*i}. The later merged case usually shows the dative ending. Neither a form that already contained \emph{*u} nor a form that acquired \emph{-um} by levelling need have undergone this raising. Campbell's account of preserving unstressed \emph{u} before \emph{m} concerns that later survival, not the ancestry of every merged plural [@Ringe2017, p. 300; @RingeTaylor2014, pp. 17, 55--58; @Campbell1959, p. 156, §373].

## SC005. Unstressed \emph{*a}-raising before \emph{*m} (`PNWGmcAToUBeforeM`) {#rule-PNWGmcAToUBeforeM}

```foma
define PNWGmcAToUBeforeM Ctx([
    [
    {*a} -> {*u} ||
    EnglishStarVocalic EnglishStarConsonant+ _ {*m}
        [0 | {*i} | {*z} | [{*i}|{*a}] {*z}] .#.
]
]);
```

The selected dative [skúldramaz]{.recon .iv lang=pgmc sort=skuldramaz role=evidence_form} 'shoulders' raises to \emph{*skúldrumaz}. It yields attested [*sċuldrum*]{.iv lang=oe sort=sculdrum role=evidence_form} 'shoulders' after loss of the final \emph{*z} and \emph{*a}. Starting with the already raised \emph{*skúldrumaz} would miss the operation. In the parallel instrumental [skúldramiz]{.recon .iv lang=pgmc sort=skuldramiz role=comparison_form} 'shoulders', the raised vowel protects final *i* from [SC006 PWGmcEarlyIApocope](#rule-PWGmcEarlyIApocope); the model predicts [*sċyldreme*]{.pred}, not a separate attestation. The dative preserves the unmutated root; the northern spelling *scyldrum* 'shoulders' is also susceptible to independent postpalatal fronting [@Sweet1871, p. 52, l. 1; @Kroonen2013, p. 450; @SieversBrunner1965, p. 66].

The independent nominal example is ON [*dǫgum*]{.iv lang=on sort=dogum role=evidence_form} 'days', OE [*dagum*]{.iv lang=oe sort=dagum role=evidence_form} 'days', OS [*dagun*]{.iv lang=os sort=dagun role=evidence_form} 'days', OHG [*tagum*]{.iv lang=ohg sort=tagum role=evidence_form} 'days', beside Gothic [*dagam*]{.iv lang=goth sort=dagam role=evidence_form} 'days'. Hatton *æfter his dagum* ‘after his days’ supplies a syntactic dative, not just another spelling of the lemma [@Sweet1871, p. 39, l. 5].

The strong-adjective dative singular ON [*góðum*]{.iv lang=on sort=godum role=evidence_form} 'good', OE [*gōdum*]{.iv lang=oe sort=godum role=evidence_form} 'good' and OS [*gōdum*]{.iv lang=os sort=godum role=evidence_form} 'good' compare with Gothic [*godamma*]{.iv lang=goth sort=godamma role=evidence_form} 'good'. This has the same immediately following nasal, but in inherited \emph{*-ammai}; loss of the last syllable remains a separate problem, and OHG remodelled its ending on the determiner. First-plural ON [*berum*]{.iv lang=on sort=berum role=evidence_form} 'we carry' and OHG [*berumēs*]{.iv lang=ohg sort=berumes role=evidence_form} 'we carry' compare with Gothic [*baíram*]{.iv lang=goth sort=bairam role=evidence_form} 'we carry'. The northern West Germanic languages generalized the third-plural form, so an Old English first plural is not a direct witness of the old verbal ending [@RingeTaylor2014, p. 17].

The definition implements the narrower word-edge shapes needed for the inherited plurals. The adjective and verbal parallels support the conditioning and Northwest Germanic scope; they do not justify adding an unconditioned repair for their later English endings.
