# Foma semantic defects and the nonfinal interface

The reference for this review is `c2f2733f541ca43a2dded1f360fee560923fb76c`,
with `germanic.txt` SHA-256
`7269e0e42d83d929060604b23705fd90eaf2f9ca770c021b8374de2256f0ba5c`.
The reference exports, both Old English chronologies, the independent
unrestricted relation, and the frozen lexical baseline serve different
purposes and are not interchangeable.

## Exact integration

`DutchConsonantRules` spells its original unconditional `v → f`
explicitly. This is not a decision about the history of Dutch. SC040
names the temporary medial units and the operations that mark, select,
and clear them. It does not reinterpret their marks as reconstructed
stress. The exact-source comparison includes the 16 SC040 constituents
and wrappers and both the Dutch component and endpoint. All 18 normalized
exports match. The static check rejects the demonstrated truncated `.#`
token; it deliberately leaves `.#.` and SC052's native `,,` intact.

The independently rebuilt 126 production/checkpoint exports and five
selectable application exports all match the reference serialization
after normalizing network names. The separately built unrestricted
relation also matches (2,392,335 states, 31,734,200 arcs). The complete
404-entry trace body and both current model capture bodies are unchanged.
The accepted comparison still has 396 matches, eight documented
mismatches, and no ambiguous selected outputs; the active citation
comparison for A separately reports 395 matches and nine mismatches.

Historical whole-source assertions now use a commit-pinned archive.
Surviving live shape assertions authenticate only the replacements they
actually inspect. See [Historical replay](HISTORICAL_REPLAY.md) for the
independent route for a substantive successor. Nothing in this adapter
changes a live Foma definition or the scientific runtime.

## Separate behavioral candidates

The [SC079 quantitative diagnostic](../Germanic/docs/sound_changes/audits/sc079-quantitative-engineering-review.md)
preserves the four earlier regressions and leaves all selected A/B2
outputs unchanged without a following-vowel condition. Its full
endpoint relations are nevertheless different. With the additional
following-vowel condition some selected results also change. Neither
variant belongs in the exact integration.

The separate SC098 interface admits a single leading nonfinal mark,
releases the relocated mark just before lexical foot annotation, and
omits only SC063's final-apocope alternative in that lane. In both
models, the complete extension domain is disjoint from the old domain,
contained in early admission, and contains only singly marked inputs.
Old-domain preservation follows from the direct union; for A the
shared-suffix construction and the direct union also have identical
validated paired-label graphs. There is no loss at relocation or
release, nor at the modified SC063 rule itself. Exact first-loss
languages are nonempty at `OEEwLongDiphthong`,
`OEMedUnstressedILowering`, and `OldEnglishSurface` in both
chronologies. The first two wrappers reject on-path segment symbols:
`ᶜàa-mawą` reaches the first with `*aeu`, and `ᶜòga-zàrði`
reaches the second with `*ee`. `ᶜǭ` reaches the surface gate as
`*ǭ`. None of these witnesses retains the external context mark.
These are lexical alphabet or surface restrictions, not grounds
for broadening the interface. None of the 400 admitted cases in
the marked lexical/diagnostic panel was rejected downstream; this
panel does not cover the residual rejection languages.

| Cold Model A endpoint | Wall seconds | CPU seconds | Peak MiB | States | Arcs |
| --- | ---: | ---: | ---: | ---: | ---: |
| Prior | 77.2 | 77.0 | 818 | 188,946 | 2,066,370 |
| Shared suffix | 200.4 | 194.0 | 1,119 | 258,613 | 2,761,161 |
| Direct union | 224.8 | 202.8 | 818 | 258,613 | 2,761,161 |

These are single cold runs with overlapping review tasks; compare CPU
and child peak RSS, not the wall gap as an isolated measurement.
Neither architecture is a performance improvement over the prior
endpoint. The endpoint binary grows from 4.35 MB to 6.00 MB
(shared) or 6.04 MB (direct). Examples such as nonfinal
`ízwiz → īei` are predictions, not attestations.

## Identity and boundary diagnostics

Matching an expression on one tape does not capture a value for use on
the other. In the pinned compiler:

| Construction | Literal control | Candidate |
| --- | --- | --- |
| `EnglishRhoticBreaking`, optional high tail | `*ɔː*r*d` has three outputs; with `*i` already present there are five, including duplicated and deleted tails. | Rewrite only the vowel before `*r*d`. The old empty tail alternative already made the right-edge condition nonrestrictive. |
| `EnglishRhoticBreaking`, weak tail | `*ɔː*r*d*ą` permits both `*ɪə*r*d*ą` and `*ɪə*r*d*ɔ̆`. | Put the unchanged tail on the right flank. The preceding independent `*r*g` mapping deliberately consumes its weak tail. |
| `EnglishRhoticColoring` | `*a*k*r` has 21 component outputs, including `*æ*b*r`; `*e*n*r` likewise allows any member of the output class. | Keep the five vowel pairs explicit and place the unchanged consonant plus `*r` in the flank. Each control now has one output. |

The scan also checked literal segment permutations and marker movement:
explicit segment pairs do not have this class-binding problem. A
many-to-one rewrite such as consuming the weak tail in `*r*g` is not
itself evidence of a defect.

This counterfactual branch implements the two rhotic identity repairs
without changing English historical predictions. The full prefixes
composed with each original and proposed operation independently
serialize identically: 218,220 states / 1,630,192 arcs at breaking and
258,061 / 1,856,907 at coloring. Applying the first repair therefore
does not change the relation entering the second repair. Both independently
rebuilt Modern English endpoints have 215,305 states / 2,021,411 arcs and
normalized SHA-256
`80093e4a76c44b839fa9f1192e985017a0a240b9ac7e6aec8b9f871328708f22`.
Equality preserves the complete forward and inverse string-pair relations.
The constituent controls still show why the repair matters when those
operations are reused outside the present cascade. No strict runtime or
publication certificate is claimed for this candidate branch.

`GermanStopShift` illustrates why removing one nullable arm can be
ineffective: `GermanStopShiftSuffix` independently admits epsilon, so
`*a*k*u*t` still undergoes the shift, and removing just the coda helper's
epsilon leaves the owner relation identical. A separate test gives the
suffix an actual right edge and uses native coda conditioning in the
other clauses. That changes the compiled German endpoint. The unused
`EnglishNoFinalWeakTail` also contains replacement-boundary notation in
an ordinary language; its spelling is not evidence that it enforces
word-finality. It is not invoked by the maintained cascade.

`EnglishGhDeletion` has a separately reviewable internal correction.
It stops deleting the gh marker in the before-`k` control, while the
before-`t` and final controls still delete. The complete prefix has
neither the marker in its alphabet nor wildcard output arcs; the
corrected reachable relation and complete Modern English endpoint
serialize identically. `EnglishGhMarker` is not invoked by the
maintained cascade; this review does not activate it.

Dutch initial-only and final-only candidates scope `v → f` separately
from `w`, `dj`, and `g`. Both differ from the historical implementation.
Restoring a condition on `GermanFinalNasalLoss`, likewise, is separate
from the previous exact spelling of unconditional deletion.

## Reproducing the counterfactuals

Use the canonical pinned backend. From the review worktree, write the
reference into an ignored directory under `backend/.ci-results`:

```sh
out=backend/.ci-results/semantic-review
mkdir -p "$out"
git show c2f2733f541ca43a2dded1f360fee560923fb76c:Germanic/fsts/germanic.txt > "$out/reference.foma"
for family in sc079 nonfinal daughter; do
  python3 Germanic/tools/foma_semantic_experiment.py "$out/reference.foma" "$out" "$family"
done
```

For each experiment name (e.g. `sc079-A`, `sc079-components`, or
`daughter-components`) use this command **inside** the backend, from
`/usr/app/.ci-results/semantic-review`:

```sh
python3 /usr/app/tools/foma_foundations_experiment.py \
  --inventory "$name.json" --source "$name.foma" --out "$name-bins"
```

Run the unrestricted experiments serially and without other substantial
compiles. The build driver separates Foma wall time, child user/system
CPU, and child peak RSS from Docker startup and from lookups. Compare
the two OE models and Modern English independently. The observation
driver takes `sc079`, `nonfinal`, `nonfinal-losses` (exact stage
partitions), or `daughter` in place of `$family`:

```sh
PYTHONPATH=/usr/app:/usr/app/tools \
  python3 /usr/app/tools/foma_semantic_observations.py . "$family"
```

A matching validated serialization or paired-label graph certifies
equality. A different paired-label graph is not by itself a witness
against equality of string pairs; use the actual forward or inverse
witnesses. Finite probe counts do not delimit the complete difference.
