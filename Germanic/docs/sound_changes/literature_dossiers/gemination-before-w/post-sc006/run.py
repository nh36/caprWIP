"""Reassess late stop doubling and the need for earlier wi fusion."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = "2d573d81a0275c82c137654357b9ebe4c3d6ea2e"
CASES = {
    "native": (),
    "expanded": (),
    "late-stop": (("PWGmcSyllabicJ", "GwStop"),),
    "late-stop-with-fusion": (
        ("PNWGmcFinalHighShort", "GwbFuseWI"),
        ("PWGmcSyllabicJ", "GwStop"),
    ),
}


def main(experiment_id, log_dir):
    root = HERE.parents[5]
    old = HERE.parent
    sys.path.insert(0, str(root / "Germanic/tools"))
    from adjudication_control import run_logged
    from experiment_snapshot import create_snapshot

    frozen = {
        "worker": old / "stop-chronology/run.py",
        "source": root / "Germanic/fsts/germanic.txt",
        "capture": root / "Germanic/docs/models/sc047/captures/sc047-current.json.gz",
        "first_rules": old / "hypotheses.foma",
        "second_rules": old / "phase2/hypotheses.foma",
        "rules": old / "stop-chronology/hypotheses.foma",
    }
    for path in frozen.values():
        if path.read_bytes() != subprocess.check_output(
            ["git", "show", f"{BASE}:{path.relative_to(root)}"], cwd=root
        ):
            raise SystemExit(f"Input differs from {BASE}: {path}")
    files = {"runner": Path(__file__), **frozen, "probes": HERE / "probes.tsv"}
    snapshot = create_snapshot(
        experiment_id, "Discriminate late doubling from the need for early wi fusion.",
        files, variants={"orders": json.dumps(CASES), "baseline": BASE},
    )
    directory = snapshot.stage_in_container()
    targets = [directory + "/" + snapshot.input_path(name).name for name in files]
    result = run_logged(
        ["docker", "compose", "exec", "-T", "backend", "python3", targets[0],
         "--worker", *targets[1:]], cwd=root, label=experiment_id, log_dir=log_dir,
    )
    print(result["returncode"], result["receipt_path"])
    raise SystemExit(result["returncode"])


if __name__ == "__main__":
    if sys.argv[1] == "--worker":
        spec = importlib.util.spec_from_file_location("stop_worker", sys.argv[2])
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.CASES = CASES
        module.REPLACEMENTS = {}
        module.worker(*(Path(arg) for arg in sys.argv[3:]))
    else:
        main(sys.argv[1], Path(sys.argv[2]).resolve())
