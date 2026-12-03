# SC123: Early labial loss in *kwu*

## Identity

SC123; executable identifier `EarlyDorsalWLossU`; base
`842b65c729547a9b93cc37a3c4f4616f59a3473e`.

## Question

Was a resolved medial *kw* cluster delabialized before short unstressed
*u*, independently of later English loss and without presupposing a
production rule for gemination? An inherited English *kwu* cell that
regularly preserved *w*, or a compelling pre-cluster derivation of the
English singleton, would undermine this account.

## Current state (before any edits)

At the base there is no corresponding historical rule. SC054 operates
much later and targets *w* before unstressed *i/ī*, not *u*. The native
input gate excludes the full *nákwudaz* adjective. The three
[earlier adjudications](gemination-before-w-phase-three.md) and their
captures are historical references, not this increment's production
baseline. The hay-derived *LABIAL_STEMS* investigation (`62eedeb5`)
concerns a **postvocalic** glide and coda vocalization; neither requires
this rule or an edit to the hay research.

## Diagnosis

The independent loss arm in phase three gives *nákwud > nákud >
nacod* in A and B2. With no loss the same admitted input gives
*næcwod*; loss allows back-vowel-conditioned restoration in the
unstressed-*u* history. The *a*-suffix comparison does not undergo
the loss. Local *cwicum* and *wlacum* projections test the same
environment; they do not prove which historical *w*-bearing cells
were present. Already vocalized direct cells are retention controls.
The existing phase-three combination used a wider target but did not
change the 399 selected derivations; the production census must
separately check the precise implementation and new witness.

## Literature

Paul (1880:162–163) infers pre-*u* loss before consonant lengthening
from the English and Continental singleton evidence. His account
allows inherited alternation of suffix vowels to explain the
apparent exceptions. EWA s.v. *nackut* independently assigns *uđa-*
to the English formation; Gothic *naqaþs* supports *ađa-*.
Ringe and Taylor (2014:49) present the *a*-formation and mixed
Continental quantity evidence. The two formations should not be
treated as alternate spellings of a single inherited cell.

Herzfeld (1900:18, l. 20), St Felix, supplies the masculine singular
predicate *nacod*. Bosworth–Toller, Supplement s.vv. *nacian* and
*nacod*, explicitly separates the adjective from the later
participle *onsended*.

## Historical analysis

The book adopts the securely illustrated English development in the
pre-Old English West Germanic corridor. Middle Franconian *nachet*
rhymes with singleton stops and Middle Low German *naket* agrees in
quantity (Paul:163). Those parallels do not isolate a pan-West
Germanic innovation or establish the history of all continental
doublets. The operative condition is a resolved *kw* after a nucleus
before unstressed short *u*. No long-*ū* control establishes its
inclusion. The competing *river* paradigms do not securely measure
the English timing of loss after a dorsal fricative. Paul's broader
formulation does not establish a general conditioning class from the
English evidence. Initial clusters, intervocalic *w*, final glide
vocalization and delabialization of unit labiovelars are distinct
cases, not implicit extensions.

The comparative absence of doubling motivates Paul's order relative
to possible stop doubling, conditional on its actual domain. Loss
must follow the availability of the cluster and precede the English
changes that require a singleton followed by *u*. There is no
independently demonstrated order relative to ordinary *j*-doubling or
the apocope of an unrelated word. The shared slot after the two model
orders rejoin is an executable choice, not a calendar date.

## Verdict

**SPLIT** the early short-*u* cluster development from later labial
loss, as an independent historical identity.

Registry-verdict: SC123=SPLIT

## Propagation (only after verdict)

Implement the short-*u* stop environment in both models and extend the
input gate by productive dorsal cluster plus dental-suffix shapes.
Admit the strong masculine nominative, with a reader chapter and
lexical article; leave the independently attested Gothic comparison
and the later SC054 operation untouched. The only intended selected
change is the addition of ‘naked’.

Validation cost: `test_adoption_capture_is_bound_to_active_source_and_preserves_historical_controls`
reuses the existing A/B2 capture. The selected witness adds one input to
the current catalogue pass; the matched *a*-suffix comparison adds one
probe to the same batch. This adds no compiler invocation, fixture,
variant, emitted network for testing, corpus sweep or concurrent worker.

## Residue

The exact common history of the Continental singleton forms, the
fricative and long-vowel environments, and pre-*w* gemination remain
separate questions.
