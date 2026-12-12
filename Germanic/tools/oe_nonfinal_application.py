"""Optional Old English application export; not a scientific build input."""

import hashlib

from capr_runtime import layout
from executable_facts import parse_defines
from foma_semantic_experiment import scoped_program
from oe_input_context import ANNOTATION_MARKS, WEAK_NONFINAL_MARK
from oe_pipeline import parse_stages
from sc047_models import editor_source, model_orders


def definition(model):
    source = layout().germanic_fst
    text = source.read_text(encoding="utf-8")
    order = model_orders([stage.foma_identifier for stage in parse_stages(source)])[model]
    foot = order.index("OEStressFootContext")
    hvd = order.index("OEHighVowelApocope")
    body = parse_defines(text)[order[hvd]].body
    edge = "[.#. | OEAnyConsonant"
    if foot >= hvd or body.count(edge) != 1:
        raise ValueError("Expected the nonfinal release before the SC063 final alternative")
    marks = "|".join("{" + mark + "}" for mark in ANNOTATION_MARKS)
    stages = [
        "NFInput", *order[:foot], "NFRelease", *order[foot:hvd], "NFHvd", *order[hvd + 1:],
    ]
    return text, {
        "NFInput": f"[{{{WEAK_NONFINAL_MARK}}} [?* - [?* [{marks}] ?*]]]",
        "NFRelease": "[[?* - [?* [{*ᶜ}|{*ᵘ}] ?*]] {*ᶜ}:0]",
        "NFHvd": body.replace(edge, "[OEAnyConsonant"),
        "CAPRNonfinal": " .o. ".join(stages),
    }


def export(filename):
    return f"\nclear stack\nregex CAPRNonfinal;\nsave stack {filename}\n"


def standalone_program(model, filename):
    source, expressions = definition(model)
    return scoped_program(source, {}, expressions) + export(filename) + "quit\n"


def recipe_digest(program):
    return hashlib.sha256(program.encode("utf-8")).hexdigest()


def contextual_editor_source(model):
    _, expressions = definition(model)
    definitions = "".join(f"define {name} {body};\n" for name, body in expressions.items())
    return editor_source(model).removesuffix("\nquit\n") + "\n" + definitions + export(
        "old_english_nonfinal.bin") + "quit\n"
