#!/usr/bin/env python3
"""Deterministic firing census for one sound change (container-side worker).

Normally invoked FOR the agent by:

    python3 Germanic/tools/adjudicate.py SCNNN --evidence

which rebuilds the stage bins first and then runs this script inside the
backend container. Direct use (debugging only):

    docker compose exec -T backend python3 /usr/app/tools/sc_evidence.py \
        PNWGmcLongELowering --min-mtime <epoch> [--witnesses "sheep; year"]

For the named executable rule it reports, for every selected Old English
corpus row, the form immediately BEFORE the rule's sandbox stage and the
form immediately AFTER it, listing every row the rule changes (the live
firing census) plus explicit before/after lines for any requested
chronology-witness lexemes even when unchanged.

Freshness contract: the stage bins used are validated against --min-mtime
(the epoch recorded just before the rebuild) and a minimum size, and the
sha256 of the live FST sources is printed. Stale or degenerate bins are a
fatal error — this script never silently falls back to whatever .bin
happens to exist, and it never reads bins from the fsts/ source directory.
"""

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import oe_pipeline  # noqa: E402
from capr_runtime import MIN_BIN_BYTES, layout, sha256_of  # noqa: E402
from oe_pipeline import display_form, evaluation_input, load_rows  # noqa: E402
from sc047_comparison import load_capture  # noqa: E402
from sound_change_order_sensitivity import batch_apply_down  # noqa: E402

# Stage truth comes from the shared executable model (oe_pipeline), which
# uses canonical Foma identifiers throughout — no alias table.
STAGES = [(s.foma_identifier, s.snapshot_bin)
          for s in oe_pipeline.named_stages()]


def find_stage(fst_identifier):
    """Return (index, stage_name, bin_name) for a registry fst_identifier."""
    for index, (name, bin_name) in enumerate(STAGES):
        if name == fst_identifier:
            return index, name, bin_name
    known = ", ".join(name for name, _ in STAGES)
    raise KeyError(
        f"{fst_identifier!r} is not a stage of the production OE cascade "
        f"(fsts/germanic.txt). Known stages: {known}"
    )


def validate_bin(path, min_mtime):
    """Fail loudly on missing, degenerate, or stale stage bins."""
    if not path.is_file():
        raise SystemExit(
            f"EVIDENCE FAILED: stage bin missing: {path}\n"
            "The sandbox rebuild did not produce it. Do not fall back to "
            "other copies; fix the rebuild."
        )
    size = path.stat().st_size
    if size < MIN_BIN_BYTES:
        raise SystemExit(
            f"EVIDENCE FAILED: stage bin {path} is only {size} bytes — a "
            "degenerate/failed build, not a usable transducer."
        )
    mtime = path.stat().st_mtime
    if min_mtime is not None and mtime < min_mtime:
        raise SystemExit(
            f"EVIDENCE FAILED: stage bin {path} (mtime {int(mtime)}) predates "
            f"the rebuild timestamp ({int(min_mtime)}). The census must run "
            "on freshly rebuilt bins, never stale pre-existing ones."
        )
    return size, mtime


def report_population(rows, before_outputs, after_outputs, witnesses):
    if not len(rows) == len(before_outputs) == len(after_outputs):
        raise ValueError("Firing census lookup returned the wrong number of rows")
    firings = []
    witness_lines = []
    for row, before, after in zip(rows, before_outputs, after_outputs):
        line = (f"{row['concept']}\t{row['proto']}\t"
                f"{' | '.join(display_form(form) for form in before) or '(no output)'}\t"
                f"{' | '.join(display_form(form) for form in after) or '(no output)'}\t"
                f"attested: {row['counterpart']}")
        if before != after:
            firings.append(line)
        if row["concept"] in witnesses:
            status = "CHANGED" if before != after else "unchanged"
            witness_lines.append(f"[{status}] {line}")

    print(f"=== LIVE FIRING CENSUS ({len(firings)} of {len(rows)} selected "
          "corpus rows changed) ===")
    print("concept\tprotoform\tbefore rule\tafter rule\tattested")
    for line in firings:
        print(line)
    if witnesses:
        print()
        print("=== CHRONOLOGY WITNESS PRE/POST ===")
        for line in witness_lines:
            print(line)
        for missing in sorted(witnesses - {row["concept"] for row in rows}):
            print(f"[NOT IN SELECTED CORPUS] {missing}")


def report_b2(stage, rows, witnesses):
    model = load_capture()["models"]["B2"]
    recorded = model["active_corpus"]
    if [(row["row_id"], row["fst_input"], row["counterpart"]) for row in recorded] != [
        (row["row_id"], row["fst_input"], row["counterpart"]) for row in rows
    ]:
        raise ValueError("B2 capture does not cover the same selected population")
    index = model["order"].index(stage)
    earlier = set(model["order"][:index])
    before_outputs, after_outputs = [], []
    for row in recorded:
        changed = dict(row["trace"])
        before = next((out for name, out in reversed(row["trace"]) if name in earlier),
                      [row["fst_input"]])
        before_outputs.append(before)
        after_outputs.append(changed.get(stage, before))
    print("\n=== MODEL B2 (verified component capture) ===")
    report_population(rows, before_outputs, after_outputs, witnesses)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fst_identifier",
                        help="registry fst_identifier of the target rule")
    parser.add_argument("--min-mtime", type=int, default=None,
                        help="epoch seconds; stage bins older than this are "
                             "rejected as stale")
    parser.add_argument("--witnesses", default="",
                        help="semicolon-separated concept names to report "
                             "before/after for even when unchanged")
    args = parser.parse_args()

    rt = layout()
    bin_dir = rt.bin_dir
    tsv_path = rt.corpus_tsv
    fsts_dir = rt.fsts_dir

    index, tracer_name, bin_name = find_stage(args.fst_identifier)
    if index == 0:
        prev_name, prev_bin = "canonical evaluation input", None
    else:
        prev_name, prev_bin_name = STAGES[index - 1]
        prev_bin = bin_dir / prev_bin_name
    target_bin = bin_dir / bin_name
    stage_bins = (target_bin,) if prev_bin is None else (prev_bin, target_bin)

    print("=== SC EVIDENCE CENSUS ===")
    print("model: A (fresh sandbox)")
    print(f"rule: {args.fst_identifier} (tracer stage: {tracer_name}, "
          f"stage {index} of {len(STAGES) - 1})")
    print(f"previous stage: {prev_name}")
    print(f"canonical bin dir: {bin_dir}")
    print()
    print("=== FRESHNESS ===")
    for label in ("germanic.txt", "old_english_sandbox.txt"):
        print(f"{label} sha256: {sha256_of(fsts_dir / label)}")
    print(f"germanic-aligned-final.tsv sha256: {sha256_of(tsv_path)}")
    for path in stage_bins:
        size, mtime = validate_bin(path, args.min_mtime)
        print(f"{path.name}: {size} bytes, mtime {int(mtime)} "
              f"({time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(mtime))})")
    for path in stage_bins:
        stale = fsts_dir / path.name
        if stale.exists():
            print(f"NOTE: ignoring duplicate copy {stale} "
                  f"({stale.stat().st_size} bytes) — bins in the fsts/ source "
                  "directory are never authoritative.")
    print()

    rows = load_rows(tsv_path)
    witnesses = {w.strip() for w in args.witnesses.split(";") if w.strip()}
    forms = [evaluation_input(row) for row in rows]
    before_outputs = ([[form] for form in forms] if prev_bin is None
                      else batch_apply_down(prev_bin, forms))
    after_outputs = batch_apply_down(target_bin, forms)
    report_population(rows, before_outputs, after_outputs, witnesses)
    report_b2(args.fst_identifier, rows, witnesses)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
