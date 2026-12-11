#!/usr/bin/env python3
"""Private OE checkpoint-cache trial. Run only inside the pinned backend."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
from unittest.mock import patch

from capr_runtime import sha256_of
from executable_facts import _blank_comments, parse_defines
from foma_composition_experiment import bin_info, paired_graph_digest, replace_definition
import oe_pipeline

SOURCE = Path("/usr/app/fsts/germanic.txt")
TOKEN = re.compile(r"[A-Za-z][A-Za-z0-9_]*")
DEFINE = re.compile(r"^define ([A-Za-z][A-Za-z0-9_]*)\b(.*?);", re.M | re.S)
CHECKPOINT = re.compile(r"^define (S\d+\w+) (.*?);", re.M | re.S)
SAVE = re.compile(r"^clear stack\nregex (S\d+\w+);\nsave stack ([A-Za-z0-9_]+\.bin)\n", re.M)
PRODUCTION = ("old_english.bin", "english.bin", "dutch.bin", "german.bin")
CASES = ("late", "early", "class", "context", "order", "parser", "runtime", "comment")


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def candidate(text, case):
    replacements = {
        "late": ("OldEnglishSurface", "OldEnglishSurfaceSyllable+ .o. [{y} -> {i}]"),
        "early": ("PGmcGmSimplification", "Ctx([{*g} -> 0 || _ {*n}])"),
        "class": ("OEAnyConsonant", "[[EnglishStarConsonant | EnglishPalatalConsonant] - {*x}]"),
        "context": ("Ctx", "(T) SentenceCtx([[{*ᶠ}|0] [ContextSegments+ .o. T]])"),
        "parser": ("SC047ProtoInput", "EnglishProtoInput"),
    }
    if case in replacements:
        name, body = replacements[case]
        gap = "" if body.startswith("(T)") else " "
        return replace_definition(text, name, f"define {name}{gap}{body};")
    if case == "order":
        old = "    .o. OEXsMerge\n    .o. OEWsIoMerger"
        if text.count(old) != 1:
            raise ValueError("order fixture no longer identifies one adjacent pair")
        return text.replace(old, "    .o. OEWsIoMerger\n    .o. OEXsMerge")
    if case == "comment":
        return "# Private comment-only cache fixture.\n" + text
    return text


def plan(source, environment):
    text = source.read_text(encoding="utf-8")
    facts = parse_defines(text)
    blank = _blank_comments(text)
    spans = list(DEFINE.finditer(blank))
    if [m[1] for m in spans] != list(facts) or any(
        m[2].strip() != facts[m[1]].body for m in spans
    ):
        raise ValueError("unsupported definition boundaries")
    # Keep executable definition bytes, including comments within macros.
    raw = {m[1]: text[m.start():m.end()] for m in spans}
    commands = DEFINE.sub("", blank)
    commands = tuple(line.strip() for line in commands.splitlines() if line.strip())
    allowed = {"clear stack", *(f"save stack {name}" for name in PRODUCTION),
               *(f"regex {name};" for name in ("OldEnglish", "English", "Dutch", "German"))}
    if set(commands) != allowed:
        raise ValueError("unsupported global Foma commands")
    context = digest([environment, list(facts), commands])
    closure = {}
    with patch.object(oe_pipeline, "stages", return_value=oe_pipeline.parse_stages(source)):
        checkpoints = oe_pipeline.sandbox_text()
    definitions = list(CHECKPOINT.finditer(checkpoints))
    saves = SAVE.findall(checkpoints + "\n")
    if [m[1] for m in definitions] != [name for name, _ in saves] or not saves:
        raise ValueError("unrecognized sandbox form")
    keys = []
    previous = None
    for definition, (_, filename) in zip(definitions, saves):
        body = definition[2]
        if previous:
            start = previous + "\n    .o. "
            if not body.startswith(start):
                raise ValueError("not a cumulative chain")
            body = body[len(start):]
        frontier = set(TOKEN.findall(body)) & raw.keys()
        while frontier:
            name = frontier.pop()
            if name not in closure:
                closure[name] = sha256_of_text(raw[name])
                frontier.update((set(TOKEN.findall(raw[name])) & raw.keys()) - closure.keys())
        keys.append((definition[1], filename, digest([context, keys[-1][2] if keys else None,
                                                       body, closure])))
        previous = definition[1]
    return keys, definitions


def sha256_of_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def prepare_cache(keys, seed, seed_record, work):
    seed_info = json.loads(seed_record.read_text())
    if (seed_info["source_sha256"] != sha256_of(SOURCE)
            or set(seed_info["exports"]) != set(PRODUCTION) | {name for _, name, _ in keys}):
        raise ValueError("seed must be a complete cold build of the mounted source")
    manifest = {}
    for _, name, key in keys:
        path = seed / name
        if bin_info(path) != seed_info["exports"][name]:
            raise ValueError(f"seed archive differs from recorded cold build: {name}")
        manifest[name] = {"key": key, "sha256": sha256_of(path)}
    (work / "cache.json").write_text(json.dumps(manifest), encoding="utf-8")
    return manifest


def restore_prefix(keys, manifest, seed, target):
    for index, (_, name, key) in enumerate(keys):
        record = manifest.get(name, {})
        if record.get("key") != key:
            return index, "dependency mismatch"
        try:
            shutil.copyfile(seed / name, target / name)
            if sha256_of(target / name) == record["sha256"]:
                continue
        except (OSError, KeyError):
            pass
        (target / name).unlink(missing_ok=True)
        return index, "missing or corrupt checkpoint"
    return len(keys), "complete hit"


def compile_stages(source, target, keys, definitions, prefix, environment, compiler_env):
    last = keys[prefix - 1][0] if prefix else None
    restore = f"clear stack\nload stack {keys[prefix - 1][1]}\ndefine {last}\n" if last else ""
    suffix = "\n".join(m[0] for m in definitions[prefix:])
    exports = "".join(f"\nclear stack\nregex {name};\nsave stack {filename}\n"
                      for name, filename, _ in keys[prefix:])
    (target / "build.foma").write_text(source.read_text() + "\necho CAPR_PREFIX_BEGIN\n"
                                       + restore + "echo CAPR_SUFFIX_BEGIN\n" + suffix
                                       + "\necho CAPR_EXPORT_BEGIN\n" + exports)
    start = time.monotonic()
    process = subprocess.Popen(["stdbuf", "-oL", "foma", "-l", "build.foma", "-e", "quit"],
                               cwd=target, env=compiler_env, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, text=True)
    phases = {}
    diagnostics = []
    with process.stdout, (target / "compiler.log").open("w") as log:
        for line in process.stdout:
            elapsed = time.monotonic() - start
            log.write(f"{elapsed:.6f} {line}")
            if line.startswith("CAPR_"):
                phases[line.strip()] = elapsed
            if re.search(r"\berror\b|not defined|unknown command|not enough", line, re.I):
                diagnostics.append(line)
    _, status, usage = os.wait4(process.pid, 0)
    process.returncode = os.waitstatus_to_exitcode(status)
    wall = time.monotonic() - start
    if process.returncode or diagnostics:
        raise RuntimeError(f"Foma build failed; see {target / 'compiler.log'}")
    expected = set(PRODUCTION) | {name for _, name, _ in keys}
    if {p.name for p in target.glob("*.bin")} != expected:
        raise ValueError(f"incomplete build: {target}")
    start_manifest = time.monotonic()
    binaries = {name: {"sha256": sha256_of(target / name), **bin_info(target / name)}
                for name in sorted(expected)}
    (target / "private-manifest.json").write_text(json.dumps({
        "source_sha256": sha256_of(source), "environment": environment,
        "restored_prefix": prefix, "checkpoint_keys": keys, "exports": binaries,
    }))
    return {"wall_s": wall, "cpu_s": usage.ru_utime + usage.ru_stime,
            "peak_rss_kib": usage.ru_maxrss,
            "production_s": phases["CAPR_PREFIX_BEGIN"],
            "prefix_load_s": phases["CAPR_SUFFIX_BEGIN"] - phases["CAPR_PREFIX_BEGIN"],
            "suffix_compile_s": phases["CAPR_EXPORT_BEGIN"] - phases["CAPR_SUFFIX_BEGIN"],
            "suffix_export_s": wall - phases["CAPR_EXPORT_BEGIN"],
            "manifest_s": time.monotonic() - start_manifest}, binaries


def trace_digest(source, bins, output):
    wrapper = """import sys
from pathlib import Path
sys.path.insert(0, '/usr/app/tools')
import oe_pipeline
variant = oe_pipeline.parse_stages(Path(sys.argv.pop(1)))
oe_pipeline.stages = lambda: variant
import oe_full_trace_report
oe_full_trace_report.main()
"""
    subprocess.run([sys.executable, "-c", wrapper, str(source), "--all", "--debug-bins",
                    "--bin-dir", str(bins), "--bin", str(bins / "old_english.bin"),
                    "--output", str(output)], stdout=sys.stderr, check=True)
    _, body = output.read_text(encoding="utf-8").split("\n\n", 1)
    return sha256_of_text(body)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=Path, required=True)
    parser.add_argument("--seed-record", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--image", required=True, help="inspection-derived backend image ID")
    parser.add_argument("--case", choices=CASES + ("missing", "corrupt", "mismatched"), action="append")
    args = parser.parse_args()
    args.out.mkdir(parents=True)
    environment = dict(image=args.image, executable=sha256_of(Path(shutil.which("foma"))),
                       flags=["-l", "-e", "quit"],
                       locale={key: os.getenv(key) for key in
                               ("LANG", "LC_ALL", "LC_CTYPE", "LD_PRELOAD", "LD_LIBRARY_PATH")},
                       driver=sha256_of(Path(__file__)), pipeline=sha256_of(Path(oe_pipeline.__file__)))
    text = SOURCE.read_text()
    seed = args.seed.resolve()
    keys, _ = plan(SOURCE, environment)
    start = time.monotonic()
    manifest = prepare_cache(keys, seed, args.seed_record, args.out)
    print(json.dumps({"seed_manifest_s": time.monotonic() - start,
                      "seed_exports_bytes": sum((seed / name).stat().st_size for _, name, _ in keys),
                      "environment": environment}), flush=True)
    for case in args.case or CASES + ("missing", "corrupt", "mismatched"):
        root = args.out / case
        cold, incremental = root / "cold", root / "incremental"
        cold.mkdir(parents=True)
        incremental.mkdir()
        source = root / "candidate.foma"
        source.write_text(candidate(text, case))
        start = time.monotonic()
        compiler_env = os.environ.copy()
        plan_env = environment
        if case == "runtime":
            compiler_env["LC_ALL"] = "C" if os.getenv("LC_ALL") != "C" else "C.UTF-8"
            plan_env = {**environment, "locale": {**environment["locale"], "LC_ALL": compiler_env["LC_ALL"]}}
        current, definitions = plan(source, plan_env)
        plan_s = time.monotonic() - start
        start = time.monotonic()
        with tempfile.TemporaryDirectory(dir=root) as temp:
            private_seed = seed
            private_manifest = manifest
            if case in ("missing", "corrupt", "mismatched"):
                private_seed = Path(temp)
                fault = keys[-3][1]
                for _, name, _ in keys:
                    if name != fault:
                        (private_seed / name).symlink_to(seed / name)
                if case != "missing":
                    (private_seed / fault).write_bytes(b"corrupt")
                if case == "mismatched":
                    (private_seed / fault).unlink()
                    (private_seed / fault).symlink_to(seed / fault)
                    private_manifest = {**manifest, fault: {**manifest[fault], "key": "wrong"}}
            prefix, reason = restore_prefix(current, private_manifest, private_seed, incremental)
        restore_s = time.monotonic() - start
        if case in ("missing", "corrupt", "mismatched"):
            fresh_time = None  # The fixture has the same source and environment as the cold seed.
            cold = seed
            fresh = {p.name: bin_info(p) for p in seed.glob("*.bin")}
        else:
            fresh_time, fresh = compile_stages(source, cold, current, definitions, 0,
                                                plan_env, compiler_env)
        incremental_time, reused = compile_stages(source, incremental, current, definitions, prefix,
                                                   plan_env, compiler_env)
        proofs = {"serialized": 0, "paired-graph": 0, "different": []}
        start = time.monotonic()
        for name, prior in fresh.items():
            if prior["normalized_sha256"] == reused[name]["normalized_sha256"]:
                proofs["serialized"] += 1
            elif paired_graph_digest(cold / name) == paired_graph_digest(incremental / name):
                proofs["paired-graph"] += 1
            else:
                proofs["different"].append(name)
        comparison_s = time.monotonic() - start
        start = time.monotonic()
        traces = [trace_digest(source, bins, root / f"{label}.trace.txt")
                  for label, bins in (("cold", cold), ("incremental", incremental))]
        data = {"case": case, "prefix": prefix, "reason": reason, "plan_s": plan_s,
                "restore_s": restore_s, "fresh": fresh_time, "incremental": incremental_time,
                "proofs": proofs, "comparison_s": comparison_s,
                "trace_sha256": traces, "trace_comparison_s": time.monotonic() - start}
        print(json.dumps(data), flush=True)
        if proofs["different"] or traces[0] != traces[1]:
            raise SystemExit(f"{case}: incremental graph or derivation identity not established")


if __name__ == "__main__":
    main()
