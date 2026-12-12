# Old English contextual interface and representation closeout

The comparison reference is the consolidated engineering revision
`7af8ab7d820b756735024a2841bc5ff2faac6090`. The separate SC098 artifact
was reviewed at `f307ea6d39e14c7613892eeaf9eb64254d4397de`; the
unaccented fronted-au repair was reviewed at
`8df902a1dde99594bb0dd90fe224dd91a1d6e8aa`. The earlier
[contextual compilation review](FOMA_CONTEXTUAL_COMPILATION_REVIEW.md)
describes the unchanged constituent corrections and their proofs.

## Interface

The ordinary A and B2 artifacts still serve citation and weak-final
requests. The optional artifacts serve only explicitly weak-nonfinal
requests. The latter validate a recipe hash and a binary hash and are
provisioned independently:

```sh
docker compose exec -T backend python3 tools/build_germanic_models.py --nonfinal
docker compose exec -T backend python3 tools/check_nonfinal_application.py --editor
```

Omit `--editor` to check the provisioned binaries without another Foma
compilation. Default editor text does not build the sidecar; select
**Include nonfinal FST on load** to generate text that can build it.
The internal application reports an unavailable nonfinal artifact only
when that lane is requested. A sidecar attaches no new historical
status to the result: *ízwiz* → *īei* in the nonfinal lane is a
computational prediction, not an attestation.

## Representation repair

`ContextSegments` now carries the existing atomic `*aeu`, alongside
`*áeu`, from SC030 to SC032. No new mapping or surface symbol was
introduced. The notation encodes fronted *au* as one symbol, not a
historical triphthong. The new `àa-mawą` → `āmēa` prediction illustrates
the restored handoff; it does not add an item to the frozen corpus.

The reached SC030 checkpoint is unchanged: it already emits `*aeu`.
The first reached relation extension occurs at `OEEwLongDiphthong`,
which now passes `*à*a*m*aeu` unchanged. SC032 subsequently emits
`*à*a*m*ēa`. At both checkpoints, and at SC063 and preconsonantal
degemination (both direct users of the context inventory), the complete
previously supported relation is preserved. In the accented control,
`galáubijaną` still gives `ġelīefan`.

Of the 126 canonical exports, 49 have unchanged normalized
serializations and two (*awj* resolution and au brightening) have
unchanged paired graphs despite different serialization. The other 75
have different graphs: the 73 checkpoints from `OEEwLongDiphthong`
through the final surface stage, and the two English production
endpoints. A different paired graph is not by itself evidence of a
changed prediction on an old input.

The relation comparison distinguishes equality of complete serialized
networks, equality of validated paired-label graphs, and genuine
extensions. For any enlarged endpoint, it checks both upper-domain
subtractions and compares the candidate restricted to the old upper
domain with the old complete relation. Reported state and arc counts
describe the added upper-domain automata, not numbers of new words.

The production Old English and Modern English endpoints preserve the
complete relation on their old domains. The two upper-domain additions
have 12,707 states / 167,503 arcs and 15,848 states / 195,036 arcs,
respectively. `àa-mawą` and `ᵘàa-mawą` now reach `āmēa` and, through the
existing Modern English cascade, `eɪmiːa`. The independently compiled
production German and Dutch networks are unchanged. This is a consequence
of repairing the shared handoff, not a change to the daughter-language
rules.

The independently built ordinary A and B2 endpoints likewise preserve
all previously supported pairs. The added upper-domain graph is
12,707 states / 167,503 arcs for A and 12,712 states / 167,574 arcs for B2.

The two nonfinal endpoints preserve the complete previously reviewed
marked relations on their old domains. A adds a 1,224-state /
16,102-arc upper-domain graph; B2 adds a 1,228-state / 16,151-arc graph.
Both newly derive `ᶜàa-mawą` → `āmēa` and still reject unmarked,
weak-final, and multiply marked lexical inputs in the nonfinal artifact.

The selected trace body is unchanged across all 404 derivations and
122 checkpoints. Both model captures are unchanged apart from the FST
source hash, including the separate 394-entry model-specific panels.
The frozen comparison still has 396 matches, eight documented mismatches,
and no ambiguous selected outputs. No scientific baseline was refrozen.

## Deferred research

[SC074's atomic `*ee` audit](../Germanic/docs/sound_changes/audits/sc074-atomic-ee.md)
records the producer, the first rejection, and the risk of applying a
broader offglide guard to `*io`. SC074 is unchanged; no `*ee` or
standalone nasal-vowel surface reflex is admitted to hide a rejection.

SC079 also remains unchanged and unadjudicated. Its
[formulation history](../Germanic/docs/sound_changes/audits/sc079-formulation-history.md)
is linked from the SC050 handoff in `CURRENT_STATE.md` so the inherited
consonantal *j* versus syllabic *i* distinction is available to future
work. This is not an instruction to move SC079 or begin SC050.
