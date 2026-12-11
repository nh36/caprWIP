# Foma integration closeout

The production base is `59baee495c5ca07a0b538b49cec0b8623b310dda` on
`origin/update`. The two unchanged milestones are `60f0681c` (source
elegance) and `49d488c1` (composition efficiency). The integration branch
adds only the opt-in proof driver, its synthetic tests, and this note to
the second milestone. No production ref or deployment was changed.

## What is eligible for integration

The base is an ancestor of the candidate. The combined changes are Foma
restatements, logical stage parsing, their exact historical guards, and the
associated source and publication projections. The selected corpus,
protected baselines, stage order and generated sandbox are unchanged. The
runtime/build manifests and publication provenance refer to the current
source, not to an older scientific model.

The live `EnglishProtoToOE(Input)` call supplies the existing parser and
prelude before any historical laws. `EnglishProtoToOE(?*)` remains an
explicit research entry point. The order and intervention tools read the
logical composition through `oe_pipeline`; they do not look up a compiled
object with the old name. The old SC004 split scripts are version-bound
replay tools: the split comparison supports both wrapper spellings, and
the output check builds its own `ExpEnglishProtoToOE`. Their original
manifest/order assumptions still require the appropriate historical checkout.
Historical snapshots, reports, cards and frozen stage tables are not live
consumers.

Application A exports the independently compiled production machine; B2
derives its alternate order from the same stages. Its definition-image
loader restores parameterized functions omitted by `save defined`.
`backend/germanic_models.py` checks model certificates against the live
source/tool and archive digests. The editor and comparison/refishing routes
still pass complete source to Foma. Production Compose, API, frontend,
model selection and deployment configuration are unchanged. The tracked
GitHub workflow on `update` runs portable validation, not deployment.

The [source-elegance](FOMA_SOURCE_ELEGANCE.md) and
[composition-efficiency](FOMA_COMPOSITION_EFFICIENCY.md) reports identify
their exact certified revisions. In particular, strict serial, exclusive
and publication evidence for the composition implementation is bound to
`6b68b3b9`, not to this documentation/tooling tip. The opt-in driver is
outside the canonical build and validation closures. Its new tests use
small in-memory fixtures and add no Foma runs, fixtures, or concurrency.
The read-only control plane returned `STATUS OK` against the retained
canonical manifests and local holdings. The focused portable lane passed
107 tests and seven subtests (two skips). Rechecking the retained canonical
archives against each baseline with the hardened reader gave 129 serialized
identities and two paired-graph identities in each comparison; this was a
fresh comparison, not a fresh canonical build.

## Reproduce the comparisons

The committed benchmark recipes and original observation data remain in
the two milestone reports. Use the pinned image and executable SHA there,
run against an empty output directory per observation, and use the sandbox
for the relevant source revision. The original timing queue's frozen
driver hash is recorded; its earlier private copy is not needed to rerun the
recipes with the checked-in driver. The absolute image ID refers to a local
image, not a registry tag; the backend Dockerfile pins Foma's source but not
every upstream build input, so a rebuilt image must be identified separately.

The default comparison now expects **131** specific regular files, not
two coincidentally equal directory listings. Stage names come from the
shared parser. For other scopes choose `--inventory production`, `stages`,
`research`, or `marker`; for example:

```sh
python3 Germanic/tools/foma_composition_experiment.py \
  --compare "$cold_diagnostic" "$other_diagnostic" --inventory stages
```

Compiler `--out` paths must not exist. The reader validates the single-network
Foma format, sigma (including reserved labels), record counts, destinations,
reachability and determinism over input/output label pairs, even when
serialization digests match. It refuses aliased inputs. Different graphs are
not evidence of unequal relations, and equal graphs do not certify which
source built a file; keep the run record or canonical manifest with each
independently built set. Cached copies of a checkpoint must not replace the
independent production witness.

## Integration command (not executed)

After explicit approval, fetch the two refs, confirm `origin/update` still
equals the base above, and push only the reviewed candidate commit to
`refs/heads/update` with normal fast-forward protection:

```sh
git fetch origin update engineering/foma-integration-ready
test "$(git rev-parse origin/update)" = 59baee495c5ca07a0b538b49cec0b8623b310dda &&
  git merge-base --is-ancestor origin/update origin/engineering/foma-integration-ready &&
  git push origin origin/engineering/foma-integration-ready:refs/heads/update
```

The push would install one coherent tip atomically. The preserved campaign I
review commits separate source restatements from later publication refresh;
those intermediate Git commits are **not** individually deployable releases.
If production policy requires every new first-parent commit to be deployable,
use a separately approved integration merge instead of a fast-forward.
Incremental experiments are not part of this candidate or an adoption gate.
