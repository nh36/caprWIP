"""Two-entry publication delta against the reviewed SC112 scientific closure."""

import ast
import csv
import difflib
import hashlib
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
BASE = "5a3fced14d616ccaef5d703278d5cba2ffbca5cb"
PUBLICATION_CLOSURE = "3c015def36599ca95d666b589ea533735d626de3"
ARCHITECTURE_CLOSURE = "60b91080d2adadf431c92f7388ab1dd6199a4c7a"
ASSEMBLY = ROOT / "Germanic/docs/assembly"
MODELS = ROOT / "Germanic/docs/lexeme_reports/model_entries"
sys.path.insert(0, str(ASSEMBLY))
sys.path.insert(0, str(ROOT / "Germanic/tools"))
sys.path.insert(0, str(ROOT / "Germanic/docs/sound_changes/reader_facing"))
import build_class_manifests as manifests
import build_full_lexical_volume as volume
import check_reader_facing_semantics as semantics
import check_bibliographic_section_locators as locators
import check_reader_facing_crossrefs as crossrefs
import reader_facing_check_utils as reader


def committed(path, commit=BASE):
    return subprocess.check_output(
        ["git", "show", f"{commit}:{path.relative_to(ROOT)}"], cwd=ROOT, text=True)


def table(text):
    return list(csv.DictReader(StringIO(text), delimiter="\t"))


def function_source(source, name):
    for node in ast.parse(source).body:
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return ast.get_source_segment(source, node)
    raise AssertionError(f"{name} not found")


class Sc112LexicalPublicationTests(unittest.TestCase):
    def test_sc112_companion_heading_and_links_follow_existing_reader_contract(self):
        path = reader.ROOT / "112-monosyllabic-final-r-lengthening.md"
        headings = reader.extract_rule_headings(path)
        self.assertEqual(len(headings), 1)
        self.assertEqual((headings[0].sc_number, headings[0].rule_name, headings[0].anchor),
                         ("SC112", "PNWGmcMonosyllabicFinalRLengthening",
                          "#rule-PNWGmcMonosyllabicFinalRLengthening"))
        current = reader.build_rule_heading_map()
        all_rules = reader.build_all_source_rule_heading_map()
        issues, _ = crossrefs.scan_file(
            path, current, all_rules,
            {(heading.sc_number, heading.rule_name) for heading in current.values()},
        )
        self.assertEqual(issues, [])

    def test_source_locator_gate_matches_rendered_gate_not_audit_metadiscussion(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "source.md"
            for text in (
                "no residual sect/sects citation locators in TeX or PDF",
                "[@Hill2017, pp. 142--148]", "[@Campbell1959, §125]",
            ):
                path.write_text(text)
                self.assertEqual(locators.scan_file(path), [], text)
            for text in (
                "[@Campbell1959, sect. 125]", "[@Campbell1959, sects 125--126]",
                "Campbell (1959), Sect. 125", "SECTS. 125 and 126",
            ):
                path.write_text(text)
                self.assertEqual(locators.scan_file(path), [(1, text)])

    def test_sc112_and_authorized_later_publications_are_the_only_manifest_additions(self):
        path = ASSEMBLY / "manifest_all_by_class.tsv"
        old = {row["row_id"]: row for row in table(committed(path))}
        current = table(path.read_text())
        now = {row["row_id"]: row for row in current}
        self.assertEqual(len(current), len(now))
        self.assertEqual((len(old), len(now)), (165, 196))
        self.assertEqual(set(now) - set(old), {
            "2148", "2333", "2334", "2335", "2336", "2201", "2282", "2006",
            "2337", "2208", "2338", "2339", "2061", "2340", "2341",
            "1956", "2055", "2099", "2117", "2343", "2344",
            "2120", "2327", "2328", "2329", "2345", "2346", "2347", "2348", "2349", "2350"})
        self.assertEqual(set(old) - set(now), set())
        self.assertEqual(sum(r["derivation_class"] == "regular" for r in current), 120)
        # Positions are editorial (see test_lexical_editorial_order); every
        # scientific column of every pre-existing entry must be unchanged.
        presentation = {"global_order", "class_order"}
        for row_id, before in old.items():
            after = now[row_id]
            if row_id == "2302":
                before = dict(before, protoform="*wír-àldiz", protoform_variety="",
                              derivation_class="regular", class_bucket="regular",
                              section_title="Regular derivations")
            if row_id == "2011":
                before = dict(before, counterpart="fundne", protoform="*fúnðanai")
            if row_id == "2141":
                self.assertEqual((before["counterpart"], before["proto"], before["protoform"]),
                                 ("mare", "*márōn", "*márōn"))
                before = dict(before, counterpart="mære",
                              trace_match_basis="lexical item + PROTOFORM + PROTO + EXPECTED + OUTPUTS")
            if row_id == "2016":
                self.assertEqual(before["counterpart"], "flasce")
                self.assertEqual(before["trace_match_basis"],
                                 "lexical item + PROTOFORM + EXPECTED + OUTPUTS")
                before = dict(before,
                              protoform="*fláskōniz", counterpart="flascan",
                              derivation_class="regular", class_bucket="regular",
                              section_title="Regular derivations",
                              trace_match_basis="lexical item + PROTOFORM + EXPECTED + OUTPUTS")
            if row_id == "2053":
                before = dict(
                    before, counterpart="hamer", protoform="*xámaraz",
                    derivation_class="attested_variant", class_bucket="attested_variant",
                    section_title="Attested variants and selected comparison forms",
                    trace_match_basis="lexical item + PROTOFORM + PROTO + EXPECTED + OUTPUTS")
            if row_id == "2069":
                before = dict(before, proto="*xágjō", protoform="*xágjō")
            if row_id == "2152":
                before = dict(before, protoform="*rástǭ")
            if row_id == "2183":
                before = dict(before, proto="*skuldraz", protoform="*skúldramaz",
                              derivation_class="regular", class_bucket="regular",
                              section_title="Regular derivations",
                              trace_match_basis="lexical item + PROTOFORM + EXPECTED + OUTPUTS")
            if row_id in {"2186", "2317", "2318"}:
                protoform = {"2186": "*skáwwōjaną", "2317": "*skáwwô", "2318": "*skáwwōθi"}
                before = dict(before, proto="*skáwwōjaną", protoform=protoform[row_id],
                              derivation_class="regular", class_bucket="regular",
                              section_title="Regular derivations")
            if row_id in {"2138", "2332"}:
                protoform, target = {
                    "2138": ("*nátjai", "nette"), "2332": ("*xíwjas", "hīewes"),
                }[row_id]
                before = dict(before, protoform=protoform, counterpart=target,
                              notes="title counterpart differs from metadata COUNTERPART",
                              trace_match_basis="lexical item + PROTOFORM + EXPECTED + OUTPUTS")
            self.assertEqual(
                {k: v for k, v in after.items() if k not in presentation},
                {k: v for k, v in before.items() if k not in presentation},
            )
        for row_id, word, target, proto in (
            ("2333", "there", "þǣr", "*θár"), ("2334", "where", "hwǣr", "*xwár"),
        ):
            row = now[row_id]
            self.assertEqual((row["lexical_item"], row["counterpart"], row["proto"],
                              row["protoform"], row["derivation_class"]),
                             (word, target, proto, proto, "regular"))
            self.assertEqual(row["trace_match_status"], "confident")
            self.assertEqual(row["section_title"], "Regular derivations")
            regular = table((ASSEMBLY / "manifest_regular.tsv").read_text())
            self.assertEqual([r for r in regular if r["row_id"] == row_id], [row])

    def test_each_book_includes_each_entry_once_with_its_own_trace(self):
        traces = volume.parse_trace_entries(volume.TRACE_REPORT_PATH.read_text())
        for word, target, proto, lengthened, fronted in (
            ("there", "þǣr", "*θár", "θār", "θǣr"),
            ("where", "hwǣr", "*xwár", "xwār", "xwǣr"),
        ):
            path = next(MODELS.glob(f"*-{word}-{target}.model.md"))
            model = volume.parse_model_entry(path)
            trace, _, confident = volume.match_trace_entry(model, traces)
            self.assertTrue(confident)
            self.assertEqual((trace["title"], trace["proto"], trace["expected"], trace["outcome"]),
                             (word, proto, target, target))
            self.assertFalse(manifests.parse_model_entry(path)["missing_metadata"])
            self.assertTrue(path.with_name(path.name.replace(".model.", ".source_ledger.")).is_file())
            if word == "where":
                rewritten = volume.rewrite_entry(model, trace)
                self.assertIn(r"while \emph{*xw-} represents", rewritten)
                self.assertIn(r"orthographically as \emph{hw-}", rewritten)
                self.assertNotIn("*xw-*", rewritten)
            for filename, start, stop in (
                ("lexical_volume_alpha_01.md", "## Part I. Regular derivations",
                 "## Part II. Attested variants"),
                ("capr_book_draft_alpha_01.md", "# Regular derivations",
                 "# Attested variants"),
            ):
                text = (ASSEMBLY / filename).read_text()
                heading = f"{word} — OE _{target}_"
                self.assertEqual(text.count(heading), 1)
                self.assertLess(text.index(start), text.index(heading))
                self.assertLess(text.index(heading), text.index(stop))
                entry = text[text.index(heading):].split("Reconstruction and comparative evidence", 1)[0]
                if filename == "lexical_volume_alpha_01.md":
                    self.assertIn(f"Proto input: _\\{proto}_", entry)
                    self.assertIn(f"Old English form: _{target}_", entry)
                    self.assertIn("PNWGmc Monosyllabic Final R Lengthening", entry)
                else:
                    forms = " → ".join(f"`{form}`" for form in (proto[1:], lengthened, fronted, target))
                    self.assertIn(f"Model A: {forms}\n", entry)

    def test_publication_index_delta_has_only_exact_new_provenance(self):
        path = semantics.ALLOWLIST_TSV
        fields = ("action", "language", "form", "form_role", "source_scope", "source_ref")
        keys = lambda rows: {tuple(row[field] for field in fields) for row in rows}
        old = keys(table(committed(path)))
        current = keys(table(subprocess.check_output([
            "git", "show", "5665e3038dab311a4803e64b0f517b03b4806b4d:"
            + str(path.relative_to(ROOT))], cwd=ROOT, text=True)))
        self.assertEqual(old - current, set())
        prefix = "Germanic/docs/lexeme_reports/model_entries/"
        there = prefix + "2333-there-þǣr.model.md"
        where = prefix + "2334-where-hwǣr.model.md"
        expected = {
            ("oe", "þǣr", "target_form", "explicit_tag", there),
            ("oe", "ðǣr", "comparison_form", "explicit_tag", there),
            ("oe", "ðēr", "comparison_form", "explicit_tag", there),
            ("oe", "hwǣr", "target_form", "explicit_tag", where),
            ("oe", "hwēr", "comparison_form", "explicit_tag", where),
            ("pgmc", "þar", "source_protoform", "explicit_tag", there),
            ("pgmc", "hwar", "source_protoform", "explicit_tag", where),
            ("pgmc", "xwar", "source_protoform", "explicit_tag", where),
            ("pgmc", "θár", "selected_input", "explicit_tag", there),
            ("pgmc", "xwár", "selected_input", "explicit_tag", where),
            ("pgmc", "*θár", "source_protoform", "lexical_protoform", "there — OE þǣr"),
            ("pgmc", "*xwár", "source_protoform", "lexical_protoform", "where — OE hwǣr"),
        }
        self.assertEqual(current - old, {("add", *row) for row in expected})
        semantics.run_index_fingerprint_checks()

    def test_sc112_publication_did_not_change_scientific_sources_or_receipts(self):
        # This is an assertion about the completed SC112 publication, not a
        # permanent freeze of the living registry against later adjudications.
        paths = (
            "Germanic/data", "Germanic/fsts", "Germanic/docs/sound_changes/registry",
            "Germanic/docs/sound_changes/cascade_baseline",
            "Germanic/docs/sound_changes/audits/sc015-r-adverb-lengthening-investigation",
            "Germanic/docs/lexeme_reports/pgmc_reconstructions",
        )
        changed = subprocess.check_output(
            ["git", "diff", BASE, PUBLICATION_CLOSURE, "--name-only", "--", *paths],
            cwd=ROOT, text=True).split()
        self.assertEqual(changed, [])

    def test_stage_resolution_provenance_migration_was_exact(self):
        receipt = "Germanic/docs/lexeme_reports/pgmc_reconstructions/survey_provenance.json"
        self.assert_stage_resolution_provenance_migration(receipt)

    def assert_stage_resolution_provenance_migration(self, receipt):
        """The one documented difference from the SC112 closure receipt.

        Stage resolution moved unchanged from the lexical assembler to
        tools/entry_stages.py so presentation edits cannot alter scientific
        provenance. This is a dependency migration, not a new scientific result:
        only the three code-input keys below may differ, every output digest and
        other field is identical, and the moved functions are byte-identical.
        """
        generator = "Germanic/docs/assembly/build_class_manifests.py"
        stages = "Germanic/tools/entry_stages.py"
        survey = "Germanic/tools/pgmc_reconstruction_survey.py"
        # Test the completed dependency migration, not a permanent freeze of
        # bibliographic inputs against subsequent source acquisitions.
        now = json.loads(committed(ROOT / receipt, ARCHITECTURE_CLOSURE))
        base = json.loads(committed(ROOT / receipt))
        differing = {key for key in set(now["inputs"]) | set(base["inputs"])
                     if now["inputs"].get(key) != base["inputs"].get(key)}
        self.assertEqual(differing, {generator, stages, survey})
        self.assertNotIn(generator, now["inputs"])
        self.assertNotIn(stages, base["inputs"])
        self.assertEqual(
            now["inputs"][stages],
            hashlib.sha256(committed(ROOT / stages, ARCHITECTURE_CLOSURE).encode()).hexdigest())
        for record in (now, base):
            record.pop("inputs")
        self.assertEqual(now, base)

        old_generator = committed(ROOT / generator)
        moved = committed(ROOT / stages, ARCHITECTURE_CLOSURE)
        for name in ("load_stage_metadata", "resolve_stages"):
            self.assertEqual(function_source(moved, name), function_source(old_generator, name))
        old_lines = committed(ROOT / survey).splitlines()
        new_lines = committed(ROOT / survey, ARCHITECTURE_CLOSURE).splitlines()
        edits = [line for line in difflib.ndiff(old_lines, new_lines)
                 if line[:2] in ("- ", "+ ") and line[2:].strip()]
        self.assertEqual(sorted(edits), sorted([
            '- sys.path.insert(0, str(ROOT / "Germanic/docs/assembly"))',
            "- from build_class_manifests import resolve_stages",
            "+ from entry_stages import resolve_stages",
            '-         ROOT / "Germanic/docs/assembly/build_class_manifests.py",',
            '+         ROOT / "Germanic/tools/entry_stages.py",',
        ]))


if __name__ == "__main__":
    unittest.main()
