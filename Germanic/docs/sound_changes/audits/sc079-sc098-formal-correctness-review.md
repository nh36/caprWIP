# SC079 and SC098 formal-correctness review

## Identity

SC079 `OEJLossAfterHeavy` and SC098 `PWGmcUnstressedWordFinalIApocope`.
Review branch `engineering/formal-correctness-and-simplification`,
12 December 2026; reference `cd2821f41be4c9a8720375f68ed1c51b573e3bf9`.
This is a diagnostic record, not a new historical registry decision.

## Question

Does the printed SC079 weight context impose any weight test? Would
requiring the first nucleus alter reachable histories or final
relations? For SC098, does the nonfinal marker survive until its
consumer, and can the missing context be supplied without changing
the behavior of any previously supported input? Exact paired
comparison, reachable stage traces and witnessed inverse changes
distinguish the engineering and scientific cases.

## Current state before edits

SC079 is Old English, English-specific, confidence A, unadjudicated.
The inventory describes j loss after heavy syllables. Executably the
first alternative accepted a permitted last consonant preceded by
an optional long nucleus (`EnglishStarLongVowel | EnglishStarDiphthong`).
The second required a short vowel and two consonants with the same
last-consonant set. Neither required a following vowel. The last
consonant is from `EnglishStarConsonantNoR | EnglishPalatalConsonant`;
an earlier r inside a cluster is not excluded.

SC098 is Proto-West Germanic, pan-West-Germanic, confidence B,
context implemented. See the [SC098 adjudication](sc098-context-apocope-adjudication.md)
and [dossier](sc098-dossier-unstressed-word-final-i-apocope.md).
Selected forms are normally strong-final citation inputs; `ízwiz`
has the source-discussed weak-final evaluation context. The lexical
acute in `ízwiz` is not sentence stress. The board interface accepts
`SC098` input-context metadata for stressed-final, unstressed-final
and unstressed-nonfinal only, using no mark, leading raw `ᵘ`, or
leading raw `ᶜ` respectively. The native admission grammar stars
the mark; reconstructions and displayed forms do not contain it.

## Diagnosis

**SC079 firing census.** The reference compatibility trace reports 31
live firings: believe, bow, fast, follow, heal, hedge, hind, last,
laugh, lead, light, lung, mean, net, seek, send, set, singe, sit,
smear, spread, start, still, stretch, think, will (both selected
forms), betray, hue, bed and kin. The frozen original corpus remains
an archival reference, not a new execution population here.

The compiled original and explicit consonant test have the same
5-state, 113-arc relation. Bare `*k*j`, `*a*k*j` and `*á*k*j`
distinguish that relation from requiring the nucleus; bare forms
are constituent controls, not evidence of historical light words.
`*ā*k*j`, `*a*r*k*j` and `*a*k*k*j` delete j in both versions.
An immediately adjacent r is a negative control in both.

The unchanged short-vowel alternative in the stricter candidate
counts exactly two consonants, not an unrestricted cluster, and
the required-long alternative counts exactly one. The candidate
therefore misses some **heavy** reachable inputs as well as excluding
bare or light controls. The independently built Model A prefix gives
`aikkjan → *ē*ʧ*ʧ*j*a*n` (synthetic, admitted). The stricter candidate
retains j there; both A and B2 change the final from `ēċċan` to
`ēċċġan`. The inverse of `ēċċan` loses `aikkjan` in both models.
The independent Modern English candidate changes `aikkj` from
`iːʧʧ` to `iːʧʧj`, losing that same mapping on inverse lookup.

Of the 404 selected inputs, both OE models change the four finals
`lǣstan → lǣstġan`, `līehtan → līehtġan`, `smierwan → smierwġan`
and `hliehhan → hliehhġan`. Modern English changes one:
`léuxtijaną → liːɪhtjæn` instead of `liːɪhtæn`. Among 86,240
synthetic query strings, including admissions and rejections, A,
B2 and Modern English change 3,497, 3,588 and 3,385 distinct output
sets respectively. These are formal differences, not counts of
historical counterexamples.

Complete selected trace comparison in both model orders shares the
103 pre-SC079 checkpoints and finds those same four differences at
each of the 19 checkpoints from SC079 onward. For example, `láistijaną`
has `*l*ǣ*s*t*a*n` after the original rule and `*l*ǣ*s*t*j*a*n`
after the candidate. The stage evidence is
`sc079-selected-private-traces.json`, SHA-256
`57849f15ed59cc5d04493de3024745446e8c84c7282de51854d0791825f132d4`.

**SC098 firing and transport.** The reference compatibility trace
reports one selected firing, weak-final `ízwiz`. In the unchanged
chain SC098 consumes `*ᵘ`; it moves leading `*ᶜ` to the right edge
without deleting the high vowel. In five tested nonfinal histories
(`ízwiz`, `umbi`, `fūri`, `gástiz`, `ríki`) the first rejection is
`OEStressFootContext`, not SC063. Its `SentenceCtx` wrapper admits
the sentence marker only before the segment-and-foot relation and
excludes it from the segment inventory. SC063's cleanup is inside
another filtering wrapper and never sees the relocated mark.

The private A/B2 fork stays on the native marked cascade until just
before `OEStressFootContext`. It consumes exactly one trailing mark
there, retaining the nonfinal distinction as branch membership,
then omits only SC063's final deletion alternative in that branch.
The remaining medial environment is unchanged. For the five tested
forms both forked models give `īei`, `ymbe`, `fȳre`, `ġieste`,
and `riċe` respectively. Some paths produce the same surface string
twice; that is not ambiguity of surface output. `ᶜumbiᶜ`,
`ᶜᵘízwiz` and `ᶜnonsense` reject. `īei` is a model output, not an
attestation. The strong/weak citation controls for `ízwiz` remain
`īe` and `ēow`.

Native complete upper-domain subtraction and intersection show
that in both models the prior nonfinal endpoint is empty, the fork
does not overlap the original input domain, and the new domain is
a **strict subset** of the early-admitted singly nonfinal domain.
The private union therefore preserves the full previously supported
relation, not just selected outputs. The actual board adapter's
nonfinal inverse newly contains `ízwiz` for `īei`; it does not add
that candidate to old context selections. This is Category C, not
an exact refactor. The raw variants, generator, negative controls
and domain proof are separate from the maintained evaluator.

## Literature

Brunner, *Altenglische Grammatik*, pp. 145–146, §177.3, describes
consonant-conditioned loss before vocalic endings, except after r,
and distinguishes inherited j after West Germanic gemination from
corresponding i after a long nucleus. This supports neither a
generic nucleus-free phonological law nor the candidate's exact
two-alternative test. The existing SC079 chronology card and
079–087 dossier delimit the accepted claims.

For SC098, Ringe and Taylor, pp. 41–42, 55, 57–58, discuss the
you doublet, stressed disyllabic negatives, and retention under
proclisis (including the *ymbe* comparison); Campbell, p. 283,
identifies the West Saxon weak-final target. Nonfinal branch
membership and its removal seam are CAPR implementation choices,
not part of those accounts.

## Historical analysis

Do not revise historical stage, geographic scope, or conditioning
from these experiments. For SC079, the current proxy is broader
than the historical statement. Stronger restrictions require an
independently justified analysis of gemination, consonant groups,
quantity, inherited i/j and the subsequent vowel. No positive
analogy evidence emerged. The existing SC055-before-SC079 feeding
and SC079-before-SC080 final-geminate interaction still stand;
the strict-weight experiment does not independently date any
additional edge.

For SC098 the relative timing follows the existing verdict: loss
of final z feeds the eligible weak-final i/u loss, which bleeds
i-umlaut. The nonfinal branch is an interface representation of
the same conditioning, not a new chronology edge, a morphological
condition, or a lexical allowance. No analogy is invoked.

## Verdict

SC079: retain the executable relation, reformulate its exact spelling,
and defer a different historical restriction. Registry status stays
unadjudicated; there is no registry verdict to add. The strict-weight
candidate is Category D because it changes admitted mappings,
including on the maintained selected inputs.

SC098: retain the adopted historical verdict and current production
interface pending a separate extension decision.

Registry-verdict: SC098=REFORMULATE

## Propagation

Only the exact SC079 spelling and the account of the currently
unsupported SC098 context enter the review. The strict-weight
candidate, nonfinal union, and their application probes do not
replace any production network. No input metadata, frozen baseline,
registry verdict, protected chronology or language admission changes.
The optionality guard adds no compiler call to ordinary validation.

## Residue

SC079 still needs a historically justified formulation of the
complete quantity and vocalic-ending domain if the scientific model
is to change. SC098's private fork is intentionally not promoted:
the remaining early-admitted but endpoint-rejected forms, the
downstream surface and inverse effects, and the limits of isolated
proclitic evaluation need separate review.
