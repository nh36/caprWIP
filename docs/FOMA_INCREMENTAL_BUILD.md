# Foma diagnostic and incremental build experiments

These are opt-in experiments based on `49d488c1`, not changes to production,
the canonical sandbox generator, or scientific certification. The separate
[integration closeout](https://github.com/nh36/caprWIP/blob/a2321b7f/docs/FOMA_INTEGRATION_CLOSEOUT.md)
does not depend on these results.
The experimental driver is pinned at `ddd5d4db4653f3977736c5e00ed289e845d85826`.
Individual observations, environment and source fingerprints, and proof results
are in [foma-incremental-results.json](foma-incremental-results.json).

## What was measured

The diagnostic experiment compares `reference --stages` with
`reuse --stages` in the same pinned backend. `reference` compiles the
production source independently of all checkpoints; `reuse` emits the
diagnostic Old English output from the last checkpoint. The latter must not
be used as its own equivalence witness. A separate cold production-only
build provides that witness. Neither strategy alters the independent A/B2
application compiler.

| Diagnostic lane, three-run medians | Compiler wall | Compiler CPU | Peak RSS (KiB) | Build through trace extraction |
|---|---:|---:|---:|---:|
| Independent production + stages | 122.74 s | 122.70 s | 1,902,564 | 128.90 s |
| Last checkpoint reused | 97.45 s | 97.43 s | 1,754,568 | 103.25 s |

Reuse was faster in each pair: **21% less compiler wall time and 8% less
peak RSS** at the median. The diagnostic workflow interval includes
container exec, writing archives, inventory and fingerprint checks, and
full-corpus debug trace extraction. It ends before experimental graph
certification and does not include rebuilding application models or
publication. The start and end are the birth time of the new compiler
result file and the write of the trace timing result, respectively.

Of the 126 exports, 125 normalized serializations matched and production
OE had the same complete paired-label graph. The three repetitions of
each strategy reproduced the corresponding serializations; all six
404-entry, 122-stage derivation reports matched outside provenance.
The separately built production-only export set also matched (three
serializations and one paired graph). That independent compile took
43.73 s and the four-archive proof took another 10.26 s. Paying for the
independent build every time would put reuse above **146 s before proof**,
against the ordinary 129 s diagnostic workflow. Keep reuse available for
private iteration, not as the cold canonical certification path.

The unchanged application compiler was run separately: 101.94 s wall,
100.40 s child CPU and 1,108,976 KiB maximum child RSS. Both A and B2
checked all 404 active entries against their own traces. All five
application exports were serialization-identical to the retained
Campaign II exports. The unrestricted research function was not rebuilt
in these trials; its source and invocation are unchanged, and the
independently compiled Campaign II comparison remains the evidence for it.
No new strict serial, exclusive or publication certificate is claimed:
neither experiment changes a canonical build or validation path.

The prefix trial keeps the entire production build independent in every
run. It uses `oe_pipeline` to parse the private fixture and emit its
checkpoints. The unchanged part is copied into a new private directory;
Foma loads only the last verified checkpoint and composes the remaining
suffix. The experiment writes a manifest with the source hash, environment,
cumulative keys, reuse boundary and hashes of each output. This manifest is
private evidence, never `oe_build_manifest.json`.

The key hashes the ordered stage expressions (including inline operands)
and transitive source of each named dependency, chaining the preceding
key. Definition order and recognized global commands, compiler arguments,
image and executable, selected environment variables, and script/parser
identities are included. The parser is the first modeled stage. Existing
`executable_facts` supplies definition boundaries; the experiment retains
the raw bytes within definitions, because normalized source can erase
comments that the pinned Foma treats as tokens in parameterized functions.
Only a comment outside definitions is free in the comment trial. Unrecognized
global commands are refused. This is a conservative scanner for the CAPR
source, not a Foma-language dependency resolver.

The shared-class and context edits reach the parser indirectly:
`SC047ProtoInput` → `EnglishProtoInput` → `EnglishProtoNative` →
`pgrmWord` → `pgrmSimpleWord` → `pgrmWeakTailVowel` →
`EAFFinalZDeletion`, which uses both `OEAnyConsonant` and `Ctx`. A key
that only describes the edited stage would incorrectly retain the parser.
The order edit instead keeps exactly the checkpoints before the swapped
pair. The three fault tests break the third-to-last checkpoint: the driver
must stop there even when later checkpoint archives are intact.

`compile_cache.py` addresses entire builds with source and environment hashes;
its checksummed archive pattern is useful, but a source edit invalidates the
whole entry. The prefix trial instead verifies each copied archive against
an independently built seed and stops at the first key or digest failure.
That seed is trusted: the driver checks its source, inventory and archive
fingerprints, but the launch procedure ties the cold seed to the inspected
container. The old compiler record does not attest the complete runtime
environment on its own. Do not feed the driver a seed from another
runtime or treat its private manifest as a portable cache credential.
`incremental_regression.py` already compares canonical traces and requires no
new Foma execution when authoritative reports are current; its Git-version
comparison is not a cache key. Definition images avoid reparsing already
compiled definitions when the source has not changed but omit native macros.
Reusing images across edited sources would have to prove global binding,
macro and dependency invalidation separately; this experiment does not do so.

Compiler wall is split at Foma `echo` markers into the independent
production build, checkpoint load, suffix construction, and suffix
export. Prefix workflow wall adds planning, copying and hashing retained
archives, and writing the private manifest. The seed cost and the
independent graph and trace comparisons are recorded separately. Prefix
measurements are one fresh/incremental pair per fixture, sensitivity tests
rather than repeated performance estimates.

| Private edit | Checkpoints retained | Fresh workflow | Incremental workflow |
|---|---:|---:|---:|
| Late rule | 121 | 139.46 s | 57.90 s |
| Early rule | 1 | 140.25 s | 116.13 s |
| Shared class | 0 | 108.51 s | 99.59 s |
| Context function | 0 | 143.84 s | 113.53 s |
| Executable order | 116 | 116.87 s | 76.78 s |
| Input parser | 0 | 127.99 s | 137.79 s |
| Runtime locale | 0 | 182.33 s | 138.34 s |
| Leading comment | 122 | 118.64 s | 45.15 s |
| Missing checkpoint | 119 | Cold seed | 56.95 s |
| Corrupt checkpoint | 119 | Cold seed | 63.32 s |
| Mismatched checkpoint key | 119 | Cold seed | 71.84 s |

Building the seed took a full cold build, then 3.65 s to verify its
129,962,466 bytes of checkpoints and write the cache manifest. For the
late edit the experiment copied and checked 121 archives in 0.51 s, loaded
the last in 0.15 s, and compiled and exported the suffix in 3.08 s. The
independent production build still took 50.72 s. The late-edit compiler
used 1,016,560 KiB versus 1,902,860 KiB fresh. The early edit retained only
the parser: most of its apparent wall saving came from the unrelated
production phase taking 17 s less. Differences between zero-hit lanes
are run-to-run variation, not cache benefits. The order and comment hits
saved real suffix work, but neither establishes a production-wide gain.

All eleven incremental results matched the **126 expected exports** by
normalized serialization, including the independent production network,
and matched their fresh peers' complete selected-corpus debug traces.
The three damaged-cache cases used the independently built unchanged
seed as their cold peer; all stopped at the first suspect checkpoint.
The edit fixtures were not inert: for example, normalized fingerprints
changed against the unchanged seed for two exports in the late edit,
123 in the shared-class edit, and two in the order edit. The proof is
compiled-network identity under the pinned serialization, not agreement
on probes alone. The fixture traces verify the experimental workflow;
their altered outputs are not scientific results.

The selective benefit is useful for private late-stage diagnostics.
Do not install a permanent prefix cache yet: early edits and shared
dependencies force most or all of the work, while a production-grade cache
would need an attested seed, a sound definition-dependency resolver, and
an atomic artifact/provenance boundary. Keep the current independent
production and full diagnostic builds for canonical certification.

## Reproduce

Use the [campaign-II runtime](FOMA_COMPOSITION_EFFICIENCY.md#reproduction):
arm64 image `sha256:a5e586ac0343df2f113cb3854ec9f0104472b3ec222ca6d29158667f57b05648`,
Foma `0.10.0alpha` with executable SHA-256
`b2e1c7d8bc966624367cd03c9ccfad04760eac6f2e64d49403639f865b89e824`.
Use an isolated Compose override that sets that backend image, resets ports
and dependencies, and sets `network_mode: none`. Start only `backend`, with
`--no-build --pull never --no-deps`. Replace `docker compose` below with the
same explicit project and file selection used to start the backend.

```sh
docker compose exec -T backend python3 tools/foma_composition_experiment.py \
  reference --out /usr/app/.ci-results/production > production.json
docker compose exec -T backend python3 tools/foma_composition_experiment.py \
  reference --stages --out /usr/app/.ci-results/cold > cold.json
docker compose exec -T backend python3 tools/foma_composition_experiment.py \
  reuse --stages --out /usr/app/.ci-results/reuse > reuse.json
docker compose exec -T backend python3 tools/oe_full_trace_report.py --all --debug-bins \
  --bin-dir /usr/app/.ci-results/reuse --bin /usr/app/.ci-results/reuse/old_english.bin \
  --output /usr/app/.ci-results/reuse-trace.txt
docker cp cold.json "$(docker compose ps -q backend):/tmp/capr-prefix-seed.json"
docker compose exec -T backend python3 tools/foma_prefix_experiment.py \
  --image "$(docker inspect --format '{{.Image}}' "$(docker compose ps -q backend)")" \
  --seed /usr/app/.ci-results/cold --seed-record /tmp/capr-prefix-seed.json \
  --out /usr/app/.ci-results/prefix-matrix > prefix.jsonl
```

Use new directories for every observation. The paired run order was
reference–reuse, reuse–reference, reference–reuse. Filesystem caches were not
flushed; no Foma definition or whole-build cache was used. `--case` can
limit the prefix driver to one or more fixtures. It uses the mounted
production file as the sole starting source, and writes all perturbations
to the private output tree. The `runtime` fixture changes `LC_ALL` on the
same executable, not the compiler binary or platform.

The hardened comparison tool on `engineering/foma-integration-ready`
supports explicit inventories; compare each independently constructed
diagnostic set with `--inventory stages`. For the independent production
comparison, extract the four diagnostic production filenames into an empty
reference directory and compare them with the cold production-only build
using `--inventory production`. Proof CPU and I/O are separate from compiler
wall time. The prefix driver also runs full debug traces against each
fixture's own stage order and compares them after removing provenance, not
as canonical scientific receipts.

For the application control, call the unchanged `sc047_models.run` in
the same container with `MODELS`, `build_germanic_models.CONTROLS`,
`active=True` and `binaries` set to a new private `germanic-model-bins`
directory. It checks each model's composed output against its trace on
the live and frozen corpora, paradigm cells and explicit controls. Use the
hardened driver's `compare_exports` with its `APPLICATION` inventory
to compare the private parent directory with the retained application
reference. This is separate from the checkpoint timing and from building
canonical certificates.

## Historical guards

The existing projections already pin commit content and assert exact
approved definition transformations before looking at older evidence. An
incremental-build closure may prove that a dependency has not changed; it
cannot prove that a changed closure has the same relation. A useful next
step, if more such adapters accumulate, would be a small versioned record
per transition: old and new exact definitions, allowed replacements, and
the independently compiled graph proof or historical execution receipt.
Raw macro bodies and layout-sensitive syntax deserve special care. The
current matrix closure is a provenance scanner, not a replacement for
those assertions. No historical guard was changed.
