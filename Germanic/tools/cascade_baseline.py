#!/usr/bin/env python3
"""Freeze a reproducible output baseline for the Old English cascade.

Phase 1 of the historical-cascade-order project needs an authoritative record of
exactly what the current cascade accepts and produces, so that any later reorder
can be proven output-equivalent.  Foma compilation is byte-non-deterministic
(recompiling ``germanic.txt`` yields different ``.bin`` checksums), so the
baseline is anchored on **outputs**, not on compiled-artifact checksums.

For every Old English lexeme in the aligned dataset this tool records:

* the normalised proto input actually fed to the transducer;
* whether the transducer accepted the input;
* the full, order-independent set of surface outputs;
* the output multiplicity (how many distinct outputs);
* whether the attested counterpart is among the outputs.

It then emits a deterministic per-lexeme TSV and a summary JSON containing an
``outputs_sha256`` computed over the sorted ``proto_norm -> sorted-outputs``
mapping.  Two runs against two independent recompiles of the same source must
produce the same ``outputs_sha256``; that hash is the reproducibility marker
that replaces bin checksums.

Because it calls ``flookup``, this tool is designed to run inside the backend
container (where foma/flookup and the freshly compiled bins live).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
from pathlib import Path
from oe_pipeline import evaluation_input, load_rows
from oe_input_context import InputContext

# Matches the normalisation used by oe_mismatch_report.load_rows so the baseline
# feeds the transducer exactly what the existing reports feed it.
_PROTO_STRIP_RE = re.compile(r"[{}*\s/()]")


def normalize_proto(raw: str) -> str:
    normalized = _PROTO_STRIP_RE.sub("", raw or "")
    return normalized.replace("þ", "θ")


def load_oe_rows(tsv_path: Path) -> list[dict[str, str]]:
    """Load Old English lexeme rows (DOCULECT == Old_English) with normalised proto."""
    return load_rows(tsv_path)


def legacy_subset(records: list[dict], legacy_rows: list[dict],
                  migrations: list[dict], *, retired_nonlegacy=None) -> list[dict]:
    """Resolve frozen identities, permitting only exact documented migrations."""
    by_key = {}
    by_id = {}
    for record in records:
        key = (record["proto_norm"], record["counterpart"], record["concept"])
        if key in by_key or record["row_id"] in by_id:
            raise ValueError(f"duplicate baseline identity: {key}")
        by_key[key] = record
        by_id[record["row_id"]] = record
    approved = {}
    chains = {}
    for migration in migrations:
        if set(migration) != {"row_id", "concept", "counterpart", "new_counterpart",
                              "old_proto", "new_proto", "old_outputs", "new_outputs",
                              "adjudication_memo"} or not all(migration.values()):
            raise ValueError("invalid approved input migration")
        if len(migration["old_outputs"].split("|")) != len(migration["new_outputs"].split("|")):
            raise ValueError("unapproved migration output_count drift")
        key = (normalize_proto(migration["old_proto"]),
               migration["counterpart"], migration["concept"])
        if migration["old_proto"] == migration["new_proto"] and (
            migration["counterpart"] == migration["new_counterpart"]
            and migration["old_outputs"] == migration["new_outputs"]
        ):
            raise ValueError("unchanged-input migration must change target or outputs")
        previous = chains.get(migration["row_id"])
        if previous is None:
            if key in approved:
                raise ValueError("duplicate approved input migration")
            approved[key] = dict(migration)
            chains[migration["row_id"]] = (key, migration)
        else:
            first_key, last = previous
            if any(last[before] != migration[after] for before, after in (
                ("concept", "concept"), ("new_proto", "old_proto"),
                ("new_counterpart", "counterpart"), ("new_outputs", "old_outputs"),
            )):
                raise ValueError("noncontiguous approved input migration")
            # Keep the frozen starting identity and the exact terminal state.
            approved[first_key].update(
                (field, migration[field])
                for field in ("new_proto", "new_counterpart", "new_outputs"))
            chains[migration["row_id"]] = (first_key, migration)
    selected = []
    used = set()
    seen = set()
    for old in legacy_rows:
        key = (old["proto_norm"], old["counterpart"], old["concept"])
        if key in seen:
            raise ValueError(f"duplicate frozen identity: {key}")
        seen.add(key)
        migration = approved.get(key)
        if migration:
            if (old["proto"] != migration["old_proto"]
                    or old["outputs"] != migration["old_outputs"]):
                raise ValueError(f"migration old record mismatch: {key}")
            current = by_id.get(migration["row_id"])
            if current is None or any(current[field] != migration[value] for field, value in (
                ("proto", "new_proto"), ("concept", "concept"),
                ("counterpart", "new_counterpart"), ("outputs", "new_outputs")
            )) or current["proto_norm"] != normalize_proto(migration["new_proto"]):
                raise ValueError(f"migration current identity mismatch: {key}")
            used.add(key)
        else:
            current = by_key.get(key)
            if current is None or current["proto"] != old["proto"]:
                raise ValueError(f"unapproved legacy input drift: {key}")
        for field in ("accepted", "output_count", "match", "outputs"):
            if migration and field == "outputs":
                continue
            if migration and field == "match":
                for record in (old, current):
                    expected_match = str(int(record["counterpart"] in record["outputs"].split("|")))
                    if record["match"] != expected_match:
                        raise ValueError(f"inconsistent migrated match flag: {key}")
                continue
            if current[field] != old[field]:
                raise ValueError(f"unapproved legacy {field} drift: {key}")
        selected.append(current)
    legacy_ids = {record["row_id"] for record in selected}
    if retired_nonlegacy is None:
        # Archived experiments use the live ledger without passing a directory.
        retired_nonlegacy = ()
        if any(approved[key]["row_id"] not in by_id for key in set(approved) - used):
            retired_nonlegacy = approved_retirement_records(
                Path(__file__).resolve().parents[1] / "docs/sound_changes/cascade_baseline")
    retired = {row["row_id"]: row for row in retired_nonlegacy}
    for key in set(approved) - used:
        migration = approved[key]
        identifier = migration["row_id"]
        current = by_id.get(identifier, retired.get(identifier))
        # The approval ledger also covers cells admitted after the frozen subset.
        if current is None or current["row_id"] in legacy_ids or any(
            current[field] != migration[value] for field, value in (
                ("proto", "new_proto"), ("concept", "concept"),
                ("counterpart", "new_counterpart"), ("outputs", "new_outputs")
            )
        ) or current["proto_norm"] != normalize_proto(migration["new_proto"]):
            raise ValueError("migration does not resolve a current nonlegacy identity")
    return sorted(selected, key=lambda r: (r["proto_norm"], r["counterpart"], r["concept"]))


def apply_batch(bin_path: Path, forms: list[str]) -> dict[str, list[str]]:
    """Apply the transducer to a batch of forms; return {form: sorted-unique-outputs}.

    A single flookup invocation processes all forms (one per line) for speed.
    ``+?`` (rejection) yields an empty output list for that form.
    """
    proc = subprocess.run(
        ["flookup", "-i", str(bin_path)],
        input=("\n".join(forms) + "\n").encode("utf-8"),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    results: dict[str, set[str]] = {form: set() for form in forms}
    for raw in proc.stdout.decode("utf-8").splitlines():
        raw = raw.rstrip("\n")
        if not raw.strip():
            continue
        parts = raw.split("\t", 1)
        inp = parts[0]
        out = parts[1] if len(parts) == 2 else ""
        if inp not in results:
            results.setdefault(inp, set())
        if out and out != "+?":
            results[inp].add(out)
    return {form: sorted(results.get(form, set())) for form in forms}


def build_baseline(tsv_path: Path, bin_path: Path, *,
                   check_legacy: bool = True, retired_nonlegacy=None) -> dict[str, object]:
    """Evaluate native outputs; optionally enforce the protected B2 migration ledger."""
    rows = load_oe_rows(tsv_path)
    # Deterministic input order for reproducibility.
    rows.sort(key=lambda r: (evaluation_input(r), r["counterpart"], r["concept"]))

    # One flookup call over all normalised protos.
    forms = [evaluation_input(r) for r in rows]
    outputs_by_form = apply_batch(bin_path, forms)

    records: list[dict[str, object]] = []
    accepted = rejected = matched = mismatched = ambiguous = 0
    for r in rows:
        outs = outputs_by_form.get(evaluation_input(r), [])
        is_accepted = bool(outs)
        is_match = r["counterpart"] in outs
        if is_accepted:
            accepted += 1
        else:
            rejected += 1
        if is_match:
            matched += 1
        else:
            mismatched += 1
        if len(outs) > 1:
            ambiguous += 1
        records.append({
            "row_id": r["row_id"],
            "concept": r["concept"],
            "proto": r["proto"],
            "proto_norm": r["proto_norm"],
            "fst_input": evaluation_input(r),
            "word_stress": r["word_stress"],
            "phonological_finality": r["phonological_finality"],
            "counterpart": r["counterpart"],
            "accepted": "1" if is_accepted else "0",
            "output_count": str(len(outs)),
            "match": "1" if is_match else "0",
            "outputs": "|".join(outs),
        })

    # Reproducibility marker: hash the canonical proto->outputs projection.
    hasher = hashlib.sha256()
    for r in records:
        hasher.update((r["fst_input"] + "\x1f" + r["outputs"] + "\x1e").encode("utf-8"))
    outputs_sha256 = hasher.hexdigest()
    lexical_hasher = hashlib.sha256()
    for r in sorted(records, key=lambda r: (r["proto_norm"], r["counterpart"], r["concept"])):
        lexical_hasher.update((r["proto_norm"] + "\x1f" + r["outputs"] + "\x1e").encode("utf-8"))

    # Archived inputs remain immutable; approved migrations select the same
    # original identities under their explicitly documented current inputs.
    legacy_subset_sha256 = ""
    legacy_subset_count = 0
    legacy_path = tsv_path.parent.parent / "docs/sound_changes/cascade_baseline/cascade_baseline_outputs_legacy380.tsv"
    if not legacy_path.exists():
        # container layout: /usr/app/data + /usr/app/docs
        legacy_path = Path("docs/sound_changes/cascade_baseline/cascade_baseline_outputs_legacy380.tsv")
    if check_legacy and legacy_path.exists():
        with legacy_path.open(encoding="utf-8") as handle:
            legacy_rows = list(csv.DictReader(handle, delimiter="\t"))
        migration_path = legacy_path.with_name("approved_input_migrations.tsv")
        with migration_path.open(encoding="utf-8") as handle:
            migrations = list(csv.DictReader(handle, delimiter="\t"))
        if retired_nonlegacy is None:
            retired_nonlegacy = approved_retirement_records(legacy_path.parent)
        selected = legacy_subset(records, legacy_rows, migrations,
                                 retired_nonlegacy=retired_nonlegacy)
        legacy_hasher = hashlib.sha256()
        for r in selected:
            legacy_hasher.update((r["proto_norm"] + "\x1f" + r["outputs"] + "\x1e").encode("utf-8"))
            legacy_subset_count += 1
        legacy_subset_sha256 = legacy_hasher.hexdigest()

    summary = {
        "total_lexemes": len(records),
        "accepted": accepted,
        "rejected": rejected,
        "matched": matched,
        "mismatched": mismatched,
        "ambiguous_outputs": ambiguous,
        "outputs_sha256": outputs_sha256,
        "lexical_outputs_sha256": lexical_hasher.hexdigest(),
        "legacy_subset_count": legacy_subset_count,
        "legacy_subset_sha256": legacy_subset_sha256,
    }
    return {"summary": summary, "records": records}


def projection_sha256(records: list[dict], field: str) -> str:
    hasher = hashlib.sha256()
    for row in sorted(records, key=lambda r: (
        r.get(field, r["proto_norm"]), r["counterpart"], r["concept"],
    )):
        hasher.update((row.get(field, row["proto_norm"]) + "\x1f"
                       + row["outputs"] + "\x1e").encode("utf-8"))
    return hasher.hexdigest()


def validate_context_transition(previous: dict, candidate: dict, approval: dict) -> None:
    """Authorize only the declared evaluator-input delta, never lexical/output drift."""
    old_rows, new_rows = previous["records"], candidate["records"]
    old = {r["row_id"]: r for r in old_rows}
    new = {r["row_id"]: r for r in new_rows}
    if (len(old) != len(old_rows) or len(new) != len(new_rows)
            or not all(old) or old.keys() != new.keys()):
        raise ValueError("context migration has missing, duplicate or changed stable identities")
    expected = {change["row_id"]: (change["old_fst_input"], change["new_fst_input"])
                for change in approval["input_changes"]}
    if len(expected) != len(approval["input_changes"]) or not expected:
        raise ValueError("invalid or duplicate approved context-input changes")
    changes = {}
    lexical_fields = (
        "row_id", "concept", "proto", "proto_norm", "counterpart",
        "accepted", "output_count", "match", "outputs",
    )
    for identifier, before in old.items():
        after = new[identifier]
        if any(before[field] != after[field] for field in lexical_fields):
            raise ValueError(f"{identifier}: unapproved lexical, target, output or multiplicity drift")
        context = InputContext(after["word_stress"], after["phonological_finality"])
        if context.encode(after["proto_norm"]) != after["fst_input"]:
            raise ValueError(f"{identifier}: context disagrees with assembled evaluator input")
        old_input = before.get("fst_input", before["proto_norm"])
        if old_input != after["fst_input"]:
            changes[identifier] = (old_input, after["fst_input"])
    if changes != expected:
        raise ValueError(f"unapproved context-input delta: {changes!r}")
    for actual, expected_hash in (
        (projection_sha256(old_rows, "fst_input"), approval["old_evaluator_sha256"]),
        (projection_sha256(new_rows, "fst_input"), approval["new_evaluator_sha256"]),
        (projection_sha256(new_rows, "proto_norm"), approval["lexical_sha256"]),
    ):
        if actual != expected_hash:
            raise ValueError(f"context migration fingerprint mismatch: {actual} != {expected_hash}")
    summary = candidate["summary"]
    if (summary["outputs_sha256"] != approval["new_evaluator_sha256"]
            or summary["lexical_outputs_sha256"] != approval["lexical_sha256"]
            or summary["legacy_subset_sha256"] != approval["legacy_subset_sha256"]):
        raise ValueError("context migration summary disagrees with approved projections")
    for field in ("total_lexemes", "accepted", "rejected", "matched", "mismatched",
                  "ambiguous_outputs", "legacy_subset_count", "legacy_subset_sha256"):
        if summary[field] != previous["summary"][field]:
            raise ValueError(f"unapproved baseline summary drift: {field}")


def read_baseline(outputs_path: Path, summary_path: Path) -> dict:
    with outputs_path.open(encoding="utf-8", newline="") as handle:
        records = list(csv.DictReader(handle, delimiter="\t"))
    return {"records": records, "summary": json.loads(summary_path.read_text(encoding="utf-8"))}


def validate_cell_transition(previous: dict, candidate: dict, approval: dict) -> None:
    fields = {"proto", "proto_norm", "fst_input", "counterpart", "outputs"}
    summary_fields = {"outputs_sha256", "lexical_outputs_sha256", "legacy_subset_sha256"}
    required_fields = {
        "adjudication", "adjudication_memo", "previous_summary",
        "legacy_archive_sha256", "changes",
    }
    if (not isinstance(approval, dict)
            or set(approval) not in (required_fields, required_fields | {"transition_id"})
            or not isinstance(approval["adjudication"], str) or not re.fullmatch(
        r"SC[0-9]{3}", approval["adjudication"]
    )):
        raise ValueError("invalid paradigm-cell migration approval")
    if "transition_id" in approval and (
        not isinstance(approval["transition_id"], str)
        or not re.fullmatch(r"[a-z][a-z0-9_]*", approval["transition_id"])
    ):
        raise ValueError("invalid selected-input transition id")
    if (not isinstance(approval["previous_summary"], dict)
            or set(approval["previous_summary"]) != summary_fields
            or not isinstance(approval["changes"], list)
            or approval["adjudication_memo"] !=
            f"Germanic/docs/sound_changes/audits/{approval['adjudication'].lower()}-adjudication.md"):
        raise ValueError("invalid paradigm-cell migration approval")
    for value in [*approval["previous_summary"].values(), approval["legacy_archive_sha256"]]:
        if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value):
            raise ValueError("invalid paradigm-cell approval fingerprint")
    for field, value in approval["previous_summary"].items():
        if previous["summary"].get(field) != value:
            raise ValueError(f"paradigm-cell previous summary mismatch: {field}")
    before = {row["row_id"]: row for row in previous["records"]}
    after = {row["row_id"]: row for row in candidate["records"]}
    if (len(before) != len(previous["records"]) or len(after) != len(candidate["records"])
            or not all(before) or before.keys() != after.keys()):
        raise ValueError("paradigm-cell migration has duplicate, missing or changed identities")
    changes = {}
    for change in approval["changes"]:
        if (not isinstance(change, dict) or set(change) != {"row_id", "before", "after"}
                or not isinstance(change["row_id"], str) or not change["row_id"]
                or not isinstance(change["before"], dict) or not isinstance(change["after"], dict)
                or set(change["before"]) not in (fields, fields | {"match"})
                or set(change["after"]) != set(change["before"])
                or not all(isinstance(value, str) and value
                           for side in ("before", "after") for value in change[side].values())
                or change["before"] == change["after"]
                or change["row_id"] in changes):
            raise ValueError("invalid or duplicate paradigm-cell migration")
        changes[change["row_id"]] = change
    if not changes or not changes.keys() <= before.keys():
        raise ValueError("paradigm-cell migration names no valid identities")
    for identifier, old in before.items():
        expected = dict(old)
        if identifier in changes:
            change = changes[identifier]
            if any(old[field] != value for field, value in change["before"].items()):
                raise ValueError(f"paradigm-cell old record mismatch: {identifier}")
            expected.update(change["after"])
            if expected["proto_norm"] != normalize_proto(expected["proto"]):
                raise ValueError(f"invalid paradigm-cell replacement: {identifier}")
        if after[identifier] != expected:
            raise ValueError(f"unapproved paradigm-cell record drift: {identifier}")
        outputs = expected["outputs"].split("|") if expected["outputs"] else []
        context = InputContext(expected["word_stress"], expected["phonological_finality"])
        if (expected["accepted"] not in {"0", "1"} or expected["match"] not in {"0", "1"}
                or context.encode(expected["proto_norm"]) != expected["fst_input"]
                or int(expected["output_count"]) != len(outputs)
                or (expected["accepted"] == "1") != bool(outputs)
                or (expected["match"] == "1") != (expected["counterpart"] in outputs)):
            raise ValueError(f"inconsistent paradigm-cell replacement: {identifier}")
    for field in ("outputs_sha256", "lexical_outputs_sha256"):
        input_field = "fst_input" if field == "outputs_sha256" else "proto_norm"
        if previous["summary"][field] != projection_sha256(previous["records"], input_field):
            raise ValueError(f"paradigm-cell previous fingerprint mismatch: {field}")
        if candidate["summary"][field] != projection_sha256(candidate["records"], input_field):
            raise ValueError(f"paradigm-cell fingerprint mismatch: {field}")
    for field, value in previous["summary"].items():
        if field not in {"outputs_sha256", "lexical_outputs_sha256", "legacy_subset_sha256"}:
            if field in {"matched", "mismatched"}:
                expected = sum(row["match"] == ("1" if field == "matched" else "0")
                               for row in candidate["records"])
            else:
                expected = value
            if candidate["summary"].get(field) != expected:
                raise ValueError(f"unapproved paradigm-cell summary drift: {field}")


def adopt_cell_baseline(candidate: dict, out_dir: Path, approval: dict) -> None:
    if not isinstance(approval, dict) or not isinstance(approval.get("adjudication"), str) or not re.fullmatch(
        r"SC[0-9]{3}", approval["adjudication"]
    ):
        raise ValueError("invalid paradigm-cell adjudication")
    if "transition_id" in approval and (
        not isinstance(approval["transition_id"], str)
        or not re.fullmatch(r"[a-z][a-z0-9_]*", approval["transition_id"])
    ):
        raise ValueError("invalid selected-input transition id")
    outputs_path = out_dir / "cascade_baseline_outputs.tsv"
    summary_path = out_dir / "cascade_baseline_summary.json"
    suffix = approval["adjudication"].lower()
    if "transition_id" in approval:
        suffix += "_" + approval["transition_id"]
    archive_outputs = out_dir / f"cascade_baseline_outputs_pre_{suffix}.tsv"
    archive_summary = out_dir / f"cascade_baseline_summary_pre_{suffix}.json"
    current = read_baseline(outputs_path, summary_path)
    if archive_outputs.exists() != archive_summary.exists():
        raise ValueError("incomplete pre-cell baseline archive")
    previous = read_baseline(archive_outputs, archive_summary) if archive_outputs.exists() else current
    validate_cell_transition(previous, candidate, approval)
    with (out_dir / "cascade_baseline_outputs_legacy380.tsv").open(encoding="utf-8") as handle:
        legacy_rows = list(csv.DictReader(handle, delimiter="\t"))
    if projection_sha256(legacy_rows, "proto_norm") != approval["legacy_archive_sha256"]:
        raise ValueError("immutable legacy380 archive fingerprint changed")
    with (out_dir / "approved_input_migrations.tsv").open(encoding="utf-8") as handle:
        migrations = list(csv.DictReader(handle, delimiter="\t"))
    selected = legacy_subset(candidate["records"], legacy_rows, migrations,
                             retired_nonlegacy=approved_retirement_records(out_dir))
    if projection_sha256(selected, "proto_norm") != candidate["summary"]["legacy_subset_sha256"]:
        raise ValueError("paradigm-cell active legacy fingerprint mismatch")
    if archive_outputs.exists() and current == candidate:
        return
    if current != previous:
        raise ValueError("active baseline differs from preserved pre-cell baseline")
    if not archive_outputs.exists():
        archive_outputs.write_bytes(outputs_path.read_bytes())
        archive_summary.write_bytes(summary_path.read_bytes())
    write_outputs(candidate, out_dir)


def adopt_context_baseline(candidate: dict, out_dir: Path, approval: dict) -> None:
    outputs_path = out_dir / "cascade_baseline_outputs.tsv"
    summary_path = out_dir / "cascade_baseline_summary.json"
    archive_outputs = out_dir / "cascade_baseline_outputs_pre_sc031_sc098.tsv"
    archive_summary = out_dir / "cascade_baseline_summary_pre_sc031_sc098.json"
    current = read_baseline(outputs_path, summary_path)
    if archive_outputs.exists() != archive_summary.exists():
        raise ValueError("incomplete pre-context baseline archive")
    previous = (
        read_baseline(archive_outputs, archive_summary)
        if archive_outputs.exists() else current
    )
    validate_context_transition(previous, candidate, approval)
    legacy_path = out_dir / "cascade_baseline_outputs_legacy380.tsv"
    with legacy_path.open(encoding="utf-8", newline="") as handle:
        legacy_rows = list(csv.DictReader(handle, delimiter="\t"))
    if projection_sha256(legacy_rows, "proto_norm") != approval["legacy_archive_sha256"]:
        raise ValueError("immutable legacy380 archive fingerprint changed")
    if current["summary"]["outputs_sha256"] == approval["new_evaluator_sha256"]:
        if not archive_outputs.exists() or current != candidate:
            raise ValueError("active context baseline lacks its archive or differs from fresh evaluation")
        return
    if current != previous:
        raise ValueError("active baseline no longer equals the preserved pre-context baseline")
    if not archive_outputs.exists():
        archive_outputs.write_bytes(outputs_path.read_bytes())
        archive_summary.write_bytes(summary_path.read_bytes())
    write_outputs(candidate, out_dir)


def validate_expansion_transition(previous: dict, candidate: dict, approval: dict) -> None:
    """Permit explicit lexical admissions without changing any protected record."""
    required = {"adjudication", "adjudication_memo", "transition_id",
                "previous_summary", "legacy_archive_sha256", "additions"}
    fingerprints = {"outputs_sha256", "lexical_outputs_sha256", "legacy_subset_sha256"}
    fields = {"row_id", "concept", "proto", "proto_norm", "fst_input", "word_stress",
              "phonological_finality", "counterpart", "accepted", "output_count", "match", "outputs"}
    if (not isinstance(approval, dict) or set(approval) != required
            or not isinstance(approval["adjudication"], str)
            or not re.fullmatch(r"SC[0-9]{3}", approval["adjudication"])
            or not isinstance(approval["transition_id"], str)
            or not re.fullmatch(r"[a-z][a-z0-9_]*", approval["transition_id"])
            or approval["adjudication_memo"] !=
            f"Germanic/docs/sound_changes/audits/{approval['adjudication'].lower()}-adjudication.md"
            or not isinstance(approval["previous_summary"], dict)
            or set(approval["previous_summary"]) != fingerprints
            or not isinstance(approval["additions"], list) or not approval["additions"]):
        raise ValueError("invalid lexical expansion approval")
    for value in [*approval["previous_summary"].values(), approval["legacy_archive_sha256"]]:
        if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value):
            raise ValueError("invalid lexical expansion fingerprint")
    if any(previous["summary"].get(field) != value
           for field, value in approval["previous_summary"].items()):
        raise ValueError("lexical expansion previous summary mismatch")
    old = {row["row_id"]: row for row in previous["records"]}
    new = {row["row_id"]: row for row in candidate["records"]}
    additions = {}
    concepts = {row["concept"] for row in previous["records"]}
    for row in approval["additions"]:
        if (not isinstance(row, dict) or set(row) != fields
                or not all(isinstance(value, str) and value for value in row.values())
                or not re.fullmatch(r"[1-9][0-9]*", row["row_id"])
                or row["row_id"] in old or row["row_id"] in additions
                or row["concept"] in concepts):
            raise ValueError("invalid or duplicate approved lexical admission")
        additions[row["row_id"]] = row
        concepts.add(row["concept"])
    if (len(old) != len(previous["records"]) or len(new) != len(candidate["records"])
            or not all(old) or new != old | additions):
        raise ValueError("lexical expansion changes protected records or unapproved identities")
    for identifier, row in additions.items():
        outputs = row["outputs"].split("|")
        context = InputContext(row["word_stress"], row["phonological_finality"])
        if (row["proto_norm"] != normalize_proto(row["proto"])
                or context.encode(row["proto_norm"]) != row["fst_input"]
                or row["accepted"] != "1" or row["output_count"] != "1"
                or len(outputs) != 1 or outputs == ["+?"]
                or row["match"] not in {"0", "1"}
                or (row["match"] == "1") != (row["counterpart"] in outputs)):
            raise ValueError(f"inconsistent lexical admission: {identifier}")
    validate_population_summaries(previous, candidate)


def validate_population_summaries(previous, candidate):
    for baseline in (previous, candidate):
        records = baseline["records"]
        expected = {
            "total_lexemes": len(records),
            "accepted": sum(row["accepted"] == "1" for row in records),
            "rejected": sum(row["accepted"] == "0" for row in records),
            "matched": sum(row["match"] == "1" for row in records),
            "mismatched": sum(row["match"] == "0" for row in records),
            "ambiguous_outputs": sum(int(row["output_count"]) > 1 for row in records),
            "outputs_sha256": projection_sha256(records, "fst_input"),
            "lexical_outputs_sha256": projection_sha256(records, "proto_norm"),
            "legacy_subset_count": previous["summary"]["legacy_subset_count"],
            "legacy_subset_sha256": previous["summary"]["legacy_subset_sha256"],
        }
        if baseline["summary"] != expected:
            raise ValueError("lexical transition summary disagrees with records or protected legacy")


def adopt_expansion_baseline(candidate: dict, out_dir: Path, approval: dict) -> None:
    if (not isinstance(approval, dict)
            or not isinstance(approval.get("adjudication"), str)
            or not re.fullmatch(r"SC[0-9]{3}", approval["adjudication"])
            or not isinstance(approval.get("transition_id"), str)
            or not re.fullmatch(r"[a-z][a-z0-9_]*", approval["transition_id"])):
        raise ValueError("invalid lexical expansion identity")
    outputs = out_dir / "cascade_baseline_outputs.tsv"
    summary = out_dir / "cascade_baseline_summary.json"
    suffix = approval["adjudication"].lower() + "_" + approval["transition_id"]
    archive_outputs = out_dir / f"cascade_baseline_outputs_pre_{suffix}.tsv"
    archive_summary = out_dir / f"cascade_baseline_summary_pre_{suffix}.json"
    if archive_outputs.exists() != archive_summary.exists():
        raise ValueError("incomplete pre-expansion baseline archive")
    current = read_baseline(outputs, summary)
    previous = read_baseline(archive_outputs, archive_summary) if archive_outputs.exists() else current
    validate_expansion_transition(previous, candidate, approval)
    with (out_dir / "cascade_baseline_outputs_legacy380.tsv").open(encoding="utf-8") as handle:
        legacy = list(csv.DictReader(handle, delimiter="\t"))
    if projection_sha256(legacy, "proto_norm") != approval["legacy_archive_sha256"]:
        raise ValueError("immutable legacy380 archive fingerprint changed")
    with (out_dir / "approved_input_migrations.tsv").open(encoding="utf-8") as handle:
        migrations = list(csv.DictReader(handle, delimiter="\t"))
    selected = legacy_subset(candidate["records"], legacy, migrations,
                             retired_nonlegacy=approved_retirement_records(out_dir))
    if projection_sha256(selected, "proto_norm") != candidate["summary"]["legacy_subset_sha256"]:
        raise ValueError("lexical expansion active legacy fingerprint mismatch")
    if archive_outputs.exists() and current == candidate:
        return
    if current != previous:
        raise ValueError("active baseline differs from preserved pre-expansion baseline")
    if not archive_outputs.exists():
        archive_outputs.write_bytes(outputs.read_bytes())
        archive_summary.write_bytes(summary.read_bytes())
    write_outputs(candidate, out_dir)


def retirement_names(approval: dict) -> tuple[str, str, str]:
    if not isinstance(approval, dict):
        raise ValueError("invalid lexical retirement approval")
    transition = approval.get("transition_id")
    if not isinstance(transition, str) or not re.fullmatch(r"[a-z][a-z0-9_]*", transition):
        raise ValueError("invalid lexical retirement identity")
    return (f"approved_{transition}_retirement.json",
            f"cascade_baseline_outputs_pre_{transition}_retirement.tsv",
            f"cascade_baseline_summary_pre_{transition}_retirement.json")


def _check_file_hash(path: Path, expected: str) -> None:
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"lexical retirement fingerprint changed: {path.name}")


def _retired_record(directory: Path, approval: dict, outputs: Path, summary: Path) -> dict:
    _check_file_hash(outputs, approval["before"]["outputs_sha256"])
    _check_file_hash(summary, approval["before"]["summary_sha256"])
    legacy = directory / "cascade_baseline_outputs_legacy380.tsv"
    _check_file_hash(legacy, approval["before"]["legacy_archive_sha256"])
    record = approval["record"]
    previous = read_baseline(outputs, summary)
    if sum(row == record for row in previous["records"]) != 1:
        raise ValueError("approved retirement does not name the complete previous record")
    return record


def validate_retirement_source(previous_text: str, candidate, approval: dict) -> None:
    if hashlib.sha256(previous_text.encode()).hexdigest() != approval["before"]["corpus_sha256"]:
        raise ValueError("lexical retirement predecessor corpus fingerprint changed")
    previous = list(csv.DictReader(io.StringIO(previous_text), delimiter="\t"))
    record = approval["source_record"]
    row_id = approval["record"]["row_id"]
    matches = [row for row in previous if row["ID"] == row_id]
    if matches != [record] or record["COUNTERPART"] != approval["record"]["counterpart"]:
        raise ValueError("lexical retirement source record does not match the predecessor")
    current = [row for row in candidate if row["ID"] == row_id]
    if (len(current) != 1 or current[0]["COUNTERPART"] != "-"
            or current[0]["DERIVATION_CLASS"]):
        raise ValueError("retired lexical source must remain present as research only")
    expected = dict(record, COUNTERPART="-", DERIVATION_CLASS="", NOTE=current[0]["NOTE"])
    if candidate != [expected if row["ID"] == row_id else row for row in previous]:
        raise ValueError("lexical retirement changes unrelated aligned source fields")


def approved_retirement_records(directory: Path) -> list[dict]:
    records = []
    for path in sorted(directory.glob("approved_*_retirement.json")):
        approval = json.loads(path.read_text(encoding="utf-8"))
        name, outputs, summary = retirement_names(approval)
        if path.name != name:
            raise ValueError("lexical retirement approval filename mismatch")
        # A proposed approval is not in force until the adopter freezes its predecessor.
        if not (directory / outputs).exists() and not (directory / summary).exists():
            continue
        records.append(_retired_record(directory, approval, directory / outputs,
                                       directory / summary))
    return records


def validate_retirement_transition(previous: dict, candidate: dict, approval: dict) -> None:
    retired = approval["record"]
    if sum(row == retired for row in previous["records"]) != 1 or candidate["records"] != [
            row for row in previous["records"] if row["row_id"] != retired["row_id"]]:
        raise ValueError("lexical retirement changes records beyond the approved row")
    if len(candidate["records"]) != len(previous["records"]) - 1:
        raise ValueError("lexical retirement requires exactly one previously selected identity")
    validate_population_summaries(previous, candidate)


def adopt_retirement_baseline(candidate: dict, directory: Path, approval: dict) -> None:
    filename, archive_outputs, archive_summary = retirement_names(approval)
    if json.loads((directory / filename).read_text(encoding="utf-8")) != approval:
        raise ValueError("lexical retirement requires its explicit approval file")
    outputs = directory / "cascade_baseline_outputs.tsv"
    summary = directory / "cascade_baseline_summary.json"
    if (directory / archive_outputs).exists() or (directory / archive_summary).exists():
        raise ValueError("lexical retirement cannot overwrite its frozen predecessor")
    record = _retired_record(directory, approval, outputs, summary)
    migration_path = directory / "approved_input_migrations.tsv"
    _check_file_hash(migration_path, approval["before"]["migrations_sha256"])
    previous = read_baseline(outputs, summary)
    validate_retirement_transition(previous, candidate, approval)
    with (directory / "cascade_baseline_outputs_legacy380.tsv").open(encoding="utf-8") as handle:
        legacy = list(csv.DictReader(handle, delimiter="\t"))
    with migration_path.open(encoding="utf-8") as handle:
        migrations = list(csv.DictReader(handle, delimiter="\t"))
    if any(row["row_id"] == record["row_id"] for row in legacy_subset(
            previous["records"], legacy, migrations,
            retired_nonlegacy=approved_retirement_records(directory))):
        raise ValueError("cannot retire a legacy380 identity")
    selected = legacy_subset(candidate["records"], legacy, migrations,
                             retired_nonlegacy=[*approved_retirement_records(directory), record])
    if projection_sha256(selected, "proto_norm") != previous["summary"]["legacy_subset_sha256"]:
        raise ValueError("lexical retirement changes the active legacy fingerprint")
    (directory / archive_outputs).write_bytes(outputs.read_bytes())
    (directory / archive_summary).write_bytes(summary.read_bytes())
    write_outputs(candidate, directory)


def write_outputs(baseline: dict[str, object], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    records = baseline["records"]  # type: ignore[index]
    fields = ["row_id", "concept", "proto", "proto_norm", "fst_input", "word_stress",
              "phonological_finality", "counterpart", "accepted", "output_count", "match", "outputs"]
    tsv_lines = ["\t".join(fields)]
    for r in records:  # type: ignore[assignment]
        tsv_lines.append("\t".join(str(r[f]) for f in fields))
    (out_dir / "cascade_baseline_outputs.tsv").write_text("\n".join(tsv_lines) + "\n", encoding="utf-8")
    (out_dir / "cascade_baseline_summary.json").write_text(
        json.dumps(baseline["summary"], indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8"
    )


def main() -> int:
    from capr_runtime import layout
    runtime = layout()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tsv", type=Path, default=runtime.corpus_tsv)
    network = parser.add_mutually_exclusive_group()
    network.add_argument("--model", choices=("A", "B2"), default="A",
                         help="Active model (default: A); only B2 checks the legacy ledger")
    network.add_argument("--bin", type=Path,
                         help="Explicit experimental binary (no legacy ledger check)")
    parser.add_argument("--out-dir", type=Path, help="Scratch directory for diagnostic artifacts")
    parser.add_argument("--print-summary", action="store_true",
                        help="Print the summary JSON to stdout without writing files")
    args = parser.parse_args()

    protected = (runtime.docs_dir / "sound_changes/cascade_baseline").resolve()
    if args.out_dir and args.out_dir.resolve().is_relative_to(protected):
        parser.error("protected baselines can change only through approved adjudication adoption")
    check_legacy = args.bin is None and args.model == "B2"
    if args.bin is None:
        from germanic_models import model_bin_path
        args.bin = model_bin_path(args.model)
    baseline = build_baseline(args.tsv, args.bin, check_legacy=check_legacy)
    if args.print_summary or args.out_dir is None:
        print(json.dumps(baseline["summary"], indent=2, ensure_ascii=False))
    else:
        write_outputs(baseline, args.out_dir)
        s = baseline["summary"]
        print(f"wrote baseline to {args.out_dir}")
        print(f"  lexemes={s['total_lexemes']} accepted={s['accepted']} rejected={s['rejected']} "
              f"matched={s['matched']} mismatched={s['mismatched']} ambiguous={s['ambiguous_outputs']}")
        print(f"  outputs_sha256={s['outputs_sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
