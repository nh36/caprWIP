"""Low-vowel loss, final-n exposure and source-backed weak-cell admission."""
import copy
import csv
import functools
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zipfile

import pytest

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / "Germanic/docs/sound_changes/audits/sc047-sc048-evidence"
BASE = "3f2bbd90307e0b4157e8c544da55b1de8f759a93"
FORMAL_BEFORE = "cd2821f41be4c9a8720375f68ed1c51b573e3bf9"
FORMAL_AFTER = "679a3fc33e0bf3f729ade5bca908e906e3d15f4e"
# Paired-graph and canonical-export evidence: capr-formal-correctness-review.
FORMAL_DELTA = "1e78a6af2acc50334095c400395003537afe5169a0bf6716e50888a2b0b018ef"
sys.path.insert(0, str(ROOT / "Germanic/tools"))
from executable_facts import parse_defines
from oe_trace_parse import parse_entries


@functools.lru_cache(maxsize=1)
def baseline_definitions():
    return parse_defines(subprocess.check_output(
        ["git", "show", BASE + ":Germanic/fsts/germanic.txt"], cwd=ROOT, text=True))


@functools.lru_cache(maxsize=1)
def west_saxon_sources():
    return tuple(parse_defines(subprocess.check_output(
        ["git", "show", commit + ":Germanic/fsts/germanic.txt"], cwd=ROOT, text=True))
        for commit in ("575ed741c456ae6076ba3cfa4fac34bb283fdfc6",
                       "56d42581e06c2ca5c8e2b36593083c7ba635b965"))


@functools.lru_cache(maxsize=1)
def foma_elegance_sources():
    return tuple(parse_defines(subprocess.check_output(
        ["git", "show", commit + ":Germanic/fsts/germanic.txt"], cwd=ROOT, text=True))
        for commit in ("59baee495c5ca07a0b538b49cec0b8623b310dda",
                       "789bff8193937bd6eb1f0419f0f508a51e627471"))


def before_foma_elegance(current, names=None):
    """Undo only the reviewed, equivalent source spellings for historical guards."""
    before, after = foma_elegance_sources()
    result = dict(current)
    for name, fact in after.items():
        if names is not None and name not in names:
            continue
        if name in before and fact.definition_raw == before[name].definition_raw:
            continue
        assert current[name].definition_raw == fact.definition_raw, name
        if name in before:
            result[name] = before[name]
        else:
            del result[name]
    return result


def before_foma_composition(current):
    """Undo exactly the admitted-first wrapper, retaining the pinned law order."""
    _, previous = foma_elegance_sources()
    bundle, core = "EnglishProtoToOE", "OldEnglishCore"
    expected = previous[bundle].definition_raw.replace(
        f"define {bundle} [", f"define {bundle} (Input) [ Input .o.", 1)
    assert current[bundle].definition_raw == expected, bundle
    expected = (f"define {core} {bundle}([ "
                "SC047ProtoInput .o. EarlyGermanicConsonantPipeline ]);")
    assert current[core].definition_raw == expected, core
    return {**current, bundle: previous[bundle], core: previous[core]}


@functools.lru_cache(maxsize=1)
def foma_foundation_sources():
    return tuple(parse_defines(subprocess.check_output(
        ["git", "show", commit + ":Germanic/fsts/germanic.txt"], cwd=ROOT, text=True))
        for commit in ("a2321b7fe96be8b4f1f54c0f90891d4b2b5b57b7",
                       "ed5bb82905cb9bfaf66bbe8faa9946669d7f6aaa"))


@functools.lru_cache(maxsize=1)
def before_systematics_source():
    return parse_defines(subprocess.check_output(
        ["git", "show", "aa7a1c4ce3d637e700ab4560e1cfdeeecd8407ee:Germanic/fsts/germanic.txt"],
        cwd=ROOT, text=True))


def before_foma_systematics(current, names=None):
    """Undo only the reviewed stress and weak-tail definitions."""
    changes = {
        "EnglishShortVowelContextual": "3cbb2cae2a0e9bcaa0044940646246e2311db9e378fa5c94fc3bb67784f1c33d",
        "EnglishStrutRescue": "476760a7378585772b7e5e7d03c241b72b0c21766ff9a94b803a751c21711f85",
        "EnglishWeakTailContext": "17507969301310843fb921749e8cec5db2979924f1f2bde7195038ab223345ed",
        "EnglishWeakTailReductions": "8d2ecbd160ce08ee9f5a73a66c34640fb77ca22490189348cb9aea355abbef84",
        "EnglishWeakTailVowel": "85216b15199cef44d598b71d138338f97d6de87366a506488d6f03160ff449d8",
        "OEARestorationWeakTailVowel": "871507fbca924cb85058231018116c0f24422886d6099d992af7ca82e6e3c440",
        "PGmcStarVowel": "5da4e1a8ed648db8a10ebf6baea81fbfece43c3b5af3858a647b291efc98f6d8",
        "pgrmIlaStemTails": "8253e63b19c6eb2b6bdb379e793c114a55a7dcb99e73d40a2277b436dd11327a",
        "pgrmInStemTails": "1ca2ee85e694dfbdea862860ce9ff5764bebf57c85a0569096f4c02afdde839a",
        "pgrmWeakTailVowel": "4b16b387ff6d379352fa647c9b8cd9e7466952abe5c1ebde656859f375987111",
    }
    previous = before_systematics_source()
    result = dict(current)
    for name, digest in changes.items():
        if names is not None and name not in names:
            continue
        assert hashlib.sha256(current[name].definition_raw.encode()).hexdigest() == digest, name
        if name in previous:
            result[name] = previous[name]
        else:
            del result[name]
    return result


@functools.lru_cache(maxsize=1)
def before_conditioning_source():
    return parse_defines(subprocess.check_output(
        ["git", "show", "b63c517ea80493742626ccafd84dc698dcc3a904:Germanic/fsts/germanic.txt"],
        cwd=ROOT, text=True))


def before_conditioning_vocabulary(current, names=None):
    """Keep archived shape guards on the last pre-vocabulary source."""
    shapes = {
        "PGmcStarShortHighVowel": "3ec13c9f3487f37725a43fd5ecb4b4cfcffc6a9bbaab7438c041a0ba6dcc4661",
        "PWGmcUnprotectedPenult": "9e13cd7172e100a130407f6020f2b598a4943fc8108e3b48778e46d39c4d7f26",
        "OEARestorationRightContext": "ef443850948bf4ecbd2bdf2879f6025cb7bacd8e96cf6d34d186cbabf911979d",
        "PNWGmcULoweringIntervening": "5e3aa938439269a778879aac8fe684e807a1a813482cf0ae04f0e386f33ff15a",
        "EnglishStarLabialOrLiquid": "8403681a57950a5819e5e453c1d64fa3450e1b59e5fe9e0b14fab2f2e8f052ca",
        "PWGmcEarlyIApocope": "9150bb68c767fda6e448c9ad9bb9c2ec5d0ae3d4afe4825302441d231c19e3e8",
        "PNWGmcULowering": "f36a5c0d2666d4b1e7bc6e225869495772c03d80b2bb48e7fb4d2625e5f1a1b1",
        "OEARestoration": "76d56cc8df5b4f86dcfbca5ef41fcac0e33ce07dc9be723d845629fbba85cd6e",
        "OEBackMutation": "aba11e98119c63677cb735884dad3e305ff656c7408dd2778abef86b6a71e9bb",
    }
    previous = before_conditioning_source()
    result = before_formal_correctness(current, names)
    for name in shapes if names is None else sorted(set(names).intersection(shapes)):
        digest = shapes[name]
        assert hashlib.sha256(result[name].definition_raw.encode()).hexdigest() == digest, name
        if name in previous:
            result[name] = previous[name]
        else:
            del result[name]
    return result


def normalized_definition(facts, name):
    return facts[name].definition_raw if name in facts else "-"


@functools.lru_cache(maxsize=1)
def formal_transformation():
    before, after = (parse_defines(subprocess.check_output(
        ["git", "show", f"{commit}:Germanic/fsts/germanic.txt"], cwd=ROOT, text=True))
        for commit in (FORMAL_BEFORE, FORMAL_AFTER))
    changed = tuple(name for name in sorted(before.keys() | after.keys())
                    if normalized_definition(before, name) != normalized_definition(after, name))
    delta = "\n".join(f"{name}\t{normalized_definition(after, name)}" for name in changed)
    assert hashlib.sha256(delta.encode()).hexdigest() == FORMAL_DELTA
    return before, after, changed


def before_formal_correctness(current, names=None):
    """Reverse just the relevant, authenticated equivalent spellings."""
    before, after, changed = formal_transformation()
    result = dict(current)
    for name in changed if names is None else sorted(set(names).intersection(changed)):
        assert normalized_definition(current, name) == normalized_definition(after, name), name
        if name in before:
            result[name] = before[name]
        else:
            del result[name]
    return result


def formal_archive():
    """Read the pinned post-campaign tree for historical whole-source assertions."""
    return formal_transformation()[1]


@functools.lru_cache(maxsize=1)
def before_listing_cleanup_source():
    return parse_defines(subprocess.check_output(
        ["git", "show", "2ea7c989cecb9cfe03f8a6feeb11c65acbcbd5b5:Germanic/fsts/germanic.txt"],
        cwd=ROOT, text=True))


def before_foma_listing_cleanup(current, names=None):
    current = before_conditioning_vocabulary(current, names)
    shapes = {
        "PWGmcJGemination": "ddd86a8628ffe28675dcc30a55d4873594a8243033686356b21afc5c3e3c1628",
        "OEIUmlautFronting": "3c3d9756d7967dee1a9b5bce2a65c3ff6f1f8359544ae6d8cb2160e7cdd6b7fd",
        "OEIUmlautDiphthong": "879bc12314f9a3b832a0ab0cbffacd71ec9e16bb57e113839406f7b058750e9d",
    }
    previous = before_listing_cleanup_source()
    result = dict(current)
    for name, digest in shapes.items():
        if names is not None and name not in names:
            continue
        assert hashlib.sha256(current[name].definition_raw.encode()).hexdigest() == digest, name
        result[name] = previous[name]
    return result


def before_foma_foundations(current, names=None):
    """Project back only the exact paired-grammar refactor."""
    current = before_foma_listing_cleanup(current, names)
    current = before_foma_systematics(current, names)
    before, after = foma_foundation_sources()
    result = dict(current)
    for name, fact in after.items():
        if names is not None and name not in names:
            continue
        if name in before and fact.definition_raw == before[name].definition_raw:
            continue
        assert current[name].definition_raw == fact.definition_raw, name
        if name in before:
            result[name] = before[name]
        else:
            del result[name]
    return result


def before_compatibility_retirement():
    """Keep the original source guards on the last compatibility tree."""
    current = before_foma_foundations(formal_archive())
    current = before_foma_elegance(before_foma_composition(current))
    compact = lambda body: "".join(body.split())
    pre_nuclei = parse_defines(subprocess.check_output(
        ["git", "show", "c6575fdfa281030a5631e4d7f4be6dd2553e36e0:Germanic/fsts/germanic.txt"],
        cwd=ROOT, text=True))
    added = {"FinalIju", "MNuc"}
    assert current.keys() == pre_nuclei.keys() | added
    expected = {name: compact(rule.body) for name, rule in pre_nuclei.items()}
    expected["FinalIju"] = "Ctx([{*j}->0||[{*i}|{*í}]_{*u}.#.])"
    expected["MNuc"] = "Ctx([[{*iu}|{*íu}]->{*ēo}]).o.OEDiphthongLeveling"
    expected["EnglishProtoToOE"] = expected["EnglishProtoToOE"].replace(
        ".o.PNWGmcFinalLongORaising", ".o.PNWGmcFinalLongORaising.o.FinalIju")
    expected["EnglishPreModernChanges"] = expected["EnglishPreModernChanges"].replace(
        ".o.OEDiphthongLeveling", ".o.MNuc")
    expected["LabJoin"] = expected["LabJoin"].replace(
        "{*é}{*u}->{*éu}||_.#.", "{*é}{*u}->{*éu}||_.#.,"
        "{*i}{*u}->{*iu}||_.#.,{*í}{*u}->{*íu}||_.#.")
    expected["OEDiphthongLeveling"] = expected["OEDiphthongLeveling"].replace(
        "{*iu}->{*ēo},{*íu}->{*ēo}", "{*iu}->{*īo},{*íu}->{*īo}")
    expected["OEUnstressedLongVowelShortening3"] = expected[
        "OEUnstressedLongVowelShortening3"].replace("?-e", "?-[e|o]")
    for name in current:
        assert compact(current[name].body) == expected[name], name
    current = pre_nuclei
    pre_show = parse_defines(subprocess.check_output(
        ["git", "show", "0aac4f1fb00d1057170c93f0425e6e0b41e53587:Germanic/fsts/germanic.txt"],
        cwd=ROOT, text=True))
    assert pre_show.keys() - current.keys() == {"SC047NarrowAw"}
    assert current.keys() - pre_show.keys() == {"MEndAw"}
    assert {name for name in current.keys() & pre_show.keys()
            if compact(current[name].body) != compact(pre_show[name].body)} == {
                "EnglishProtoToOE", "EarlyEnglishLineChanges", "FW", "PWGmcEndinglessAw"}
    assert compact(current["EnglishProtoToOE"].body) == compact(
        pre_show["EnglishProtoToOE"].body).replace(".o.SC047NarrowAw", "")
    assert compact(current["MEndAw"].body) == compact(pre_show["PWGmcEndinglessAw"].body)
    assert compact(current["EarlyEnglishLineChanges"].body) == compact(
        pre_show["EarlyEnglishLineChanges"].body).replace(".o.PWGmcEndinglessAw", ".o.MEndAw")
    current = pre_show
    pre_labial = parse_defines(subprocess.check_output(
        ["git", "show", "bc1f81b83513805dc021af43e988f44048488f58:Germanic/fsts/germanic.txt"],
        cwd=ROOT, text=True))
    assay = ROOT / "Germanic/docs/sound_changes/literature_dossiers/early-labial-stems"
    labial = parse_defines((assay / "integration.foma").read_text())
    added = {"LabOpenLoss", "LabJoin"}
    assert current.keys() - pre_labial.keys() == added
    assert pre_labial.keys() <= current.keys()
    for name in added:
        assert compact(current[name].body) == compact(labial[name].body), name
    for name in pre_labial:
        expected = compact(pre_labial[name].body)
        if name == "FW":
            expected += ".o." + compact(labial["LabFinalW"].body)
        elif name == "EnglishProtoToOE":
            expected = expected.replace(".o.FW", ".o.FW.o.LabOpenLoss.o.LabJoin")
        assert compact(current[name].body) == expected, name
    current = pre_labial
    pre_dative = parse_defines(subprocess.check_output(
        ["git", "show", "244c1c5f93af09899afbe830e8dc71c0a4b3bcad:Germanic/fsts/germanic.txt"],
        cwd=ROOT, text=True))
    assert current.keys() == pre_dative.keys()
    rule, parser = "PNWGmcAToUBeforeM", "SC047ExtraCell"
    assert {name for name, old in pre_dative.items()
            if compact(old.body) != compact(current[name].body)} == {rule, parser}
    assert compact(current[rule].body) == compact(pre_dative[rule].body).replace(
        "({*i})?({*z})?", "[0|{*i}|{*z}|[{*i}|{*a}]{*z}]",
    )
    assert compact(current[parser].body) == compact(pre_dative[parser].body).replace(
        "i:{*i}d:{*d}ē:{*ē}]",
        "i:{*i}d:{*d}ē:{*ē}|[a:{*a}|u:{*u}]m:{*m}[a:{*a}|i:{*i}]z:{*z}]",
    )
    current = pre_dative
    pre_apocope = parse_defines(subprocess.check_output(
        ["git", "show", "3b7aee11c8d571264564fc161f137e2f86971064:Germanic/fsts/germanic.txt"],
        cwd=ROOT, text=True))
    assert current.keys() == pre_apocope.keys()
    assert {name for name, old in pre_apocope.items()
            if compact(old.body) != compact(current[name].body)} == {"PWGmcEarlyIApocope"}
    current = pre_apocope
    pre_shortening = parse_defines(subprocess.check_output(
        ["git", "show", "b97407eb13abee1ff02a6912e52486428e4393df:Germanic/fsts/germanic.txt"],
        cwd=ROOT, text=True))
    assert current.keys() - pre_shortening.keys() == {"PNWGmcFinalHighShort"}
    assert pre_shortening.keys() <= current.keys()
    assert {name for name, old in pre_shortening.items()
            if compact(old.body) != compact(current[name].body)} == {
                "EnglishProtoToOE", "SC047ExtraCell",
            }
    assert compact(current["EnglishProtoToOE"].body).replace(
        ".o.PNWGmcFinalHighShort", "") == compact(pre_shortening["EnglishProtoToOE"].body)
    assert compact(current["SC047ExtraCell"].body) == (
        compact(pre_shortening["SC047ExtraCell"].body)[:-1]
        + compact("| PGCellRoot [ī:{*ī} | ū:{*ū}]") + "]"
    )
    current = pre_shortening
    pre_u = parse_defines(subprocess.check_output(
        ["git", "show", "842b65c729547a9b93cc37a3c4f4616f59a3473e:Germanic/fsts/germanic.txt"],
        cwd=ROOT, text=True))
    assert current.keys() - pre_u.keys() == {"EarlyDorsalWLossU"}
    assert pre_u.keys() <= current.keys()
    assert {name for name, old in pre_u.items()
            if compact(old.body) != compact(current[name].body)} == {
                "EnglishProtoToOE", "SC047ExtraCell",
            }
    assert compact(current["EnglishProtoToOE"].body).replace(
        ".o.EarlyDorsalWLossU", "") == compact(pre_u["EnglishProtoToOE"].body)
    kw_cell = """| pgrmOnset [pgrmShortVowel | pgrmLongVowel] k:{*k} w:{*w}
        [a:{*a} | u:{*u}] [d:{*d} | ð:{*ð}] [a:{*a} [0 | z:{*z}] | ō:{*ō}]"""
    assert compact(current["SC047ExtraCell"].body) == (
        compact(pre_u["SC047ExtraCell"].body)[:-1] + compact(kw_cell) + "]"
    )
    current = pre_u
    before_geminate = parse_defines(subprocess.check_output(
        ["git", "show", "9ac2b54f5367e34db05d765fa51abd45508f64ca:Germanic/fsts/germanic.txt"],
        cwd=ROOT, text=True))
    assert current.keys() == before_geminate.keys()
    for name, definition in before_geminate.items():
        expected = compact(definition.body)
        if name == "OEPostVelarWLoss":
            assert expected.endswith("EnglishStarVocalic])")
            expected = expected[:-2] + (
                ",EnglishStarVocalic[{*x}|{*ç}][{*x}|{*ç}]_EnglishStarVocalic])")
        assert compact(current[name].body) == expected, name

    retired_call = parse_defines(subprocess.check_output(
        ["git", "show", "50aa5b1a61419e7438227e1d8b7ed34112e05cd9:Germanic/fsts/germanic.txt"],
        cwd=ROOT, text=True))
    assert before_geminate.keys() == retired_call.keys()
    weak_preterite = parse_defines(subprocess.check_output(
        ["git", "show", "d025170ef39772d71768deb52ad1ba24aa9715b0:Germanic/fsts/germanic.txt"],
        cwd=ROOT, text=True))
    weak_cell = "PGCellRoot PGCellStem* [ō:{*ō} [i:{*i} | m:{*m} i:{*i} z:{*z}] | i:{*i} d:{*d} ē:{*ē}]"
    assert weak_preterite.keys() == retired_call.keys()
    for name in retired_call:
        expected = "[pgrmPrefix | 0] " + weak_cell if name == "SC047ExtraCell" else retired_call[name].body
        assert compact(weak_preterite[name].body) == compact(expected), name
    expected = {
        "SC047ExtraCell": "[pgrmPrefix | 0] [" + weak_cell
        + " | pgrmOnset pgrmShortVowel n:{*n} x:{*x} a:{*a} n:{*n} ą:{*ą}]",
        "OEContraction": weak_preterite["OEContraction"].body.replace(
            "[", "[{*īo} {*a} -> {*īo}, {*īo} {*æ} -> {*īo},", 1),
    }
    for name in weak_preterite:
        assert compact(before_geminate[name].body) == compact(
            expected.get(name, weak_preterite[name].body)), name
    previous = parse_defines(subprocess.check_output(
        ["git", "show", "ab20881f795d3a8687d6a5ec90a448818ea48376:Germanic/fsts/germanic.txt"],
        cwd=ROOT, text=True))
    added = {"EnglishPreModernChanges", "EnglishLateShared", "EnglishPreModernCore",
             "SC047NarrowAw", "SC047FinalOi", "SC047FinalIi", "SC047ExtraCell",
             "SC047ProtoInput", "FW", "FON", "FNG"}
    wrapped = {"EnglishProtoToOE", "OldEnglishCore", "EnglishReflexes"}
    assert retired_call.keys() - previous.keys() == added
    assert not previous.keys() - retired_call.keys()
    for name in previous.keys() - wrapped:
        assert compact(retired_call[name].body) == compact(previous[name].body), name
    return previous


def before_sc047_adoption():
    """Authenticate the archived narrow deltas before applying older exact guards."""
    from test_sc059_clause_separation import before_sc059_separation
    current = before_compatibility_retirement()
    before_ws, adopted_ws = west_saxon_sources()
    compact = lambda body: "".join(body.split())
    assert adopted_ws.keys() - before_ws.keys() == {"OEWsIoMerger"}
    assert not before_ws.keys() - adopted_ws.keys()
    assert {name for name in before_ws
            if compact(before_ws[name].body) != compact(adopted_ws[name].body)} == {
                "OEAwLongDiphthong", "OEContraction", "OldEnglishRules"}
    assert current.keys() == adopted_ws.keys()
    for name in adopted_ws:
        assert compact(current[name].body) == compact(adopted_ws[name].body), name
    current = before_sc059_separation(before_ws)
    previous = baseline_definitions()
    extra = """a:{*a} n:{*n} ų:{*ų} |
        a:{*a} m:{*m} a:{*a} z:{*z} |
        a:{*a} m:{*m} m:{*m} a:{*a} z:{*z} |
        o:{*o} n:{*n} m:{*m} i:{*i} z:{*z}"""
    expected = {
        "PGWeakTails": previous["PGWeakTails"].body.rstrip()[:-1] + "|" + extra + "]",
        "OEUnstressedEIContraction": f"FootCtx({previous['OEUnstressedEIContraction'].body})",
        "OEPostVelarWLoss": """Ctx([
            {*w} -> 0 || {*n} {*g} _,
                        EnglishStarVocalic [{*x}|{*ç}] _ EnglishStarVocalic
        ])""",
    }
    assert current.keys() == previous.keys()
    for name in previous:
        body = expected.get(name, previous[name].body)
        assert "".join(current[name].body.split()) == "".join(body.split()), name
    return previous


@functools.lru_cache(maxsize=1)
def archived_observations():
    manifest = json.loads((AUDIT / "manifest.json").read_text())
    assert hashlib.sha256((AUDIT / "experiments.zip").read_bytes()).hexdigest() == (
        manifest["archive_sha256"])
    snapshots = {
        "initial": "sc047-apocope-60dc1031",
        "followup": "sc047-apocope-10c83962",
        "admission": "sc047-apocope-ed090c66",
    }
    with zipfile.ZipFile(AUDIT / "experiments.zip") as archive:
        assert set(archive.namelist()) == set(manifest["members"])
        for name, digest in manifest["members"].items():
            assert hashlib.sha256(archive.read(name)).hexdigest() == digest
        return {name: json.loads(archive.read(root + "/results/observed.json"))
                for name, root in snapshots.items()}


def assert_archived_projection(data):
    observed = archived_observations()
    assert data["base"] == BASE
    for key in ["source_sha256", "corpus_sha256"]:
        assert data[key] == observed["initial"][key]
    assert data["runs"] == {
        name: {
            label: {k: v for k, v in summary.items() if k != "rows"} | {
                "deltas": [r for r in summary["rows"]
                           if r["baseline"] != r["outputs"]]}
            for label, summary in result["corpus"].items()}
        for name, result in observed.items()}
    assert data["cost"] == {name: result["cost"]
                            for name, result in observed.items()}
    admission = observed["admission"]
    assert data["admitted_source_cells"] == dict(zip(
        admission["heldout_labels"],
        admission["queries"]["admission:heldout"]["outputs"], strict=True))
    for sc, before, after in [
        ("SC047", "OEARestoration", "OEHeavySyllableNasalApocope"),
        ("SC048", "OEHeavySyllableNasalApocope", "OESecondaryNasalization"),
    ]:
        rows = [r for r in observed["initial"]["rows"]
                if r["live"][before] != r["live"][after]]
        assert len(data["census"][sc]) == len(rows)
        for summary, original in zip(data["census"][sc], rows, strict=True):
            assert {key: summary[key] for key in original} == original
            assert summary["before"] == original["live"][before]
            assert summary["after"] == original["live"][after]
    path = ROOT / ("Germanic/docs/sound_changes/order_tests/summaries/"
                   "order_sensitivity_first_break_pilot_03_failures.tsv")
    with path.open() as handle:
        historical = [r for r in csv.DictReader(handle, delimiter="\t")
                      if r["change_id"] == "SC047" and r["direction"] == "later"]
    assert len(data["historical_reversal"]) == len(historical)
    for summary, original in zip(data["historical_reversal"], historical, strict=True):
        assert {key: summary[key] for key in original} == original
        word = original["lexical_item"]
        mechanism = ("h-loss/hiatus" if word in {"flee", "slay"} else
                     "extra back mutation" if word in {"steal", "weave"} else
                     "weak-ian tail" if original["baseline_output"].endswith("ian")
                     else "plain an/en")
        assert summary["mechanism"] == mechanism


@functools.lru_cache(maxsize=1)
def report():
    data = json.loads((AUDIT / "evidence.json").read_text())
    assert_archived_projection(data)
    return data


def test_current_census_deletes_short_nasal_a_without_a_weight_or_class_filter():
    entries = parse_entries(
        (ROOT / "Germanic/docs/debug_snapshots/oe_full_trace_report.txt").read_text())
    nasal, secondary = set(), set()
    for entry in entries.values():
        for label, population in [
            ("OEHeavySyllableNasalApocope", nasal),
            ("OESecondaryNasalization", secondary),
        ]:
            i = next(i for i, stage in enumerate(entry.stages) if stage.label == label)
            before, after = entry.stages[i - 1].forms, entry.stages[i].forms
            if before == after:
                continue
            population.add(entry.concept)
            assert len(before) == len(after) == 1
            if label == "OEHeavySyllableNasalApocope":
                assert entry.proto.endswith("ą")
                assert before[0].endswith("*ą")
                assert after == (before[0][:-2],)
            else:
                assert entry.proto.endswith("aną")
                assert before[0].endswith("*a*n")
                assert after == (before[0][:-4] + "*ą*n",)
    expected = report()["census"]
    assert nasal == {r["concept"] for r in expected["SC047"]} - {"deer", "net", "hue"} | {"see", "straw"}
    assert secondary == {r["concept"] for r in expected["SC048"]} | {"see"}
    assert {"thatch", "horn", "bake", "bind", "hay"} <= nasal
    assert {"bake", "bind", "sow", "betray"} <= secondary
    assert not {"flask", "rainbow", "earthly"} & nasal
    assert not {"thatch", "horn", "bast", "do", "flask"} & secondary


def test_archived_matrix_authenticates_execution_and_distinct_mechanisms():
    data = report()
    for path in [
        ("runs", "initial", "early_loss", "changed"),
        ("runs", "initial", "47-48-46", "deltas", 0, "outputs"),
        ("census", "SC047", 0, "final"),
        ("admitted_source_cells", "guma_acc_RTaylor"),
    ]:
        altered = copy.deepcopy(data)
        parent = altered
        for key in path[:-1]:
            parent = parent[key]
        parent[path[-1]] = None
        with pytest.raises(AssertionError):
            assert_archived_projection(altered)
    initial = data["runs"]["initial"]
    assert initial["early_loss"]["changed"] == 0
    assert initial["47-46-48"]["changed"] == 0
    assert initial["47-48-46"]["changed"] == 7
    assert initial["48-47-46"]["changed"] == 89
    assert initial["before_SC023_negative"]["rejected"] == 1
    assert [r["concept"] for r in initial["before_SC023_negative"]["deltas"]
            if not r["outputs"]] == ["do"]
    followup = data["runs"]["followup"]
    assert followup["early_coda_i_onset_restore"]["changed"] == 0
    assert followup["direct_strict_WS"]["changed"] == 0
    assert initial["nasal_after_back_WS"]["changed"] == 2
    assert followup["nasal_after_back_strict_WS"]["changed"] == 0
    assert data["runs"]["admission"]["after_rhotacism"]["changed"] == 0
    assert {r["lexical_item"] for r in data["historical_reversal"]} == (
        {r["concept"] for r in data["census"]["SC048"]} - {"sow", "betray"})


def test_only_the_source_backed_productive_input_tails_change():
    before_sc047_adoption()


def test_formal_projection_authenticates_only_approved_replacements():
    before, after, changed = formal_transformation()
    assert before_formal_correctness(after) == before | {
        name: after[name] for name in after if name not in changed}
    guarded = "OEJLossAfterHeavy"
    unrelated = "DutchConsonantRules"
    assert guarded in changed and unrelated not in changed
    live = parse_defines(subprocess.check_output(
        ["git", "show", "23ad59d8e26891cf70bc0dacbfe8f5bae718453a:Germanic/fsts/germanic.txt"],
        cwd=ROOT, text=True))
    projected = before_formal_correctness(live, {guarded})
    assert projected[guarded] == before[guarded]
    assert projected[unrelated] == live[unrelated]
    new = parse_defines(f"define {guarded} 0; define {unrelated} 0;")
    live[unrelated] = new[unrelated]
    assert before_formal_correctness(live, {guarded})[unrelated] == new[unrelated]
    live[guarded] = new[guarded]
    with pytest.raises(AssertionError, match=guarded):
        before_formal_correctness(live, {guarded})
    # A successor verdict replaces its owning live assertion; it does not
    # get reverse-projected through an equivalence it no longer satisfies.
    assert before_formal_correctness(live, {unrelated})[guarded] == new[guarded]
    assert formal_archive()[guarded] == after[guarded]


@pytest.mark.runtime
def test_live_gate_accepts_unselected_source_cells_without_repairing_their_histories():
    from capr_runtime import check_build_manifest, layout, run_in_runner
    import oe_pipeline
    assert check_build_manifest(
        oe_pipeline.expected_snapshot_bins() + ["old_english.bin"], layout()) == []
    forms = ["gúmanų", "gúmamaz", "gúmammaz", "gúmonmiz", "gúmonų", "gúmaniz",
             "gárwidē", "stráwidē", "léwidē", "gagárwidē", "wúndōdē", "gárwudē",
             "θínxaną", "p", "-"]
    gate = oe_pipeline.stage_for("SC047ProtoInput").snapshot_bin
    result = run_in_runner(
        "flookup -i " + gate, input="\n".join(forms) + "\n",
        text=True, capture_output=True, check=True, timeout=120)
    observed = {form: [] for form in forms}
    for line in result.stdout.splitlines():
        if line.strip():
            form, output = line.split("\t", 1)
            if output != "+?" and output not in observed[form]:
                observed[form].append(output)
    for form in forms:
        assert observed[form] == (
            [] if form in {"gárwudē", "p", "-"} else ["*" + "*".join(form)])
    # Admission is not evidence that the whole paradigm is implemented.
    candidate = report()["admitted_source_cells"]
    assert candidate["guma_acc_RTaylor"] == ["gumn"]
    assert candidate["guma_acc_Fulk_PGmc"] == ["guman"]
