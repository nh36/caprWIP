"""Extend the frozen finite assay without rewriting its inputs or results."""
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = "d4fae905ff3f7df908cbcc4b138d00f3c04bb51f"
GEM = "PWGmcJGemination"
LOSS = "OEPostVelarWLoss"
STOP = (LOSS, "GwStopLoss")
CASES = {
    "native": (),
    "baseline": (),
    "u-loss-only": ((GEM, "GwLossU"),),
    "stop-with-existing-delabialization": ((GEM, "GwStop"),),
    "stop": ((GEM, "GwStop"), STOP),
    "stop-after-u": ((GEM, "GwLossU GwStop"), STOP),
    "stop-after-u-and-fusion": ((GEM, "GwLossU GwbFuseWI GwStop"), STOP),
    "stop-before-fusion": ((GEM, "GwLossU GwStop GwbFuseWI"), STOP),
    "fusion-before-final-i-loss": (
        ("PWGmcEarlyIApocope", "GwbFuseWI"), (GEM, "GwLossU GwStop"), STOP),
    "shortening-before-fusion": (
        ("PWGmcEarlyIApocope", "GwcFinalIShort"),
        (GEM, "GwLossU GwbFuseWI GwStop"), STOP),
    "fusion-before-shortening": (
        ("PWGmcEarlyIApocope", "GwbFuseWI GwcFinalIShort"), (GEM, "GwLossU GwStop"), STOP),
    "stop-after-shortening": (
        ("PWGmcEarlyIApocope", "GwcFinalIShort"), (GEM, "GwLossU GwStop"), STOP),
    "stop-fricative-heavy": ((GEM, "GwLossU GwbFuseWI GwStop GwLongTail"), STOP),
    "stop-after-edge-vocalization": (
        ("PWGmcSyllabicJ", "GwLossU GwbFuseWI GwStop"), STOP),
}


def worker(assay, source, capture, first_rules, second_rules, third_rules,
           first_probes, second_probes, third_probes):
    spec = importlib.util.spec_from_file_location("phase2_assay", assay)
    phase2 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(phase2)
    phase2.CASES = CASES
    with tempfile.TemporaryDirectory(prefix="capr_gwc_") as temporary:
        rules = Path(temporary) / "rules.foma"
        probes = Path(temporary) / "probes.tsv"
        definitions = second_rules.read_text() + "\n" + third_rules.read_text()
        rules.write_text(definitions.replace("GwbProto", "GwbProtoBase").replace("GwcProto", "GwbProto"))
        probes.write_text(second_probes.read_text() + third_probes.read_text().split("\n", 1)[1])
        phase2.worker(source, capture, first_rules, rules, first_probes, probes)


def main(experiment_id, log_dir):
    root = HERE.parents[5]
    sys.path.insert(0, str(root / "Germanic/tools"))
    from adjudication_control import run_logged
    from experiment_snapshot import create_snapshot

    phase1 = HERE.parent
    phase2 = phase1 / "phase2"
    files = {
        "runner": Path(__file__),
        "assay": phase2 / "run.py",
        "source": root / "Germanic/fsts/germanic.txt",
        "capture": root / "Germanic/docs/models/sc047/captures/sc047-current.json.gz",
        "first_rules": phase1 / "hypotheses.foma",
        "second_rules": phase2 / "hypotheses.foma",
        "third_rules": HERE / "hypotheses.foma",
        "first_probes": phase1 / "probes.tsv",
        "second_probes": phase2 / "probes.tsv",
        "third_probes": HERE / "probes.tsv",
    }
    for label, path in files.items():
        if label not in ("runner", "third_rules", "third_probes"):
            assert path.read_bytes() == subprocess.check_output(
                ["git", "show", f"{BASE}:{path.relative_to(root)}"], cwd=root)
    snapshot = create_snapshot(experiment_id, "Compare pre-w integration and its paradigm controls.",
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
