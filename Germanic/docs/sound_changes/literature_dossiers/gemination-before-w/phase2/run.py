"""Reproduce the phase-two assays without altering the phase-one capture."""
import csv
import gzip
import json
import subprocess
import sys
import tempfile
from pathlib import Path

BASE = "b81f37e109a97a18fb9f10724fb3598f0f8a7402"
HERE = Path(__file__).resolve().parent
GEM = "PWGmcJGemination"
PAL = "OEVelarPalatalization"
LOSS = "OEPostVelarWLoss"
CASES = {
    "native": (),
    "baseline": (),
    "stop-early-u-late-w": ((GEM, "GwLossU GwStop"), (LOSS, "GwStopLoss")),
    "stop-early-u-front-tail": ((GEM, "GwLossU GwbFrontTailK"), (LOSS, "GwStopLoss")),
    "stop-axe-fusion-early": ((GEM, "GwLossU GwbFuseWI GwStop"), (LOSS, "GwStopLoss")),
    "stop-axe-fusion-late": ((GEM, "GwLossU GwStop GwbFuseWI"), (LOSS, "GwStopLoss")),
    "stop-j-only-expose": ((GEM, "GwbDropKW"),),
    "stop-j-only-extra-early-j-loss": ((GEM, "GwbDropKW"), (PAL, "GwbDropKJ")),
    "stop-w-before-remodeling": ((GEM, "GwStop"), (LOSS, "GwStopLoss")),
    "fric-long": ((GEM, "GwLongTail"),),
    "fric-long-u-bleed": ((GEM, "GwLossU GwLongTail"),),
    "fric-long-late-simplification": ((GEM, "GwLongTail"), ("OEHLoss", "GwbXXBeforeLight")),
    "fric-any-prew-simplification": ((GEM, "GwVelar"), (LOSS, "GwbXXBeforeW")),
    "fric-any-late-simplification": ((GEM, "GwVelar"), ("OEHLoss", "GwbXXBeforeLight")),
    "fric-any-early-simplification": ((GEM, "GwVelar GwbXXBeforeLightW"),),
}


def worker(source, capture, first_rules, new_rules, first_probes, new_probes):
    sys.path.insert(0, "/usr/app/tools")
    from anglo_frisian_experiments import compile_isolated
    from oe_pipeline import parse_stages
    from sc047_models import model_orders, trace

    orders = model_orders([s.foma_identifier for s in parse_stages(source)])
    base = json.loads(gzip.decompress(capture.read_bytes()))["models"]
    probes = {"full": {}, "local": {}}
    for path in (first_probes, new_probes):
        with path.open(encoding="utf-8") as handle:
            for row in csv.DictReader(handle, delimiter="\t"):
                assert row["id"] not in probes[row["entry"]]
                probes[row["entry"]][row["id"]] = row["input"]
    names = {name for edits in CASES.values() for _, addition in edits for name in addition.split()}
    recipe = {"definitions": first_rules.read_text() + "\n" + new_rules.read_text(),
              "component_checks": [{"component": name} for name in sorted(
                  set(orders["A"]) | names | {"GwbProto"})]}
    results = {}
    with tempfile.TemporaryDirectory(prefix="capr_gwb_") as temporary:
        work = Path(temporary)
        text = source.read_text(encoding="utf-8")
        start = text.index("# Canonical Old English composition:")
        late = text.index("define OEWsIoMerger [", start)
        end = text.index("define OldEnglishRules ", late)
        components = work / "component-source.foma"
        components.write_text(text[:start] + text[late:end], encoding="utf-8")
        paths = compile_isolated(components, recipe, [], work, components_only=True)
        for model, canonical in orders.items():
            assert canonical == base[model]["order"]
            selected = {row["row_id"]: row for row in base[model]["active_corpus"]}
            inputs = {**probes["full"], **{key: row["fst_input"] for key, row in selected.items()}}
            model_results = results[model] = {}
            # Use one entry anchor in both models; FON precedes JGemination in both.
            entry = "FON"
            for label, edits in CASES.items():
                stages = canonical.copy()
                if label != "native":
                    stages[stages.index("SC047ProtoInput")] = "GwbProto"
                for anchor, addition in edits:
                    index = stages.index(anchor)
                    stages[index:index] = addition.split()
                outputs, changes = trace(stages, paths, inputs)
                for change in changes.values():
                    if change and change[0][0] == "GwbProto":
                        change[0][0] = "SC047ProtoInput"
                deltas = {key: [outputs[key], changes[key], row["outputs"], row["trace"]]
                          for key, row in selected.items()
                          if (outputs[key], changes[key]) != (row["outputs"], row["trace"])}
                if label in ("native", "baseline"):
                    assert not deltas, (model, label, deltas)
                suffix = stages[stages.index(entry):]
                local_outputs, local_changes = trace(suffix, paths, probes["local"])
                model_results[label] = {
                    "order": stages, "local_entry": entry, "selected_checked": len(selected),
                    "selected_deltas": deltas,
                    "full": {key: [outputs[key], changes[key]] for key in probes["full"]},
                    "local": {key: [local_outputs[key], local_changes[key]] for key in probes["local"]},
                }
    print(json.dumps(results, ensure_ascii=False, sort_keys=True, indent=2))


def main(experiment_id, log_dir):
    root = HERE.parents[5]
    sys.path.insert(0, str(root / "Germanic/tools"))
    from adjudication_control import run_logged
    from experiment_snapshot import create_snapshot

    files = {
        "runner": Path(__file__),
        "source": root / "Germanic/fsts/germanic.txt",
        "capture": root / "Germanic/docs/models/sc047/captures/sc047-current.json.gz",
        "first_rules": HERE.parent / "hypotheses.foma",
        "rules": HERE / "hypotheses.foma",
        "first_probes": HERE.parent / "probes.tsv",
        "probes": HERE / "probes.tsv",
    }
    for label in ("source", "capture", "first_rules", "first_probes"):
        path = files[label]
        assert path.read_bytes() == subprocess.check_output(
            ["git", "show", f"{BASE}:{path.relative_to(root)}"], cwd=root)
    snapshot = create_snapshot(experiment_id, "Compare pre-w formation, stemming and simplification.",
                               files, variants={"orders": json.dumps(CASES)})
    directory = snapshot.stage_in_container()
    targets = [directory + "/" + snapshot.input_path(name).name for name in files]
    result = run_logged(
        ["docker", "compose", "exec", "-T", "backend", "python3", targets[0],
         "--worker", *targets[1:]], cwd=root, label=experiment_id, log_dir=log_dir, timeout=3600)
    print(result["returncode"], result["receipt_path"])
    raise SystemExit(result["returncode"])


if __name__ == "__main__":
    if sys.argv[1] == "--worker":
        worker(*(Path(name) for name in sys.argv[2:]))
    else:
        main(sys.argv[1], Path(sys.argv[2]).resolve())
