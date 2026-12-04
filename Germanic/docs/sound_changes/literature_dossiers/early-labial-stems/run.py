"""Compare the existing early labial routes to a complete-cell integration."""
import csv
import gzip
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = "bc1f81b83513805dc021af43e988f44048488f58"
STAGES = ["LabFinalW", "LabOpenLoss", "LabJoin"]


def worker(source, capture, definitions, probes):
    sys.path.insert(0, "/usr/app/tools")
    from anglo_frisian_experiments import compile_isolated
    from oe_pipeline import parse_stages
    from sc047_models import CITATION_CONTEXT, model_orders, trace

    orders = model_orders([s.foma_identifier for s in parse_stages(source)])
    base = json.loads(gzip.decompress(capture.read_bytes()))["models"]
    with probes.open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file, delimiter="\t"))
    full = {row["id"]: CITATION_CONTEXT.encode(row["input"]) for row in rows}
    checks = sorted(set(orders["A"]) | set(STAGES))
    recipe = {"definitions": definitions.read_text(encoding="utf-8"),
              "component_checks": [{"component": name} for name in checks]}
    results = {}
    with tempfile.TemporaryDirectory(prefix="capr-labial-integration-") as directory:
        work = Path(directory)
        text = source.read_text(encoding="utf-8")
        start = text.index("# Canonical Old English composition:")
        tail = text.index("define OEWsIoMerger [", start)
        end = text.index("define OldEnglishRules ", tail)
        components = work / "component-source.foma"
        components.write_text(text[:start] + text[tail:end], encoding="utf-8")
        paths = compile_isolated(components, recipe, [], work, components_only=True)
        for model, canonical in orders.items():
            assert canonical == base[model]["order"]
            selected = {row["row_id"]: row for row in base[model]["active_corpus"]}
            inputs = full | {key: row["fst_input"] for key, row in selected.items()}
            results[model] = {}
            for label, extra in (("current", []), ("integration", STAGES)):
                stages = canonical.copy()
                position = stages.index("FW") + 1
                stages[position:position] = extra
                outputs, changes = trace(stages, paths, inputs)
                delta = {
                    key: [row["outputs"], outputs[key], row["trace"], changes[key]]
                    for key, row in selected.items()
                    if (outputs[key], changes[key]) != (row["outputs"], row["trace"])
                }
                if label == "current":
                    assert not delta, (model, delta)
                results[model][label] = {
                    "selected_checked": len(selected), "selected_deltas": delta,
                    "probes": {key: [outputs[key], changes[key]] for key in full},
                }
    print(json.dumps(results, ensure_ascii=False, sort_keys=True))


def main(experiment_id, log_dir):
    root = HERE.parents[4]
    sys.path.insert(0, str(root / "Germanic/tools"))
    from adjudication_control import run_logged
    from experiment_snapshot import create_snapshot

    source = root / "Germanic/fsts/germanic.txt"
    capture = root / "Germanic/docs/models/sc047/captures/sc047-current.json.gz"
    for path in (source, capture):
        assert path.read_bytes() == subprocess.check_output(
            ["git", "show", f"{BASE}:{path.relative_to(root)}"], cwd=root)
    rules = HERE / "integration.foma"
    files = {"runner": Path(__file__), "source": source, "capture": capture,
             "rules": rules, "probes": HERE / "complete-cells.tsv"}
    snapshot = create_snapshot(
        experiment_id, "Compare full inherited cells and measure integration against selected traces.",
        files, variants={"integration": rules.read_text(encoding="utf-8")},
        expected_outcomes={"tree-direct-pl": "trēo", "servant-nom-sg": "þēo"},
        negative_controls=["claw-long-nom", "knee-dat-sg", "tree-dat-pl",
                           "few-closed-sensitivity", "naked-sc123"],
    )
    directory = snapshot.stage_in_container()
    targets = [directory + "/" + snapshot.input_path(name).name for name in files]
    receipt = run_logged(
        ["docker", "compose", "exec", "-T", "backend", "python3", targets[0],
         "--worker", *targets[1:]], cwd=root, label=experiment_id, log_dir=log_dir,
    )
    print(receipt["returncode"], receipt["receipt_path"])
    raise SystemExit(receipt["returncode"])


if __name__ == "__main__":
    if sys.argv[1:] and sys.argv[1] == "--worker":
        worker(*(Path(arg) for arg in sys.argv[2:]))
    else:
        main(sys.argv[1], Path(sys.argv[2]).resolve())
