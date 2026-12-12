#!/usr/bin/env python3
"""Compare private semantic-review exports; run inside the pinned backend."""

import argparse
import gzip
import itertools
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from functools import lru_cache

from capr_runtime import layout
from foma_composition_experiment import bin_info, paired_graph_digest
from foma_semantic_experiment import HVD, NONFINAL, RELEASE, SC079, SEAM, chain
from oe_pipeline import load_rows, parse_stages, snapshot_bin_name
from sc047_models import FROZEN, apply_stage, model_orders, read_cells, selections


def look(path, forms, forward=True):
    if not forms:
        return {}
    result = subprocess.run(
        ["flookup", *(["-i"] if forward else []), str(path)],
        input="".join(form + "\n" for form in forms),
        text=True, capture_output=True, check=True,
    )
    blocks = result.stdout.rstrip("\n").split("\n\n")
    if len(blocks) != len(forms):
        raise ValueError(f"Lookup lost alignment in {path}")
    return {form: sorted(value for line in block.splitlines()
                         if (value := line.partition("\t")[2]) != "+?")
            for form, block in zip(forms, blocks)}


def relation(left, right):
    a, b = map(bin_info, (left, right))
    if a["normalized_sha256"] == b["normalized_sha256"]:
        paired_graph_digest(left, validate_only=True)
        return {"proof": "serialized", "before": a, "after": b}
    for path, record in ((left, a), (right, b)):
        record["paired_graph_sha256"] = graph_digest(path)
    return {"proof": ("paired-graph" if a["paired_graph_sha256"] ==
                      b["paired_graph_sha256"] else "unequal-paired-graphs"),
            "before": a, "after": b}


graph_digest = lru_cache(maxsize=32)(paired_graph_digest)


def inverse_summary(path, surface, witness):
    query = (surface + "\n").encode()
    sought = witness.encode()
    paths = 0
    found = False
    with tempfile.TemporaryFile() as results:
        with subprocess.Popen(["flookup", str(path)], stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE) as process:
            process.stdin.write(query)
            process.stdin.close()
            for line in process.stdout:
                _, separator, value = line.rstrip(b"\n").partition(b"\t")
                if separator and value != b"+?":
                    paths += 1
                    found |= value == sought
                    results.write(value + b"\n")
            if process.wait() != 0:
                raise RuntimeError(f"Foma inverse failed for {path}")
        results.seek(0)
        with subprocess.Popen(["sort", "-u", "-S", "16M"], stdin=results,
                              stdout=subprocess.PIPE, env=os.environ | {"LC_ALL": "C"}) as sort:
            distinct = sum(1 for _ in sort.stdout)
            if sort.wait() != 0:
                raise RuntimeError("Unable to count distinct Foma inverse candidates")
    return distinct, paths, found


def comparison(old, new, inputs, *, forward_outputs=None, longer_witness=False):
    a, b = forward_outputs or (look(old, inputs), look(new, inputs))
    changes = {form: [a[form], b[form]] for form in inputs if set(a[form]) != set(b[form])}
    inverse = {}
    if changes:
        pairs = ((form, out) for form in changes for out in sorted(set(a[form]) ^ set(b[form])))
        witness, output = max(pairs, key=lambda pair: len(pair[1])) if longer_witness else next(pairs)
        x, y = (inverse_summary(path, output, witness) for path in (old, new))
        inverse = {"surface": output, "input": witness, "prior_count": x[0],
                   "new_count": y[0], "prior_paths": x[1], "new_paths": y[1],
                   "prior_contains": x[2], "new_contains": y[2]}
    return {"query_count": len(inputs), "changed_sets": len(changes),
            "changed_multisets": sum(a[f] != b[f] for f in inputs),
            "examples": dict(itertools.islice(changes.items(), 25)), "inverse": inverse}


def sweep():
    return ["".join(parts) for parts in itertools.product(
        ("", "ga", "an", "un", "bi"), ("", "b", "k", "n", "r", "f", "w", "l"),
        ("a", "á", "á", "e", "é", "i", "í", "u", "ú", "ai", "ā", "ī", "ǭ", "au"),
        ("", "b", "d", "g", "k", "n", "r", "f", "w", "l", "kk", "rk", "kr", "ng"),
        ("jaz", "ją", "jô", "jō", "jiz", "janą", "jan", "ja", "j", "jis", "niz"),
    )]


def j_results(root, rows, orders, requested):
    results = {}
    with gzip.open(FROZEN, "rt", encoding="utf-8") as stream:
        frozen = json.load(stream)["corpus"]
    controls = ("*k*j*a", "*a*k*j*a", "*ā*k*j*a", "*a*r*k*j*a", "*ie*k*j*a",
                "*īe*k*j*a", "*a*k*k*j*a", "*a*k*k*j", "*a*k*r*j*a")
    for model in requested or ("A", "B2", "Modern"):
        path = root / f"sc079-{model}-bins"
        cells = selections(frozen, read_cells(), model) if model != "Modern" else {}
        queries = {row["row_id"]: cells.get(row["row_id"], {}).get(
            "selected_input", row["fst_input"]) for row in rows}
        records = {}
        reference = path / "JOldEndpoint.bin"
        parts = root / "sc079-components-bins"
        for variant, component in (("Quant", "JQuantitative"), ("Ending", "JVocalicEnding")):
            target = path / f"J{variant}Endpoint.bin"
            rule, proposed = parts / "JReference.bin", parts / f"{component}.bin"
            selected_inputs = sorted(set(queries.values()))
            before_lookup, after_lookup = (look(p, selected_inputs) for p in (reference, target))
            case = {
                "constituent": relation(rule, proposed),
                "reachable": relation(path / "JReachable.bin", path / f"J{variant}Reachable.bin"),
                "endpoint": relation(reference, target),
                "selected": comparison(reference, target, selected_inputs,
                                       forward_outputs=(before_lookup, after_lookup)),
                "synthetic": comparison(reference, target, sorted(set(sweep()))),
                "constituent_controls": [look(p, controls) for p in (rule, proposed)],
            }
            case["selected"]["rows"] = len(queries)
            case["selected"]["changed_rows"] = {
                key: [before_lookup[form], after_lookup[form]] for key, form in queries.items()
                if set(before_lookup[form]) != set(after_lookup[form])
            }
            if model != "Modern":
                order = orders[model]
                first = order.index(SC079)
                before = apply_stage(path / "JPrefix.bin", {k: [v] for k, v in queries.items()})
                old = apply_stage(rule, before)
                new = apply_stage(proposed, before)
                staged = {SC079: {key: [old[key], new[key]] for key in queries
                                  if old[key] != new[key]}}
                for i, stage in enumerate(order[first + 1:], first + 1):
                    tail = root / "sc079-A-bins" / f"JTail{i}.bin"
                    old, new = apply_stage(tail, old), apply_stage(tail, new)
                    staged[stage] = {key: [old[key], new[key]] for key in queries
                                     if old[key] != new[key]}
                case["trace"] = {"inputs": len(queries), "shared_prefix_checkpoints": first,
                                 "deltas": staged}
            records[variant] = case
        results[model] = records
    return results


def research_results(root, rows, orders):
    def endpoint(label):
        return root / f"sc079-Research-{label}-bins/ResearchEndpoint.bin"

    old = endpoint("Reference")
    canonical = root / "exact-research/unrestricted.bin"
    baseline = bin_info(canonical)
    reference = bin_info(old)
    if reference["normalized_sha256"] != baseline["normalized_sha256"]:
        raise ValueError("Unrestricted experiment reference differs from canonical export")
    early = snapshot_bin_name(orders["A"][1])
    raw = sorted({row["fst_input"] for row in rows} |
                 {"anajan", "anajaną", "abjiz", "abjō", "aikkjan", "burdiz"})
    inputs = sorted({value for values in look(root / "exact-stages" / early, raw).values()
                     for value in values})
    reference_outputs = look(old, inputs)
    cases = {}
    for label in ("JQuantitative", "JVocalicEnding"):
        path = endpoint(label)
        new = look(path, inputs)
        changed = {form: [reference_outputs[form], new[form]] for form in inputs
                   if set(reference_outputs[form]) != set(new[form])}
        cases[label] = {"export": bin_info(path), "changed_strings": changed,
                        "changed_multisets": sum(reference_outputs[f] != new[f] for f in inputs)}
    return {"reference": reference, "query_count": len(inputs), "cases": cases}


def native(*commands):
    result = subprocess.run(
        ["foma", *(item for cmd in (*commands, "quit") for item in ("-e", cmd))],
        text=True, capture_output=True, check=True,
    )
    if "error" in result.stdout.lower() or result.stderr.strip():
        raise RuntimeError(result.stdout + result.stderr)
    return result.stdout


def imported(path):
    return f'@"{path.resolve()}"'


def domain_checks(expressions):
    checks = {}
    for name, expression in expressions.items():
        output = native(f"regex {expression};", "test null")
        values = re.findall(r"([01]) \(1 = TRUE, 0 = FALSE\)", output)
        if len(values) != 1:
            raise RuntimeError(f"{name}: {output}")
        checks[name] = values == ["1"]
    return checks


def nonfinal_results(root, rows, orders):
    from foma import FST
    from oe_input_context import board_context, lexical_fst

    forms = ("ízwiz", "umbi", "fūri", "gástiz", "ríki", "galáubijaną", "régna-bùgô",
             "θūs-èndi", "wír-àldiz", "gariki", "gaříki", "furi", "fūri", "nonsense",
             "ᶜumbi", "ᵘízwiz", "umbiᶜ", "umbiᶠ")
    controls = sorted({context + form for context in ("", "ᵘ", "ᶜ") for form in forms})
    marked = sorted({"ᶜ" + row["proto_norm"] for row in rows} |
                    {form for form in controls if form.startswith("ᶜ")})
    result = {}
    for model, order in orders.items():
        path = root / f"nonfinal-{model}-bins"
        refs = {name: imported(path / f"Nonfinal{name}.bin") for name in (
            "Admission", "AfterSC098", "AtSeam", "Decoded", "AtHvd", "AfterHvd",
            "BeforeSurface", "Endpoint")}
        original = root / f"sc079-{model}-bins/JOldEndpoint.bin"
        prior = imported(original)
        props = {"old_nonfinal_empty": f"[{{ᶜ}} ?*] & {prior}.u",
                 "old_new_overlap_empty": f"{prior}.u & {refs['Endpoint']}.u",
                 "extension_outside_admission_empty": f"{refs['Endpoint']}.u - {refs['Admission']}",
                 "extension_outside_single_mark_empty": f"{refs['Endpoint']}.u - {NONFINAL}"}
        buckets = {}
        past = refs["Admission"]
        for stage in ("AfterSC098", "AtSeam", "Decoded", "AtHvd", "AfterHvd",
                      "BeforeSurface", "Endpoint"):
            difference = f"[{past} - {refs[stage]}.u]"
            props[f"no_loss_through_{stage}"] = difference
            buckets[stage] = difference
            past = refs[stage] + ".u"
        domains = domain_checks(props)
        assert all(domains[key] for key in list(props)[:4]), domains
        lane = path / "NonfinalEndpoint.bin"
        union = root / f"nonfinal-union-{model}.bin"
        native(f"regex [{prior} | {imported(lane)}];", f"save stack {union.resolve()}")
        wrapped = lexical_fst(FST.load(str(union)), "Old_English")
        assert hasattr(wrapped, "network")
        ctx = board_context({"wordStress": "unstressed", "phonologicalFinality": "nonfinal",
                             "checkpoint": "SC098"})
        assert set(wrapped.apply_down("ízwiz", ctx)) == {"īei"}
        assert "ízwiz" in wrapped.apply_up("īei", ctx)
        board = {}
        for stress, edge in (("stressed", "final"), ("unstressed", "final"),
                             ("unstressed", "nonfinal")):
            context = board_context({"wordStress": stress, "phonologicalFinality": edge,
                                     "checkpoint": "SC098"})
            board[f"{stress}-{edge}"] = {
                form: sorted(wrapped.apply_down(form, context)) for form in forms}
        stages = root / f"nonfinal-trace-{model}-bins"
        states = {form: [form] for form in marked}
        losses = {}
        for i, stage in enumerate(order):
            if stage == SEAM:
                decoded = {key: [f[:-2] for f in values if f.endswith("*ᶜ") and
                                 "*ᶜ" not in f[:-2] and "*ᵘ" not in f]
                           for key, values in states.items()}
                lost = [key for key in states if states[key] and not decoded[key]]
                if lost:
                    losses["NonfinalRelease"] = {"count": len(lost), "examples": lost[:12]}
                states = decoded
            new = apply_stage(stages / f"N{i}.bin", states)
            lost = [key for key in states if states[key] and not new[key]]
            if lost:
                losses[stage] = {"count": len(lost), "examples": lost[:12]}
            states = new
        assert all(set(out) == set(states[form]) for form, out in look(lane, marked).items())
        architectures = {}
        for label in ("shared", "union"):
            candidate = root / f"context-cost-{model}-{label}-bins/Endpoint.bin"
            if candidate.exists():
                architectures[label] = relation(union, candidate)
        result[model] = {"domain_observations": domains, "rejection_partition": buckets,
                         "panels": {"forms": len(marked), "first_loss": losses},
                         "native": look(union, controls), "board": board,
                         "union": bin_info(union), "architectures": architectures}
    return result


def nonfinal_stage_partitions(root, orders):
    result = {}
    for model, order in orders.items():
        start = order.index(SEAM)
        stage_bins = root / f"nonfinal-trace-{model}-bins"
        checkpoints = root / f"nonfinal-{model}-bins"
        partitions = root / f"nonfinal-loss-{model}"
        partitions.mkdir(exist_ok=True)
        program = partitions / "losses.foma"
        commands = [f"define NFPrev {imported(checkpoints / 'NonfinalDecoded.bin')};"]
        for i in range(start, len(order)):
            commands.extend((
                f"define NFNext [NFPrev .o. {imported(stage_bins / f'N{i}.bin')}];",
                "clear stack", "regex [NFPrev.u - NFNext.u];", "test null",
                f"save stack {partitions / f'loss-{i:03d}.bin'}",
                "define NFPrev NFNext;", "undefine NFNext",
            ))
        final = partitions / "endpoint.bin"
        commands.extend(("clear stack", "regex NFPrev;", f"save stack {final}"))
        program.write_text("\n".join(commands) + "\n", encoding="utf-8")
        completed = subprocess.run(["foma", "-l", str(program), "-e", "quit"],
                                   text=True, capture_output=True, check=True)
        (partitions / "compiler.log").write_text(completed.stdout, encoding="utf-8")
        checks = re.findall(r"([01]) \(1 = TRUE, 0 = FALSE\)", completed.stdout)
        if len(checks) != len(order) - start or re.search(r"\berror\b", completed.stdout, re.I):
            raise RuntimeError(completed.stdout + completed.stderr)
        nonempty = {stage: str(partitions / f"loss-{i:03d}.bin")
                    for i, (stage, check) in enumerate(zip(order[start:], checks), start)
                    if check == "0"}
        result[model] = {"stages": nonempty,
                         "endpoint": relation(checkpoints / "NonfinalEndpoint.bin", final)}
    return result


def daughter_results(root, rows, requested):
    all_daughter = sorted({row["proto_norm"] for row in rows} | set(sweep()) |
                          {"ava", "awa", "ag", "adja", "bąō", "bąaz", "burdiz", "bardăz",
                           "akraz", "brankraz", "bekrar", "bikabj", "vav"})
    result = {}
    components = root / "daughter-components-bins"
    for exported in sorted(components.glob("*Prior.bin")):
        name = exported.stem.removesuffix("Prior")
        if requested and name not in requested:
            continue
        path = root / f"{name}-bins"
        family = next((prefix for prefix in ("English", "German", "Dutch")
                       if name.startswith(prefix) and not name.endswith("reference")), None)
        if family is None:
            continue
        reference = root / f"{family}-reference-bins/Endpoint.bin"
        component = relation(components / f"{name}Prior.bin",
                             components / f"{name}Proposed.bin")
        inventory = json.loads((root / f"{name}.json").read_text(encoding="utf-8"))
        if "Endpoint" not in inventory:
            result[name] = {"component": component, "live_consumer": False}
            continue
        endpoint = relation(reference, path / "Endpoint.bin")
        result[name] = {"component": component, "endpoint": endpoint,
                        "reachable": relation(path / "ReferenceReachable.bin",
                                              path / "CandidateReachable.bin"),
                        "sweep": comparison(reference, path / "Endpoint.bin", all_daughter,
                                            longer_witness=True)}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("family", choices=("sc079", "research", "nonfinal",
                                          "nonfinal-losses", "daughter"))
    parser.add_argument("--j-model", action="append", choices=("A", "B2", "Modern"))
    parser.add_argument("--daughter-rule", action="append")
    args = parser.parse_args()
    root = args.directory.resolve()
    orders = model_orders([stage.foma_identifier for stage in parse_stages(root / "reference.foma")])
    rows = load_rows(layout().corpus_tsv)
    if args.family == "sc079":
        observations = j_results(root, rows, orders, args.j_model)
    elif args.family == "research":
        observations = research_results(root, rows, orders)
    elif args.family == "nonfinal":
        observations = nonfinal_results(root, rows, orders)
    elif args.family == "nonfinal-losses":
        observations = nonfinal_stage_partitions(root, orders)
    else:
        observations = daughter_results(root, rows, args.daughter_rule)
    print(json.dumps(observations, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
