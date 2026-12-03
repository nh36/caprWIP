"""World's source-critical conclusions and complete-cascade diagnostics."""
import csv
import hashlib
import io
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

import pytest

ROOT = Path(__file__).resolve().parents[2]
ASSAY = ROOT / "Germanic/docs/sound_changes/audits/world-2302-experiments"
BASE = "6b2baf5f88af8a3c7702628bb3376c53c466e2a6"
FOLLOWUP_BASE = "61a0d67ef02a8da681ab21fba741b0ad63ea0a95"
sys.path.insert(0, str(ROOT / "Germanic/tools"))
import adjudicate
from capr_runtime import run_in_runner
from check_bibliography_sanity import parse_entries
from test_lexical_editorial_publication import (
    assert_nightmare_index_delta, assert_final_nasal_index_delta,
    assert_flask_nompl_index_delta, assert_sc083_sc053_index_delta,
    assert_sc086_index_delta, assert_weak_preterite_index_delta,
    without_early_labial_and_shortening_index_deltas,
)


def receipt():
    return json.loads((ASSAY / "evidence.json").read_text())


def base_bytes(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT)


@pytest.fixture
def candidate_worker():
    spec = importlib.util.spec_from_file_location("world_worker", ASSAY / "experiment.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_candidate_batches_preserve_duplicates_changes_and_rejection(candidate_worker):
    worker = candidate_worker
    bins = {"component:First": Path("first.bin"), "component:Second": Path("second.bin")}
    with patch.object(worker, "batch_apply_down", side_effect=[
            [["b"], [], ["b"]], [["c"], ["c"]]]) as batch:
        traces = worker.candidate_traces(bins, ["First", "Second"], ["a", "x", "a"])
    assert batch.call_count == 2
    assert batch.call_args_list[1].args == (Path("second.bin"), ["b", "b"])
    assert traces[0] == traces[2]
    assert traces[0] is not traces[2]
    assert traces[0]["final"] == "c"
    assert [(step["stage"], step["post"]) for step in traces[0]["trace"]] == [
        ("First", "b"), ("Second", "c")]
    assert traces[1]["status"] == "rejected" and traces[1]["final"] is None
    assert traces[1]["trace"] == []
    assert traces[1]["rejection"]["stage"] == "First"
    assert traces[1]["rejection"]["outputs"] == []


def test_candidate_batches_preserve_identity_and_fail_on_ambiguity(candidate_worker):
    worker = candidate_worker
    bins = {"component:First": Path("first.bin")}
    form = worker.oe_pipeline.evaluation_input(
        {"proto_norm": worker.oe_pipeline.normalize_proto("a")})
    with patch.object(worker, "batch_apply_down", return_value=[[form]]):
        trace = worker.candidate_trace(bins, ["First"], "a")
    assert trace["trace"] == [] and trace["final"] == form
    with patch.object(worker, "batch_apply_down", return_value=[["a", "b"]]):
        with pytest.raises(RuntimeError, match="candidate ambiguity: First: a"):
            worker.candidate_trace(bins, ["First"], "a")


def test_candidate_batches_stop_after_all_reject_and_skip_empty_inputs(candidate_worker):
    bins = {"component:First": Path("first.bin")}
    with patch.object(candidate_worker, "batch_apply_down", return_value=[[]]) as batch:
        assert candidate_worker.candidate_traces(bins, ["First"], []) == []
        batch.assert_not_called()
        rejected = candidate_worker.candidate_traces(bins, ["First", "Missing"], ["x"])
        assert rejected[0]["status"] == "rejected"
        assert batch.call_count == 1


def read_tsv(text):
    return list(csv.DictReader(io.StringIO(text), delimiter="\t"))


def test_scientific_sources_and_archives_are_preserved():
    paths = [
        "Germanic/data/entry_context_metadata.tsv",
    ]
    for directory in (
        "Germanic/docs/sound_changes/cascade_baseline",
        "Germanic/docs/sound_changes/audits/sc036-experiments",
    ):
        archived = subprocess.check_output(
            ["git", "ls-tree", "-r", "--name-only", BASE, directory],
            cwd=ROOT, text=True).splitlines()
        paths.extend(path for path in archived if (
            "sc036-experiments/" in path or "_pre_" in path or
            "legacy380" in path or
            (Path(path).name.startswith("approved_") and
             not path.endswith("/approved_input_migrations.tsv"))))
    for path in paths:
        if path.endswith("/oe_equivalence_report.json"):
            continue
        assert (ROOT / path).read_bytes() == base_bytes(path), path
    equivalent = json.loads((ROOT /
        "Germanic/docs/sound_changes/cascade_baseline/oe_equivalence_report.json").read_text())
    assert equivalent["status"] == "equivalent"
    assert equivalent["rows_compared"] == 401


def test_only_authorized_world_fields_changed():
    for path, allowed in (
        ("Germanic/data/germanic-aligned-final.tsv",
         {"NOTE", "PROTOFORM", "DERIVATION_CLASS"}),
        ("Germanic/data/entry_stage_metadata.tsv",
         {"evidence", "protoform_variety", "decision_type"}),
    ):
        old = read_tsv(base_bytes(path).decode())
        new = read_tsv(subprocess.check_output(
            ["git", "show", "ee73f189d2c4af2fab6170f7af066d96611ce749:" + path],
            cwd=ROOT, text=True))
        # Rows 2333/2334 (SC112), 2335 (filth) and 2336 (earthly) are subsequent
        # authorized corpus admissions; the world comparison covers the
        # shared population.
        old_ids = {row.get("ID", row.get("row_id")) for row in old}
        added = {row.get("ID", row.get("row_id")) for row in new} - old_ids
        assert added <= {"2333", "2334", "2335", "2336"}
        new = [row for row in new if row.get("ID", row.get("row_id")) in old_ids]
        assert len(old) == len(new)
        differences = []
        for before, after in zip(old, new):
            changed = {key for key in before if before[key] != after[key]}
            if changed:
                assert changed == allowed
                assert before.get("ID", before.get("row_id")) == "2302"
                differences.append(changed)
        assert len(differences) == 1


def test_full_start_candidates_do_not_reuse_staged_rejection():
    evidence = receipt()
    assert evidence["base_commit"] == BASE
    assert evidence["selected_rows"] == 389
    assert evidence["legacy380_identities"] == 380
    assert evidence["protected_files_unchanged"] >= 169
    assert evidence["identity_composed_incremental_snapshots_agree"]
    assert evidence["source_sha256"] == hashlib.sha256(
        base_bytes("Germanic/fsts/germanic.txt")).hexdigest()
    identity = evidence["models"]["identity"]
    assert [(r["row_id"], r["concept"]) for r in identity["firings"]] == [
        ("2201", "soul"), ("2302", "world")]
    candidates = identity["full_cascade_candidates"]
    assert len({r["input"] for r in candidates}) == 12
    for row in candidates:
        assert row["status"] == "accepted"
        assert row["trace"][0]["stage"] == "EnglishProtoInput"
        if row["input"].endswith("ldiz"):
            assert row["final"] == "wereald"
            assert "PWGmcEarlyIApocope" in {t["stage"] for t in row["trace"]}
            assert "OEInterStressRaising" not in {t["stage"] for t in row["trace"]}
        elif "ra-à" in row["input"]:
            assert row["final"] == "weorauld"
            assert "OECompoundLinkingSyncope" not in {t["stage"] for t in row["trace"]}
        else:
            assert row["final"] == "weorold"
            assert ("PNWGmcFinalLongORaising" in {t["stage"] for t in row["trace"]}) == (
                row["input"].endswith("ō"))


def test_positive_negative_and_hiatus_contexts():
    evidence = receipt()
    inputs = evidence["component_inputs"]
    raising = evidence["component_results"]["OEInterStressRaising"]
    assert raising["ordinary-positive"] == "*w*é*r*u*l*d*u"
    for name in ("right-j", "following-i", "primary-before-l",
                 "plain-before-l-without-u", "grave-before-l-without-u"):
        assert raising[name] == inputs[name]
    syncope = evidence["component_results"]["OECompoundLinkingSyncope"]
    assert syncope["literal-vowel-hiatus"] == inputs["literal-vowel-hiatus"]
    assert syncope["consonantal-linking-control"] == "*w*é*r*t*à*l*d*u"
    wide = evidence["component_results"]["WWide"]
    assert wide["plain-before-l-without-u"] == "*w*é*r*o*l*d*a"
    assert wide["primary-before-l"] == inputs["primary-before-l"]


def test_model_deltas_and_marker_dependency_are_not_adopted():
    models = receipt()["models"]
    for name in ("identity", "strip-after-SC037-before-raising",
                 "factored-rounding-then-raising"):
        assert models[name]["final_differences"] == []
    for name in ("strip-after-input", "strip-before-SC036"):
        assert [(r["row_id"], r["existing"], r["candidate"]) for r in
                models[name]["final_differences"]] == [
                    ("2148", "reġnboga", "reġnofuga")]
    for name in ("rounding-only-same-context", "wide-before-l-diagnostic"):
        assert [(r["row_id"], r["candidate"]) for r in
                models[name]["final_differences"]] == [
                    ("2201", "sāwal"), ("2302", "weorald")]
    assert all(r["legacy380_identity"] for m in models.values()
               for r in m["final_differences"])
    row = adjudicate.load_registry_row("SC036")
    assert (row["verdict"], row["confidence"]) == ("REFORMULATE", "C")


def test_paradigm_rejections_are_explicit_input_coverage_gaps():
    comparisons = receipt()["models"]["identity"]["paradigm_comparisons"]
    assert len(comparisons) == 6
    for name in ("i-stem-long-i-dative-comparison",
                 "i-stem-genitive-comparison",
                 "o-stem-genitive-trimoric-comparison"):
        row = comparisons[name]
        assert row["status"] == "rejected"
        assert row["final"] is None
        assert row["rejection"]["stage"] == "EnglishProtoInput"
    assert comparisons["i-stem-short-i-comparison"]["final"] == "wereald"
    for name in ("o-stem-accusative-comparison",
                 "o-stem-genitive-bimoric-comparison"):
        assert comparisons[name]["final"] == "werealde"


def test_source_evidence_keys_mappings_and_verification_limits():
    claims = read_tsv((ASSAY / "source-evidence.tsv").read_text())
    assert len({r["claim_id"] for r in claims}) == len(claims)
    assert all(None not in r and all(r.values()) for r in claims)
    by_id = {r["claim_id"]: r for r in claims}
    assert by_id["CA244"]["verification"] == "original_page_checked"
    assert by_id["GO2023"]["verification"] == "full_text_read_reflow_images_checked"
    entries = {e.key for e in parse_entries((ROOT / "docs/refs.bib").read_text())}
    assert {r["source"] for r in claims if r["source"] != "CAPR"} <= entries
    intake = ROOT / "docs/references/world_2026-10-26"
    holdings = read_tsv((intake / "holdings.tsv").read_text())
    assert {r["citation_key"] for r in holdings} == {
        "Fulk2010", "Fulk2022", "Britton1996", "Hogg1996",
        "Minkova1996", "Goering2023", "Cermak2005", "Sauer1992"}
    maps = read_tsv((intake / "page_map.tsv").read_text())
    assert {r["printed_page_or_range"] for r in maps
            if r["citation_key"] == "Fulk2010"} == {str(p) for p in range(126, 145)}
    assert {r["printed_page_or_range"] for r in maps
            if r["citation_key"] == "Hogg1996"} == {str(p) for p in range(3, 13)}
    for key, sheet, printed in (
        ("Cermak2005", "1", "unnumbered (blank)"),
        ("Cermak2005", "6", "39"),
        ("Cermak2005", "12", "45"),
        ("Sauer1992", "5", "V"),
        ("Sauer1992", "28", "XXVIII"),
        ("Sauer1992", "29", "1"),
        ("Sauer1992", "118", "90"),
        ("Sauer1992", "384", "356"),
    ):
        assert [r["printed_page_or_range"] for r in maps
                if r["citation_key"] == key and r["pdf_sheet"] == sheet] == [printed]


def reassessment():
    return json.loads((ASSAY / "reassessment.json").read_text())


def inherited_candidate(model):
    return next(row for row in model["full_cascade_candidates"]
                if row["input"] == "*wír-àldiz")


def test_followup_preserves_production_and_prior_receipts():
    paths = [
        "Germanic/data/entry_context_metadata.tsv",
        "Germanic/docs/sound_changes/audits/world-2302-closeout.md",
        "Germanic/docs/sound_changes/audits/world-2302-experiments/evidence.json",
    ]
    for path in paths:
        old = subprocess.check_output(
            ["git", "show", f"{FOLLOWUP_BASE}:{path}"], cwd=ROOT)
        assert (ROOT / path).read_bytes() == old, path
    evidence = reassessment()
    assert evidence["base_commit"] == FOLLOWUP_BASE
    assert evidence["selected_rows"] == 389
    assert evidence["legacy380_identities"] == 380
    assert evidence["protected_files_unchanged"] >= 172
    assert evidence["identity_incremental_all_snapshots_agree"]
    assert evidence["prior_receipt_sha256"] == hashlib.sha256(
        (ASSAY / "evidence.json").read_bytes()).hexdigest()
    assert evidence["corpus_sha256"] == hashlib.sha256(
        subprocess.check_output([
            "git", "show",
            f"{FOLLOWUP_BASE}:Germanic/data/germanic-aligned-final.tsv"],
            cwd=ROOT)).hexdigest()
    assert set(evidence["families"]) == set("ABCDEF")
    assert len(evidence["component_inputs"]) == 23
    for model in evidence["models"].values():
        assert len(model["full_cascade_candidates"]) == 18
        assert len(model["paradigm_comparisons"]) == 6
        for raw in ("*wír-aldį", "*wír-àldį"):
            candidate = next(r for r in model["full_cascade_candidates"]
                             if r["input"] == raw)
            assert candidate["status"] == "rejected"
            assert candidate["rejection"]["stage"] == "EnglishProtoInput"
    reader_path = "Germanic/docs/sound_changes/reader_facing/036-inter-stress-raising.md"
    reader = subprocess.check_output(
        ["git", "show", "ee73f189d2c4af2fab6170f7af066d96611ce749:" + reader_path],
        cwd=ROOT, text=True)
    before = subprocess.check_output(
        ["git", "show", f"{FOLLOWUP_BASE}:{reader_path}"], cwd=ROOT, text=True)
    assert reader.split("### The distinct history of soul", 1)[1].split(
        "\n\nThe separate temporary branch", 1)[0].strip() == (
        before.split("### The distinct history of soul", 1)[1].split(
            "\n\n## SC036", 1)[0].strip())
    adopted = (ROOT / reader_path).read_text()
    for author in ("Ringe", "Taylor", "Campbell", "Luick", "Fulk"):
        assert author in adopted
    assert "The former continuous medial-raising proxy is retired." in adopted


def test_inherited_success_is_not_evidence_for_necessary_analogy():
    models = reassessment()["models"]
    identity = inherited_candidate(models["identity"])
    assert identity["status"] == "accepted"
    assert identity["final"] == "wereald"
    for name in ("C-early-high", "C-postfront-high", "C-supplement-high",
                 "D-rounded-then-high", "D-high-u-only-back"):
        row = inherited_candidate(models[name])
        assert row["final"] == "weorold"
        stages = {step["stage"]: step for step in row["trace"]}
        assert stages["PWGmcEarlyIApocope"]["post"] == "*w*í*r*à*l*d*z"
        assert "OEInterStressRaising" not in stages
        assert "OEBreaking" not in stages
        back = "WBackU" if name == "D-high-u-only-back" else "OEBackMutation"
        assert stages[back]["post"] == "*w*éo*r*u*l*d"
    trace = inherited_candidate(models["C-postfront-high"])["trace"]
    stages = {row["stage"]: row for row in trace}
    assert stages["EAFBrighteningUnstressed"]["post"] == "*w*é*r*æ*l*d"
    assert stages["WToU"]["pre"] == "*w*é*r*æ*l*d"
    assert stages["WToU"]["post"] == "*w*é*r*u*l*d"
    assert inherited_candidate(models["C-after-breaking"])["final"] == "wereald"
    assert models["C-supplement-high"]["final_differences"] == []


def test_rounded_failure_is_later_lowering_not_an_impossible_o_stage():
    models = reassessment()["models"]
    rounded = inherited_candidate(models["D-rounded-only"])
    assert rounded["final"] == "weorald"
    steps = {row["stage"]: row for row in rounded["trace"]}
    assert steps["WToO"]["post"] == "*w*é*r*o*l*d"
    assert steps["OEBackMutation"]["post"] == "*w*éo*r*o*l*d"
    assert steps["OEFinalUnstressedOLowering"]["post"] == "*w*éo*r*a*l*d"
    assert inherited_candidate(models["D-no-final-lowering"])["final"] == "weorold"
    assert inherited_candidate(models["D-rounded-u-only-back"])["final"] == "werald"
    assert inherited_candidate(models["D-high-before-u-only"])["final"] == "weorald"
    assert inherited_candidate(models["D-existing-raising-earlier"])["final"] == "weorald"


def test_back_mutation_shared_contexts_are_measured_not_silently_corrected():
    evidence = reassessment()
    controls = evidence["component_results"]
    inputs = evidence["component_inputs"]
    for probe, expected in (
        ("back-mutation-with-o", "*w*éo*r*o*l*d"),
        ("back-mutation-plain-e-o", "*w*eo*r*o*l*d"),
        ("back-mutation-with-a", "*w*éo*r*a*l*d"),
    ):
        assert controls["OEBackMutation"][probe] == expected
        assert controls["WBackU"][probe] == inputs[probe]
    for component in ("OEBackMutation", "WBackU"):
        assert controls[component]["back-mutation-with-u"] == "*w*éo*r*u*l*d"
        assert controls[component]["back-mutation-fronted-a-o"] == "*w*ea*r*o*l*d"
        probe = "back-mutation-dental-control"
        assert controls[component][probe] == inputs[probe]
    assert evidence["models"]["back-u-only-control"]["final_differences"] == []


def test_broader_candidate_has_controls_but_no_proven_prosodic_domain():
    evidence = reassessment()
    controls = evidence["component_results"]
    inputs = evidence["component_inputs"]
    for probe in ("right-j", "primary-before-l", "strong-accent-before-l",
                  "primary-fronted-before-l", "weak-l-without-cluster",
                  "toward-shaped-weak"):
        assert controls["WToU"][probe] == inputs[probe]
    assert controls["WToU"]["weak-noncompound-shaped"] == "*s*é*t*u*l*d"
    for probe in ("twofold-shaped-weak", "twofold-shaped-grave"):
        assert controls["WToU"][probe] == "*t*w*í*f*u*l*d"
    assert controls["OEInterStressRaising"]["fronted-world-final"] == (
        inputs["fronted-world-final"])
    assert controls["WToU"]["fronted-world-final"] == "*w*é*r*u*l*d"
    assert controls["OECompoundLinkingSyncope"]["literal-vowel-hiatus"] == (
        inputs["literal-vowel-hiatus"])


@pytest.mark.parametrize("name,expected", [
    ("identity", []),
    ("C-early-high", [("2201", "sāwel")]),
    ("C-postfront-high", [("2201", "sāwel")]),
    ("C-supplement-high", []),
    ("C-after-breaking", [("2201", "sāwel"), ("2302", "wereald")]),
    ("D-rounded-only", [("2201", "sāwel"), ("2302", "weorald")]),
    ("D-rounded-then-high", [("2201", "sāwel")]),
    ("D-high-before-u-only", [("2201", "sāwel")]),
    ("D-existing-raising-earlier", [("2201", "sāwel"), ("2327", "wundode")]),
    ("D-no-final-lowering", [
        ("2127", "mōnoþ"), ("2201", "sāwel"), ("2310", "macoþ"),
        ("2312", "boroþ"), ("2314", "leornoþ"), ("2316", "liccoþ"),
        ("2318", "sċēawoþ")]),
    ("back-u-only-control", []),
    ("D-rounded-u-only-back", [("2201", "sāwel"), ("2302", "werald")]),
    ("D-high-u-only-back", [("2201", "sāwel")]),
    ("F-global-strip-control", [("2148", "reġnofuga")]),
])
def test_every_reassessment_selected_final_delta_is_explicit(name, expected):
    models = reassessment()["models"]
    differences = models[name]["final_differences"]
    assert [(row["row_id"], row["candidate"]) for row in differences] == expected
    assert all(row["legacy380_identity"] == (row["row_id"] != "2327")
               for row in differences)
    assert all(stage["stage"] in models[name]["order"]
               for stage in models[name]["intermediate_differences"])


@pytest.mark.runtime
def test_current_migration_repeats_adopted_semantics_and_protected_outputs(
        tmp_path, isolated_definitions):
    result = run_in_runner(
        isolated_definitions + "python3 docs/sound_changes/audits/world-2302-experiments/experiment.py"
        " --migration",
        text=True, capture_output=True, check=True, timeout=1800)
    current = json.loads(result.stdout)
    (tmp_path / "world-migration-current.json").write_text(result.stdout)
    observed = json.loads((ASSAY / "migration.json").read_text())
    expected = dict(observed["component_results"]["MCombined"])
    for name in ("twofold-shaped-grave", "grave-before-l-without-u"):
        assert expected[name] == observed["component_inputs"][name]
        expected[name] = expected[name].replace("*à", "*u")
    assert current["notation_transport"] == {
        "MWeakA": {"from": "{*a}", "to": "[{*a}|{*à}]"}}
    assert current["component_results"]["OEInterStressRaising"] == expected
    assert current["component_results"]["MCombined"] == expected
    assert current["selected_rows"] == 401
    assert current["legacy380_identities"] == 380
    for name, model in current["models"].items():
        # WBackU retains the historical, unrestricted SC059 counterfactual.
        differences = ([{
            "row_id": "2148", "concept": "rainbow", "existing": "reġnboga",
            "candidate": "reġneafoga", "target": "reġnboga",
            "legacy380_identity": True,
        }] if name == "A-light-combined-strict-back" else [])
        assert model["final_differences"] == differences
        assert inherited_candidate(model)["final"] == "weorold"
        assert model["focal_traces"]["2201"][-1]["post"] == "sāwle"
        assert model["focal_traces"]["2148"][-1]["post"] == (
            "reġneafoga" if differences else "reġnboga")
    assert current["protected_files_unchanged"] >= 172
    assert current["identity_incremental_all_snapshots_agree"]


def test_migration_receipt_preserves_predecessors_and_compares_both_placements():
    evidence = json.loads((ASSAY / "migration.json").read_text())
    base = evidence["base_commit"]
    assert base == "5665e3038dab311a4803e64b0f517b03b4806b4d"
    for field, path in (
        ("source_sha256", "Germanic/fsts/germanic.txt"),
        ("corpus_sha256", "Germanic/data/germanic-aligned-final.tsv"),
        ("prior_receipt_sha256", str((ASSAY / "evidence.json").relative_to(ROOT))),
        ("prior_reassessment_sha256",
         str((ASSAY / "reassessment.json").relative_to(ROOT))),
    ):
        assert evidence[field] == hashlib.sha256(
            subprocess.check_output(["git", "show", f"{base}:{path}"],
                                    cwd=ROOT)).hexdigest()
    assert evidence["selected_rows"] == 389
    assert evidence["legacy380_identities"] == 380
    assert len(evidence["models"]) == 6
    for name, model in evidence["models"].items():
        assert model["final_differences"] == []
        assert model["paradigm_comparisons"] == {}
        assert inherited_candidate(model)["final"] == (
            "wereald" if name == "identity" else "weorold")
    a = inherited_candidate(evidence["models"]["A-light-combined"])
    b = inherited_candidate(evidence["models"]["B-light-supplement"])
    assert "EAFBrighteningUnstressed" not in {step["stage"] for step in a["trace"]}
    assert "EAFBrighteningUnstressed" in {step["stage"] for step in b["trace"]}
    assert inherited_candidate(
        evidence["models"]["A-light-combined-strict-back"])["final"] == "weorold"
    stages = {step["stage"]: step for step in a["trace"]}
    assert stages["PWGmcEarlyIApocope"]["post"] == "*w*í*r*à*l*d*z"
    assert stages["OEStripSecondaryStress"]["post"] == "*w*é*r*a*l*d"
    assert stages["MCombined"]["post"] == "*w*é*r*u*l*d"
    assert stages["OEBackMutation"]["post"] == "*w*éo*r*u*l*d"
    assert stages["OEMedUnstressedULowering"]["post"] == "*w*éo*r*o*l*d"
    assert "OEHighVowelApocope" not in stages
    assert "OEBreaking" not in stages


def test_bounded_weak_domain_has_actual_positive_and_negative_controls():
    evidence = json.loads((ASSAY / "migration.json").read_text())
    controls, inputs = evidence["component_results"], evidence["component_inputs"]
    for probe in ("onefold-secondary-before-strip", "onefold-weak-after-strip",
                  "heavy-initial-cluster", "initial-weak-vowel", "primary-medial",
                  "right-j", "literal-vowel-hiatus"):
        assert controls["MWeakA"][probe] == inputs[probe]
    assert controls["MWeakA"]["world-after-strip"] == "*w*é*r*u*l*d"
    assert controls["MWeakA"]["twofold-light"] == "*t*w*í*f*u*l*d"
    assert controls["MWideA"]["onefold-weak-after-strip"] == "*ā*n*f*u*l*d"
    assert controls["MProxy"]["world-after-strip"] == inputs["world-after-strip"]
    assert controls["MCombined"]["world-after-strip"] == "*w*é*r*u*l*d"


def test_current_order_and_class_do_not_claim_to_derive_compound_junction():
    import oe_pipeline
    order = [stage.foma_identifier for stage in oe_pipeline.stages()]
    assert order.index("OECompoundLinkingSyncope") < order.index("OEStripSecondaryStress")
    assert order.index("OEStripSecondaryStress") + 1 == order.index("OEInterStressRaising")
    assert order.index("OEInterStressRaising") < order.index("EAFBrighteningUnstressed")
    assert order.index("OEInterStressRaising") < order.index("OEBackMutation")
    rows = read_tsv((ROOT / "Germanic/data/germanic-aligned-final.tsv").read_text())
    row = next(r for r in rows if r["ID"] == "2302")
    assert (row["PROTO"], row["PROTOFORM"], row["COUNTERPART"],
            row["DERIVATION_CLASS"]) == (
                "*wíra-àldiz", "*wír-àldiz", "weorold", "regular")
    assert "pre-encoded, not derived" in row["NOTE"]
    stages = read_tsv((ROOT / "Germanic/data/entry_stage_metadata.tsv").read_text())
    stage = next(r for r in stages if r["row_id"] == "2302")
    assert stage["protoform_stage"] == "pgmc"
    assert stage["protoform_variety"] == ""


def test_exact_input_only_baseline_adoption_and_all_finals_are_preserved():
    import cascade_baseline
    directory = ROOT / "Germanic/docs/sound_changes/cascade_baseline"
    previous = cascade_baseline.read_baseline(
        directory / "cascade_baseline_outputs_pre_sc036_world.tsv",
        directory / "cascade_baseline_summary_pre_sc036_world.json")
    current = cascade_baseline.read_baseline(
        # The post-world baseline is frozen by the SC065 expansion archive;
        # the live baseline adds only row 2335 (filth) with its own receipt.
        directory / "cascade_baseline_outputs_pre_sc065_expansion.tsv",
        directory / "cascade_baseline_summary_pre_sc065_expansion.json")
    approval = json.loads((directory / "approved_world_input_migration.json").read_text())
    cascade_baseline.validate_cell_transition(previous, current, approval)
    old = {row["row_id"]: row for row in previous["records"]}
    new = {row["row_id"]: row for row in current["records"]}
    assert {key for key in old if old[key] != new[key]} == {"2302"}
    for identifier in old:
        for field in ("outputs", "counterpart", "accepted", "match", "output_count",
                      "word_stress", "phonological_finality"):
            assert old[identifier][field] == new[identifier][field]


def test_index_approval_changes_only_exact_world_input_and_variety_provenance():
    path = "Germanic/docs/book/index_semantic_fingerprint_allowlist.tsv"
    previous = read_tsv(subprocess.check_output([
        "git", "show", "5665e3038dab311a4803e64b0f517b03b4806b4d:" + path],
        cwd=ROOT, text=True))
    current = read_tsv((ROOT / path).read_text())
    assert all(row in current for row in previous)
    added = [row for row in current if row not in previous]
    consolidation = [row for row in added
                     if row["note"].startswith("SC065 syncope consolidation:")]
    assert len(consolidation) == 10
    added = [row for row in added if row not in consolidation]
    earthly = [row for row in added if row["source_ref"] == "earthly — OE eorþcunde"]
    assert len(earthly) == 4
    added = [row for row in added if row not in earthly]
    # The independent rainbow publication test pins these eight exact additions.
    rainbow_refs = {
        "rainbow — OE reġnboga",
        "Germanic/docs/lexeme_reports/model_entries/2148-rainbow-reġnboga.model.md",
    }
    rainbow = [row for row in added if row["source_ref"] in rainbow_refs]
    assert len(rainbow) == 8
    added = [row for row in added if row not in rainbow]
    # The SC065 adjudication and the filth publication closeout (row 2335)
    # pin their own rows: 3 under the volume heading ref, 8 under the model
    # path, 2 explicit section-20 cognate tags (os/ohg).
    filth_refs = {
        "filth — OE fȳlþ",
        "Germanic/docs/lexeme_reports/model_entries/2335-filth-fȳlþ.model.md",
    }
    filth = [row for row in added if row["source_ref"] in filth_refs
             or (row["source_ref"].endswith("reader_facing_local_section_20.md")
                 and (row["language"], row["form"]) in {("os", "fulitha"),
                                                        ("ohg", "fülida")})]
    assert len(filth) == 13
    added = [row for row in added if row not in filth]
    four_cell_refs = (
        "find — OE ", "hammer — OE ", "soul — OE ", "west — OE ",
        "Germanic/docs/lexeme_reports/model_entries/2011-",
        "Germanic/docs/lexeme_reports/model_entries/2053-",
        "Germanic/docs/lexeme_reports/model_entries/2201-",
        "Germanic/docs/lexeme_reports/model_entries/2282-",
    )
    four_cells = [row for row in added if row["source_ref"].startswith(four_cell_refs)]
    assert len(four_cells) == 70
    assert sum(row["action"] == "add" for row in four_cells) == 47
    assert sum(row["action"] == "remove" for row in four_cells) == 23
    added = [row for row in added if row not in four_cells]
    sc037_hock_keys = {
        ("oe", "heonan", "comparison_form"),
        ("oe", "neoðan", "comparison_form"),
        ("pgmc", "đura-warđaz", "source_protoform"),
        ("goth", "daura-wards", "comparison_form"),
        ("oe", "duru", "comparison_form"),
        ("pgmc", "durō-", "source_protoform"),
        ("oe", "duruweard", "comparison_form"),
        ("oe", "reġnboga", "evidence_form"),
        ("oe", "eorþcunde", "evidence_form"),
        ("oe", "Sigfrið", "comparison_form"),
        ("oe", "Hyglāc", "comparison_form"),
        ("oe", "seleweard", "comparison_form"),
        ("pgmc", "sali-warđaz", "source_protoform"),
        ("pgmc", "sali-warđuz", "source_protoform"),
        ("on", "sal-vǫrðr", "comparison_form"),
    }
    sc037_hock = [row for row in added if
                  row["source_ref"] == "Germanic/docs/sound_changes/reader_facing/"
                  "reader_facing_local_section_20.md" and
                  (row["language"], row["form"], row["form_role"]) in sc037_hock_keys]
    assert len(sc037_hock) == 15
    assert {(row["language"], row["form"], row["form_role"])
            for row in sc037_hock} == sc037_hock_keys
    assert all(row["action"] == "add" and row["source_scope"] == "explicit_tag"
               and not row["variety"] for row in sc037_hock)
    added = [row for row in added if row not in sc037_hock]
    intervention_keys = {
        ("preoe", "ūtumist", "source_protoform"),
        ("preoe", "ȳtymist", "source_protoform"),
        ("oe", "ȳtmest", "evidence_form"),
        ("preoe", "skuldihātijā", "source_protoform"),
        ("preoe", "sċyldihǣtjā", "source_protoform"),
        ("oe", "sċyldhǣta", "comparison_form"),
        ("pgmc", "wiđuwōn", "source_protoform"),
        ("oe", "widuwe", "comparison_form"),
        ("oe", "wuduwe", "evidence_form"),
        ("preoe", "gaduling", "source_protoform"),
        ("oe", "gædeling", "evidence_form"),
    }
    intervention = [row for row in added if
                    row["source_ref"] == "Germanic/docs/sound_changes/reader_facing/"
                    "reader_facing_local_section_20.md" and
                    (row["language"], row["form"], row["form_role"]) in intervention_keys]
    assert len(intervention) == 11
    assert {(row["language"], row["form"], row["form_role"])
            for row in intervention} == intervention_keys
    assert all(row["action"] == "add" and row["source_scope"] == "explicit_tag"
               and not row["variety"] for row in intervention)
    added = [row for row in added if row not in intervention]
    fee = [row for row in added if row["source_ref"] in {
        "fee — OE feoh", "Germanic/docs/lexeme_reports/model_entries/2006-fee-feoh.model.md"}]
    assert len(fee) == 8
    assert sum(row["action"] == "add" for row in fee) == 7
    assert sum(row["action"] == "remove" for row in fee) == 1
    added = [row for row in added if row not in fee]
    published_hvd = read_tsv(subprocess.check_output([
        "git", "show", "e16ac243382280b0c7ffc50335d6cc1f28051b3e:" + path],
        cwd=ROOT, text=True))
    hvd = [row for row in published_hvd if row["note"].startswith(
        ("SC063 lexical coverage:", "SC063 closeout:"))]
    assert len(hvd) == 22
    assert all(row in added for row in hvd)
    added = [row for row in added if row not in hvd]
    livestock = "Germanic/docs/lexeme_reports/model_entries/2338-livestock-nīetenu.model.md"
    dart = "Germanic/docs/lexeme_reports/model_entries/2339-dart-sċytel.model.md"
    finish_keys = {
        ("oe", "", form, role, "explicit_tag", reference)
        for reference, forms in (
            (livestock, (("nietenu", "comparison_form"), ("nytenu", "comparison_form"),
                         ("nētenu", "comparison_form"), ("nīetenu", "target_form"))),
            (dart, (("scytel", "comparison_form"), ("scytil", "comparison_form"),
                    ("sċytel", "target_form"))),
        )
        for form, role in forms
    } | {
        ("pgmc", "", form, role, "explicit_tag", reference)
        for reference, forms in (
            (livestock, (("nautīnō", "source_protoform"), ("náutīnō", "selected_input"))),
            (dart, (("skutilaz", "source_protoform"), ("skútilaz", "selected_input"))),
        )
        for form, role in forms
    } | {
        ("oe", "", "nīetenu", "target_form", "lexical_heading", "livestock — OE nīetenu"),
        ("oe", "", "sċytel", "target_form", "lexical_heading", "dart — OE sċytel"),
    } | {
        ("pgmc", "", form, role, scope, reference)
        for reference, citation, selected in (
            ("livestock — OE nīetenu", "*nautīną", "*náutīnō"),
            ("dart — OE sċytel", "*skutilaz", "*skútilaz"),
        )
        for form, role, scope in (
            (citation, "source_protoform", "lexical_proto"),
            (selected, "source_protoform", "lexical_protoform"),
            (selected, "selected_input", "trace_proto_input"),
        )
    }
    finish = [row for row in added if row["note"].startswith("SC063 coverage finish:")]
    assert len(finish) == len(finish_keys) == 19
    assert {(row["language"], row.get("variety", ""), row["form"], row["form_role"],
             row["source_scope"], row["source_ref"]) for row in finish} == finish_keys
    assert all(row["action"] == "add" for row in finish)
    added = [row for row in added if row not in finish]
    little = [row for row in added if row["source_ref"] ==
              "Germanic/docs/lexeme_reports/model_entries/2337-little-lȳtelu.model.md"]
    assert len(little) == 2
    assert {row["form"] for row in little} == {"hlūtor", "lūtan"}
    assert all(row["action"] == "add" and row["language"] == "oe"
               and row["form_role"] == "comparison_form"
               and row["source_scope"] == "override" and not row["variety"]
               for row in little)
    added = [row for row in added if row not in little]
    nightmare = [row for row in added if row["source_ref"].startswith("nightmare — OE ")
                 or "2141-nightmare-mare.model.md" in row["source_ref"]]
    assert_nightmare_index_delta(nightmare)
    added = [row for row in added if row not in nightmare]
    final_nasal = [row for row in added if row["note"].startswith("Final nasal candidate:")]
    assert_final_nasal_index_delta(final_nasal)
    added = [row for row in added if row not in final_nasal]
    flask = [row for row in added if row["note"].startswith("Flask nominative-plural adoption:")]
    assert_flask_nompl_index_delta(flask)
    added = [row for row in added if row not in flask]
    added = [row for row in added if not row["note"].startswith("SC047 model adoption:")]
    medial = [row for row in added if row["note"].startswith("SC083/SC053 lexical publication:")]
    assert_sc083_sc053_index_delta(medial)
    added = [row for row in added if row not in medial]
    west_saxon = [row for row in added if row["note"].startswith("SC086 West Saxon integration:")]
    assert_sc086_index_delta(west_saxon)
    added = [row for row in added if row not in west_saxon]
    preterites = [row for row in added if row["note"].startswith("SC001 weak preterite:")]
    assert_weak_preterite_index_delta(preterites)
    added = [row for row in added if row not in preterites]
    added = without_early_labial_and_shortening_index_deltas(added)
    assert len(added) == 8
    expected = {
        ("selected_input", "explicit_tag", "*wír-àld"),
        ("selected_input", "explicit_tag", "wír-àld"),
        ("source_protoform", "lexical_protoform", "*wír-àld"),
        ("selected_input", "trace_proto_input", "*wíràld"),
    }
    for action, suffix, variety in (("add", "iz", ""), ("remove", "u", "transponent")):
        rows = [row for row in added if row["action"] == action]
        assert {(r["form_role"], r["source_scope"], r["form"]) for r in rows} == {
            (role, scope, stem + suffix) for role, scope, stem in expected}
        assert all(r["language"] == "pgmc" and (r.get("variety") or "") == variety
                   and ("2302-world-" in r["source_ref"] or
                        r["source_ref"] == "world — OE weorold") for r in rows)
