#!/usr/bin/env python3
"""Generate the private SC079, SC098 and daughter-language review programs."""

import argparse
import json
import re
from pathlib import Path

from executable_facts import parse_defines
from foma_composition_experiment import replace_definition
from oe_pipeline import composition_members_of, parse_stages
from sc047_models import model_orders


SC079 = "OEJLossAfterHeavy"
HVD = "OEHighVowelApocope"
SEAM = "OEStressFootContext"
NONFINAL = "[{ᶜ} [?* - [?* [{ᶜ}|{ᵘ}|{ᶠ}] ?*]]]"
RELEASE = "[[?* - [?* [{*ᶜ}|{*ᵘ}] ?*]] {*ᶜ}:0]"
LONG = "[EnglishStarLongVowel | EnglishStarLongDiphthong]"
SHORT = "[EnglishStarShortVowel | EnglishStarShortDiphthong]"
HEAVY = f"[{LONG} OEAnyConsonant* | {SHORT} OEAnyConsonant+]"
NON_R = "[EnglishStarConsonantNoR | EnglishPalatalConsonant]"


def chain(parts):
    return " .o. ".join(parts)


def scoped_program(source, additions, local=None):
    """Keep the source definition order and native macro declarations."""
    facts = parse_defines(source)
    macros = set(re.findall(r"^define (\w+)\(", source, re.M))
    required = set()

    def include(expression):
        for name in re.findall(r"\b[A-Za-z][A-Za-z0-9_]*\b", expression):
            if name in facts and name not in required:
                required.add(name)
                include(facts[name].body)

    for expression in additions.values():
        include(expression)
    if local:
        for expression in local.values():
            include(expression)
    return "\n".join([
        *(f"define {name}{'' if name in macros else ' '}{fact.body};"
          for name, fact in facts.items() if name in required),
        *(f"define {name} {expression};" for name, expression in (local or {}).items()),
        *(f"define {name} {expression};" for name, expression in additions.items()),
        "",
    ])


def write(out, label, source, cases, local=None):
    (out / (label + ".foma")).write_text(scoped_program(source, cases, local), encoding="utf-8")
    (out / (label + ".json")).write_text(json.dumps(cases, ensure_ascii=False, indent=2) + "\n")


def substitute(order, name, value):
    if order.count(name) != 1:
        raise ValueError(f"expected exactly one {name}")
    return [value if stage == name else stage for stage in order]


def edited(body, old, new):
    if old not in body:
        raise ValueError(f"expected {old!r} in {body!r}")
    return body.replace(old, new)


def nonfinal_recipes(out, source, facts, orders):
    no_final = edited(facts[HVD].body, "[.#. | OEAnyConsonant",
                      "[OEAnyConsonant")
    marked = {"NonfinalInput": NONFINAL, "NonfinalRelease": RELEASE, "NonfinalHvd": no_final}
    for model, order in orders.items():
        seam = order.index(SEAM)
        early = order.index("PWGmcUnstressedWordFinalIApocope")
        hvd = order.index(HVD)
        write(out, f"nonfinal-{model}", source, {
            "NonfinalAdmission": f"[NonfinalInput .o. {order[0]}].u",
            "NonfinalAfterSC098": chain(["NonfinalInput", *order[:early + 1]]),
            "NonfinalAtSeam": chain(["NonfinalInput", *order[:seam]]),
            "NonfinalDecoded": "NonfinalAtSeam .o. NonfinalRelease",
            "NonfinalAtHvd": chain(["NonfinalDecoded", *order[seam:hvd]]),
            "NonfinalAfterHvd": "NonfinalAtHvd .o. NonfinalHvd",
            "NonfinalBeforeSurface": chain(["NonfinalAfterHvd", *order[hvd + 1:-1]]),
            "NonfinalEndpoint": f"NonfinalBeforeSurface .o. {order[-1]}",
        }, marked)
        write(out, f"nonfinal-trace-{model}", source, {
            f"N{index}": name
            for index, name in enumerate(substitute(order, HVD, "NonfinalHvd"))
        }, marked)
        prefix = chain(order[:hvd])
        branch = chain(["NonfinalInput", *order[:seam], "NonfinalRelease", *order[seam:hvd]])
        suffix = chain(order[hvd + 1:])
        for label, expr in {
            "baseline": chain(order),
            "union": f"[[{chain(order)}] | [{branch} .o. NonfinalHvd .o. {suffix}]]",
            "shared": f"[[{prefix} .o. {HVD}] | [{branch} .o. NonfinalHvd]] .o. {suffix}",
        }.items():
            write(out, f"context-cost-{model}-{label}", source, {"Endpoint": expr}, marked)


def sc079_recipes(out, source, orders, modern):
    variants = {
        "JQuantitative": f"[{{*j}} -> 0 || {HEAVY} {NON_R} _]",
        "JVocalicEnding": f"[{{*j}} -> 0 || {HEAVY} {NON_R} _ EnglishStarVocalic]",
    }
    write(out, "sc079-components", source, {"JReference": SC079, **variants})
    for model, order in {**orders, "Modern": modern}.items():
        j = order.index(SC079)
        write(out, f"sc079-{model}", source, {
            "JReference": SC079,
            "JPrefix": chain(order[:j]),
            "JReachable": chain(["JPrefix", SC079]),
            "JQuantReachable": chain(["JPrefix", "JQuantitative"]),
            "JEndingReachable": chain(["JPrefix", "JVocalicEnding"]),
            "JOldEndpoint": chain(["JReachable", *order[j + 1:]]),
            "JQuantEndpoint": chain(["JQuantReachable", *order[j + 1:]]),
            "JEndingEndpoint": chain(["JEndingReachable", *order[j + 1:]]),
            **({f"JTail{index}": name for index, name in enumerate(order[j + 1:], j + 1)}
               if model == "A" else {}),
        }, variants)
    for label, body in {"Reference": None, **variants}.items():
        text = source if body is None else replace_definition(
            source, SC079, f"define {SC079} {body};")
        write(out, f"sc079-Research-{label}", text, {
            "ResearchEndpoint": "EnglishProtoToOE(?*)",
        })


def daughter_recipes(out, source, facts, orders):
    def body(name):
        return facts[name].body

    def require(name):
        return edited(body(name), "[0 | ", "[")

    rhotic = edited(body("EnglishRhoticBreaking"),
        "[{*ɔː} {*r} {*d} EnglishRhoticWeakTail -> {*ɪə} {*r} {*d} EnglishRhoticWeakTail]",
        "[{*ɔː} -> {*ɪə} || _ {*r} {*d} EnglishRhoticWeakTail]")
    rhotic = edited(rhotic,
        "[{*ɔː} {*r} {*d} [0 | {*i} | {*ī}] -> {*ɜː} {*r} {*d} [0 | {*i} | {*ī}]]",
        "[{*ɔː} -> {*ɜː} || _ {*r} {*d}]")
    coloring = "[[" + " | ".join(
        f"{{*{left}}}:{{*{right}}}"
        for left, right in (("a", "æ"), ("e", "ɛ"), ("i", "ə"), ("u", "ɔː"), ("o", "ɔː"))
    ) + "] -> || _ EnglishStarConsonant {*r}]"
    coda = edited(body("GermanStopShift"), "GermanStopShiftCodaRight",
                  "[PGmcStarConsonant | .#.]")
    coda = edited(coda, "_ GermanStopShiftSuffix", "_ GermanStopShiftSuffix .#.")
    # These are counterfactuals, not claims that every nonempty flank is historical.
    guesses = {
        "English": {
            name: require(name) for name in (
                "EnglishGhMarker", "EnglishGhDeletion", "EnglishORaisedFront",
                "EnglishURaisedTargets", "EnglishShortVowelContextual",
                "EnglishPostVocalicRLoss", "EnglishOoLowering", "EnglishStrutRescue")
        } | {"EnglishRhoticBreaking": rhotic, "EnglishRhoticColoring": coloring},
        "German": {
            name: require(name) for name in (
                "GermanStopShiftCodaRight", "GermanXPalatalization", "GermanIuToIi",
                "GermanLongVowelRules", "GermanThemeApocope", "GermanVowelAdjustments")
        } | {"GermanFinalNasalLoss": "[{*ą} -> 0 || _ .#.]",
             "GermanStopShiftStrict": coda},
        "Dutch": {"DutchConsonantRules":
                   "[v -> {f} || .#. _] .o. [w -> {ʋ}, {dj} -> nd, g -> {x}]",
                  "DutchConsonantFinal":
                   "[v -> {f} || _ .#.] .o. [w -> {ʋ}, {dj} -> nd, g -> {x}]"},
    }
    components = {}
    for family, variants in guesses.items():
        order = orders[family]
        write(out, f"{family}-reference", source, {"Endpoint": chain(order)})
        for name, candidate in variants.items():
            if name in ("GermanStopShiftCodaRight", "GermanStopShiftStrict"):
                owner = "GermanStopShift"
            elif name == "DutchConsonantFinal":
                owner = "DutchConsonantRules"
            else:
                owner = name
            components[f"{name}Prior"] = body(owner)
            expression = (edited(body(owner), name, "CandidateComponent")
                          if name == "GermanStopShiftCodaRight" else "CandidateComponent")
            components[f"{name}Proposed"] = expression.replace("CandidateComponent",
                                                                  f"[{candidate}]")
            if owner not in order:
                write(out, name, source, {"ReferenceComponent": name}, {
                    "CandidateComponent": candidate,
                })
                continue
            j = order.index(owner)
            write(out, name, source, {
                "ReferenceComponent": owner,
                "Prefix": chain(order[:j]),
                "ReferenceReachable": f"Prefix .o. {owner}",
                "CandidateReachable": f"Prefix .o. {expression}",
                "Endpoint": chain(["CandidateReachable", *order[j + 1:]]),
            }, {"CandidateComponent": candidate, "CandidateOwner": expression})
    write(out, "daughter-components", source, components)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("family", choices=("sc079", "nonfinal", "daughter", "english-consolidation"))
    args = parser.parse_args()
    source = args.source.read_text(encoding="utf-8")
    facts = parse_defines(source)
    orders = model_orders([stage.foma_identifier for stage in parse_stages(args.source)])
    members = lambda name: composition_members_of(name, args.source)
    modern = ["EnglishProtoInput", "EarlyGermanicConsonantPipeline",
              *members("EnglishPreModernChanges"), *members("EnglishLateShared"),
              *members("EnglishOEToModern"), "RemoveStars", "EnglishSurface"]
    if args.family == "sc079":
        sc079_recipes(args.out, source, orders, modern)
    elif args.family == "nonfinal":
        nonfinal_recipes(args.out, source, facts, orders)
    elif args.family == "english-consolidation":
        for target in ("EnglishVowelRules", "EnglishVowelRulesPreRhotic",
                       "EnglishVowelRulesPostRhotic", "EnglishOFrontContext",
                       "EnglishUFrontContext", "EnglishLMEShortVowelSplit"):
            modern = [member for stage in modern for member in (
                members(stage) if stage == target else [stage])]
        targets = {"EnglishGhDeletion", "EnglishRhoticBreaking", "EnglishRhoticColoring"}
        if not targets <= set(modern):
            raise ValueError("Expected all three consolidation targets in the Modern cascade")
        write(args.out, "english-consolidation", source, {
            label: expr
            for name in sorted(targets)
            for label, expr in (
                (name + "Component", name),
                (name + "Reached", chain(modern[:modern.index(name) + 1])),
            )
        })
    else:
        orders = {
            "English": [name for stage in modern for name in (
                members(stage) if stage == "EnglishVowelRules" else [stage])],
            "German": ["GermanProtoInput", *members("GermanRules"),
                       "GermanSurface", "GermanLengthOrthography"],
            "Dutch": [*members("DutchReflexes"), "DutchSurface"],
        }
        for family, targets in {
            "English": ("EnglishVowelRulesPreRhotic", "EnglishVowelRulesPostRhotic",
                        "EnglishOFrontContext", "EnglishUFrontContext", "EnglishLMEShortVowelSplit"),
            "German": ("GermanEwChain",),
        }.items():
            for target in targets:
                orders[family] = [member for stage in orders[family] for member in (
                    members(stage) if stage == target else [stage])]
        daughter_recipes(args.out, source, facts, orders)


if __name__ == "__main__":
    main()
