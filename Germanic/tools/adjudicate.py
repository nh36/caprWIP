#!/usr/bin/env python3
"""Narrow adjudication interface for one SC.

    python3 Germanic/tools/adjudicate.py --next
        Report the next SC to adjudicate, derived from the canonical
        registry and explicit programme start (first pending historical
        change in the programme, excluding technical support stages).

    python3 Germanic/tools/adjudicate.py SC024 --prepare
        Assemble a compact packet from canonical sources: registry row, rule
        text and executable position, chronology relations and witnesses,
        an explicit registry-driven reading list (required sources, existing
        adjudication, chronology evidence, publication prose, historical
        support), frozen fingerprints, and the standard commands.

    python3 Germanic/tools/adjudicate.py --refresh
        Control-plane refresh: bring EVERY generated artifact up to date
        from its authority via the unified artifact graph
        (Germanic/tools/artifact_graph.py) — executable-order projections,
        generated sandbox, registry views, coverage census, reader book,
        book draft, index verborum, and (only when their recorded input
        provenance shows them stale) the runtime evidence: stage bins,
        canonical full trace, interaction matrix. Ends with
        'CONTROL PLANE CLEAN' or one actionable authority-tied error.
        This is the ONE command to run after any SOURCE edit, including
        rule moves. May also be invoked as 'SCNNN --refresh'.

    python3 Germanic/tools/adjudicate.py --status
        Read-only canonical completion report across three independent
        axes: scientific adjudication (registry), corpus/baseline and
        generated-artifact freshness, and lexical publication obligations
        (explicitly selected articles must be present, assembled and
        ledgered). Full strict validation is reported as a separate axis
        that this command never claims to have performed.

    python3 Germanic/tools/adjudicate.py SC063 --adopt-expansion-baseline --approval approved_NAME_expansion.json
        Adopt explicitly approved lexical additions from a fresh canonical
        runtime evaluation. Every previous record, the immutable original
        population and the existing migration ledger remain protected;
        the exact pre-expansion baseline is archived before writing.

    python3 Germanic/tools/adjudicate.py SC083 --adopt-retirement-baseline --approval approved_sc083_call_retirement.json
        Retain one precisely identified non-legacy row as research only.
        Verify the previous source and native evaluator records, preserve the
        previous baseline bytes and reject every unrelated change.

    python3 Germanic/tools/adjudicate.py SC024 --evidence
        Deterministically gather the executable (runtime) evidence: run the
        control-plane refresh with an unconditional stage-bin rebuild
        (fsts/old_english_sandbox.txt inside the backend container, build
        manifest, production-vs-sandbox semantic equivalence, canonical
        full trace when stale), then print the complete live firing census
        for the SC's executable rule (lexeme, protoform, form immediately
        before the rule, form immediately after), plus before/after lines
        for the SC's chronology witnesses. No manual foma/flookup work is
        ever needed.

    python3 Germanic/tools/adjudicate.py SC024 --finalize
        Control-plane refresh plus the SC-specific propagation checks.
        Never fabricates runtime evidence (the census fails closed on stale
        trace evidence) and never rewrites ARCHIVE/FROZEN snapshots. Run
        after editing SOURCE files. A cheap mandatory preflight (registry,
        verdict, memo syntax/sections, frozen-record safety, runner
        availability) runs first and blocks before any expensive work.

    python3 Germanic/tools/adjudicate.py SC024 --preflight [--for OP] [--json]
        Genuinely read-only prerequisite validation (no regeneration, no
        container compilation). OP is investigate (default), evidence or
        finalize; an investigation preflight does not require a completed
        verdict, a finalisation preflight does. Prints one PASS / BLOCKED /
        NOT_APPLICABLE line per check and exits nonzero when blocked.

    python3 Germanic/tools/adjudicate.py SC024 --run start|status|advance|decide
        Durable workflow journal for one adjudication (operational
        metadata under untracked .capr-work/runs/<SC>/; never a scientific
        authority). Stages: INSPECT -> PREFLIGHT -> SNAPSHOT -> INVESTIGATE
        -> DECIDE -> PROPAGATE -> VALIDATE -> COMPLETE.
          --run start                      begin (or archive a finished) run
          --run status                     read-only: stage, valid evidence,
                                           blockers, next permitted command
          --run advance STAGE [--note T] [--evidence FILE.json]
                                           complete a stage (VALIDATE needs
                                           run_logged receipts as evidence)
          --run decide DECISION.json       record the scientific decision
                                           (DEFER is legitimate; failing
                                           required negative controls or
                                           unacknowledged counterexamples
                                           cannot be recorded as resolved)
          --run begin-propagation CHANGES.json
                                           before SOURCE edits, pin the decision's
                                           path-to-target-SHA256 modifications
          --run set-reference COMMIT WHY   record the explicit scientific
                                           baseline state for this run

    python3 Germanic/tools/adjudicate.py SC024 --check
        Validate propagation consistency only (no regeneration): SC
        metadata checks plus a non-mutating freshness check of every
        artifact-graph node.

    python3 Germanic/tools/adjudicate.py SC033 --adopt-cell-baseline
        Evaluate fresh container runtime bins and apply only the exact
        approved_cell_migration.json transition. Preserve the previous
        baseline bytes and immutable legacy identities; reject all
        undeclared record, output, multiplicity and context drift.
        Routine refresh/finalize never adopts a baseline.

    python3 Germanic/tools/adjudicate.py SC033 --adopt-cell-baseline \
        --approval approved_hue_input_migration.json
        Select a separate exact approved input transition. Its transition_id
        creates a distinct archive without overwriting the knee receipt.

Canonical sources read: registry/sc_registry.tsv, registry/chronology_edges.tsv,
registry/sc_inventory_notes.tsv, Germanic/fsts/germanic.txt,
cascade_baseline/cascade_order_manifest.tsv,
cascade_baseline/cascade_baseline_summary.json. Archives are not current
scientific authority; explicit baseline adoption reads and protects them.
"""

from __future__ import annotations

import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "Germanic/tools"))

from generate_registry_views import (  # noqa: E402
    ANNOTATIONS,
    EDGE_REGISTRY,
    SC_REGISTRY,
    VERDICT_VOCABULARY,
    read_tsv,
)

import artifact_graph  # noqa: E402
import adjudication_control  # noqa: E402
from capr_runtime import run_in_runner  # noqa: E402
import cascade_baseline  # noqa: E402

SC_DIR = REPO_ROOT / "Germanic/docs/sound_changes"
FST = REPO_ROOT / "Germanic/fsts/germanic.txt"
SANDBOX_FST = REPO_ROOT / "Germanic/fsts/old_english_sandbox.txt"
# Runtime layout (authoritative bin dir, runner) comes from capr_runtime.
ORDER_MANIFEST = SC_DIR / "cascade_baseline/cascade_order_manifest.tsv"
BASELINE_SUMMARY = SC_DIR / "cascade_baseline/cascade_baseline_summary.json"
TEMPLATE = SC_DIR / "audits/ADJUDICATION_TEMPLATE.md"
PROTOCOL = REPO_ROOT / "Germanic/docs/RESEARCH_ADJUDICATION_PROTOCOL.md"
PROGRAMME = SC_DIR / "registry/adjudication_programme.json"
# ONE artifact graph (Germanic/tools/artifact_graph.py) owns every generated
# artifact: its authority, freshness check and builder. There are no other
# builder lists. ARCHIVE/FROZEN artifacts (historical_audit_table.tsv,
# rename_migration_manifest.tsv) are deliberately NOT in the graph: frozen
# snapshots are never rewritten.

# Canonical directories in which bare-filename registry pointers may live.
DOC_SEARCH_DIRS = (
    SC_DIR / "audits",
    SC_DIR / "book_dossiers",
    SC_DIR / "literature_dossiers",
    SC_DIR / "reader_facing",
    SC_DIR / "order_tests/chronology_cards",
    REPO_ROOT / "Germanic/docs",
    SC_DIR,
)

VERDICT_LINE_RE = re.compile(r"^Registry-verdict:\s*(.+)$", re.MULTILINE)


def load_registry_row(sc_id):
    for row in read_tsv(SC_REGISTRY):
        if row["sc_id"] == sc_id:
            return row
    return None


def load_annotation_row(sc_id):
    for row in read_tsv(ANNOTATIONS):
        if row["change_id"] == sc_id:
            return row
    return None


def find_rule(fst_identifier):
    if not fst_identifier:
        return None, None
    for lineno, line in enumerate(FST.read_text(encoding="utf-8").splitlines(), 1):
        if re.match(rf"\s*define\s+{re.escape(fst_identifier)}\b", line):
            return lineno, line.strip()
    return None, None


def edges_for(sc_id):
    return [
        e
        for e in read_tsv(EDGE_REGISTRY)
        if sc_id in (e["source_change_id"], e["target_change_id"])
    ]


def resolve_doc(ref):
    """Resolve one registry document pointer to a repo-relative Path.

    A pointer containing '/' is repo-relative; a bare filename is looked up
    in the canonical document directories. Returns None if unresolvable.
    """
    ref = ref.strip()
    if not ref:
        return None
    if "/" in ref:
        p = REPO_ROOT / ref
        return p.relative_to(REPO_ROOT) if p.is_file() else None
    for d in DOC_SEARCH_DIRS:
        p = d / ref
        if p.is_file():
            return p.relative_to(REPO_ROOT)
    return None


def split_refs(value):
    return [part.strip() for part in value.split(";") if part.strip()]


def reading_list(row, ann):
    """Build the registry-driven reading list for one SC.

    Returns (sections, warnings) where sections is an ordered dict of
    section title -> list of repo-relative path strings, and warnings lists
    registry pointers that failed to resolve. No filename guessing: every
    entry comes from an explicit canonical registry/annotation field.
    """
    sections = {
        "REQUIRED CURRENT SOURCES": [],
        "EXISTING ADJUDICATION": [],
        "CHRONOLOGY EVIDENCE": [],
        "PUBLICATION PROSE (inspect/update after verdict)": [],
        "OPTIONAL / HISTORICAL SUPPORT": [],
    }
    warnings = []

    def add(section, ref):
        p = resolve_doc(ref)
        if p is None:
            warnings.append(f"unresolvable registry pointer: {ref!r}")
            return
        s = str(p)
        if s not in sections[section]:
            sections[section].append(s)

    if ann and ann.get("rule_source_path"):
        anchor = ann.get("rule_source_anchor", "")
        entry = ann["rule_source_path"] + (f"  ({anchor})" if anchor else "")
        sections["REQUIRED CURRENT SOURCES"].append(entry)
    for ref in split_refs(row.get("capr_evidence", "")):
        p = resolve_doc(ref)
        if p is None:
            warnings.append(f"unresolvable registry pointer: {ref!r}")
            continue
        parent = p.parts[-2] if len(p.parts) > 1 else ""
        if parent == "literature_dossiers":
            section = "OPTIONAL / HISTORICAL SUPPORT"
        elif parent in ("book_dossiers", "reader_facing"):
            section = "PUBLICATION PROSE (inspect/update after verdict)"
            # Grouped book dossiers are also primary CAPR evidence.
            if str(p) not in sections["REQUIRED CURRENT SOURCES"]:
                sections["REQUIRED CURRENT SOURCES"].append(str(p))
        else:
            section = "REQUIRED CURRENT SOURCES"
        if str(p) not in sections[section]:
            sections[section].append(str(p))
    if row.get("adjudication_memo"):
        add("EXISTING ADJUDICATION", row["adjudication_memo"])
    if row.get("chronology_card"):
        add("CHRONOLOGY EVIDENCE", row["chronology_card"])
    if row.get("source_reader_facing_file"):
        add("PUBLICATION PROSE (inspect/update after verdict)",
            row["source_reader_facing_file"])
    return sections, warnings


def sc_num(sc_id):
    return int(sc_id[2:5])


def next_sc():
    """First pending historical change at or after the explicit programme start.

    Scoped verdicts cannot advance past earlier pending work. Programme
    order is an administrative SC-ID sequence, not executable or historical order.
    """
    rows = read_tsv(SC_REGISTRY)
    policy = json.loads(PROGRAMME.read_text(encoding="utf-8"))
    if (not isinstance(policy, dict) or set(policy) != {"start_sc"}
            or not isinstance(policy["start_sc"], str)
            or not re.fullmatch(r"SC\d{3}", policy["start_sc"])):
        raise ValueError(f"{PROGRAMME}: expected exactly one start_sc (SCNNN)")
    start = policy["start_sc"]
    if not any(r["sc_id"] == start for r in rows):
        raise ValueError(f"{PROGRAMME}: programme start {start} is not registered")
    pending = sorted(
        (sc_num(r["sc_id"]), r["sc_id"])
        for r in rows
        if r["lifecycle_status"] == "active"
        and r["adjudication_status"] != "adjudicated"
        and r["entry_type"] not in {"support_stage", "technical_marker"}
        and sc_num(r["sc_id"]) >= sc_num(start)
    )
    return pending[0][1] if pending else None


def refresh(*, mode: str = "full") -> int:
    """Serialize standalone refreshes of the shared runtime."""
    try:
        with adjudication_control.runtime_lock("refresh"):
            return _refresh_unlocked(mode=mode)
    except RuntimeError as exc:
        print(f"REFRESH FAILED: {exc}", file=sys.stderr)
        return 1


def _refresh_unlocked(*, mode: str = "full") -> int:
    """Control-plane refresh: drive the ONE artifact graph to a clean state."""
    print("== control-plane refresh (artifact graph) ==")
    try:
        artifact_graph._refresh_unlocked(mode=mode)
    except artifact_graph.GraphError as exc:
        print(f"REFRESH FAILED: {exc}", file=sys.stderr)
        return 1
    problems = artifact_graph.verify_all(mode=mode)
    if problems:
        for p in problems:
            print(f"STALE AFTER REFRESH: {p}", file=sys.stderr)
        return 1
    print("PORTABLE PROJECTIONS CLEAN; runtime and full holding-dependent checks NOT RUN"
          if mode == "portable" else "CONTROL PLANE CLEAN")
    return 0


def evidence(sc_id) -> int:
    """Deterministically gather the executable evidence for one SC.

    Fails loudly at every step; never falls back to stale artifacts.
    A failed mandatory preflight prevents all expensive work from starting.
    """
    pre = adjudication_control.preflight(sc_id, "evidence")
    print(pre.render())
    if pre.blocked:
        return 1
    row = load_registry_row(sc_id)
    ident = row["fst_identifier"]
    edges = edges_for(sc_id)
    witnesses = "; ".join(
        w for e in edges for w in split_refs(e["representative_lexemes"]))

    print(f"# Executable evidence: {sc_id} ({ident})")
    print("\n## Chronology relations and witnesses (canonical edge registry)")
    if not edges:
        print("- none recorded")
    for e in edges:
        print(f"- {e['source_change_id']} -> {e['target_change_id']} "
              f"[{e['relation_type']}; {e['evidence_basis']}; "
              f"role: {e['witness_role'] or '-'}]")
        if e["representative_lexemes"]:
            print(f"  witnesses: {e['representative_lexemes']}")
        if e["representative_forms"]:
            print(f"  forms: {e['representative_forms']}")

    if not SANDBOX_FST.is_file():
        print(f"EVIDENCE FAILED: missing {SANDBOX_FST}", file=sys.stderr)
        return 1
    try:
        clock = run_in_runner("date +%s", capture_output=True, text=True)
    except RuntimeError as exc:
        print(f"EVIDENCE FAILED: {exc}", file=sys.stderr)
        return 1
    if clock.returncode != 0:
        print(clock.stderr, file=sys.stderr)
        print("EVIDENCE FAILED: backend container is not reachable "
              "(is `docker compose up -d` running?)", file=sys.stderr)
        return 1
    min_mtime = int(clock.stdout.strip())

    # Control-plane refresh with an unconditional stage-bin rebuild: the
    # graph regenerates the mechanical projections, rebuilds the full OE
    # cascade + stage bins in the container (writing the build manifest and
    # proving production/sandbox equivalence), regenerates the canonical
    # full trace only when its recorded provenance is stale, and brings
    # every downstream projection up to date. The runtime lock prevents a
    # concurrent process from interleaving rebuilds of the same mutable
    # container artifacts.
    print("\n## Control-plane refresh (forced stage-bin rebuild) ...")
    sys.stdout.flush()
    try:
        with adjudication_control.runtime_lock(f"evidence {sc_id}"):
            try:
                artifact_graph._refresh_unlocked(force=frozenset({"runtime_bins"}))
            except artifact_graph.GraphError as exc:
                print(f"EVIDENCE FAILED: {exc}", file=sys.stderr)
                return 1
            stale = artifact_graph.verify_all()
            if stale:
                for s in stale:
                    print(f"EVIDENCE FAILED (stale after refresh): {s}", file=sys.stderr)
                return 1

            print("\n## Firing census (fresh stage bins only)")
            sys.stdout.flush()
            inner = (f"python3 tools/sc_evidence.py {shlex.quote(ident)} "
                     f"--min-mtime {min_mtime}")
            if witnesses:
                inner += f" --witnesses {shlex.quote(witnesses)}"
            census = run_in_runner(inner)
            if census.returncode != 0:
                print(f"EVIDENCE FAILED: census exited {census.returncode}",
                      file=sys.stderr)
                return 1
    except RuntimeError as exc:
        print(f"EVIDENCE FAILED: {exc}", file=sys.stderr)
        return 1
    return 0


def prepare(sc_id) -> int:
    row = load_registry_row(sc_id)
    if row is None:
        print(f"{sc_id} not found in {SC_REGISTRY.relative_to(REPO_ROOT)}", file=sys.stderr)
        return 1
    print(f"# Adjudication packet: {sc_id}")
    print(f"\n## Protocol\nFollow {PROTOCOL.relative_to(REPO_ROOT)} and fill "
          f"{TEMPLATE.relative_to(REPO_ROOT)} (copy to "
          f"Germanic/docs/sound_changes/audits/{sc_id.lower()}-adjudication.md).")
    print("\n## Registry row (canonical metadata)")
    for key, value in row.items():
        if value:
            print(f"- {key}: {value}")
    print("\n## Executable rule")
    lineno, text = find_rule(row["fst_identifier"])
    if lineno:
        print(f"- {row['fst_identifier']} at Germanic/fsts/germanic.txt line {lineno}:")
        print(f"  {text}")
        manifest = {r["foma_identifier"]: r["position"] for r in read_tsv(ORDER_MANIFEST)}
        pos = manifest.get(row["fst_identifier"])
        if pos:
            print(f"- executable cascade position (order manifest): {pos}")
    else:
        print(f"- no live `define {row['fst_identifier'] or '?'}` in germanic.txt "
              f"(lifecycle: {row['lifecycle_status']})")
    print("\n## Chronology relations (canonical edge registry)")
    edges = edges_for(sc_id)
    if not edges:
        print("- none recorded")
    for e in edges:
        print(f"- {e['source_change_id']} -> {e['target_change_id']} "
              f"[{e['relation_type']}; {e['evidence_basis']}; role: {e['witness_role'] or '-'}] "
              f"lexemes: {e['representative_lexemes'] or '-'}")
    print("\n## Reading list (registry-driven; no repository searching needed)")
    sections, warnings = reading_list(row, load_annotation_row(sc_id))
    for title, entries in sections.items():
        print(f"\n### {title}")
        if not entries:
            print("- (none recorded)")
        for entry in entries:
            print(f"- {entry}")
    for w in warnings:
        print(f"WARNING: {w}", file=sys.stderr)
    print("\n## Frozen fingerprints (observations, not goals)")
    summary = json.loads(BASELINE_SUMMARY.read_text(encoding="utf-8"))
    print(f"- expanded-{summary['total_lexemes']}: {summary['outputs_sha256']}")
    print(f"- legacy-{summary['legacy_subset_count']}: {summary['legacy_subset_sha256']}")
    print("\n## Standard commands")
    print(f"- executable evidence (rebuild + firing census): "
          f"python3 Germanic/tools/adjudicate.py {sc_id} --evidence")
    print(f"- finalize after SOURCE edits: python3 Germanic/tools/adjudicate.py {sc_id} --finalize")
    print("- full suite: cd Germanic/tests && python3 -m pytest -q")
    print("All container FST work (rebuild, freshness checks, firing census, "
          "witness pre/post) is encapsulated by --evidence; never compile or "
          "probe transducers by hand.")
    print("\n## Procedure and permitted operations")
    print("- Steps and the SOURCE files you may edit: "
          "Germanic/docs/sound_changes/registry/CONTROL_PLANE.md, "
          "\"Standard workflow for one SC adjudication\".")
    print("- Read-only: --next, --prepare, --check. Regenerate GENERATED files only: "
          "--refresh, --evidence, --finalize (--evidence and --finalize need the "
          "backend container running: `docker compose ps`).")
    print("- Never hand-edit GENERATED files or ARCHIVE records; frozen baselines "
          "change only through an approved receipt (protocol step 13).")
    return 0


def finalize(sc_id) -> int:
    """Control-plane refresh plus SC-specific propagation checks.

    The agent never decides which builders to run: the artifact graph owns
    every generated artifact and regenerates whatever is stale. Runtime
    evidence is never fabricated here — runtime nodes rebuild only when
    their recorded input provenance shows them stale, and the coverage
    census fails closed on stale trace evidence. ARCHIVE/FROZEN snapshots
    are never rewritten.

    A failed mandatory preflight (registry/verdict/memo syntax and
    sections, frozen-record safety, runner availability, runtime-conflict
    detection) blocks before any expensive regeneration starts.
    """
    pre = adjudication_control.preflight(sc_id, "finalize")
    print(pre.render())
    if pre.blocked:
        return 1
    try:
        with adjudication_control.runtime_lock(f"finalize {sc_id}"):
            rc = _refresh_unlocked()
            if rc:
                return rc
            print("== propagation checks ==")
            return check(sc_id)
    except RuntimeError as exc:
        print(f"FINALIZE FAILED: {exc}", file=sys.stderr)
        return 1


def check_memo(sc_id, *, row=None) -> list[str]:
    errors = []
    if row is None:
        row = load_registry_row(sc_id)
    if row is None:
        return [f"{sc_id} not found in registry"]
    if row["adjudication_status"] != "adjudicated":
        errors.append(f"registry adjudication_status is {row['adjudication_status']!r}, not 'adjudicated'")
    verdict = row["verdict"]
    if not verdict:
        errors.append("registry verdict is empty")
    else:
        for token in verdict.split("/"):
            if token not in VERDICT_VOCABULARY:
                errors.append(f"verdict token {token!r} not in controlled vocabulary")
    memo_rel = row["adjudication_memo"]
    if not memo_rel:
        errors.append("registry adjudication_memo is empty")
    else:
        memo_path = REPO_ROOT / memo_rel
        if not memo_path.is_file():
            errors.append(f"memo missing: {memo_rel}")
        else:
            text = memo_path.read_text(encoding="utf-8")
            match = VERDICT_LINE_RE.search(text)
            if not match:
                errors.append(f"memo {memo_rel} has no 'Registry-verdict:' line")
            else:
                declared = dict(
                    part.split("=", 1)
                    for part in (p.strip() for p in match.group(1).split(";"))
                    if "=" in part
                )
                if declared.get(sc_id) != verdict:
                    errors.append(
                        f"memo Registry-verdict {declared.get(sc_id)!r} != registry verdict {verdict!r}"
                    )
    if "RETIRE" in (verdict or ""):
        if row["lifecycle_status"] != "retired":
            errors.append("verdict RETIRE but lifecycle_status is not 'retired'")
    if row["lifecycle_status"] == "retired":
        lineno, _ = find_rule(row["fst_identifier"])
        if lineno:
            errors.append(
                f"retired SC still has a live define {row['fst_identifier']} "
                f"at germanic.txt line {lineno}"
            )
    return errors


def check(sc_id) -> int:
    row = load_registry_row(sc_id)
    if row is None:
        print(f"{sc_id} not found in registry", file=sys.stderr)
        return 1
    errors = check_memo(sc_id, row=row)
    # the registry never stores positions; the executable model owns them,
    # and stale projections are caught by the artifact-graph check below
    # every generated artifact must be fresh (non-mutating graph check)
    errors.extend(artifact_graph.verify_all())
    if errors:
        for e in errors:
            print(f"CHECK FAILED: {e}", file=sys.stderr)
        return 1
    print(f"{sc_id}: propagation checks passed. Remember: cd Germanic/tests && python3 -m pytest -q")
    return 0


def status() -> int:
    """Canonical completion report from existing authorities (read-only).

    Distinguishes three independent axes an assignment can leave open:
    scientific completion (registry adjudications), publication completion
    (explicitly selected lexical articles present, assembled and ledgered),
    and full validation (strict test suite, which this report cannot attest
    and therefore never claims). No artifact is regenerated or rewritten.
    """
    from collections import Counter  # stdlib, local to keep import cost low
    import pgmc_lexical_integration as pli

    failures = 0
    rows = read_tsv(SC_REGISTRY)
    counts = Counter(r["adjudication_status"] for r in rows)
    print("== scientific adjudication (registry) ==")
    for key_, value in sorted(counts.items()):
        print(f"  {key_}: {value}")
    nxt = next_sc()
    print(f"  next pending historical change: {nxt or 'none'}")

    print("== active Old English model results ==")
    from sc047_comparison import load_capture, scores
    try:
        for model, (matched, total) in scores(load_capture()).items():
            print(f"  {model}: {matched}/{total}")
    except (OSError, EOFError, ValueError, KeyError) as exc:
        failures += 1
        print(f"  active results unavailable: {exc}")

    print("== Model B2 selected-output migration reference ==")
    summary = json.loads(BASELINE_SUMMARY.read_text(encoding="utf-8"))
    for key_ in ("total_lexemes", "accepted", "matched", "mismatched", "outputs_sha256"):
        if key_ in summary:
            print(f"  {key_}: {summary[key_]}")

    print("== generated-artifact freshness (non-mutating) ==")
    problems = artifact_graph.verify_all()
    if problems:
        failures += 1
        for p in problems:
            print(f"  STALE: {p}")
    else:
        print("  all artifact-graph nodes fresh")

    print("== lexical publication obligations ==")
    try:
        _, _, stats = pli.build()
    except ValueError as exc:
        failures += 1
        print(f"  PUBLICATION FAILED: {exc}")
    else:
        for key_ in ("selected", "assembled", "required", "philological_selected"):
            print(f"  {key_}: {stats[key_]}")
        selected_models = stats["publication_selected_models"]
        print(f"  explicitly selected model publications ({len(selected_models)}): "
              + ", ".join(selected_models))
        if stats["publication_missing_ledgers"]:
            failures += 1
            print("  PUBLICATION FAILED: missing source ledgers: "
                  + ", ".join(stats["publication_missing_ledgers"]))
        else:
            print("  all selected model publications carry source ledgers")
        if stats["required_not_assembled"]:
            print("  required_not_assembled (standing editorial policy, not a failure): "
                  + ", ".join(stats["required_not_assembled"]))

    print("== full validation ==")
    print("  not attested by this report; run the full strict suite:")
    print("  cd Germanic/tests && python3 -m pytest -q")
    print("  plus INDEX_VERBORUM_STRICT=1 bash Germanic/docs/assembly/build_capr_book_draft_docker.sh")
    print("STATUS " + ("FAILED" if failures else "OK (scientific/publication axes consistent; "
                                                 "full validation must still be run)"))
    return 1 if failures else 0


def check_a_adoption(previous, candidate, approval):
    """Keep A's unrelated selected outputs protected alongside the B2 ledger."""
    declared = approval.get("changes", approval.get("additions", []))
    allowed = {row["row_id"] for row in declared}
    old = {row["row_id"]: row["outputs"] for row in previous}
    if {key: value for key, value in old.items() if key not in allowed} != {
        key: value for key, value in candidate.items() if key not in allowed
    }:
        raise ValueError("unapproved Model A output or population change")


def adopt_lexical_retirement(approval_path, approval):
    import csv
    import gzip
    import hashlib
    from sc047_models import CURRENT_CAPTURE

    try:
        filename, _, _ = cascade_baseline.retirement_names(approval)
        if approval_path.name != filename or not approval["rationale"].strip():
            raise ValueError("lexical retirement requires a named approval and rationale")
        corpus = "Germanic/data/germanic-aligned-final.tsv"
        previous = subprocess.check_output(
            ["git", "show", f"HEAD:{corpus}"], cwd=REPO_ROOT, text=True)
        with (REPO_ROOT / corpus).open(encoding="utf-8", newline="") as source:
            cascade_baseline.validate_retirement_source(
                previous, list(csv.DictReader(source, delimiter="\t")), approval)
        for field in ("research_destination", "source_ledger", "decision_record"):
            path = (REPO_ROOT / approval[field]).resolve()
            if not path.is_relative_to(REPO_ROOT / "Germanic/docs") or not path.is_file():
                raise ValueError(f"preserved lexical retirement evidence missing: {field}")
        captured = subprocess.check_output(
            ["git", "show", f"HEAD:{CURRENT_CAPTURE.relative_to(REPO_ROOT)}"], cwd=REPO_ROOT)
        if hashlib.sha256(captured).hexdigest() != approval["before"]["capture_sha256"]:
            raise ValueError("lexical retirement predecessor model capture changed")
        before = json.loads(gzip.decompress(captured))["models"]["A"]["active_corpus"]
        record = approval["record"]
        approved_retirements = cascade_baseline.approved_retirement_records(BASELINE_SUMMARY.parent)
        code = (
            "import json,sys;sys.path.insert(0,'tools');"
            "from capr_runtime import layout;"
            "from germanic_models import model_bin_path;"
            "from cascade_baseline import build_baseline;"
            "rt=layout();"
            "print(json.dumps({'A':build_baseline(rt.corpus_tsv,model_bin_path('A'),check_legacy=False),"
            "'B2':build_baseline(rt.corpus_tsv,model_bin_path('B2'),"
            f"retired_nonlegacy=json.loads({json.dumps([*approved_retirements, record])!r}))}}))"
        )
        result = run_in_runner("python3 -c " + shlex.quote(code),
                               capture_output=True, text=True)
        if result.returncode:
            raise ValueError(result.stderr.strip())
        candidate = json.loads(result.stdout)
        identity = ("row_id", "concept", "proto", "proto_norm", "fst_input",
                    "word_stress", "phonological_finality", "counterpart")
        expected_a = {
            row["row_id"]: (*[row[k] for k in identity], "|".join(row["outputs"]))
            for row in before if row["row_id"] != record["row_id"]
        }
        got_a = {row["row_id"]: tuple(row[k] for k in (*identity, "outputs"))
                 for row in candidate["A"]["records"]}
        if len(before) != len(expected_a) + 1 or got_a != expected_a:
            raise ValueError("lexical retirement changes unrelated Model A records")
        cascade_baseline.adopt_retirement_baseline(
            candidate["B2"], BASELINE_SUMMARY.parent, approval)
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        print("BASELINE FAILED: " + str(exc), file=sys.stderr)
        return 1
    print("Approved lexical retirement adopted; every other selected record and legacy protection unchanged.")
    return 0


def main() -> int:
    args = sys.argv[1:]
    if len(args) in {2, 4} and args[1] in {
        "--adopt-context-baseline", "--adopt-cell-baseline", "--adopt-expansion-baseline",
        "--adopt-retirement-baseline",
    }:
        cell_migration = args[1] == "--adopt-cell-baseline"
        expansion = args[1] == "--adopt-expansion-baseline"
        retirement = args[1] == "--adopt-retirement-baseline"
        approval_kind = "retirement" if retirement else "expansion" if expansion else "migration"
        if (expansion or retirement) and len(args) != 4:
            print(f"BASELINE FAILED: lexical {approval_kind} requires an explicit approval", file=sys.stderr)
            return 2
        if len(args) == 4 and (
            not (cell_migration or expansion or retirement) or args[2] != "--approval"
            or not re.fullmatch(
                rf"approved_[a-z0-9_]+_{approval_kind}\.json",
                args[3])
        ):
            print("BASELINE FAILED: invalid explicit approval filename", file=sys.stderr)
            return 2
        approval_path = BASELINE_SUMMARY.with_name(
            args[3] if len(args) == 4 else (
                "approved_cell_migration.json" if cell_migration else "approved_context_migration.json"
            )
        )
        approval = json.loads(approval_path.read_text(encoding="utf-8"))
        if args[0] != approval["adjudication"]:
            print("BASELINE FAILED: command does not name the approved adjudication", file=sys.stderr)
            return 2
        if retirement:
            return adopt_lexical_retirement(approval_path, approval)
        code = (
            "import sys,json;sys.path.insert(0,'tools');"
            "from capr_runtime import layout;"
            "from germanic_models import model_bin_path;"
            "from cascade_baseline import build_baseline;"
            "from oe_pipeline import load_rows,evaluation_input;"
            "from sound_change_order_sensitivity import batch_apply_down;"
            "rt=layout();"
            "rows=load_rows(rt.corpus_tsv);"
            "outputs=batch_apply_down(model_bin_path('A'),[evaluation_input(r) for r in rows]);"
            "print(json.dumps({'A':{r['row_id']: sorted(set(out)) for r,out in zip(rows,outputs)},"
            "'B2':build_baseline(rt.corpus_tsv,model_bin_path('B2'))}))"
        )
        result = run_in_runner("python3 -c " + shlex.quote(code),
                               capture_output=True, text=True)
        if result.returncode:
            print("BASELINE FAILED: " + result.stderr.strip(), file=sys.stderr)
            return 1
        try:
            import gzip
            from sc047_models import CURRENT_CAPTURE

            captured = subprocess.check_output(
                ["git", "show", f"HEAD:{CURRENT_CAPTURE.relative_to(REPO_ROOT)}"], cwd=REPO_ROOT)
            before = json.loads(gzip.decompress(captured))["models"]["A"]["active_corpus"]
            candidate = json.loads(result.stdout)
            check_a_adoption(before, candidate["A"], approval)
            adopter = (
                cascade_baseline.adopt_expansion_baseline if expansion
                else cascade_baseline.adopt_cell_baseline if cell_migration
                else cascade_baseline.adopt_context_baseline
            )
            adopter(
                candidate["B2"], BASELINE_SUMMARY.parent, approval,
            )
        except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
            print("BASELINE FAILED: " + str(exc), file=sys.stderr)
            return 1
        print("Approved lexical expansion adopted; every prior record and legacy protection unchanged."
              if expansion else
              "Approved selected-input/paradigm-cell baseline adopted; archived identities remain protected."
              if cell_migration else
              "Approved context baseline adopted; lexical finals and both legacy protections unchanged.")
        return 0
    if args == ["--next"]:
        try:
            nxt = next_sc()
        except (OSError, ValueError) as exc:
            print(f"QUEUE FAILED: {exc}", file=sys.stderr)
            return 2
        if nxt is None:
            print("no pending active historical change remains in the adjudication programme")
            return 1
        print(nxt)
        print(f"next step: python3 Germanic/tools/adjudicate.py {nxt} --prepare",
              file=sys.stderr)
        return 0
    if args == ["--refresh"]:
        return refresh()
    if args == ["--status"]:
        return status()
    if (len(args) == 3 and args[:2] == ["--refresh", "--mode"]
            and args[2] in {"full", "portable"}):
        return refresh(mode=args[2])
    if (len(args) >= 2 and args[1] == "--preflight"
            and re.fullmatch(r"SC\d{3}", args[0])):
        rest = args[2:]
        as_json = "--json" in rest
        rest = [a for a in rest if a != "--json"]
        operation = "investigate"
        if (len(rest) == 2 and rest[0] == "--for"
                and rest[1] in adjudication_control.OPERATIONS):
            operation = rest[1]
            rest = []
        if rest:
            print(__doc__.strip(), file=sys.stderr)
            return 2
        return adjudication_control.preflight_main(
            args[0], operation, as_json=as_json)
    if (len(args) >= 2 and args[1] == "--run"
            and re.fullmatch(r"SC\d{3}", args[0])):
        import adjudication_run
        sc_id, sub = args[0], args[2:]
        try:
            if sub == ["start"]:
                run = adjudication_run.start(sc_id)
                print(f"run started: {run.root}")
                print(run.report())
                return 0
            if sub == ["status"]:
                print(adjudication_run.load(sc_id).report())
                return 0
            if sub[:1] == ["advance"] and len(sub) >= 2:
                note, stage_evidence, rest = "", None, sub[2:]
                while rest:
                    if rest[:1] == ["--note"] and len(rest) >= 2:
                        note, rest = rest[1], rest[2:]
                    elif rest[:1] == ["--evidence"] and len(rest) >= 2:
                        stage_evidence = json.loads(
                            Path(rest[1]).read_text(encoding="utf-8"))
                        rest = rest[2:]
                    else:
                        print(__doc__.strip(), file=sys.stderr)
                        return 2
                run = adjudication_run.load(sc_id)
                run.complete_stage(sub[1], note=note,
                                   evidence=stage_evidence)
                print(run.report())
                return 0
            if sub[:1] == ["decide"] and len(sub) == 2:
                run = adjudication_run.load(sc_id)
                decision = json.loads(Path(sub[1]).read_text(encoding="utf-8"))
                run.complete_stage("DECIDE", evidence=decision)
                print(run.report())
                return 0
            if sub[:1] == ["begin-propagation"] and len(sub) == 2:
                run = adjudication_run.load(sc_id)
                run.begin_propagation(json.loads(Path(sub[1]).read_text(encoding="utf-8")))
                print(run.report())
                return 0
            if sub[:1] == ["set-reference"] and len(sub) == 3:
                run = adjudication_run.load(sc_id)
                adjudication_run.set_scientific_reference(run, sub[1], sub[2])
                print(run.report())
                return 0
        except adjudication_run.WorkflowError as exc:
            print(f"RUN BLOCKED: {exc}", file=sys.stderr)
            return 1
        print(__doc__.strip(), file=sys.stderr)
        return 2
    if (len(args) != 2
            or args[1] not in ("--prepare", "--check", "--finalize",
                               "--evidence", "--refresh")
            or not re.fullmatch(r"SC\d{3}", args[0])):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    sc_id, mode = args
    if mode == "--prepare":
        return prepare(sc_id)
    if mode == "--evidence":
        return evidence(sc_id)
    if mode == "--finalize":
        return finalize(sc_id)
    if mode == "--refresh":
        return refresh()
    return check(sc_id)


if __name__ == "__main__":
    raise SystemExit(main())
