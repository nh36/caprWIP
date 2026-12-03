# SC006 apocope-scope experiment

This comparison is pinned to production commit
`5da29661ae0dbc5537d02ddb2d13bf8566acb650`. It records the native,
restricted, extended, literal-edge, stage-proxy and explicit-staging
variants in A and B2. The native run reproduced the complete selected
traces; the result records the full trace delta and every probe for each
variant. The uncompressed `a-b2-traces.json.gz` SHA-256 is
`96fd6e5c014836969f84e84b687e9e61f30338bd3aeee6a73ca554f428b36fc1`.

To reproduce, copy `sc006-assay.py`, `sc006-hypotheses.foma` and
`sc006-probes.tsv` together to a writable evidence directory, then run
`python3 /path/to/evidence/sc006-assay.py` from a checkout at the pinned
commit with its backend container mounted and running. The runner checks
the production FST and model capture against HEAD, snapshots its inputs,
and compiles only private experimental components. See
[the adjudication](../../audits/sc006-adjudication.md) for the historical
verdict and the interpretation of the controls.
