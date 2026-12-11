#!/usr/bin/env python3
"""Export an explicit set of source relations; compare with the hardened driver."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import resource
import shutil
import subprocess
import tempfile
import time

from executable_facts import parse_defines
from foma_composition_experiment import bin_info, compare_exports, validate_inventory


def build(source, names, out):
    text = source.read_text(encoding="utf-8")
    definitions = parse_defines(text)
    if not set(names) <= definitions.keys():
        raise ValueError(f"unknown definitions: {sorted(set(names) - definitions.keys())}")
    expected = {Path(name + ".bin") for name in names}
    out.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        # Leave production exports in the source so these compile with its
        # actual global settings and definition order. Keep them out of the proof.
        commands = "".join(f"\nclear stack\nregex {name};\nsave stack {name}.bin\n"
                           for name in names)
        (work / "foundations.foma").write_text(text + commands, encoding="utf-8")
        start = time.monotonic()
        child = subprocess.Popen(
            ["stdbuf", "-oL", "foma", "-l", "foundations.foma", "-e", "quit"],
            cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        )
        diagnostics = []
        with child.stdout, (out / "compiler.log").open("w") as log:
            for line in child.stdout:
                log.write(f"{time.monotonic() - start:9.3f} {line}")
                if re.search(r"\berror\b|not defined|unknown command|not enough", line, re.I):
                    diagnostics.append(line)
        status = child.wait()
        wall = time.monotonic() - start
        usage = resource.getrusage(resource.RUSAGE_CHILDREN)
        if status or diagnostics:
            raise RuntimeError(f"Foma failed ({status}): {''.join(diagnostics)}")
        for path in sorted(expected):
            shutil.move(work / path, out / path)
    validate_inventory(out, expected)
    return {
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "wall_s": wall, "user_s": usage.ru_utime, "sys_s": usage.ru_stime,
        "peak_rss_kib": usage.ru_maxrss,
        "exports": {str(path): bin_info(out / path) for path in sorted(expected)},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", type=Path, required=True,
                        help="JSON object whose keys name the expected relations")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--source", type=Path)
    mode.add_argument("--compare", type=Path, nargs=2)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    names = list(json.loads(args.inventory.read_text(encoding="utf-8")))
    if not names or len(set(names)) != len(names) or any(
        not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", name) for name in names
    ):
        parser.error("invalid relation inventory")
    if args.compare:
        result = compare_exports(*args.compare, {Path(name + ".bin") for name in names})
        print(json.dumps(result, sort_keys=True))
        return int(any(record["proof"] == "different" for record in result.values()))
    if not args.out:
        parser.error("--source requires a new --out directory")
    print(json.dumps(build(args.source, names, args.out), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
