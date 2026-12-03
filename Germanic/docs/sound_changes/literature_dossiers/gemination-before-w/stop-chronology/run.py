"""Compare early stop-doubling orders without replaying the old matrices."""
import csv
import gzip
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = "b97407eb13abee1ff02a6912e52486428e4393df"
EARLY = "PWGmcEarlyIApocope"
LOSS = "EarlyDorsalWLossU"
SHORT = "GwdShort"
CASES = {
    "native": (),
    "expanded": (),
    "shortening-only": ((EARLY, SHORT),),
    "early-stop-general": ((EARLY, f"{LOSS} GwStop {SHORT}"),),
    "early-stop-long-tail": ((EARLY, f"{LOSS} GwdLongStop {SHORT}"),),
    "fusion-before-early-stop": ((EARLY, f"{LOSS} GwbFuseWI GwStop {SHORT}"),),
    "early-stop-before-fusion": ((EARLY, f"{LOSS} GwStop {SHORT} GwbFuseWI"),),
    "late-stop-after-early-fusion": ((EARLY, f"GwbFuseWI {SHORT}"), ("PWGmcSyllabicJ", "GwStop")),
    "shortening-protected-apocope": ((EARLY, SHORT),),
}
REPLACEMENTS = {"shortening-protected-apocope": {EARLY: "GwdEarlyI"}}


def worker(source, capture, first_rules, second_rules, rules, probes_file):
    sys.path.insert(0, "/usr/app/tools")
    from anglo_frisian_experiments import compile_isolated
    from oe_pipeline import parse_stages
    from sc047_models import model_orders, trace

    orders = model_orders([s.foma_identifier for s in parse_stages(source)])
    base = json.loads(gzip.decompress(capture.read_bytes()))["models"]
    with probes_file.open(encoding="utf-8") as handle:
        probes = list(csv.DictReader(handle, delimiter="\t"))
    assert len({p["id"] for p in probes}) == len(probes)
    names = {name for edits in CASES.values() for _, addition in edits for name in addition.split()}
    names.update(name for replacements in REPLACEMENTS.values() for name in replacements.values())
    recipe = {
        "definitions": "\n".join(p.read_text() for p in (first_rules, second_rules, rules)),
        "component_checks": [{"component": name} for name in sorted(
            set(orders["A"]) | names | {"GwdProto"})],
    }
    results = {}
    with tempfile.TemporaryDirectory(prefix="capr_gwd_") as temporary:
        work = Path(temporary)
        text = source.read_text(encoding="utf-8")
        start = text.index("# Canonical Old English composition:")
        late = text.index("define OEWsIoMerger [", start)
        end = text.index("define OldEnglishRules ", late)
        components = work / "component-source.foma"
        components.write_text(text[:start] + text[late:end], encoding="utf-8")
        paths = compile_isolated(components, recipe, [], work, components_only=True)
        full = {p["id"]: p["input"] for p in probes if p["entry"] == "input"}
        local = {
            entry: {p["id"]: p["input"] for p in probes if p["entry"] == entry}
            for entry in sorted({p["entry"] for p in probes} - {"input"})
        }
        for model, canonical in orders.items():
            assert canonical == base[model]["order"]
            selected = {row["row_id"]: row for row in base[model]["active_corpus"]}
            inputs = {**full, **{key: row["fst_input"] for key, row in selected.items()}}
            model_results = results[model] = {}
            for label, edits in CASES.items():
                stages = canonical.copy()
                if label != "native":
                    stages[stages.index("SC047ProtoInput")] = "GwdProto"
                for anchor, addition in edits:
                    if LOSS in addition.split():
                        stages.remove(LOSS)
                    index = stages.index(anchor)
                    stages[index:index] = addition.split()
                replacements = REPLACEMENTS.get(label, {})
                stages = [replacements.get(stage, stage) for stage in stages]
                outputs, changes = trace(stages, paths, inputs)
                for change in changes.values():
                    if change and change[0][0] == "GwdProto":
                        change[0][0] = "SC047ProtoInput"
                deltas = {key: [outputs[key], changes[key], row["outputs"], row["trace"]]
                          for key, row in selected.items()
                          if (outputs[key], changes[key]) != (row["outputs"], row["trace"])}
                if label in ("native", "expanded"):
                    assert not deltas, (model, label, deltas)
                observations = {key: [outputs[key], changes[key]] for key in full}
                for entry, batch in local.items():
                    anchor = next((addition.split()[0] for before, addition in edits
                                   if before == entry), replacements.get(entry, entry))
                    local_outputs, local_changes = trace(stages[stages.index(anchor):], paths, batch)
                    observations.update({key: [local_outputs[key], local_changes[key]] for key in batch})
                model_results[label] = {
                    "order": stages, "selected_checked": len(selected),
                    "selected_deltas": deltas, "probes": observations,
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
        "second_rules": HERE.parent / "phase2/hypotheses.foma",
        "rules": HERE / "hypotheses.foma",
        "probes": HERE / "probes.tsv",
    }
    for label in ("source", "capture", "first_rules", "second_rules"):
        path = files[label]
        assert path.read_bytes() == subprocess.check_output(
            ["git", "show", f"{BASE}:{path.relative_to(root)}"], cwd=root)
    snapshot = create_snapshot(experiment_id, "Early stop gemination and inherited final shortening.",
                               files, variants={"orders": json.dumps(CASES),
                                                "replacements": json.dumps(REPLACEMENTS)})
    directory = snapshot.stage_in_container()
    targets = [directory + "/" + snapshot.input_path(name).name for name in files]
    result = run_logged(
        ["docker", "compose", "exec", "-T", "backend", "python3", targets[0],
         "--worker", *targets[1:]], cwd=root, label=experiment_id, log_dir=log_dir)
    print(result["returncode"], result["receipt_path"])
    raise SystemExit(result["returncode"])


if __name__ == "__main__":
    if sys.argv[1] == "--worker":
        worker(*(Path(name) for name in sys.argv[2:]))
    else:
        main(sys.argv[1], Path(sys.argv[2]).resolve())
