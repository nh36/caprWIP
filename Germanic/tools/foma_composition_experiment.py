#!/usr/bin/env python3
"""Cold Foma composition experiment; run from /usr/app in the backend."""

import argparse
from array import array
import gzip
import hashlib
import json
from pathlib import Path
import re
import resource
import shutil
import statistics
import struct
import subprocess
import sys
import tempfile
import time

SOURCE = Path("/usr/app/fsts/germanic.txt")
SANDBOX = SOURCE.with_name("old_english_sandbox.txt")
BUNDLE = "EnglishProtoToOE"
CORE = "OldEnglishCore"
PRODUCTION = frozenset(Path(f"{name}.bin") for name in
                       ("old_english", "english", "dutch", "german"))
APPLICATION = frozenset(Path("germanic-model-bins") / name for name in
                        ("old_english_A.bin", "old_english_B2.bin",
                         "english.bin", "dutch.bin", "german.bin"))
INVENTORIES = ("production", "stages", "canonical", "research", "marker")
SPECIAL_SIGMA = (b"@_EPSILON_SYMBOL_@", b"@_UNKNOWN_SYMBOL_@", b"@_IDENTITY_SYMBOL_@")


def expected_exports(inventory, source=None):
    if inventory in ("research", "marker"):
        return {Path("unrestricted.bin" if inventory == "research" else "marker.bin")}
    if inventory == "production":
        return PRODUCTION
    if inventory not in ("stages", "canonical"):
        raise ValueError(f"unknown export inventory: {inventory}")
    from oe_pipeline import parse_stages
    from capr_runtime import layout

    stages = {Path(stage.snapshot_bin) for stage in parse_stages(source or layout().germanic_fst)
              if stage.kind == "named"}
    return PRODUCTION | stages | (APPLICATION if inventory == "canonical" else set())


def validate_inventory(root, expected):
    actual = {p.relative_to(root) for pattern in ("*.bin", "germanic-model-bins/*.bin")
              for p in root.glob(pattern)}
    if not expected or actual != expected:
        raise ValueError(f"{root}: missing {sorted(expected - actual)}; "
                         f"unexpected {sorted(actual - expected)}")
    if any(not (root / path).is_file() or (root / path).is_symlink() for path in actual):
        raise ValueError(f"{root}: exports must be regular files")


def compose(parts):
    return "\n    .o. ".join(parts)


def replace_definition(text, name, replacement):
    from executable_facts import _blank_comments

    spans = list(re.finditer(rf"(?ms)^define {name}\b.*?;", _blank_comments(text)))
    if len(spans) != 1:
        raise ValueError(f"expected exactly one definition of {name}")
    start, end = spans[0].span()
    return text[:start] + replacement + text[end:]


def prototype(source, strategy, checkpoints):
    sys.path.insert(0, "/usr/app/tools")
    from oe_pipeline import composition_members_of

    text = source.read_text(encoding="utf-8")
    if strategy == "reference":
        return text
    if strategy.startswith("marker-"):
        operation, next_operation, consonant = (
            ("MarkMedialUnits", "MarkClosedMedialHeads", "OEAnyConsonant")
            if "define MarkMedialUnits " in text else ("MPSyll", "MPAccent", "MPC")
        )
        text = text.split(f"define {next_operation} ", 1)[0]
        if strategy == "marker-paired":
            from executable_facts import parse_defines

            old = parse_defines(text)[operation].body
            prefix, singleton = old.rsplit(".o. [", 1)
            if singleton.count("{ᵇ} -> {ᵇ}") != 28:
                raise ValueError("unexpected singleton marker block")
            block = """
    .o. [[0:{ᵇ} [[CONSONANT - {*ɣ}] | {*ɡ} | {*h}] {ᵇ}:0] -> || _ MPV]
];""".replace("CONSONANT", consonant)
            text = replace_definition(text, operation, f"define {operation} " + prefix + block)
        return text + f"\nclear stack\nregex {operation};\nsave stack marker.bin\n"
    laws = composition_members_of(BUNDLE, source)
    *prelude, bundle = composition_members_of(CORE, source)
    if bundle != BUNDLE:
        raise ValueError(f"unexpected {CORE} layout")
    if strategy == "reuse":
        for name in (BUNDLE, CORE, "OldEnglishAfterEpenthesis", "OldEnglishRules",
                     "OldEnglishReflexes", "OldEnglish"):
            text = replace_definition(text, name, "")
        final = re.findall(r"(?m)^regex (S[0-9]+OldEnglishSurface);$", checkpoints)
        if len(final) != 1:
            raise ValueError("unexpected final checkpoint")
        return text.replace("clear stack\nregex English;",
                            checkpoints + "\nclear stack\nregex English;").replace(
                                "regex OldEnglish;", f"regex {final[0]};")
    if strategy == "lazy":
        text = replace_definition(text, BUNDLE,
                                  f"define {BUNDLE}(Input) [\n    "
                                  + compose(["Input", *laws]) + "\n];")
        expr = f"{BUNDLE}([{compose(prelude)}])"
    else:
        text = replace_definition(text, BUNDLE, "")
        if strategy == "group8":
            laws = ["[" + compose(laws[i:i + 8]) + "]"
                    for i in range(0, len(laws), 8)]
        expr = compose([*prelude, *laws])
    return replace_definition(text, CORE, f"define {CORE} {expr};")


def network_header(stream, path):
    if (stream.readline() != b"##foma-net 1.0##\n"
            or stream.readline() != b"##props##\n"):
        raise ValueError(f"unsupported Foma header: {path}")
    props = stream.readline().split()
    if (len(props) != 13 or any(not re.fullmatch(rb"-?\d+", item) for item in props[:-1])
            or int(props[0]) not in (1, 2) or int(props[1]) <= 0 or int(props[2]) <= 0):
        raise ValueError(f"invalid Foma properties: {path}")
    return props


def bin_info(path):
    with gzip.open(path, "rb") as stream:
        props = network_header(stream, path)
        digest = hashlib.sha256(b" ".join(props[:-1]))
        for data in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(data)
    return {"states": int(props[2]), "arcs": int(props[1]),
            "bytes": path.stat().st_size, "normalized_sha256": digest.hexdigest()}


def paired_graph_digest(path, *, validate_only=False):
    """Validate one compiled graph; optionally hash its canonical BFS."""
    with gzip.open(path, "rb") as stream:
        props = network_header(stream, path)
        arc_count, state_count = int(props[1]), int(props[2])
        if stream.readline() != b"##sigma##\n":
            raise ValueError(f"missing Foma sigma: {path}")
        sigma = {}
        seen_symbols = set()
        for line in stream:
            if line == b"##states##\n":
                break
            number, symbol = line.rstrip(b"\n").split(b" ", 1)
            number = int(number)
            if number < 0 or number in sigma or not symbol or symbol in seen_symbols:
                raise ValueError(f"invalid Foma sigma: {path}")
            if (number < len(SPECIAL_SIGMA) and symbol != SPECIAL_SIGMA[number]
                    or symbol in SPECIAL_SIGMA and number != SPECIAL_SIGMA.index(symbol)):
                raise ValueError(f"invalid reserved Foma label: {path}")
            symbol.decode("utf-8")
            sigma[number] = symbol
            seen_symbols.add(symbol)
        else:
            raise ValueError(f"missing Foma state section: {path}")
        symbols = sorted(sigma.values())
        by_symbol = {symbol: rank for rank, symbol in enumerate(symbols)}
        ranks = {number: by_symbol[symbol] for number, symbol in sigma.items()}
        width = len(symbols)
        starts = array("I", [0]) * state_count
        ends = array("I", [0]) * state_count
        labels, targets = array("I"), array("I")
        finals = bytearray([255]) * state_count
        state = None
        seen_labels = set()
        empty_state = False
        records = 0
        for line in stream:
            if line == b"-1 -1 -1 -1 -1\n":
                break
            records += 1
            parts = list(map(int, line.split()))
            if len(parts) in (4, 5):
                if state is not None:
                    ends[state] = len(labels)
                state, final = parts.pop(0), parts.pop()
                if not 0 <= state < state_count or finals[state] != 255 or final not in (0, 1):
                    raise ValueError(f"{path}: unexpected Foma state record: {line!r}")
                starts[state] = len(labels)
                finals[state] = final
                seen_labels.clear()
                empty_state = parts == [-1, -1]
                if empty_state:
                    continue
            elif len(parts) not in (2, 3) or state is None or empty_state:
                raise ValueError(f"unexpected Foma arc record: {line!r}")
            upper, dest = parts[0], parts[-1]
            lower = parts[1] if len(parts) == 3 else upper
            if (not 0 <= dest < state_count or upper not in ranks or lower not in ranks
                    or (props[0] == b"1" and upper != lower)):
                raise ValueError(f"invalid Foma arc: {line!r}")
            label = ranks[upper] * width + ranks[lower]
            if label in seen_labels:
                raise ValueError(f"nondeterministic paired-label graph: {path}")
            seen_labels.add(label)
            labels.append(label)
            targets.append(dest)
        else:
            raise ValueError(f"missing Foma state terminator: {path}")
        if stream.readline() != b"##end##\n" or stream.read(1):
            raise ValueError(f"expected exactly one Foma network: {path}")
        if state is not None:
            ends[state] = len(labels)
        if 255 in finals or (len(labels), records + 1, sum(finals)) != (
            arc_count, int(props[3]), int(props[4])
        ):
            raise ValueError(f"incomplete Foma graph: {path}")
    digest = hashlib.sha256(json.dumps([symbol.hex() for symbol in symbols]).encode())
    queue, numbers = array("I", [0]), array("i", [-1]) * len(finals)
    numbers[0] = 0
    for state in queue:
        if validate_only:
            for index in range(starts[state], ends[state]):
                target = targets[index]
                if numbers[target] == -1:
                    numbers[target] = len(queue)
                    queue.append(target)
            continue
        arcs = sorted(zip(labels[starts[state]:ends[state]], targets[starts[state]:ends[state]]))
        digest.update(struct.pack(">BI", finals[state], len(arcs)))
        for label, target in arcs:
            if numbers[target] == -1:
                numbers[target] = len(queue)
                queue.append(target)
            digest.update(struct.pack(">II", label, numbers[target]))
    if len(queue) != len(finals):
        raise ValueError(f"unreachable Foma states: {path}")
    return digest.hexdigest()


def compare_exports(before, after, expected):
    validate_inventory(before, expected)
    validate_inventory(after, expected)
    result = {}
    for path in sorted(expected):
        if (before / path).samefile(after / path):
            raise ValueError(f"comparison requires independent files: {path}")
        old, new = bin_info(before / path), bin_info(after / path)
        if old["normalized_sha256"] == new["normalized_sha256"]:
            paired_graph_digest(before / path, validate_only=True)
            proof = "serialized"
        else:
            old["paired_graph_sha256"] = paired_graph_digest(before / path)
            new["paired_graph_sha256"] = paired_graph_digest(after / path)
            proof = ("paired-graph" if old["paired_graph_sha256"] == new["paired_graph_sha256"]
                     else "different")
        result[str(path)] = {"before": old, "after": new, "proof": proof}
    return result


def measure_lookup(bins, queries):
    sys.path.insert(0, "/usr/app/tools")
    from oe_pipeline import load_rows

    forward = sorted({row[key] for row in load_rows(Path("data/germanic-aligned-final.tsv"))
                      for key in ("fst_input", "proto_norm")} |
                     {"ggai", "g-géua", "ɣó", "ɣá", "twō", "sáiwalōi", "sáiwalôi"})
    records = []
    for network, inverse in json.loads(queries.read_text(encoding="utf-8")).items():
        for direction, forms, repetitions in (("forward", forward, 64),
                                               ("inverse", inverse, 3)):
            command = ["flookup", *(["-i"] if direction == "forward" else []),
                       str(bins / f"{network}.bin")]
            payload = ("\n".join(forms) + "\n").encode() * repetitions
            startup, batch = [], []
            raw, multiset = hashlib.sha256(), hashlib.sha256()
            for _ in range(3):
                for data, timings in ((b"", startup), (payload, batch)):
                    start = time.monotonic()
                    result = subprocess.run(command, input=data, capture_output=True,
                                            check=True, timeout=90)
                    timings.append(time.monotonic() - start)
                    if data:
                        raw.update(result.stdout)
                        for block in result.stdout.split(b"\n\n"):
                            multiset.update(b"\n".join(sorted(block.splitlines())) + b"\n\n")
            records.append({
                "network": network, "direction": direction, "inputs": len(forms),
                "repetitions": repetitions, "batch_s": batch, "startup_s": startup,
                "median_batch_s": statistics.median(batch),
                "median_startup_s": statistics.median(startup),
                "responses_sha256": raw.hexdigest(),
                "response_multisets_sha256": multiset.hexdigest(),
            })
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("strategy", nargs="?", choices=(
        "reference", "left", "lazy", "group8", "reuse", "marker-reference", "marker-paired"))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--stages", action="store_true")
    mode.add_argument("--research", action="store_true")
    mode.add_argument("--lookup", type=Path, metavar="INVERSE_QUERIES_JSON")
    mode.add_argument("--compare", type=Path, nargs=2, metavar=("BEFORE", "AFTER"))
    parser.add_argument("--inventory", choices=INVENTORIES, help="expected --compare export set")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--source", type=Path)
    args = parser.parse_args()
    if args.compare:
        if args.strategy:
            parser.error("--compare is not a compilation strategy")
        result = compare_exports(*args.compare, expected_exports(args.inventory or "canonical",
                                                                 args.source))
        print(json.dumps(result, sort_keys=True))
        if any(record["proof"] == "different" for record in result.values()):
            raise SystemExit(1)
        return
    if args.inventory:
        parser.error("--inventory requires --compare")
    if args.lookup:
        if args.strategy:
            parser.error("--lookup is not a compilation strategy")
        print(json.dumps(measure_lookup(args.out or Path.cwd(), args.lookup), sort_keys=True))
        return
    if args.strategy is None:
        parser.error("select a compilation strategy or --lookup")
    if args.out and (args.out.exists() or args.out.is_symlink()):
        parser.error("compilation --out must be a new directory")
    args.source = args.source or SOURCE
    if args.research and args.strategy not in ("reference", "lazy"):
        parser.error("--research needs reference or lazy")
    if args.strategy == "reuse" and not args.stages:
        parser.error("reuse requires --stages")
    marker = args.strategy.startswith("marker-")
    if marker and args.stages:
        parser.error("marker probes do not build checkpoints")
    anchor = "source fsts/germanic.txt\n"
    sandbox = SANDBOX.read_text(encoding="utf-8")
    if sandbox.count(anchor) != 1:
        raise ValueError("unexpected checkpoint source")
    checkpoints = sandbox.split(anchor, 1)[1]
    text = prototype(args.source, args.strategy, checkpoints)
    if args.research:
        expr = f"{BUNDLE}(?*)" if f"define {BUNDLE}(Input)" in text else BUNDLE
        text = text.split(f"define {CORE} ", 1)[0] + (
            f"\nclear stack\nregex {expr};\nsave stack unrestricted.bin\n")
    with tempfile.TemporaryDirectory() as work:
        directory = Path(work)
        path = directory / "production.foma"
        path.write_text(text, encoding="utf-8")
        if args.stages and args.strategy != "reuse":
            path = directory / "checkpoints.foma"
            path.write_text("source production.foma\n" + checkpoints, encoding="utf-8")
        start = time.monotonic()
        child = subprocess.Popen(
            ["stdbuf", "-oL", "foma", "-l", path.name, "-e", "quit"],
            cwd=directory, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True,
        )
        diagnostics = []
        for line in child.stdout:
            elapsed = time.monotonic() - start
            print(f"{elapsed:9.3f} {line}", end="", file=sys.stderr, flush=True)
            if re.search(r"\berror\b|not defined|unknown command|not enough", line, re.I):
                diagnostics.append(line)
        status = child.wait()
        wall = time.monotonic() - start
        usage = resource.getrusage(resource.RUSAGE_CHILDREN)
        if status or diagnostics:
            raise SystemExit(f"Foma failed ({status}): {''.join(diagnostics)}")
        inventory = "research" if args.research else "marker" if marker else (
            "stages" if args.stages else "production")
        validate_inventory(directory, expected_exports(inventory, args.source))
        bins = {p.name: bin_info(p) for p in sorted(directory.glob("*.bin"))}
        if args.out:
            args.out.mkdir(parents=True)
            for name in bins:
                shutil.move(directory / name, args.out / name)
        print(json.dumps({
            "strategy": args.strategy, "stages": args.stages,
            "research": args.research, "wall_s": wall,
            "user_s": usage.ru_utime, "sys_s": usage.ru_stime,
            "peak_rss_kib": usage.ru_maxrss,
            "source_sha256": hashlib.sha256(args.source.read_bytes()).hexdigest(),
            "exports": bins,
        }, sort_keys=True))


if __name__ == "__main__":
    main()
