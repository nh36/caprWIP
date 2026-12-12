"""Optional Old English application export; not a scientific build input."""

import hashlib
import re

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
    relocation, seam, apocope = ("PWGmcUnstressedWordFinalIApocope",
                                 "OEStressFootContext", "OEHighVowelApocope")
    if any(order.count(stage) != 1 for stage in (relocation, seam, apocope)):
        raise ValueError("Nonfinal export requires unique SC098, foot seam and SC063 stages")
    foot, hvd = order.index(seam), order.index(apocope)
    facts = parse_defines(text)
    if any(stage not in facts for stage in (relocation, seam, apocope)):
        raise ValueError("Nonfinal export requires defined SC098, foot seam and SC063 stages")
    if (not order.index(relocation) < foot < hvd
            or re.sub(r"\s+", "", facts[seam].body)
            != "SentenceCtx([[0:{*ᶠ}OEPretonicInput]|[EnglishStarAlphabet*-OEPretonicInput]])"
            or not re.search(r"\{\*ᶜ\}:0\s+\[EnglishStarAlphabet - \{\*ᶜ\}\]\*\s+0:\{\*ᶜ\}",
                             facts[relocation].body)):
        raise ValueError("Nonfinal export requires SC098 marker relocation before the pretonic foot seam")
    body = facts[apocope].body
    medial, count = re.subn(r"(?<=HvdLaterGroup\*)\s+_\s+\[\s*\.#\.\s*\|\s*(?=OEAnyConsonant\b)",
                           " _ [", body)
    if count != 1:
        raise ValueError("Nonfinal export requires the outer SC063 final-apocope alternative")
    marks = "|".join("{" + mark + "}" for mark in ANNOTATION_MARKS)
    stages = [
        "NFInput", *order[:foot], "NFRelease", *order[foot:hvd], "NFHvd", *order[hvd + 1:],
    ]
    return text, {
        "NFInput": f"[{{{WEAK_NONFINAL_MARK}}} [?* - [?* [{marks}] ?*]]]",
        "NFRelease": "[[?* - [?* [{*ᶜ}|{*ᵘ}] ?*]] {*ᶜ}:0]",
        "NFHvd": medial,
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
