# SC098: separate nonfinal application artifact

## Scope and decision

Keep the citation and weak-final A/B2 artifacts. Provision the marked-only
nonfinal artifact separately, and select it from explicit SC098 context.
This is an application extension, not a historical adjudication or change to
the ordinary Foma source, stage order, corpus or frozen captures.

The optional recipe uses the maintained model order. It admits one leading
nonfinal marker, removes its relocated starred form immediately before
`OEStressFootContext`, and omits the outer word-edge alternative at SC063.
Its class/cluster-conditioned alternative remains active. After release, the
choice of artifact carries the context; there is no extra segment or boundary.
Lexical accent remains independent of sentence stress. Invalid combinations
(including stressed nonfinal and already annotated lexical input) do not
gain an admission path. No generalization to arbitrary sandhi is implied.

## Equality and behavior

The A and B2 sidecars have identical validated normalized serializations to
the corresponding marked-only networks of the independently assessed
`4f050f12` extension. Its complete-domain subtraction already established
that these networks admit only singly marked inputs and have disjoint
upper domains from the originals. The ordinary binaries used alongside
them are byte-for-byte unchanged. Dispatch therefore preserves the whole
old relation in its two prior contexts and adds exactly the previously
measured marked relation, including its inverse candidates.

In both models the same lexical input `ízwiz` yields `īe` in citation
context, `ēow` in weak-final context, and `īei` in weak-nonfinal context.
The last is a prediction, not an attestation. Native inverse exposes the
leading `ᶜ` on that lane; a projected application inverse returns only
segmental candidates. The board's selected inverse still verifies the
selected protoform and does not enumerate unrelated candidates. The
editor's nonfinal network is loaded before its transient build directory
closes. Missing/stale optional binaries affect nonfinal internal requests
only, not the standard model load.

The previous selected/synthetic panel, including prefixes, compounds,
stress variants and invalid marks, is covered by the complete equality
above. The existing residual segmental and surface failures are not
changed by separating the artifact.

## Costs and lookup

The pinned Foma 0.10.0alpha build reports the following cold measurements.
The combined builds are the prior matched reference measurements, not
reruns. Wall times can include competition from other review tasks; CPU
and child peak RSS separate it from Docker startup.

| Artifact | Wall s | CPU s | Peak MiB | States | Arcs | Binary bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Prior ordinary A | 77.2 | 77.0 | 818 | 188,946 | 2,066,370 | ~4.35m |
| Prior shared-suffix A | 200.4 | 194.0 | 1,119 | 258,613 | 2,761,161 | ~6.00m |
| Prior direct union A | 224.8 | 202.8 | 818 | 258,613 | 2,761,161 | ~6.04m |
| Separate A only | 20.4 | 20.2 | 341 | 78,599 | 747,231 | 1,736,024 |
| Separate B2 only | 24.8 | 24.7 | 343 | 79,693 | 752,038 | 1,754,357 |

The optional build composes only the marked cascade, with no normal
endpoint or checkpoint exports as intermediate artifacts. Ordinary
scientific refresh uses the previous build path and does not ask for an
optional recipe, compile an optional network, or validate its receipt.
Thus it has no additional Foma work. The optional binary is lazily loaded
only for an explicitly nonfinal internal request. In the integrated editor,
**Include nonfinal FST on load** is off by default. Opted-in text includes
its own export whether or not a sidecar has been provisioned. Running that
text costs one additional composition, not at scientific refresh or ordinary
native lookup.

Median fresh `flookup` child CPU seconds (three trials each):

| Artifact | Forward empty | Forward batch | Inverse empty | Inverse batch |
| --- | ---: | ---: | ---: | ---: |
| Ordinary A | 0.312 | 0.453 | 0.376 | 9.490 |
| Shared A | 0.756 | 0.968 | 0.592 | 13.083 |
| Separate A | 0.144 | 0.401 | 0.141 | 0.371 |
| Separate B2 | 0.147 | 0.362 | 0.139 | 0.329 |

Forward: 404 normalized lexical inputs repeated 64 times, with a nonfinal
prefix for the shared and separate relations. Inverse: `īei`, `ēow`,
`fȳre`, `riċe` repeated three times. The shared inverse returns all lanes
before filtering; the separate inverse does not enumerate the other
lanes. These are bounded application benchmarks, not a claim about the
whole inverse population or the history of the predicted forms.

## Reproduction

Run `python3 tools/build_germanic_models.py --nonfinal` in the pinned
backend. Each receipt authenticates the generated Foma program (including
its transitive scoped definitions, model order and annotation gate) and
the resulting binary bytes. Compare the outputs to the earlier
`nonfinal-{A,B2}-bins/NonfinalEndpoint.bin` using
`foma_semantic_observations.relation`; compile those references with
`foma_semantic_experiment.py … nonfinal` and
`foma_foundations_experiment.py` if necessary. Expected normalized SHA-256
digests:

- A: `97ec74c0f61746785f325ae5d95051ef67b7ba65e463b18d8db4f00d6757cbff`
- B2: `6be335918d48a25dae2b66db4904e41832fa686ac413dc04aac3fb8dde37ce3c`

These are the independently reviewed digests **before** the `*aeu`
transport repair. The integrated artifacts are checked for complete pair
preservation on those old domains, not equality of their enlarged domains.
Run `python3 tools/check_nonfinal_application.py --editor` in the provisioned
backend for live route, forward/inverse, and editor-loading controls. Omit
`--editor` to reuse the binaries without another Foma compilation.

Use `flookup -i` for raw forward lookup and `flookup` for raw inverse.
The focused context tests use mocks only; no compile, sweep or extra
fixture was added to the strict scientific lanes.
