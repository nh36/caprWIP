#!/usr/bin/env python3
"""Build and verify the selectable application binaries inside the backend."""
import argparse
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

from sc047_models import MODELS, run, sha
from capr_runtime import layout

CONTROLS = ("sáiwalōi", "sáiwalôi", "bádjamiz", "fánją", "fánjai", "fánjas",
            "fánjō", "wígjaz", "wígją", "wígjai", "wígjas", "wígjô", "bázjas",
            "gakáwiθi", "gakáwid", "θínxaną", "lḯxwaną", "nákwadaz")


def provision_nonfinal(models, output):
    from oe_nonfinal_application import recipe_digest, standalone_program
    from sound_change_order_sensitivity import batch_apply_down

    for model in models:
        with tempfile.TemporaryDirectory(dir=output) as temporary:
            directory = Path(temporary)
            binary = directory / f"old_english_nonfinal_{model}.bin"
            program = standalone_program(model, binary.name)
            (directory / "nonfinal.foma").write_text(program, encoding="utf-8")
            result = subprocess.run(["foma", "-q", "-f", "nonfinal.foma", "-e", "quit"],
                                    cwd=directory, capture_output=True, text=True, check=True)
            if (result.stderr or not binary.is_file()
                    or re.search(r"\*\*\*|\berror\b|not defined|unknown command|not enough",
                                 result.stdout, re.I)):
                raise RuntimeError(result.stderr + result.stdout)
            if batch_apply_down(binary, ["ᶜízwiz", "ízwiz", "ᵘízwiz", "ᶜᶜízwiz"]) != [
                    ["īei"], [], [], []]:
                raise RuntimeError(f"Nonfinal model {model} failed its context controls")
            receipt = binary.with_suffix(".json")
            receipt.write_text(json.dumps({
                "recipe_sha256": recipe_digest(program),
                "bin_sha256": sha(binary),
            }) + "\n", encoding="utf-8")
            os.replace(binary, output / binary.name)
            os.replace(receipt, output / receipt.name)
            print(f"Provisioned nonfinal model {model}: {output / binary.name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", choices=(*MODELS, "both"), default="both")
    parser.add_argument("--nonfinal", action="store_true",
                        help="build only the optional nonfinal context artifacts")
    args = parser.parse_args()
    models = tuple(MODELS) if args.model == "both" else (args.model,)
    output = layout().bin_dir / "germanic-model-bins"
    output.mkdir(parents=True, exist_ok=True)
    if args.nonfinal:
        provision_nonfinal(models, output)
        return
    with tempfile.TemporaryDirectory(dir=output) as temporary:
        directory = Path(temporary)
        result = run(models, CONTROLS, active=True, binaries=directory)
        for name in ("english.bin", "german.bin", "dutch.bin"):
            os.replace(directory / name, output / name)
        for model in models:
            binary = directory / f"old_english_{model}.bin"
            receipt = binary.with_suffix(".json")
            receipt.write_text(json.dumps({
                "fst_sha256": result["fst_sha256"],
                "runner_sha256": result["runner_sha256"],
                "bin_sha256": sha(binary),
            }) + "\n", encoding="utf-8")
            os.replace(binary, output / binary.name)
            os.replace(receipt, output / receipt.name)
    print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
