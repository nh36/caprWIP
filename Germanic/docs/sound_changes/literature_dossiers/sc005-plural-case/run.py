"""Replay the full plural inputs and isolate the effect of SC005 in A and B2."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = "244c1c5f93af09899afbe830e8dc71c0a4b3bcad"
RULE = "PNWGmcAToUBeforeM"
VARIANTS = {
    "native": [RULE],
    "dative-proxy": ["Sc5Dative"],
    "before-m": ["Sc5BeforeM"],
    "skip-raising": ["Sc5Identity"],
}
GATE = """
define Sc5Full [pgrmPrefix | 0] PGCellRoot PGCellStem*
    [a:{*a} | u:{*u}] m:{*m} [a:{*a} | i:{*i}] z:{*z};
define Sc6Input [SC047ProtoInput |
    _unambpart([[Sc5Full.u - SC047ProtoInput.u] .o. Sc5Full])];
"""


def main(experiment_id, log_dir):
    root = HERE.parents[4]
    sys.path.insert(0, str(root / "Germanic/tools"))
    from adjudication_control import run_logged
    from experiment_snapshot import create_snapshot

    frozen = {
        "worker": HERE.parent / "sc006-apocope-scope/sc006-assay.py",
        "source": root / "Germanic/fsts/germanic.txt",
        "capture": root / "Germanic/docs/models/sc047/captures/sc047-current.json.gz",
    }
    for path in frozen.values():
        if path.read_bytes() != subprocess.check_output(
            ["git", "show", f"{BASE}:{path.relative_to(root)}"], cwd=root
        ):
            raise SystemExit(f"Input differs from {BASE}: {path}")
    files = {"runner": Path(__file__), **frozen,
             "rules": HERE / "hypotheses.foma", "probes": HERE / "probes.tsv"}
    snapshot = create_snapshot(
        experiment_id, "Compare inherited dative and instrumental plurals.",
        files, variants={"baseline": BASE, "stages": json.dumps(VARIANTS)},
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
    if sys.argv[1:] and sys.argv[1] == "--worker":
        spec = importlib.util.spec_from_file_location("plural_worker", sys.argv[2])
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.VARIANTS, module.SC, module.GATE = VARIANTS, RULE, GATE
        module.worker(*(Path(arg) for arg in sys.argv[3:]))
    else:
        main(sys.argv[1], Path(sys.argv[2]).resolve())
