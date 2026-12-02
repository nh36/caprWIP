"""Reproduce the two-model gemination assays in the isolated backend."""
import csv
import gzip
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = "ddd27c083f4e299aa69ab441486bd4e0f40889b7"


def worker(source, definitions, probes, capture):
    sys.path.insert(0, "/usr/app/tools")
    from anglo_frisian_experiments import compile_isolated
    from oe_pipeline import parse_stages
    from sc047_models import model_orders, trace

    orders = model_orders([s.foma_identifier for s in parse_stages(source)])
    base = json.loads(gzip.decompress(capture.read_bytes()))["models"]
    with probes.open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    full = {row["id"]: row["input"] for row in rows if row["entry"] == "full"}
    local = {row["id"]: row["input"] for row in rows if row["entry"] == "local"}
    recipe = {"definitions": definitions.read_text(), "component_checks": [
        {"component": name} for name in set(orders["A"]) |
        {"GwAny", "GwVelar", "GwStop", "GwLongTail", "GwLossU", "GwEdgeU", "GwStopLoss", "GwProto"}
    ]}
    variants = {
        "native-baseline": [],
        "baseline": [],
        "broad": [("PWGmcJGemination", "GwAny")],
        "velar": [("PWGmcJGemination", "GwVelar")],
        "stop": [("PWGmcJGemination", "GwStop")],
        "stop-and-long-tail-fricative": [("PWGmcJGemination", "GwStop GwLongTail")],
        "u-loss-then-velar": [("PWGmcJGemination", "GwLossU GwVelar")],
        "u-loss-then-stop": [("PWGmcJGemination", "GwLossU GwStop")],
        "velar-then-u-loss": [("PWGmcJGemination", "GwVelar GwLossU")],
        "pre-apocope-velar": [("PWGmcFinalBareALoss", "GwVelar")],
        "edge-vocalization": [("PWGmcJGemination", "GwEdgeU GwVelar")],
        "early-edge-vocalization": [
            ("FON", "GwEdgeU"), ("PWGmcJGemination", "GwVelar")],
        "post-j-velar": [("PWGmcSyllabicJ", "GwVelar")],
        "stop-and-late-stop-loss": [
            ("PWGmcJGemination", "GwStop"), ("OEPostVelarWLoss", "GwStopLoss")],
        "stop-and-pre-palatal-stop-loss": [
            ("PWGmcJGemination", "GwStop"), ("OEVelarPalatalization", "GwStopLoss")],
    }
    for model, canonical in orders.items():
        assert canonical == base[model]["order"]
        assert all(anchor in canonical for edits in variants.values() for anchor, _ in edits)
    report = {}
    with tempfile.TemporaryDirectory(prefix="capr_gw_") as temporary:
        work = Path(temporary)
        text = source.read_text(encoding="utf-8")
        # Compose the candidate paths over finite inputs, not the unrelated
        # whole-language roots and exports. Keep every stage definition intact.
        components = work / "component-source.foma"
        start = text.index("# Canonical Old English composition:")
        late = text.index("define OEWsIoMerger [", start)
        end = text.index("define OldEnglishRules ", late)
        components.write_text(text[:start] + text[late:end], encoding="utf-8")
        paths = compile_isolated(components, recipe, [], work, components_only=True)
        for model, canonical in orders.items():
            selected = {
                row["row_id"]: row for row in base[model]["active_corpus"]
            }
            inputs = {**full, **{key: row["fst_input"] for key, row in selected.items()}}
            results = {}
            for label, edits in variants.items():
                stages = canonical.copy()
                if label != "native-baseline":
                    stages[stages.index("SC047ProtoInput")] = "GwProto"
                for anchor, insert in edits:
                    index = stages.index(anchor)
                    stages[index:index] = insert.split()
                ends, paths_changed = trace(stages, paths, inputs)
                for changes in paths_changed.values():
                    if changes and changes[0][0] == "GwProto":
                        changes[0][0] = "SC047ProtoInput"
                deltas = {
                    key: {"outputs": ends[key], "trace": paths_changed[key],
                          "baseline_outputs": row["outputs"], "baseline_trace": row["trace"]}
                    for key, row in selected.items()
                    if (ends[key], paths_changed[key]) != (row["outputs"], row["trace"])
                }
                if label in ("native-baseline", "baseline"):
                    assert not deltas, (model, deltas)
                local_start = stages.index("PWGmcJGemination")
                if model == "B2":
                    local_start = min(local_start, stages.index("OEHeavySyllableNasalApocope"))
                for anchor, insert in edits:
                    if anchor == "PWGmcJGemination":
                        local_start = min(local_start, stages.index(insert.split()[0]))
                local_ends, local_trace = trace(stages[local_start:], paths, local)
                results[label] = {
                    "order": stages, "selected_checked": len(selected), "selected_deltas": deltas,
                    "full": {key: [ends[key], paths_changed[key]] for key in full},
                    "local_first_stage": stages[local_start],
                    "local": {key: [local_ends[key], local_trace[key]] for key in local},
                }
                omitted = [name for _, insert in edits for name in insert.split()
                           if name not in stages[local_start:]]
                if omitted:
                    results[label]["omitted_from_local"] = omitted
            report[model] = results
    print(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2))


def main(experiment_id, output):
    root = HERE.parents[4]
    sys.path.insert(0, str(root / "Germanic/tools"))
    from adjudication_control import run_logged
    from experiment_snapshot import create_snapshot

    source = root / "Germanic/fsts/germanic.txt"
    capture = root / "Germanic/docs/models/sc047/captures/sc047-current.json.gz"
    for path in (source, capture):
        baseline = subprocess.check_output(
            ["git", "show", f"{BASE}:{path.relative_to(root)}"], cwd=root)
        assert baseline == path.read_bytes(), path
    snapshot = create_snapshot(
        experiment_id, "Compare pre-w gemination, early loss, edge vocalization and j-ordering.",
        {"source": source, "rules": HERE / "hypotheses.foma", "probes": HERE / "probes.tsv",
         "capture": capture, "runner": Path(__file__)},
        variants={"rules": (HERE / "hypotheses.foma").read_text()},
    )
    directory = snapshot.stage_in_container()
    targets = [directory + "/" + snapshot.input_path(name).name
               for name in ("runner", "source", "rules", "probes", "capture")]
    result = run_logged(
        ["docker", "compose", "exec", "-T", "backend", "python3", targets[0],
         "--worker", *targets[1:]], cwd=root, label=experiment_id,
        log_dir=output, timeout=3600,
    )
    print(result["returncode"], result["receipt_path"])
    raise SystemExit(result["returncode"])


if __name__ == "__main__":
    if sys.argv[1] == "--worker":
        worker(*[Path(name) for name in sys.argv[2:]])
    else:
        main(sys.argv[1], Path(sys.argv[2]).resolve())
