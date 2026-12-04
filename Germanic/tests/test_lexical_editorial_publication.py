from __future__ import annotations

import copy
import csv
from collections import Counter
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Germanic/tools"))
sys.path.insert(0, str(ROOT / "Germanic/docs/assembly"))
sys.path.insert(0, str(ROOT / "Germanic/docs/sound_changes/reader_facing"))

import oe_derivation_report_with_lexeme_reports as assembly
import oe_lexeme_report_coverage as coverage
import pgmc_lexical_integration as editorial
import check_reader_facing_citations as reader_citations
from build_full_lexical_volume import (
    match_trace_entry, parse_model_entry, parse_trace_entries, render_entry,
)
from validate_oe_lexeme_report_assembly import parse_entries

BASE = "b74e3ce3f60f05c8843555eb409b35020386dcf0"
REPORTS = ROOT / "Germanic/docs/lexeme_reports"
SNAPSHOTS = ROOT / "Germanic/docs/debug_snapshots"
PRINCIPAL = {"1933", "2013", "2085", "2326", "2330", "2332"}


def committed(path: Path) -> str:
    return subprocess.check_output(
        ["git", "show", f"{BASE}:{path.relative_to(ROOT)}"], cwd=ROOT, text=True)


def assert_nightmare_index_delta(rows):
    model = "Germanic/docs/lexeme_reports/model_entries/2141-nightmare-mare.model.md"
    expected = {
        (action, language, form, role, scope, f"nightmare — OE {target}")
        for action, target in (("remove", "mare"), ("add", "mære"))
        for language, form, role, scope in (
            ("oe", target, "target_form", "lexical_heading"),
            ("pgmc", "*márōn", "selected_input", "trace_proto_input"),
            ("pgmc", "*márōn", "source_protoform", "lexical_protoform"),
        )
    } | {
        ("add", "oe", form, "comparison_form", "explicit_tag", model)
        for form in ("mare", "maran")
    }
    fields = ("action", "language", "form", "form_role", "source_scope", "source_ref")
    assert len(rows) == len(expected) == 8
    assert {tuple(row[field] for field in fields) for row in rows} == expected
    assert all(not row.get("variety") for row in rows)


def assert_final_nasal_index_delta(rows):
    model = "Germanic/docs/lexeme_reports/model_entries/2016-flask-flasce.model.md"
    expected = {
        (action, language, form, role, "explicit_tag", model)
        for action, language, form, role in (
            ("add", "oe", "flascena", "comparison_form"),
            ("remove", "oe", "flasce", "regular_output"),
            ("remove", "pgmc", "*flaskō", "source_protoform"),
            ("remove", "pgmc", "*fláskōn", "selected_input"),
            ("remove", "pgmc", "flaskǭ", "source_protoform"),
        )
    }
    fields = ("action", "language", "form", "form_role", "source_scope", "source_ref")
    assert len(rows) == len(expected) == 5
    assert {tuple(row[field] for field in fields) for row in rows} == expected
    assert all(not row.get("variety") for row in rows)


def assert_flask_nompl_index_delta(rows):
    model = "Germanic/docs/lexeme_reports/model_entries/2016-flask-flasce.model.md"
    expected = {
        (action, language, form, role, scope, f"flask — OE {target}")
        for action, target, proto in (
            ("remove", "flasce", "*fláskōn"), ("add", "flascan", "*fláskōniz"))
        for language, form, role, scope in (
            ("oe", target, "target_form", "lexical_heading"),
            ("pgmc", "*flaskō", "source_protoform", "lexical_proto"),
            ("pgmc", proto, "source_protoform", "lexical_protoform"),
            ("pgmc", proto, "selected_input", "trace_proto_input"),
        )
    } | {
        (action, language, form, role, "explicit_tag", model)
        for action, language, form, role in (
            ("remove", "oe", "flasce", "target_form"),
            ("add", "oe", "flascan", "target_form"),
            ("add", "oe", "flasce", "comparison_form"),
            ("remove", "pgmc", "fláskōn", "selected_input"),
            ("add", "pgmc", "fláskōniz", "selected_input"),
        )
    }
    fields = ("action", "language", "form", "form_role", "source_scope", "source_ref")
    assert len(rows) == len(expected) == 13
    assert {tuple(row[field] for field in fields) for row in rows} == expected
    assert all(not row.get("variety") for row in rows)


def assert_sc083_sc053_index_delta(rows):
    entries = (
        ("1956", "bore", "borian", "*búrōjaną", "pgmc", None),
        ("2055", "handle", "handlian", "*xándlōjaną", "pgmc", None),
        ("2099", "lick", "liccian", "*líkkōjaną", "pgmc", None),
        ("2117", "make", "macian", "*mákōjaną", "pgmc", None),
        ("2342", "call", "ġeċēð", "*gakáwiθi", "pwgmc", "*káwjaną"),
        ("2343", "see", "sēon", "*séxwaną", "pgmc", None),
        ("2344", "filter", "sēoh", "*sī́x", "pwgmc", "*sī́xwaną"),
    )
    expected = set()
    for row_id, gloss, target, selected, stage, citation in entries:
        heading = f"{gloss} — OE {target}"
        model = f"Germanic/docs/lexeme_reports/model_entries/{row_id}-{gloss}-{target}.model.md"
        expected.update({
            ("oe", target, "target_form", "lexical_heading", heading),
            ("oe", target, "target_form", "explicit_tag", model),
            (stage, selected, "source_protoform", "lexical_protoform", heading),
        })
        if int(row_id) >= 2342:
            expected.add((stage, selected, "selected_input", "trace_proto_input", heading))
        if citation:
            expected.add(("pgmc", citation, "source_protoform", "lexical_proto", heading))
    for row_id, gloss, target, language, form, role, scope in (
        ("2342", "call", "ġeċēð", "oe", "geceð", "evidence_form", "explicit_tag"),
        ("2099", "lick", "liccian", "oe", "liciað", "evidence_form", "explicit_tag"),
        ("2055", "handle", "handlian", "oe", "handle", "comparison_form", "explicit_tag"),
        ("2055", "handle", "handlian", "on", "hǫndla", "comparison_form", "explicit_tag"),
        ("2055", "handle", "handlian", "pgmc", "*xandlōjanan", "source_protoform", "broad_prose_decision"),
        ("2055", "handle", "handlian", "pgmc", "*xanduz", "source_protoform", "broad_prose_decision"),
    ):
        model = f"Germanic/docs/lexeme_reports/model_entries/{row_id}-{gloss}-{target}.model.md"
        expected.add((language, form, role, scope, model))
    fields = ("language", "form", "form_role", "source_scope", "source_ref")
    assert len(rows) == len(expected) == 32
    assert {tuple(row[field] for field in fields) for row in rows} == expected
    assert all(row["action"] == "add" and not row.get("variety") for row in rows)


def assert_sc086_index_delta(rows):
    published = (
        ("betray", "lǣwan", "*lḗwijaną"), ("march", "mearc", "*márkō"),
        ("sow", "sāwan", "*sḗaną"), ("wound", "wundude", "*wúndōdē"),
    )
    expected = set()
    for headword, target, protoform in published:
        heading = f"{headword} — OE {target}"
        expected.update({
            ("oe", target, "target_form", "lexical_heading", heading),
            ("pgmc", protoform, "source_protoform", "lexical_protoform", heading),
        })
    heading = "call — OE ġeċīġð"
    expected.update({
        ("oe", "ġeċīġð", "target_form", "lexical_heading", heading),
        ("oe", "ġeċīġð", "target_form", "explicit_tag",
         "Germanic/docs/lexeme_reports/model_entries/2342-call-ġeċēð.model.md"),
        ("pgmc", "*káwjaną", "source_protoform", "lexical_proto", heading),
        ("pwgmc", "*gakáwiθi", "source_protoform", "lexical_protoform", heading),
        ("pwgmc", "*gakáwiθi", "selected_input", "trace_proto_input", heading),
    })
    keys = ("language", "form", "form_role", "source_scope", "source_ref")
    assert len(rows) == len(expected)
    assert {tuple(row[key] for key in keys) for row in rows} == expected
    assert all(row["action"] == "add" and not row["variety"] for row in rows)


def assert_weak_preterite_index_delta(rows):
    prepare = "prepare — OE ġierede"
    wound = "wound — OE wundude"
    fields = ("language", "form", "form_role", "source_scope", "source_ref")
    assert len(rows) == 8
    assert {tuple(row[field] for field in fields) for row in rows} == {
        ("oe", "ġierede", "target_form", "lexical_heading", prepare),
        ("pgmc", "*gárwidē", "selected_input", "trace_proto_input", prepare),
        ("pgmc", "*gárwidē", "source_protoform", "lexical_protoform", prepare),
        ("pgmc", "*gárwijaną", "source_protoform", "lexical_proto", prepare),
        ("pwgmc", "*gárwiþi", "comparison_form", "override",
         "Germanic/docs/lexeme_reports/model_entries/2345-prepare-ġierede.model.md"),
        ("pgmc", "*wúndôną", "source_protoform", "lexical_proto", wound),
        ("pwgmc", "*wúndōdē", "selected_input", "trace_proto_input", wound),
        ("pwgmc", "*wúndōdē", "source_protoform", "lexical_protoform", wound),
    }
    assert all(row["action"] == "add" and not row["variety"] for row in rows)


def without_early_labial_and_shortening_index_deltas(rows):
    plural_fields = ("action", "language", "variety", "form", "form_role",
                     "source_scope", "source_ref")
    index_path = "Germanic/docs/book/index_semantic_fingerprint_allowlist.tsv"
    before, after = (
        list(csv.DictReader(subprocess.check_output(
            ["git", "show", f"{revision}:{index_path}"], cwd=ROOT, text=True).splitlines(),
            delimiter="\t"))
        for revision in ("0aac4f1fb00d1057170c93f0425e6e0b41e53587",
                         "ae61f9fc0c1b3843c92206d602fa63be9f027238")
    )
    show = [r for r in after if r not in before]
    show_keys = sorted(tuple(r[field] for field in plural_fields) for r in show)
    assert len(show_keys) == 48 and all(r in rows for r in show)
    assert hashlib.sha256(json.dumps(show_keys, ensure_ascii=False).encode()).hexdigest() == (
        "53195b736f6767aabc56bbb7931b6c8c52d1fe6027167ed61d121687cd0756d4"
    )
    rows = [r for r in rows if r not in show]
    nuclei = [r for r in rows if r["note"].startswith("SC127 complex nuclei:")]
    nuclei_keys = sorted(tuple(r[field] for field in plural_fields) for r in nuclei)
    assert len(nuclei_keys) == 19
    assert hashlib.sha256(json.dumps(nuclei_keys, ensure_ascii=False).encode()).hexdigest() == (
        "8694a134103280110a9683fb0018817500362f861d0ff59caea0634d22d056f3"
    )
    rows = [r for r in rows if r not in nuclei]
    labial = [r for r in rows if r["note"].startswith("Early labial stems:")]
    labial_keys = sorted(tuple(r[field] for field in plural_fields) for r in labial)
    assert len(labial_keys) == 51
    assert hashlib.sha256(json.dumps(labial_keys, ensure_ascii=False).encode()).hexdigest() == (
        "d1385728a77bab740847937afa02859508265807bc9f39351f6cdec175e66ca4"
    )
    rows = [r for r in rows if r not in labial]
    plurals = [r for r in rows if r["note"].startswith("SC005 inherited plurals:")]
    keys = sorted(tuple(r[field] for field in plural_fields) for r in plurals)
    assert len(keys) == 21
    assert hashlib.sha256(json.dumps(keys, ensure_ascii=False).encode()).hexdigest() == (
        "fe2dccd44689fd1edb3e8a4b61f14b1dd82b0685229644d1f3b6750ccba2b496"
    )
    rows = [r for r in rows if r not in plurals]
    apocope = [r for r in rows if r["note"].startswith("SC006 discussion:")]
    reader = "Germanic/docs/sound_changes/reader_facing/reader_facing_local_section_20.md"
    shoulder = "Germanic/docs/lexeme_reports/model_entries/2183-shoulder-sċuldrum.model.md"
    assert len(apocope) == 8
    assert all(r["language"] == "oe" and r["source_scope"] == "explicit_tag" for r in apocope)
    assert {(r["action"], r["form"], r["form_role"], r["source_ref"], r["variety"])
            for r in apocope} == {
        ("add", form, "evidence_form", reader, variety)
        for form, variety in (("duguþ", ""), ("geoguþ", ""), ("sculdrum", ""), ("scyldrum", "north"))
    } | {
        (action, form, "comparison_form", shoulder, variety if action == "add" else "")
        for action in ("add", "remove") for form, variety in (("sceoldor", "lws"), ("scyldrum", "north"))
    }
    rows = [r for r in rows if r not in apocope]
    evidence = [r for r in rows if r["note"].startswith("Comparative index consolidation:")]
    key_fields = ("language", "form", "form_role", "source_scope", "source_ref", "variety")
    keys = sorted(tuple(r[field] for field in key_fields) for r in evidence)
    assert len(keys) == 98 and all(r["action"] == "add" for r in evidence)
    assert hashlib.sha256(json.dumps(keys, ensure_ascii=False).encode()).hexdigest() == (
        "3df2f63eed6752aff76dccd76616740b66fd9bf204cfee0b4c6eec3f4efd5b52"
    )
    rows = [r for r in rows if r not in evidence]
    fields = ("language", "form", "form_role", "source_scope")
    for source, target, proto in (
        ("naked — OE nacod", "nacod", "*nákwudaz"),
        ("fetter — OE bend", "bend", "*bándī"),
    ):
        additions = [row for row in rows if row["source_ref"] == source]
        assert len(additions) == 3
        assert {tuple(row[field] for field in fields) for row in additions} == {
            ("oe", target, "target_form", "lexical_heading"),
            ("pgmc", proto, "selected_input", "trace_proto_input"),
            ("pgmc", proto, "source_protoform", "lexical_protoform"),
        }
        assert all(row["action"] == "add" and not row["variety"] for row in additions)
        rows = [row for row in rows if row not in additions]
    return rows


class EditorialPublicationTests(unittest.TestCase):
    def test_comparative_index_keeps_language_and_discussion_sites(self):
        path = ROOT / "Germanic/docs/book/index_verborum_book_print_unique.tsv"
        with path.open(encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle, delimiter="\t"))
        for language, display, sort, lexical_site in (
            ("goth", "naqaþs", "naqaths", "2346-naked"),
            ("goth", "bandi", "bandi", "2347-fetter"),
            ("mhg", "nachet", "nachet", "2346-naked"),
            ("pgmc", "*wilī", "wili", None),
            ("pnwgmc", "*wili", "wili", None),
        ):
            with self.subTest(display=display):
                matches = [r for r in rows if (r["language"], r["display"]) == (language, display)]
                self.assertEqual(len(matches), 1)
                self.assertEqual(matches[0]["sort_key"], sort)
                sites = matches[0]["sample_sources"]
                self.assertIn("reader_facing_local_section_20.md:", sites)
                if lexical_site:
                    self.assertIn(lexical_site, sites)

    def test_selected_find_and_soul_have_one_printed_entry_with_all_sites(self):
        path = ROOT / "Germanic/docs/book/index_verborum_book_print_unique.tsv"
        with path.open() as handle:
            rows = list(csv.DictReader(handle, delimiter="\t"))
        for display in ("*fúnðanai", "*sáiwalǭ"):
            with self.subTest(display=display):
                selected = [r for r in rows if r["language"] == "pgmc"
                            and r["display"] == display and not r["printed_variety"]]
                self.assertEqual(len(selected), 1)
                self.assertGreaterEqual(int(selected[0]["occurrence_count"]), 3)

    @classmethod
    def setUpClass(cls):
        cls.rows = coverage.load_oe_rows(ROOT / "Germanic/data/germanic-aligned-final.tsv")
        entries = coverage.load_manifest(REPORTS / "report_manifest.tsv")
        diagnostics, _ = coverage.apply_manifest(
            cls.rows, entries, REPORTS, coverage.load_report_files(REPORTS))
        assert not diagnostics, diagnostics
        cls.old_required = {r.row_id for r in cls.rows if r.requires_report}
        coverage.apply_editorial_selection(cls.rows, REPORTS)
        cls.by_id = {r.row_id: r for r in cls.rows}
        cls.report_map = assembly.add_editorial_reports(
            assembly.build_production_report_map(entries, REPORTS), cls.rows, REPORTS)
        cls.compact = (SNAPSHOTS / "oe_derivation_class_trace_report.compact.md").read_text()
        cls.index = assembly.build_row_index(cls.rows)

    def test_scoped_philology_is_independent_of_derivation_status(self):
        self.assertIn("2224", self.old_required)
        self.assertIn("2208", self.old_required)
        self.assertIn("2006", self.old_required)
        self.assertEqual(len(self.old_required - {"2224", "2006"}), 177)
        straw = self.by_id["2224"]
        self.assertEqual(straw.derivation_class, "late_analogy")
        self.assertEqual(straw.editorial_case_ids, ["straw-endingless-and-levelling"])
        self.assertTrue(straw.has_publication_report)
        self.assertFalse(straw.has_production_manifest_report)
        self.assertEqual({r.row_id for r in self.rows if r.editorial_case_ids},
                         PRINCIPAL | {"1934", "1941", "2148", "2162", "2224", "2283",
                                      "2335", "2336", "2337", "2208", "2011",
                                      "2053", "2201", "2282", "2006", "2338", "2339",
                                      "2055", "2343", "2344", "2120",
                                      "2327", "2328", "2329", "2345", "2346", "2347",
                                      "2348", "2349", "2350"})
        beaver = self.by_id["1941"]
        self.assertEqual(beaver.derivation_class, "regular")
        self.assertFalse(beaver.note)
        self.assertTrue(beaver.requires_report)
        self.assertIn("philological=beaver-formation-direction", beaver.requirement_basis)
        self.assertFalse(beaver.has_production_manifest_report)
        self.assertTrue(beaver.has_publication_report)

    def test_publication_graph_node_is_fresh_and_has_one_output_owner(self):
        import artifact_graph

        nodes = [n for n in artifact_graph.nodes() if n.name == "lexeme_publication"]
        self.assertEqual(len(nodes), 1)
        self.assertEqual(nodes[0].kind, "projection")
        expected = {REPORTS / "coverage_audit.md"} | {
            SNAPSHOTS / ("oe_derivation_class_trace_report.with_lexeme_reports" + suffix)
            for suffix in (".md", ".audit.md", ".publish.md", ".publish.missing_reports.md")
        }
        self.assertEqual(set(nodes[0].outputs()), expected)
        self.assertEqual(nodes[0].verify(), [])
        owners = artifact_graph.declared_outputs()
        for path in expected:
            self.assertEqual([name for name, outputs in owners.items() if path in outputs],
                             ["lexeme_publication"])

    def test_qualified_cases_have_explicit_selected_decisions(self):
        cases = editorial.table(ROOT / editorial.DIRECTORY / "editorial_cases.tsv")
        selected = {c["case_id"] for c in cases if c["requires_extended_discussion"] == "1"}
        self.assertIn("bake-present-formation", selected)
        self.assertIn("knee-ending", selected)
        self.assertNotIn("knee-selected-cell", selected)
        self.assertTrue(all(c["missing_premise"] for c in cases
                            if c["category"] == "qualified_alternative"))

    def test_two_ordinary_controls_do_not_gain_reports(self):
        for row_id in ("1937", "1950"):
            self.assertFalse(self.by_id[row_id].editorial_case_ids)
            self.assertNotIn(row_id, self.report_map)
        selected = assembly.assemble_report(self.compact, self.index, self.report_map, mode="publish")
        entries = parse_entries(selected, self.index)
        for row_id in ("1937", "1950"):
            self.assertNotIn("### Lexeme report", entries[row_id])

    def test_audit_tags_routes_and_outputs_do_not_select_publication(self):
        row = copy.deepcopy(self.by_id["1941"])
        row.editorial_case_ids = []
        row.editorial_report_path = ""
        self.assertFalse(row.requires_report)
        for category in ("bounded_limit", "substantive_difference", "regular"):
            self.assertEqual(editorial.screen([{
                "scope": "core_triage", "comparability": "undetermined",
                "alignment_status": category, "type_tags": category, "outputs": "befer",
            }]), "ordinary_evidence_review")
        self.assertFalse(row.requires_report)

    def test_complete_derivations_are_preserved_byte_for_byte(self):
        before = parse_entries(self.compact, self.index)
        for mode in ("audit", "publish"):
            after = parse_entries(assembly.assemble_report(
                self.compact, self.index, self.report_map, mode=mode), self.index)
            self.assertEqual(set(after), set(before))
            self.assertEqual(len(after), 404)
            for row_id, lines in before.items():
                original = assembly.trim_blank_edges(
                    [line for line in lines if not line.startswith("NOTE:")])
                self.assertEqual(after[row_id][:len(original)], original, (mode, row_id))

    def test_short_source_does_not_require_a_new_model_or_expand_book(self):
        self.assertFalse(list((REPORTS / "model_entries").glob("1941-*.model.md")))
        source = self.by_id["1941"].editorial_report_path
        self.assertEqual(source, "research_memos/1941-beaver-befer.md")
        self.assertIn("opposed derivational directions", "\n".join(self.report_map["1941"]))
        manifest = ROOT / "Germanic/docs/assembly/manifest_all_by_class.tsv"
        pre_adoption = subprocess.check_output(
            ["git", "show", f"545ba40ab3fa363249562bc032f7df1c3923dc47:{manifest.relative_to(ROOT)}"],
            cwd=ROOT, text=True)
        current = list(csv.DictReader(pre_adoption.splitlines(), delimiter="\t"))
        old = list(csv.DictReader(committed(manifest).splitlines(), delimiter="\t"))
        self.assertEqual(len(current), 177)
        # Earlier publications, SC112's witnesses, the scoped rainbow model
        # and the filth/earthly publications.
        added_ids = {"2137", "2148", "2185", "2200", "2224", "2283", "2333", "2334",
                     "2335", "2336", "2337", "2208", "2201", "2282", "2006",
                     "2338", "2339"}
        added = [r for r in current if r["row_id"] in added_ids]
        self.assertEqual({r["row_id"] for r in added}, added_ids)
        unchanged = {r["row_id"]: r for r in current if r["row_id"] not in added_ids}
        self.assertEqual(set(unchanged), {r["row_id"] for r in old})
        # Presentation order is editorial; compare scientific columns by stable row ID.
        for before in old:
            now = unchanged[before["row_id"]]
            if before["row_id"] == "2162":
                self.assertEqual((before["proto"], before["protoform"]), ("*rústō", "*rústō"))
                before = dict(before, proto="*rústaz", protoform="*rústaz")
            if before["row_id"] in {"2095", "2313", "2314"}:
                selected = {"2095": "leornian", "2313": "leorna", "2314": "leornaþ"}
                before = dict(before, counterpart=selected[before["row_id"]])
            if before["row_id"] == "2141":
                before = dict(before, counterpart="mære",
                              trace_match_basis="lexical item + PROTOFORM + PROTO + EXPECTED + OUTPUTS")
            if before["row_id"] == "2016":
                self.assertEqual(before["counterpart"], "flasce")
                self.assertEqual(before["trace_match_basis"],
                                 "lexical item + PROTOFORM + EXPECTED + OUTPUTS")
                before = dict(before,
                              protoform="*fláskōniz", counterpart="flascan",
                              derivation_class="regular", class_bucket="regular",
                              section_title="Regular derivations",
                              trace_match_basis="lexical item + PROTOFORM + EXPECTED + OUTPUTS")
            if before["row_id"] == "2302":
                before = dict(before, protoform="*wír-àldiz", protoform_variety="",
                              derivation_class="regular", class_bucket="regular",
                              section_title="Regular derivations")
            if before["row_id"] == "2011":
                self.assertEqual((before["protoform"], before["counterpart"]),
                                 ("*fúnðanǭ", "fundene"))
                before = dict(before, protoform="*fúnðanai", counterpart="fundne")
            if before["row_id"] == "2053":
                self.assertEqual((before["protoform"], before["counterpart"]),
                                 ("*xámaras", "hameres"))
                before = dict(
                    before, protoform="*xámaraz", counterpart="hamer",
                    derivation_class="attested_variant", class_bucket="attested_variant",
                    section_title="Attested variants and selected comparison forms",
                    trace_match_basis="lexical item + PROTOFORM + PROTO + EXPECTED + OUTPUTS")
            self.assertEqual({k: v for k, v in now.items() if k not in {"global_order", "class_order"}},
                             {k: v for k, v in before.items() if k not in {"global_order", "class_order"}})
        self.assertEqual(sum(r["derivation_class"] == "late_analogy" for r in current), 28)

    def test_superior_knee_and_hue_sections_are_retained(self):
        for row_id in ("2085", "2332"):
            path = REPORTS / self.by_id[row_id].editorial_report_path
            old = committed(path)
            now = path.read_text()
            if row_id == "2332":
                changed = (
                    "PROTO:", "| Item |", "The selected reconstruction",
                    "Campbell prints", "| Step |", "The contrast with *hīeġ*",
                )
                old = "\n\n".join(p for p in old.split("\n\n") if not p.startswith(changed))
                self.assertIn("Cotton [hiewes]", now)
                self.assertIn("the singleton route gives *hī*", now)
            for paragraph in old.split("\n\n"):
                self.assertIn(paragraph, now, row_id)
            self.assertGreater(len(now.split()), len(old.split()))

    def test_mature_model_sources_keep_live_selected_identity(self):
        for path in (REPORTS / "model_entries").glob("*.model.md"):
            row = self.by_id[path.name.split("-")[0]]
            metadata = parse_model_entry(path)["metadata"]
            for key, value in {"PROTO": row.proto, "PROTOFORM": row.protoform,
                               "COUNTERPART": row.counterpart,
                               "DERIVATION_CLASS": row.derivation_class}.items():
                self.assertEqual(metadata[key], value, path.name)

    def test_nightmare_both_presentations_derive_the_selected_nominative(self):
        with (ROOT / "Germanic/docs/book/index_semantic_fingerprint_allowlist.tsv").open() as handle:
            index = list(csv.DictReader(handle, delimiter="\t"))
        assert_nightmare_index_delta([
            row for row in index if row["source_ref"].startswith("nightmare — OE ")
            or "2141-nightmare-mare.model.md" in row["source_ref"]])
        path = REPORTS / "model_entries/2141-nightmare-mare.model.md"
        model = parse_model_entry(path)
        trace, _, confident = match_trace_entry(model, parse_trace_entries(self.compact))
        self.assertTrue(confident)
        self.assertEqual(trace["outcome"], "mære")
        self.assertEqual(model["metadata"]["COUNTERPART"], "mære")
        with (ROOT / "Germanic/data/germanic-aligned-final.tsv").open() as handle:
            live = next(row for row in csv.DictReader(handle, delimiter="\t")
                        if row["ID"] == "2141")
        self.assertEqual((live["PROTOFORM"], live["COUNTERPART"]), ("*márōn", "mære"))
        self.assertIn("derives selected mære from unchanged input *márōn", live["NOTE"])
        self.assertNotIn("cascade still yields mare", live["NOTE"])
        with (ROOT / "Germanic/data/oe_known_problems.tsv").open() as handle:
            ledger = list(csv.DictReader(handle, delimiter="\t"))
        self.assertNotIn("*márōn", {row["proto"] for row in ledger})
        for prose in (None, ROOT / "Germanic/docs/assembly/book_prose/regular_all_01"):
            with self.subTest(prose=str(prose)):
                rendered = render_entry(
                    model, trace, entry_path=path, regular_book_prose_dir=prose)
                self.assertNotIn("implementation mismatch", rendered)
                self.assertIn("_mære_ (regular)", rendered)
                self.assertNotIn("Regular outcome:", rendered)
                self.assertNotIn("[mare]{.recon", rendered)
                self.assertIn("@Lindsay1921, 96, I225", rendered)
                self.assertIn("@Hall2007", rendered)

    def test_flask_shared_publication_selects_plural_and_preserves_singular_problem(self):
        path = REPORTS / "model_entries/2016-flask-flasce.model.md"
        model = parse_model_entry(path)
        trace, _, confident = match_trace_entry(model, parse_trace_entries(self.compact))
        self.assertTrue(confident)
        self.assertEqual(trace["outcome"], "flascan")
        self.assertEqual(model["metadata"]["PROTOFORM"], "*fláskōniz")
        self.assertEqual(model["metadata"]["COUNTERPART"], "flascan")
        for prose in (None, ROOT / "Germanic/docs/assembly/book_prose/regular_all_01"):
            rendered = render_entry(model, trace, entry_path=path, regular_book_prose_dir=prose)
            self.assertIn("_flascan_ (regular)", rendered)
            self.assertNotIn("implementation mismatch", rendered)
            self.assertIn("flæsċe", rendered)
            self.assertIn("nominative plural", rendered)
            self.assertNotIn("Regular outcome:", rendered)
            self.assertIn("@Hecht1900", rendered)
            if prose is None:
                self.assertIn("unselected genitive singular", rendered)
                self.assertNotIn("ungenitive singular", rendered)
                self.assertIn("accusative singular", rendered)
                self.assertIn("genitive plural", rendered)
                self.assertIn("not evidence for a", rendered)

    def test_final_nasal_candidate_index_changes_are_exactly_attributed(self):
        path = ROOT / "Germanic/docs/book/index_semantic_fingerprint_allowlist.tsv"
        with path.open() as handle:
            rows = [row for row in csv.DictReader(handle, delimiter="\t")
                    if row["note"].startswith("Final nasal candidate:")]
        assert_final_nasal_index_delta(rows)

    def test_flask_plural_index_changes_are_exactly_attributed(self):
        path = ROOT / "Germanic/docs/book/index_semantic_fingerprint_allowlist.tsv"
        with path.open() as handle:
            rows = [row for row in csv.DictReader(handle, delimiter="\t")
                    if row["note"].startswith("Flask nominative-plural adoption:")]
        assert_flask_nompl_index_delta(rows)

    def test_source_and_live_identity_mismatches_fail_closed(self):
        rows = copy.deepcopy(self.rows)
        next(r for r in rows if r.row_id == "1941").protoform = "*wrong"
        with self.assertRaisesRegex(ValueError, "identity mismatch"):
            assembly.add_editorial_reports({}, rows, REPORTS)

    def test_format_test_is_not_promoted_by_model_certification(self):
        self.assertTrue(self.by_id["1933"].has_format_test_manifest_report)
        self.assertFalse(self.by_id["1933"].has_production_manifest_report)
        self.assertNotIn((REPORTS / "pilot/adder.md").read_text(),
                         "\n".join(self.report_map["1933"]))

    def test_errata_and_distinct_fire_uncertainties_survive(self):
        fire = "\n".join(self.report_map["2013"])
        self.assertIn("@Toller1921, 276", fire)
        self.assertNotIn("@BosworthToller1898", fire)
        self.assertIn("neither passage", fire.lower())
        self.assertIn("interpreted by CAPR", fire)
        adder = "\n".join(self.report_map["1933"])
        self.assertIn("@Fulk2018, 132", adder)
        self.assertIn("not proof", adder)

    def test_source_metadata_and_sc_internal_references_are_retained(self):
        for row_id in PRINCIPAL:
            row = self.by_id[row_id]
            path = REPORTS / row.editorial_report_path
            model = parse_model_entry(path)
            self.assertEqual(model["metadata"]["PROTO"], row.proto)
            self.assertEqual(model["metadata"]["PROTOFORM"], row.protoform)
            old_refs = __import__("re").findall(r"\]\(#rule-[^)]+\)", committed(path))
            for reference in old_refs:
                self.assertIn(reference, path.read_text())
            self.assertNotIn("**", path.read_text())

    def test_you_variety_audit_receipt_tracks_the_unchanged_source_evidence(self):
        path = REPORTS / self.by_id["2326"].editorial_report_path
        rows = editorial.table(ROOT / "Germanic/docs/book/index_verborum_variety_annotation_audit.tsv")
        receipt = next(r for r in rows if "2326-you-" in r["source_ref"])
        line = path.read_text().splitlines()[int(receipt["source_ref"].rsplit(":", 1)[1]) - 1]
        self.assertIn("early West Saxon and Northumbrian", line)
        self.assertIn("īow", line)
        self.assertEqual(receipt["decision"], "not_variety_evidence")

    def test_current_principal_sc_links_resolve_in_assembled_book(self):
        import re

        book = (ROOT / "Germanic/docs/assembly/capr_book_draft_alpha_01.md").read_text()
        for row_id in PRINCIPAL:
            source = (REPORTS / self.by_id[row_id].editorial_report_path).read_text()
            for target in re.findall(r"\]\(#(rule-[^)]+)\)", source):
                self.assertRegex(book, r"\{#" + re.escape(target) + r"(?:\s|\})")

    def test_electronic_page_locators_remain_page_numbered(self):
        for citation in ("p. e462", "pp. e461--e463", "pp. 95--98", "p. xiv"):
            self.assertIsNotNone(reader_citations.PAGE_RE.search(citation), citation)
        for citation in ("pp. electronic edition", "p. eAppendix", "no page locator"):
            self.assertIsNone(reader_citations.PAGE_RE.search(citation), citation)

    def test_new_citation_objects_keep_keys_and_printed_page_locators(self):
        import re

        bibliography = (ROOT / "docs/refs.bib").read_text()
        keys = set(re.findall(r"@\w+\s*\{\s*([^,\s]+)", bibliography))
        count = 0
        for row in self.rows:
            if not row.editorial_report_path:
                continue
            path = REPORTS / row.editorial_report_path
            old = "" if row.row_id in {
                "1941", "2148", "2224", "2283", "2335", "2336", "2337", "2208",
                "2201", "2282", "2006", "2338", "2339", "2055", "2342", "2343", "2344",
                "2120", "2327", "2328", "2329", "2345", "2346", "2347", "2348", "2349", "2350",
            } else committed(path)
            pattern = r"\[[^\]\n]*@[^\]\n]*(?:\n[^\]]*)?\]"
            added = Counter(re.findall(pattern, path.read_text())) - Counter(re.findall(pattern, old))
            for block in added:
                for citation in block[1:-1].split(";"):
                    match = re.search(r"@(\w+)", citation)
                    self.assertIsNotNone(match, block)
                    self.assertIn(match[1], keys)
                    if row.row_id == "2148" and match[1] == "BosworthToller1898":
                        self.assertRegex(citation, r",\s*s\.v\.\s*regn-boga")
                    elif match[1] in {"BosworthToller1898", "Toller1921"}:
                        self.assertRegex(citation, r",\s*(?:pp?\.\s*\d+|s\.vv?\.\s*\S)")
                    elif match[1] == "EWANackut":
                        self.assertRegex(citation, r",\s*col\.\s*794\b")
                    else:
                        self.assertTrue(reader_citations.PAGE_RE.search(citation)
                                        or reader_citations.COLUMN_RE.search(citation), citation)
                    count += 1
        self.assertGreaterEqual(count, 20)


class PublicationCompletionGateTests(unittest.TestCase):
    """SC065 regression: an explicitly selected lexical publication must be
    present, assembled and (going forward) ledgered — visible via the stats
    exposed to `adjudicate.py --status`, and fatal in build() when absent."""

    @classmethod
    def setUpClass(cls):
        _, _, cls.stats = editorial.build(ROOT, mode="portable")

    def test_selected_model_publications_are_assembled(self):
        selected = self.stats["publication_selected_models"]
        # filth (row 2335) is the regression case for the SC065 publication gap
        self.assertEqual(selected.get("2335"),
                         "model_entries/2335-filth-fȳlþ.model.md")
        for row_id, source in selected.items():
            path = REPORTS / source
            self.assertTrue(path.is_file(), f"missing selected article: {row_id}")
            # build() itself raises on unassembled selected rows; reaching
            # here with a populated dict proves every one is in the assembly.
        self.assertTrue(selected)

    def test_source_ledger_gaps_are_fatal_not_hidden(self):
        # Build succeeding (setUpClass) proves no selected publication lacks
        # its ledger; the straw (2224) gap was closed when the requirement
        # became fatal. The stat key remains for --status compatibility.
        self.assertEqual(self.stats["publication_missing_ledgers"], [])
        self.assertEqual(
            self.stats["publication_selected_models"].get("2224"),
            "model_entries/2224-straw-strēaw.model.md")
        self.assertTrue(
            (REPORTS / "model_entries/2224-straw-strēaw.source_ledger.md").is_file())
        # filth satisfies both invariants: exact approved source assembled...
        self.assertTrue(
            (REPORTS / "model_entries/2335-filth-fȳlþ.source_ledger.md").is_file())

    def test_gate_rejects_unassembled_selected_publication(self):
        with self.assertRaisesRegex(ValueError, "not assembled: 2335"):
            editorial.publication_gate(
                {"2335": "model_entries/2335-filth-fȳlþ.model.md"}, {}, REPORTS)

    def test_gate_rejects_assembled_source_that_is_not_the_approved_one(self):
        # A different (existing) model for the same stable ID must not pass.
        with self.assertRaisesRegex(
                ValueError, "not the approved publication_source: 2335"):
            editorial.publication_gate(
                {"2335": "model_entries/2335-filth-fȳlþ.model.md"},
                {"2335": "Germanic/docs/lexeme_reports/model_entries/"
                         "2224-straw-strēaw.model.md"},
                REPORTS)

    def test_gate_accepts_exact_approved_source_with_ledger(self):
        editorial.publication_gate(
            {"2335": "model_entries/2335-filth-fȳlþ.model.md"},
            {"2335": "Germanic/docs/lexeme_reports/model_entries/"
                     "2335-filth-fȳlþ.model.md"},
            REPORTS)  # must not raise

    def test_gate_rejects_missing_source_ledger(self):
        with tempfile.TemporaryDirectory() as tmp:
            reports = Path(tmp)
            (reports / "model_entries").mkdir()
            (reports / "model_entries/9999-x-y.model.md").write_text("x")
            selected = {"9999": "model_entries/9999-x-y.model.md"}
            assembled = {"9999": "Germanic/docs/lexeme_reports/"
                                 "model_entries/9999-x-y.model.md"}
            with self.assertRaisesRegex(
                    ValueError, "missing source ledger .*: 9999"):
                editorial.publication_gate(selected, assembled, reports)
            # positive control: the same inputs pass once the ledger exists
            (reports / "model_entries/9999-x-y.source_ledger.md").write_text("x")
            editorial.publication_gate(selected, assembled, reports)


if __name__ == "__main__":
    unittest.main()
