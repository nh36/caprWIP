#!/usr/bin/env python3
"""Check a compiled representation extension without equating graph inequality with pair inequality."""

import argparse
import json
from pathlib import Path
import tempfile

from foma_semantic_observations import domain_checks, imported, look, native, relation
from foma_composition_experiment import bin_info


def compare(before, after, witnesses=()):
    old, new = imported(before), imported(after)
    result = {"complete": relation(before, after)}
    if result["complete"]["proof"] in {"serialized", "paired-graph"}:
        return result
    with tempfile.TemporaryDirectory() as temporary:
        directory = Path(temporary)
        old_domain = directory / "old-domain.bin"
        new_domain = directory / "new-domain.bin"
        # Materialize the projections separately; importing both full
        # research transducers into the same Foma process can exhaust memory.
        for transducer, domain in ((old, old_domain), (new, new_domain)):
            native(f"regex {transducer}.u;", f"save stack {domain}")
        upper_old, upper_new = imported(old_domain), imported(new_domain)
        added_expression = f"[{upper_new} - {upper_old}]"
        result["domains"] = domain_checks({
            "lost_is_empty": f"[{upper_old} - {upper_new}]",
            "added_is_empty": added_expression,
        })
        restricted = directory / "restricted.bin"
        native(f"regex [{upper_old} .o. {new}];", f"save stack {restricted}")
        result["on_old_domain"] = relation(before, restricted)
        if not result["domains"]["added_is_empty"]:
            added = directory / "added.bin"
            native(f"regex {added_expression};", f"save stack {added}")
            result["added_domain"] = bin_info(added)
            result["added_witnesses"] = look(added, witnesses)
    if witnesses:
        result["forward"] = {"before": look(before, witnesses), "after": look(after, witnesses)}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("witnesses", nargs="*")
    args = parser.parse_args()
    print(json.dumps(compare(args.before, args.after, args.witnesses), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
