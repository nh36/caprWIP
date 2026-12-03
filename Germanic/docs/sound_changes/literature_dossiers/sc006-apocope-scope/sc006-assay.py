"""Compare SC006's literal and stage-proxy analyses on both selectable models."""
import csv
import gzip
import json
import subprocess
import sys
import tempfile
from pathlib import Path

SC = "PWGmcEarlyIApocope"
Z = "EAFFinalZDeletion"
VARIANTS = {
    "native": [SC],
    "restricted-i": ["Sc6OldI"],
    "extended-i": ["Sc6Candidate"],
    "literal": ["Sc6Literal"],
    "stage-proxy": ["Sc6Proxy"],
    "explicit-staging": ["Sc6EarlyZ", "Sc6NasalHigh", "Sc6Literal"],
}

GATE = """
define Sc6Extra pgrmOnset [pgrmShortVowel | pgrmLongVowel] pgrmCoda
    [i:{*i} | u:{*u}] pgrmCoda [ī:{*ī} | ū:{*ū}];
define Sc6Input [SC047ProtoInput |
    _unambpart([[Sc6Extra.u - SC047ProtoInput.u] .o. Sc6Extra])];
"""

def worker(source, capture, definitions, probes):
    sys.path.insert(0, "/usr/app/tools")
    from anglo_frisian_experiments import compile_isolated
    from oe_pipeline import parse_stages
    from sc047_models import model_orders, trace

    orders = model_orders([s.foma_identifier for s in parse_stages(source)])
    base = json.loads(gzip.decompress(capture.read_bytes()))["models"]
    with probes.open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file, delimiter="\t"))
    local = {row["id"]: row["input"] for row in rows if row["entry"] == "stage"}
    full = {row["id"]: row["input"] for row in rows if row["entry"] == "input"}
    recipe = {
        "definitions": definitions.read_text(encoding="utf-8") + GATE,
        "component_checks": [{"component": name} for name in sorted(
            {"Sc6Input"}.union(*map(set, orders.values()), *map(set, VARIANTS.values())))],
    }
    results = {}
    with tempfile.TemporaryDirectory(prefix="capr_sc006_") as temporary:
        work = Path(temporary)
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
            inputs = {**full, **{key: row["fst_input"] for key, row in selected.items()}}
            model_results = results[model] = {}
            for label, replacement in VARIANTS.items():
                stages = canonical.copy()
                stages[stages.index("SC047ProtoInput")] = "Sc6Input"
                position = stages.index(SC)
                stages[position:position + 1] = replacement
                if label == "explicit-staging":
                    stages.remove(Z)
                outputs, changes = trace(stages, paths, inputs)
                local_outputs, local_changes = trace(stages[position:], paths, local)
                delta = {}
                for key, row in selected.items():
                    names = {replacement[-1]: SC, "Sc6Input": "SC047ProtoInput"}
                    normalized = [[names.get(s, s), forms]
                                  for s, forms in changes[key]]
                    if (outputs[key], normalized) != (row["outputs"], row["trace"]):
                        delta[key] = [outputs[key], changes[key], row["outputs"], row["trace"]]
                if label == "native":
                    assert not delta, (model, label, delta)
                model_results[label] = {
                    "order": stages, "selected_checked": len(selected), "selected_deltas": delta,
                    "probes": {key: [outputs[key], changes[key]] for key in full}
                    | {key: [local_outputs[key], local_changes[key]] for key in local},
                }
    print(json.dumps(results, ensure_ascii=False, sort_keys=True, indent=2))


def main():
    root = Path.cwd()
    here = Path(__file__).resolve().parent
    sys.path.insert(0, str(root / "Germanic/tools"))
    from adjudication_control import run_logged
    from experiment_snapshot import create_snapshot

    files = {
        "runner": Path(__file__), "source": root / "Germanic/fsts/germanic.txt",
        "capture": root / "Germanic/docs/models/sc047/captures/sc047-current.json.gz",
        "definitions": here / "sc006-hypotheses.foma", "probes": here / "sc006-probes.tsv",
    }
    for label in ("source", "capture"):
        assert files[label].read_bytes() == subprocess.check_output(
            ["git", "show", f"HEAD:{files[label].relative_to(root)}"], cwd=root)
    snapshot = create_snapshot(
        "sc006-apocope-scope-02", "Separate early high-vowel loss from retention and later endings.",
        files, variants={"stages": json.dumps(VARIANTS)},
    )
    directory = snapshot.stage_in_container()
    targets = [directory + "/" + snapshot.input_path(name).name for name in files]
    result = run_logged(
        ["docker", "compose", "exec", "-T", "backend", "python3", targets[0],
         "--worker", *targets[1:]], cwd=root, label="sc006-apocope-scope-02", log_dir=here,
    )
    print(result["returncode"], result["receipt_path"])
    raise SystemExit(result["returncode"])


if __name__ == "__main__":
    if sys.argv[1:] and sys.argv[1] == "--worker":
        worker(*(Path(arg) for arg in sys.argv[2:]))
    else:
        main()
