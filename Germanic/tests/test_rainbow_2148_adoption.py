"""The adopted rainbow history changes its route, not its selected endpoint."""
import gzip
import csv
import importlib.util
import json
from pathlib import Path
import shlex
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
ASSAY = ROOT / "Germanic/docs/sound_changes/audits/rainbow-2148-adoption"
sys.path.insert(0, str(ROOT / "Germanic/tools"))
from capr_runtime import run_in_runner
from executable_facts import parse_defines
from historical_sc035 import historical_runtime
from test_lexical_editorial_publication import (
    assert_nightmare_index_delta, assert_final_nasal_index_delta,
    assert_flask_nompl_index_delta, assert_sc083_sc053_index_delta,
    assert_sc086_index_delta, assert_weak_preterite_index_delta,
    without_early_labial_and_shortening_index_deltas,
)

# The adoption commit: replaying its frozen capture must pin both the adopted
# FST and the 389-row corpus of that moment (later admissions are separate).
ADOPTION = "2c5b139c54490a32482ef48ff4107b928460865a"


def read(name):
    with gzip.open(ASSAY / f"{name}.json.gz", "rt") as handle:
        return json.load(handle)


def test_only_the_authorized_clause_changes_and_no_order_or_scientific_field():
    from test_sc047_adjudication import before_conditioning_vocabulary
    before, after = read("before"), read("after")
    base = subprocess.check_output(
        ["git", "show", before["base_commit"] + ":Germanic/fsts/germanic.txt"],
        cwd=ROOT, text=True)
    assert {name: value.body for name, value in parse_defines(base).items()} == (
        before["definitions"])
    spec = importlib.util.spec_from_file_location("rainbow_capture", ASSAY / "capture.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    compared = dict(after)
    module.compare(before, compared)
    assert compared == after
    old = "".join(before["definitions"]["PNWGmcULowering"].split())
    new = "".join(after["definitions"]["PNWGmcULowering"].split())
    clause = ("Ctx([{*ù}->{*ò}||_[EnglishStarConsonantNoJ-EnglishStarNasal]"
              "EnglishStarConsonantNoJ*EnglishStarNonHighVowel])")
    assert new == "[" + old + ".o." + clause + "]"
    current = before_conditioning_vocabulary(
        parse_defines((ROOT / "Germanic/fsts/germanic.txt").read_text()),
        {"PNWGmcULowering"})
    assert current["PNWGmcULowering"].body == after["definitions"]["PNWGmcULowering"]


def test_firing_transfer_and_every_rainbow_stage():
    before, after = read("before"), read("after")
    assert len(after["rows"]) == 389
    assert len(after["immutable380_rows"]) == 380
    assert len(after["transitions"]) == 109
    assert len(after["mismatch_ids"]) == 8
    for report in (before, after):
        assert all(len(value) == 1 for value in report["selected_final"])
        assert sum(value == [row["counterpart"]] for row, value in
                   zip(report["rows"], report["selected_final"])) == 381
    index = next(i for i, row in enumerate(after["rows"])
                 if row["row_id"] == "2148")
    changed = {}
    previous = [after["selected_inputs"][index]]
    for step in after["transitions"]:
        value = step["selected_states"][index]
        assert len(value) == 1
        if value != previous:
            changed[step["stage"]] = value[0]
        previous = value
    assert changed == {
        "EnglishProtoInput": "*r*é*g*n*a*b*ù*g*ô",
        "PNWGmcULowering": "*r*é*g*n*a*b*ò*g*ô",
        "OECompoundLinkingSyncope": "*r*é*g*n*b*ò*g*ô",
        "OEStripSecondaryStress": "*r*é*g*n*b*o*g*ô",
        "OEVelarPalatalization": "*r*é*ʝ*n*b*o*g*ô",
        "OEUnstressedLongVowelShortening": "*r*é*ʝ*n*b*o*g*a",
        "OEPalatalFricativeMerger": "*r*é*j*n*b*o*g*a",
        "OldEnglishOrthography": "*r*éġ*n*b*o*g*a",
        "OldEnglishRemoveStars": "reġnboga",
    }
    for stage, counts in [("PNWGmcULowering", (39, 40)),
                          ("OEMedUnstressedULowering", (11, 10))]:
        old, new = [next(s for s in r["transitions"] if s["stage"] == stage)
                    for r in (before, after)]
        assert (len(old["changes"]), len(new["changes"])) == counts
        delta = {r["row_id"] for r in old["changes"]} ^ {
            r["row_id"] for r in new["changes"]}
        assert delta == {"2148"}
    for row_id in ("1963", "2060", "2063", "2201", "2302"):
        i = next(i for i, row in enumerate(after["rows"]) if row["row_id"] == row_id)
        assert [s["selected_states"][i] for s in before["transitions"]] == [
            s["selected_states"][i] for s in after["transitions"]]


def test_component_controls_keep_real_restrictions_and_expose_domain_choice():
    receipt = read("controls")
    values = receipt["outputs"]["PNWGmcULowering"]
    assert values["subordinate-root"] == ["*r*é*g*n*a*b*ò*g*ô"]
    assert values["independent-bow"] == ["*b*ó*g*ô"]
    for name in ("high-trigger", "nasal-first", "intervening-j",
                 "plain-weak-medial"):
        assert values[name] == [receipt["inputs"][name]]
    assert values["later-nasal-literal-guard"] == ["*s*á*t*ò*g*n*a"]
    assert values["grave-without-primary-synthetic"] == ["*b*ò*g*ô"]
    assert receipt["outputs"]["RCompound"]["grave-without-primary-synthetic"] == (
        ["*b*ù*g*ô"])
    assert receipt["linked"] == [["*r*é*g*n*b*ò*g*ô"]]
    assert receipt["stripped"] == [["*r*é*g*n*b*o*g*ô"]]
    assert receipt["forward_functional"]
    assert receipt["selected_general_compound_equivalent"]
    assert sorted(receipt["parser"]["known-biu-ambiguity"]) == ["*b*i*u", "*b*iu"]
    assert receipt["parser"]["rainbow"] == ["*r*é*g*n*a*b*ù*g*ô"]
    assert receipt["parser"]["invalid-ending"] == []


def test_rainbow_is_published_once_in_both_presentations_without_reclassification():
    assembly = ROOT / "Germanic/docs/assembly"
    with (assembly / "manifest_all_by_class.tsv").open() as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    assert len(rows) == 196
    regular = [row for row in rows if row["derivation_class"] == "regular"]
    assert len(regular) == 120
    rainbow = [row for row in regular if row["row_id"] == "2148"]
    assert len(rainbow) == 1
    assert (rainbow[0]["proto"], rainbow[0]["protoform"],
            rainbow[0]["counterpart"]) == (
        "*régna-bùgô", "*régna-bùgô", "reġnboga")
    words = [row["lexical_item"] for row in regular]
    assert words == sorted(words)
    for path in (assembly / "lexical_volume_alpha_01.md",
                 assembly / "capr_book_draft_alpha_01.md",
                 ROOT / "Germanic/docs/debug_snapshots/"
                 "oe_derivation_class_trace_report.with_lexeme_reports.publish.md"):
        assert path.read_text().count("The compound means 'rain-bow'.") == 1, path
    path = "Germanic/docs/book/index_semantic_fingerprint_allowlist.tsv"
    previous = list(csv.DictReader(subprocess.check_output(
        ["git", "show", read("before")["base_commit"] + ":" + path],
        cwd=ROOT, text=True).splitlines(), delimiter="\t"))
    current = list(csv.DictReader((ROOT / path).read_text().splitlines(), delimiter="\t"))
    assert all(row in current for row in previous)
    added = [row for row in current if row not in previous]
    consolidation = [row for row in added
                     if row["note"].startswith("SC065 syncope consolidation:")]
    assert len(consolidation) == 10
    added = [row for row in added if row not in consolidation]
    earthly = [row for row in added if row["source_ref"] == "earthly — OE eorþcunde"]
    assert len(earthly) == 4
    added = [row for row in added if row not in earthly]
    # The SC065 adjudication and the filth publication closeout (row 2335)
    # pin their own rows: 3 under the volume heading ref, 8 under the model
    # path, 2 explicit section-20 cognate tags (os/ohg).
    filth_refs = {
        "filth — OE fȳlþ",
        "Germanic/docs/lexeme_reports/model_entries/2335-filth-fȳlþ.model.md",
    }
    filth = [row for row in added if row["source_ref"] in filth_refs
             or (row["source_ref"].endswith("reader_facing_local_section_20.md")
                 and (row["language"], row["form"]) in {("os", "fulitha"),
                                                        ("ohg", "fülida")})]
    assert len(filth) == 13
    added = [row for row in added if row not in filth]
    four_cells = [row for row in added if row["source_ref"].startswith((
        "find — OE ", "hammer — OE ", "soul — OE ", "west — OE ",
        "Germanic/docs/lexeme_reports/model_entries/2011-",
        "Germanic/docs/lexeme_reports/model_entries/2053-",
        "Germanic/docs/lexeme_reports/model_entries/2201-",
        "Germanic/docs/lexeme_reports/model_entries/2282-",
    ))]
    assert len(four_cells) == 70
    assert sum(row["action"] == "add" for row in four_cells) == 47
    assert sum(row["action"] == "remove" for row in four_cells) == 23
    added = [row for row in added if row not in four_cells]
    sc037_hock_keys = {
        ("oe", "heonan", "comparison_form"),
        ("oe", "neoðan", "comparison_form"),
        ("pgmc", "đura-warđaz", "source_protoform"),
        ("goth", "daura-wards", "comparison_form"),
        ("oe", "duru", "comparison_form"),
        ("pgmc", "durō-", "source_protoform"),
        ("oe", "duruweard", "comparison_form"),
        ("oe", "reġnboga", "evidence_form"),
        ("oe", "eorþcunde", "evidence_form"),
        ("oe", "Sigfrið", "comparison_form"),
        ("oe", "Hyglāc", "comparison_form"),
        ("oe", "seleweard", "comparison_form"),
        ("pgmc", "sali-warđaz", "source_protoform"),
        ("pgmc", "sali-warđuz", "source_protoform"),
        ("on", "sal-vǫrðr", "comparison_form"),
    }
    sc037_hock = [row for row in added if
                  row["source_ref"] == "Germanic/docs/sound_changes/reader_facing/"
                  "reader_facing_local_section_20.md" and
                  (row["language"], row["form"], row["form_role"]) in sc037_hock_keys]
    assert len(sc037_hock) == 15
    assert {(row["language"], row["form"], row["form_role"])
            for row in sc037_hock} == sc037_hock_keys
    assert all(row["action"] == "add" and row["source_scope"] == "explicit_tag"
               and not row["variety"] for row in sc037_hock)
    added = [row for row in added if row not in sc037_hock]
    intervention_keys = {
        ("preoe", "ūtumist", "source_protoform"),
        ("preoe", "ȳtymist", "source_protoform"),
        ("oe", "ȳtmest", "evidence_form"),
        ("preoe", "skuldihātijā", "source_protoform"),
        ("preoe", "sċyldihǣtjā", "source_protoform"),
        ("oe", "sċyldhǣta", "comparison_form"),
        ("pgmc", "wiđuwōn", "source_protoform"),
        ("oe", "widuwe", "comparison_form"),
        ("oe", "wuduwe", "evidence_form"),
        ("preoe", "gaduling", "source_protoform"),
        ("oe", "gædeling", "evidence_form"),
    }
    intervention = [row for row in added if
                    row["source_ref"] == "Germanic/docs/sound_changes/reader_facing/"
                    "reader_facing_local_section_20.md" and
                    (row["language"], row["form"], row["form_role"]) in intervention_keys]
    assert len(intervention) == 11
    assert {(row["language"], row["form"], row["form_role"])
            for row in intervention} == intervention_keys
    assert all(row["action"] == "add" and row["source_scope"] == "explicit_tag"
               and not row["variety"] for row in intervention)
    added = [row for row in added if row not in intervention]
    fee = [row for row in added if row["source_ref"] in {
        "fee — OE feoh", "Germanic/docs/lexeme_reports/model_entries/2006-fee-feoh.model.md"}]
    assert len(fee) == 8
    assert sum(row["action"] == "add" for row in fee) == 7
    assert sum(row["action"] == "remove" for row in fee) == 1
    added = [row for row in added if row not in fee]
    published_hvd = list(csv.DictReader(subprocess.check_output([
        "git", "show", "de29cf3e3e4db451fb693a83b74e0f84ebe211bd:" + path],
        cwd=ROOT, text=True).splitlines(), delimiter="\t"))
    hvd = [row for row in published_hvd if row["note"].startswith(
        ("SC063 lexical coverage:", "SC063 closeout:", "SC063 coverage finish:"))]
    assert sum(row["note"].startswith("SC063 coverage finish:") for row in hvd) == 19
    assert len(hvd) == 41
    assert all(row in added for row in hvd)
    added = [row for row in added if row not in hvd]
    little = [row for row in added if row["source_ref"] ==
              "Germanic/docs/lexeme_reports/model_entries/2337-little-lȳtelu.model.md"]
    assert len(little) == 2
    assert {row["form"] for row in little} == {"hlūtor", "lūtan"}
    assert all(row["action"] == "add" and row["language"] == "oe"
               and row["form_role"] == "comparison_form"
               and row["source_scope"] == "override" and not row["variety"]
               for row in little)
    added = [row for row in added if row not in little]
    nightmare = [row for row in added if row["source_ref"].startswith("nightmare — OE ")
                 or "2141-nightmare-mare.model.md" in row["source_ref"]]
    assert_nightmare_index_delta(nightmare)
    added = [row for row in added if row not in nightmare]
    final_nasal = [row for row in added if row["note"].startswith("Final nasal candidate:")]
    assert_final_nasal_index_delta(final_nasal)
    added = [row for row in added if row not in final_nasal]
    flask = [row for row in added if row["note"].startswith("Flask nominative-plural adoption:")]
    assert_flask_nompl_index_delta(flask)
    added = [row for row in added if row not in flask]
    added = [row for row in added if not row["note"].startswith("SC047 model adoption:")]
    medial = [row for row in added if row["note"].startswith("SC083/SC053 lexical publication:")]
    assert_sc083_sc053_index_delta(medial)
    added = [row for row in added if row not in medial]
    west_saxon = [row for row in added if row["note"].startswith("SC086 West Saxon integration:")]
    assert_sc086_index_delta(west_saxon)
    added = [row for row in added if row not in west_saxon]
    preterites = [row for row in added if row["note"].startswith("SC001 weak preterite:")]
    assert_weak_preterite_index_delta(preterites)
    added = [row for row in added if row not in preterites]
    added = without_early_labial_and_shortening_index_deltas(added)
    assert len(added) == 8
    assert {(r["language"], r["form"], r["form_role"], r["source_scope"])
            for r in added} == {
        ("oe", "reġnboga", "target_form", "lexical_heading"),
        ("pgmc", "*régna-bùgô", "source_protoform", "lexical_protoform"),
        ("oe", "reġnboga", "target_form", "explicit_tag"),
        ("oe", "boga", "comparison_form", "explicit_tag"),
        ("oe", "Buga", "comparison_form", "explicit_tag"),
        ("oe", "Boga", "comparison_form", "explicit_tag"),
        ("oe", "rénboga", "evidence_form", "explicit_tag"),
        ("oe", "rénbogan", "evidence_form", "explicit_tag"),
    }
    model = "Germanic/docs/lexeme_reports/model_entries/2148-rainbow-reġnboga.model.md"
    assert all(r["action"] == "add" and not r["variety"] and
               r["source_ref"] == (
                   model if r["source_scope"] == "explicit_tag"
                   else "rainbow — OE reġnboga") for r in added)


@pytest.mark.runtime
@pytest.mark.historical_replay
def test_fresh_container_capture_and_private_controls_match_committed_receipts():
    script = """
import gzip, json, sys
from pathlib import Path
sys.path.insert(0, '/usr/app/docs/sound_changes/audits/rainbow-2148-adoption')
import capture
p = Path('/usr/app/docs/sound_changes/audits/rainbow-2148-adoption')
before, after, controls = [json.load(gzip.open(p / (n+'.json.gz'), 'rt'))
                           for n in ('before', 'after', 'controls')]
fresh = capture.capture()
capture.compare(before, fresh)
assert fresh == after
assert capture.controls(before) == controls
print('109 stages; selected389 and immutable380; private controls executed')
"""
    with historical_runtime(ADOPTION) as execute:
        result = execute("python3 -c " + shlex.quote(script), timeout=600)
    assert result.returncode == 0, result.stdout + "\n" + result.stderr
    assert "private controls executed" in result.stdout
