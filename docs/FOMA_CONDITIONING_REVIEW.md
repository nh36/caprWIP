# Conditioning environments: engineering review

## Identity, question and scope

Base: Campaign VII report `b63c517ea80493742626ccafd84dc698dcc3a904`;
integration candidate `43f15c5536146ce50f2ec91a112758797c619de3`.
This review asks whether the accepted relations can be read more readily
without changing what they admit, return, or expose to later stages.
Any difference in either tape, ambiguity, accepted derivation, or executable
stage order falsifies equivalence. No registry verdict, selected input,
historical scope, or chronology edge is changed.

## Diagnosis: where the rule sees the edge

The segment alphabet for the wrappers is
`[[EnglishStarAlphabet - [{*ᵘ}|{*ᶜ}]] | {*áeu}]`;
`ContextSegmentRun` is zero or more such segments. The explicit `*áeu`
keeps that transient nucleus visible. This is a restriction on the
input to the inner relation, not a reconstruction inventory, output
filter or historical prosodic domain. Identity prefixes outside `T`
are separately carried on both tapes:

| Wrapper | Prefix passed around `T` | Input of `T` |
|---|---|---|
| `SentenceCtx(T)` | Zero or one initial `*ᵘ` or `*ᶜ` | Remaining input in `[ContextSegments \| {*ᶠ}]*`; `T` can see `*ᶠ` and may impose narrower admission. |
| `Ctx(T)` | The same sentence prefix and an optional initial `*ᶠ` | Remaining `ContextSegmentRun`; the inner rule sees the full segmental word. |
| `FootCtx(T)` | The same sentence prefix; optionally `*ᶠ` followed by `OEAnyConsonant* EnglishStarVocalic` | Remaining `ContextSegmentRun`; on marked input the inner edge follows the first nucleus. The initial coda is not separately parsed away. |

`backend/oe_input_context.py` prefixes the independent retrieval context:
bare for stressed-final, `ᵘ` for unstressed-final, `ᶜ` for
unstressed-nonfinal. `EnglishProtoNative` maps these to starred labels.
Only the selected weak-final row for *ēow* uses an explicit annotation
in the current metadata. SC098 sees the actual prefix, drops `*ᵘ` after
the weak-final operation, and maps a leading `*ᶜ` to a trailing `*ᶜ`.
That suffix survives only relations that admit it: `Ctx` and `FootCtx`
do not. In particular SC063's cleanup is **inside** `FootCtx`, so an
isolated trailing `*ᶜ` is rejected by the input filter and a leading
`*ᶜ` stays outside the cleanup. Do not promise end-to-end nonfinal
admission based on the cleanup clause or on the existence of the
backend encoding. No new nonfinal interface behavior is proposed.

`OEStressFootContext` is the producer of `*ᶠ`. It requires an optional
onset, one of plain `*a *e *i *o *u *æ`, a nonempty consonant run, an
acute nucleus from `OEHeadedVowel`, and an admitted tail. It prepends
the marker to the whole matching string. It is not a prefix lookup,
does not infer stress from the absence of an accent, and does not
re-mark every later component. `SentenceCtx` lets SC035, SC073 and
SC076 inspect the mark explicitly; SC085 strips it **after** its
foot-scoped replacement. SC062 is the technical prosodic stage,
SC113 is the annotation stage, and neither is an independent published
syncope rule. Ordinary nonhigh syncope is SC114. `Ctx` and `FootCtx`
are retained: names suggesting merely a new segmental alphabet or a
fully parsed stress foot would hide the different identity prefixes.

### Distribution across the 127 baseline listings

In the `Ctx` row, an SC number denotes its sole direct listing except
where a particular component is specified. Mixed scope and explicit
annotation access are recorded separately. A wrapper on a composite
is not permission to move it inside the composition.

| Disposition | Listings |
|---|---|
| `Ctx` directly (65) | SC002, 103, 096, 014, 005, 024, 124, 006, 007, 008, 031, 009, 017, 019, 127, 020, 041, 047, 010, 123, 011, 028, 012, 013, 111 (`FW`), 125, 126, 015, 018, 004, 029, 030, 033, 106, 110, 032, 036 (`OELHWeakRaising`), 039, 064, 042, 107, 043 (`EAFBrightening`), 108, 045, 048, 050, 051, 052 (`OEVelarPalatalization`), 053, 054, 105, 057, 060, 061, 114 (`OESecondaryFrontDecode`), 049, 066, 116, 067, 068, 069, 071, 099, 100, 075. |
| `FootCtx` directly (11) | SC044 (`OEBreaking`), 046, 056, 055 (`OEIUmlaut`), 114 (`OENonHighSyn`), 117, 115, 070, 072, 074, 083. |
| Mixed wrappers (1) | SC059 `OEBackMutation`: foot scope for the first two branches and full segmental scope for the final three. No merging of their serial operations. |
| Wrapper plus marker access/removal (5) | SC035 `OEPrefixAReduction` and SC076 `OEPrefixIReduction`: `SentenceCtx`, explicitly require `*ᶠ`. SC073 `OEUnstressedAEMerger`: `SentenceCtx` plus nested `FootCtx`, explicitly reads `*ᶠ`. SC063 `OEHighVowelApocope`: `FootCtx`, explicit `*ᶜ` cleanup in its argument. SC085 `OEHLoss`: `FootCtx`, then explicit `*ᶠ` deletion outside it. |
| Components reached inside a wrapper (16) | `EAFBrighteningStressed` within SC043; `OEBreakingA`, `EnglishBreakingLContext`, `EnglishBreakingLContextE`, `OEBreakingE`, `EnglishBreakingWContext`, `EnglishBreakingLContextI`, `OEBreakingI`, `OEBreakingLong` within SC044; `OEGFricativePalatal`, `OEVelarPalatalizationKFront`, `OEVelarPalatalizationStops` within SC052; `OEIUmlautFronting`, `EnglishIUmlautThroughU`, `OEIUmlautRaising`, `OEIUmlautDiphthong` within SC055. |
| Unwrapped and reads/moves/removes annotations (1) | SC098 `PWGmcUnstressedWordFinalIApocope` must itself see the sentence prefix. An outer `SentenceCtx` would hide the input needed for that operation. |
| No wrapper at the listing; independently accounted for (9) | SC036 `OEInterStressRaising` delegates to already wrapped `OELHWeakRaising`. SC040 `OEMedUnstressedULowering` serially calls three wrapped phases: `MPFoot` (`SentenceCtx`) sees `*ᶠ` and inserts and removes temporary `ᵇ` markers; `MPULower` uses `FootCtx` and `MPDecode` uses `Ctx`. SC037 `OECompoundLinkingSyncope` and SC065 `OEMedialSyncope` are identity slots. SC086 `OEContraction`, SC087 `OERMetathesis`, SC088 `OEEpentheticVowel`, SC089 `OELateUnstressedAgSuffix`, SC118 `OEWsIoMerger` are downstream of foot cleanup in canonical OE; this explains why these stages need no foot transport, not why a new input filter would be harmless. |
| No wrapper; inherited implementation, rationale not established (19) | SC023, 112, 111 (`PWGmcEndinglessAw`), 097, 003, 022, 026, 027, 102, 025, 104, 101, 078, 079, 080, 081, 082, 109, 016. SC016 also operates after the foot lifetime, but on a mixed written/segmental spelling (initial unstarred `ġ`), so the segmental wrapper is not even the stated alphabet. Some early rules predate foot insertion, but that alone says nothing about sentence markers or universal admission. |

## Conditioning and source decisions

The table records the changes and the expressions singled out by review.
For every other listing in the distribution table, retain the existing
expression, wrapper and publication position: the local correspondences
or named classes already carry the useful distinction, or the apparent
abbreviation does not warrant an independent reusable phonological class.

| Rule or group | Literal interpretation / consumer | Disposition |
|---|---|---|
| SC006 `PWGmcEarlyIApocope` | Original branches were `[[PGmcStarVocalic - [*i \| *u]] PGmcStarConsonant+]` or `PGmcStarVocalic PGmcStarConsonant PGmcStarConsonant+`. Both branches sit after the earlier stressed-nucleus-plus-consonants requirement. Consumed by the early English bundle and both OE models. | Print `PGmcStarShortHighVowel` and `PWGmcUnprotectedPenult`. Subtract short plain high plus singleton from nucleus plus nonempty run. No new anchor; keep target `*i`, optional `*z`, and exact inventories. An explicitly named two-or-more cluster was tested but is unnecessary in the clearer subtraction. |
| SC017 `PNWGmcULowering` | `[EnglishStarConsonantNoJ - EnglishStarNasal] EnglishStarConsonantNoJ*` is a nonempty interval, with no `*j` and initial consonant other than `*m` or `*n`. A later nasal within the interval is not excluded by this expression. | Name the interval; print the definition. Share the plain and acute clause environment once; keep the non-high trigger visible and the grave clause serial. |
| SC046 `OEARestoration` | `OEARestorationIntervening OEARestorationTriggerVowel - OEARestorationIntervening OEARestorationWeakTailVowel` subtracts entire blocking sequences, not an altered trigger-vowel inventory. | Name and print the entire right context; preserve both serial foot operations and the initial anchor of the plain branch. |
| SC059 `OEBackMutation` | `[EnglishStarLabial \| EnglishStarLiquid]` occurs in all five clauses. Plain `*u` for the e-series and `EnglishBackMutationTrigger` for the æ-series are distinct. | Name and print one exact union. Keep the two foot and three segmental clauses serial. |
| SC063 `OEHighVowelApocope` | `HvS` is `EnglishStarShortNucleus`; `HvL` adds long diphthongs and `*ô` to long vowels; `HvV` unites the two. `HvH` is long+`C*` or short+`CC+`; `HvI` adds `short C nucleus C+`; `HvP` adds `short C short C` or `short C HvH`. All `C` here mean `OEAnyConsonant`. | Use plain-language names in the book while keeping executable compatibility identifiers. Distinguish single nuclei, multi-nuclear groups and the exhaustively different following context. No new syllabification claim. |
| SC079 `OEJLossAfterHeavy` | `(EnglishStarLongVowel \| EnglishStarDiphthong) [EnglishStarConsonantNoR \| EnglishPalatalConsonant]` actually permits an omitted nucleus; the second branch adds an unrestricted `OEAnyConsonant` before that last class after a short vowel. | Explain the optionality rather than advertise both branches as equivalent to SC063's heavy test. An earlier `*r` can occur; only immediately pre-`*j` `*r` is disallowed. |
| SC114 `OENonHighSyn` | `.#. C* V [C+ V]* C+ _ C V [C \| V \| *ô]* .#.` within the foot; `C` is `OEAnyConsonant`, `V` is `EnglishStarVocalic`. `*ô` is in the tail alternative, not the required right-hand nucleus. | Explain left and right structural tests; keep the actual inventories and serial decoding visible. |
| SC052 palatalization | The `k` subset `[*i \| *ī \| *ḯ]` differs from the `g` stop subset `[*i \| *í \| *ì \| *ī]`. The fricative's preceding `.#.` or `[EnglishStarAlphabet - [*g \| *n \| *ŋ]]` is not a consonant-only test. | Explain the alternatives beside their respective listings, not as one shared “high front” class. Preserve stop/fricative partition and the serial geminate path. |
| SC051 `OESkPalatalization` | The opposite flanks `(EnglishStarConsonant \| .#.)` in its two front-vowel clauses are optional in isolation. For example, `a s k e` and `e s k a` both palatalize, while `a s k a` does not. | Retain. A required flank or merger of the two serial clauses would require a substantive relation check, not a naming change. |
| SC020 `EAFFinalZDeletion` | `.#. ?* EnglishStarVocalic OEAnyConsonant+ [EnglishStarVocalic \| *ô] ?*` tests for separated nuclei; `.#. OEOnset EnglishStarVocalic+ OEAnyConsonant+` tests one contiguous vocalic run and a coda. | Explain both structural alternatives; neither directly matches a stress label. Keep the shared right edge and explicit coda. |
| SC036 `OELHWeakRaising` | `.#. EnglishStarConsonant* [*á \| *é \| *í \| *ó \| *ú] EnglishStarConsonant` is an initial acute short monophthong with one intervening consonant, not every stressed nucleus. See the existing prose under the executable. | Retain. A longer named alias would hide the exact retained five-symbol set. |
| SC071, SC099, SC100, SC117 and other weak-vocalism consumers | `EnglishStarVocalic OEAnyConsonant+` is a preceding nucleus separated by one or more consonants; it says nothing about the nucleus's prominence. Right conditions distinguish finality, absence of an anchor, and the extra trimoric spelling. | Explain once where SC117 combines both flanks; retain the compact expression rather than conflate different right tests under a “medial” macro. |
| SC069 `OEEarlyOShortening` | In `[{*m} \| {*n} ContextSegments]`, `ContextSegments` matches exactly one segment; it is not the starred run. Final `n` is therefore excluded. | Existing chapter already explains the nonfinal `n` restriction. Retain the single-symbol test. |
| SC018, SC097, SC112 monosyllable operations | `MonosyllableRewrite(Mapping,Onset,Coda)` anchors `.#. Onset _ Coda .#.` and applies the supplied pairs. `OEOnset` is `OEAnyConsonant*`, not a claim that every admitted run is a legal historical onset. SC112 instead supplies `EnglishStarConsonant*`. | Existing vocabulary already names the bounded monosyllable operation. Keep its three arguments visible rather than unify the different onset or coda classes. |
| SC060 `OEWsPalatalUmlaut` | Six exact mappings to `*i`, before `OEHCluster .#.` or `OEHCluster EnglishStarFrontVowel`. Both environments and the stressed-to-plain mappings are already printed. | Defer stylistic factoring: no domain change justified; do not combine this unrelated mapping-table cleanup with the conditioning edits. |
| SC087 `OERMetathesis`; SC016 `OEWsPalatalGlide` | Eight explicit vowel permutations share `EnglishStarConsonant _ {*s} {*t}`; four explicit outputs share `.#. ġ _`. Each mapping preserves its input-specific output. | Retain the tables and the spelling layer of SC016. A class-to-class rewrite would admit unwanted outputs. |
| SC011 `PWGmcSyllabicJ`; SC008 `PWGmcCoronalWAssimilation`; SC015 `PNWGmcILowering` | Two mappings per rule share respectively `EnglishStarShortVowel EnglishStarConsonant _ .#.`, `_ {*w}`, and `.#. EnglishStarConsonant* _ [{*z} [EnglishStarConsonant \| .#.] \| {*s} {*t} \| {*r}]`. | Possible literal factoring, not additional phonological vocabulary; no change in this review. |
| SC044 breaking components | `OEBreakingA` repeats one mapping across three named right contexts; `OEBreakingE` has an additional `s _ lk` path in separate plain, acute and grave branches; `OEBreakingI` distinguishes stress outcomes; `OEBreakingLong` repeats the h-context inside two serial groups. | Retain visible trigger names and order. The major linguistic distinctions are the restricted l-, w-, r- and h-contexts and the domain differences, not the number of repeated `||` tokens. |

## Witnesses, literature and verdict

SC006 is the worked case. The attested comparison, adopted history and
its distinction from the executable proxy are unchanged: see the
[SC006 chapter](../Germanic/docs/sound_changes/reader_facing/006-early-i-apocope.md),
especially its protected sequences and instrumental controls (Ringe and
Taylor 2014, pp. 55–58; Fulk 2010, pp. 132–136). The probe strings below
test the formalization; none is a new historical witness. SC063 and SC079
retain their accepted historical accounts and existing citations. An
isolated unexpected application is evidence about the interface, not a
chronology witness or a reason to patch the historical rule.

**Engineering verdict:** retain the historical analyses and the entire
relation; refactor four executable spellings and add five authoritative
helper listings. Both SC006 candidates compiled to the same rule as the
base. The subtraction helper differs in serialized ordering but has
the same canonical paired-label graph as the old union; neither
segmentation ambiguity nor an added boundary is involved.

### Independent staged controls

For these Foma probes each letter shown after a space is one starred
segment (diphthongs count as a single marked nucleus). The probes are
not sent through lexical admission. “Reject” is no output, not identity.

| Inputs | Observed behavior |
|---|---|
| SC006 `á t i k i`, `á t u j i`, `á t u w i z` | Identity: short-high singleton, including singleton glides. |
| SC006 `á t u n θ i`, `á t u w j i`, `á t ī k i z`, `á t a k i` | Lose final `i`, keep `z` where present. Two glides are not a singleton; long `ī` is not plain `i`. |
| SC006 `a t a k i`, `á t a k i z a`, `á t a k u` | Identity: missing earlier admitted stress, nonfinal target, or wrong target. |
| SC006 `b a t á t a k i z`; `ᵘ` or `ᶜ` + `á t a k i`; `ᶠ` + `b a t á t a k i` | Same deletion, with noninitial earlier stress allowed and admissible leading markers passed. Trailing `ᶜ` is rejected. |
| Test relation `[{*a} -> {*o} || .#. OEOnset _]`, on `b a t a k` | All three wrappers change the first `a`; on `ᶠ b a t a k` `SentenceCtx` changes neither, `Ctx` changes the first, `FootCtx` changes the second. Leading `ᶜ` preserves those outcomes; internal `ᶠ` is rejected by `Ctx` and `FootCtx`. |
| Foot producer on `b a t á k`, `g a l áu b`, `b a t a k`, `b a t ā k`, `r é g n æ b ò g ô` | Marks the two positively accented pretonic inputs; bare short, unaccented long, and initially stressed secondary-marked compound are unchanged. Leading `ᵘ` or `ᶜ` passes before the new foot mark. |
| SC035 `ʝ æ t á k`; SC076 `b i t á k`, bare and after `ᶠ` | Only marked input licenses explicit prefix reduction. A sentence prefix is independently passed. |
| SC098 `ᵘ ū w i`, `ᶜ ū w i`, bare `ū w i`, `ᵘ u w i` | Weak-final heavy input loses `i` and its marker; weak-nonfinal keeps `i` and moves the marker to the right; bare heavy keeps `i`; weak-final light keeps `i` and loses the marker. |
| Canonical raw `ízwiz`, `ᵘízwiz`, `ᶜízwiz` | SC098 outputs `*íu*w*i`, `*íu*w`, `*íu*w*i*ᶜ`, respectively. The third is unadmitted at the SC063 checkpoint and at the final endpoint; the first two yield `īe` and `ēow`. |
| SC063 `ā t i`, `ā t i t ā`, `ā t i t a k`, `ā t i t a`, `ā t i t a k a` | Delete on the first three only. On `ᶜ ā t i` leading `ᶜ` passes; a trailing `ᶜ` is rejected with or without a foot prefix. |
| SC079 `ā k j`, `k j`, `a r k j`, `ā r j`, `a k r j`, `ā j` | Delete on the first three only. This distinguishes the optional nucleus, nonfinal `r` and immediately preceding `r`. |
| SC017 `j ú k ą`, `b ú n a`, `b ú k n a`, `b ú k j a`, `b ú k i`, medial `b a t u k a` | Lower only the first and third: onset `j` and a later `n` are not blockers. The grave of `r é g n a b ù g ô` lowers and remains grave. |
| SC046 `b æ k a`, `b æ t r a`, `b æ s k a`, `b æ f t a`, `ᶠ b a t æ k a` | Restore in all but the `tr` context. In `r é g n æ b ò g ô` the plain medial vowel does not restore; `r é g n ǽ b a` uses the independently serialized grave-output branch. |
| SC059 `s t e l u n`, `s t e l a n`, `æ l a`, `æ k u`, `g e b æ b a`, `g e b ǽ b a` | Mutate on the first, third and last. The labial/liquid union admits `b β p f v m w l r`, not `n`, `k`, or `ʧ`. |
| SC085 `a x a`, `ᶠ b a x a`, `ᶠ b a t ā x a` | Lose the unmarked `x`, retain pretonic `x` outside the marked domain, lose root-domain `x`. The foot marker is stripped in both marked cases. |

## Propagation, validation cost and residue

Canonical source, authored chapters and the shared notation guide are
the only semantic inputs edited. Generated companions and indexes
remain graph-owned. Historical tests still check the frozen shapes:
the adapter verifies hashes of the exact new definitions before showing
the older tests their pre-review bodies. The updated source guards and
publication parity assertion introduce **zero** CI compiler calls,
fixture expansions, rebuilds or sweeps. The staged controls and exact
export proofs are private engineering commands, not added pytest work.

For the SC017 construction measurement only, the source prefix ends
immediately after the rule. The repeated comparator uses the same
intervening helper but states the first-nucleus context twice. Three
cold runs per variant, alternated in the pinned backend, each exported
one network and excluded Docker start, lookup and Foma caches.
Median definition intervals were 18 ms repeated and 10 ms shared
(difference between adjacent compiler reports); startup through export
was 1.99 s versus 1.90 s. Median Foma user+system time was
1.85+0.13 s versus 1.77+0.12 s; peak child RSS was 22,908 versus
22,312 KiB from Linux `getrusage` in separate driver processes.
Both yield the same 27-state, 532-arc relation. These small measurements
do not establish whole-cascade speedup.

The exact named comparison extends Campaign VII's 191 relations to
206. The former bins were checked against their Campaign VII receipt;
the new names use separately compiled baseline bodies, including the
literal old fragments for the five helper languages. `SentenceCtx`,
`Ctx` and `FootCtx` are instantiated on the same initial-nucleus test
rule. 205 relations match by normalized serialization and
`PWGmcUnprotectedPenult` by exact canonical paired-label graph
(`a3dddf2f0bbfc61548dff3a6ab9586875b06f8dadcb0abaa1956486e9070a85c`).
The unrestricted research relation matches by normalized serialization:
2,392,335 states, 31,734,200 arcs,
`440ab179f7352319b0f1c367bb7483789b9188f09c7186b401ef670fd34d9822`.
The 122 ordered checkpoint identifiers and every byte of the selected
trace body are unchanged (404 inputs,
`3bea92502a5d9d4e38730ab5bb4aee01446751cd32d52c306705814dea37deb8`).
Helpers and changed laws also match the baseline in independent forward
and inverse lookup batches.

All 131 canonical exports match the authenticated Campaign VII binaries
by normalized serialization. The selectable-model capture differs only
in `fst_sha256`; both accept all 404 rows, with 395 matches for A,
396 for B2, and no ambiguous selected output in either.
The regenerated 150-pair interaction matrix is byte-identical
(107 commuting and 43 noncommuting pairs).
Reviewed FST SHA-256:
`0004b1ab930fa3a6611b2f985d07a40462d6bc4c62a562e07213ef7a8d7e411d`.
The image is `sha256:a5e586ac0343df2f113cb3854ec9f0104472b3ec222ca6d29158667f57b05648`,
with Foma 0.10.0alpha executable SHA-256
`b2e1c7d8bc966624367cd03c9ccfad04760eac6f2e64d49403639f865b89e824`.

| Private result in `backend/.ci-results/conditioning/` | SHA-256 |
|---|---|
| `extended-proof.json` | `f62b057e96d19f59a10ec2a4282d93cb697f8fac0b6dbf39ff67a01a2b3a5e88` |
| `canonical-proof.json` | `3815777774ecfb4f79cbd044f5ee73a73463687f8578b3cc453d3ccbe52e5144` |
| `research-proof.json` | `4ce5056fd2fbd4a5e2195dfa6a62e8d791c2779b64b10c194e8a6fa10d893427` |
| `sc017-comparison.json` | `537243c8112045d7e7e6a56235cbd6becf92b3680b1384ba4fde20d347cd0def` |
| `additional-probes.json` | `30fe744bb9bd66dcb7413dd7959491b0f621f866e291c7578122c6da84c28587` |

The possible nonfinal interface limitation and the historical
interpretation of SC079's literal optional nucleus are outside this
review. Neither is silently “fixed”. No scientific baseline is
refrozen, and SC050 remains untouched.

## Final validation and review edition

The canonical refresh and read-only status check passed on the precommit
review snapshot; the refresh ended with `CONTROL PLANE CLEAN`. The
strict serial and exclusive lanes then passed, in that order, from the
same clean commit `c05da7ca40530853107fcb98b523c88744d89743` (source
identity `f62dd8d9e7f976ddec103dc55327a43ad94383b0e7c17f446cb2b9c68b2a2d90`).
The serial lane recorded 2,167 passed, 5 skipped and 10,249 successful
subtests; the exclusive lane recorded 26 passed and no skips. The latter
ran the live evidence checks against the isolated canonical runtime,
not the portable fallback.

| Receipt in `.ci-results/conditioning/` | SHA-256 |
|---|---|
| `conditioning-refresh-docker-typesetting-a4e0e2d6bc9c45fabb328aae1a2d9fe2.receipt.json` | `9f35321af326d95a9c22182d10252c613149045431f259d84d214daac1e9ebcc` |
| `conditioning-status-6fb5e3c3672946a3b6b67eb37ccf69b7.receipt.json` | `34524827e130e00c6ed086066e6779596cb17dee6c46f9ee147380cc17e0407c` |
| `conditioning-final-serial-31b47ed08f8943408443a89c144a80dc.receipt.json` | `fd877c2ea8a5fbded711bdc80be8022e47b26a435ecb2845e4a5bf9abe2e9c0e` |
| `conditioning-final-exclusive-b0f99a4c81194350b7d69ee5514e654f.receipt.json` | `39e7351fc18064f6f814e544589664cb60c624338db1153179e5c2b9e1675e11` |
| `conditioning-publication-final-da2588ae3c84460eb12b42f137f54963.receipt.json` (render worktree) | `6a3163a1933e57f58adca3bf606956b963482424fac3db46c0a04f2d1fd69e0c` |

Serial and exclusive JUnit SHA-256s, respectively:
`aef1855859b4033cca192bb131696c114ff85deffe260959a379609e82530520`
and `c65514fd279526538f6fc776c3e70a4264c8d9f136b0441fed4b311254f72acf`.
The original serial run failed because the SC017/SC019 reader check
assumed the law was the first listing. The passing run uses the
authoritative multi-listing checker and still requires the live law and
the qualified historical prose.

The strict Docker publication gate ran from clean
`76926958a7132ee9aaed31dbd674334238347c39` (source identity
`cdeb684c3a65d31a5c7ee9011338b3912c57677a3e10594ae3d581ad9cf8056b`).
The only difference between that revision and the strict runtime test
revision is `Germanic/tests/test_sc017_sc019_adoption.py`; it is not a
publication input. This delivery addendum changes no runtime or
publication inputs. Both manuscripts contain 132 exact authoritative
listings. Publication reported zero over-width Foma fences, citation
issues or unresolved internal references, retained exact executable
order across 108 published identities, and passed the print index
readiness and 18 negative index checks.

Visual inspection used physical PDF pages: combined 1, 9–10, 23, 29,
43, 103, 109, 118–120, 123–124, 126, 140 and 362–363; standalone
reader 8–9, 21, 26, 40, 97, 103, 112–113, 117–118, 120 and 134;
first pages of the introduction, lexical volume and both model
companions. The boundary and stress glyphs, helper boxes and their
continuations, annotation example, index and distinct A/B2 openings
were legible, with no clipping in the inspected listings.

The [370-page combined PDF](https://github.com/nh36/caprWIP/releases/download/capr-conditioning-vocabulary-review/CAPR-combined-book.pdf)
and [complete review edition](https://github.com/nh36/caprWIP/releases/tag/capr-conditioning-vocabulary-review)
were published as a separate prerelease tagged at the render revision.
The six PDFs, `manifest.json` and `SHA256SUMS` matched GitHub's upload
digests and were then anonymously downloaded and compared byte for
byte. The manifest binds the PDFs to the publication and companion
inputs. Production `update` remained at `59baee495c5ca07a0b538b49cec0b8623b310dda`;
Campaign VII's reporting branch remained at `b63c517e`. No merge or
deployment was performed.
