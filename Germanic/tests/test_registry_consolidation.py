"""Structural invariants for the consolidated control plane.

These tests enforce the SOURCE / GENERATED / ARCHIVE contract:
- the canonical registries are internally coherent;
- generated views reproduce byte-identically from canonical sources;
- retired SCs cannot re-enter live executable machinery;
- adjudication memos agree with the registry verdicts;
- archived material is not an input to current-state generation;
- current navigation docs do not present archived files as authoritative.
"""

import importlib.util
import csv
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[2]
TOOLS = REPO_ROOT / "Germanic/tools"
SC_DIR = REPO_ROOT / "Germanic/docs/sound_changes"
REGISTRY_DIR = SC_DIR / "registry"
ARCHIVE_DIRS = (
    REPO_ROOT / "Germanic/docs/archive",
    SC_DIR / "archive",
)
FST = REPO_ROOT / "Germanic/fsts/germanic.txt"
ORDER_MANIFEST = SC_DIR / "cascade_baseline/cascade_order_manifest.tsv"
BASELINE_SUMMARY = SC_DIR / "cascade_baseline/cascade_baseline_summary.json"
BASELINE = SC_DIR / "cascade_baseline"
BASELINE_OUTPUTS = BASELINE / "cascade_baseline_outputs.tsv"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, TOOLS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules.setdefault(name, mod)
    spec.loader.exec_module(mod)
    return mod


views = _load("generate_registry_views")
adjudicate = _load("adjudicate")


class RegistryCoherenceTests(unittest.TestCase):
    def setUp(self):
        self.reg = views.read_tsv(views.SC_REGISTRY)
        self.edges = views.read_tsv(views.EDGE_REGISTRY)
        self.by_id = {r["sc_id"]: r for r in self.reg}

    def test_every_sc_appears_exactly_once(self):
        ids = [r["sc_id"] for r in self.reg]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(re.fullmatch(r"SC\d{3}[a-z]?", i) for i in ids), ids)

    def test_validator_reports_no_errors(self):
        self.assertEqual(views.validate_registry(self.reg, self.edges), [])

    def test_edge_endpoints_exist_in_registry(self):
        # Boundary/technical edges may target non-SC sentinels: the
        # PWGmcChanges umbrella FST block and the RUNNER_LIMIT marker.
        sentinels = {"PWGmcChanges", "EarlyEnglishLineChanges", "RUNNER_LIMIT"}
        for e in self.edges:
            self.assertIn(e["source_change_id"], self.by_id)
            tgt = e["target_change_id"]
            if tgt in sentinels:
                self.assertIn(
                    e["relation_type"],
                    {"runner_limited_boundary", "technical_computational",
                     "superseded_experiment"},
                    e,
                )
                if e["relation_type"] == "superseded_experiment":
                    self.assertEqual(e["evidence_basis"], "archived_experiment", e)
            else:
                self.assertIn(tgt, self.by_id)

    def test_verdict_tokens_are_in_controlled_vocabulary(self):
        for r in self.reg:
            for tok in filter(None, r["verdict"].split("/")):
                self.assertIn(tok, views.VERDICT_VOCABULARY, r["sc_id"])

    def test_adjudicated_rows_point_to_existing_memo(self):
        for r in self.reg:
            if r["adjudication_status"] == "adjudicated":
                memo = r["adjudication_memo"]
                self.assertTrue(memo, r["sc_id"])
                self.assertTrue((REPO_ROOT / memo).exists(), memo)


class GeneratedViewTests(unittest.TestCase):
    def test_generated_views_reproduce_exactly(self):
        for path, text in views.build_all().items():
            self.assertTrue(path.exists(), path)
            self.assertEqual(
                path.read_text(encoding="utf-8"),
                text,
                f"{path} is dirty: regenerate with "
                "python3 Germanic/tools/generate_registry_views.py",
            )

    def test_generated_files_carry_do_not_edit_banner(self):
        for path in views.build_all():
            head = path.read_text(encoding="utf-8")[:400]
            self.assertIn("GENERATED", head, path)
            self.assertIn("DO NOT EDIT", head, path)


class RetiredExecutableTests(unittest.TestCase):
    def test_retired_fst_identifiers_are_not_live(self):
        reg = views.read_tsv(views.SC_REGISTRY)
        fst_text = FST.read_text(encoding="utf-8")
        live_lines = [
            l for l in fst_text.splitlines() if not l.lstrip().startswith("#")
        ]
        manifest_text = ORDER_MANIFEST.read_text(encoding="utf-8")
        for r in reg:
            if r["lifecycle_status"] != "retired":
                continue
            self.assertEqual(r["staging_row"], "no", r["sc_id"])
            ident = r["fst_identifier"]
            if not ident:
                continue
            for line in live_lines:
                self.assertNotRegex(
                    line,
                    rf"\bdefine\s+{re.escape(ident)}\b",
                    f"retired {r['sc_id']} identifier {ident} still defined",
                )
            self.assertNotIn(
                ident,
                manifest_text,
                f"retired {r['sc_id']} identifier {ident} in live order manifest",
            )


class MemoAgreementTests(unittest.TestCase):
    def test_memo_registry_verdict_lines_agree_with_registry(self):
        reg = views.read_tsv(views.SC_REGISTRY)
        for r in reg:
            if r["adjudication_status"] != "adjudicated":
                continue
            self.assertEqual(adjudicate.check_memo(r["sc_id"]), [], r["sc_id"])


class ReadingListTests(unittest.TestCase):
    def test_grouped_dossier_discoverable_without_literal_sc_id(self):
        # SC024's evidence dossier is the grouped SC018-SC025 book dossier,
        # whose filename does not contain the string 'sc024'. The reading
        # list must find it from the canonical capr_evidence field, not by
        # filename guessing.
        row = adjudicate.load_registry_row("SC024")
        ann = adjudicate.load_annotation_row("SC024")
        sections, warnings = adjudicate.reading_list(row, ann)
        self.assertEqual(warnings, [])
        required = sections["REQUIRED CURRENT SOURCES"]
        grouped = [p for p in required if "018-025" in p]
        self.assertTrue(grouped, required)
        self.assertNotIn("sc024", grouped[0].lower())
        prose = sections["PUBLICATION PROSE (inspect/update after verdict)"]
        self.assertTrue(any("reader_facing/024-long-e-lowering.md" in p for p in prose), prose)
        self.assertTrue(
            any("chronology_cards/SC024" in p for p in sections["CHRONOLOGY EVIDENCE"])
        )

    def test_adjudicated_sc_reading_list_includes_memo(self):
        row = adjudicate.load_registry_row("SC023")
        sections, warnings = adjudicate.reading_list(
            row, adjudicate.load_annotation_row("SC023")
        )
        self.assertEqual(warnings, [])
        self.assertTrue(
            any("sc023-adjudication.md" in p for p in sections["EXISTING ADJUDICATION"])
        )

    def test_every_registry_document_pointer_resolves(self):
        unresolved = []
        for r in views.read_tsv(views.SC_REGISTRY):
            for field in (
                "capr_evidence",
                "chronology_card",
                "source_reader_facing_file",
                "adjudication_memo",
            ):
                for ref in adjudicate.split_refs(r.get(field, "")):
                    if adjudicate.resolve_doc(ref) is None:
                        unresolved.append((r["sc_id"], field, ref))
        self.assertEqual(unresolved, [])


class NextScTests(unittest.TestCase):
    def route(self, rows, start="SC020"):
        with tempfile.TemporaryDirectory() as directory:
            policy = Path(directory) / "programme.json"
            policy.write_text(json.dumps({"start_sc": start}), encoding="utf-8")
            with patch.object(adjudicate, "PROGRAMME", policy), \
                    patch.object(adjudicate, "read_tsv", return_value=rows):
                return adjudicate.next_sc()

    def row(self, sc, status="unadjudicated", lifecycle="active",
            entry_type="sound_change"):
        return {"sc_id": sc, "adjudication_status": status,
                "lifecycle_status": lifecycle, "entry_type": entry_type}

    def test_next_sc_derives_from_registry_state(self):
        reg = views.read_tsv(views.SC_REGISTRY)
        nxt = adjudicate.next_sc()
        start = adjudicate.sc_num(json.loads(
            adjudicate.PROGRAMME.read_text(encoding="utf-8"))["start_sc"])
        pending = [r["sc_id"] for r in reg
                   if r["lifecycle_status"] == "active"
                   and r["adjudication_status"] != "adjudicated"
                   and r["entry_type"] not in {"support_stage", "technical_marker"}
                   and adjudicate.sc_num(r["sc_id"]) >= start]
        expected = min(pending, key=lambda sc: (adjudicate.sc_num(sc), sc), default=None)
        self.assertEqual(nxt, expected)
        if nxt is None:
            return
        row = {r["sc_id"]: r for r in reg}[nxt]
        self.assertEqual(row["lifecycle_status"], "active")
        self.assertNotEqual(row["adjudication_status"], "adjudicated")
        self.assertNotIn(row["entry_type"], {"support_stage", "technical_marker"})

    def test_scoped_and_out_of_band_verdicts_cannot_skip_pending_work(self):
        rows = [self.row("SC020", "adjudicated"), self.row("SC021"),
                self.row("SC056", "adjudicated"), self.row("SC057")]
        rows += [self.row(f"SC{n:03}", "adjudicated") for n in range(101, 105)]
        rows.append(self.row("SC105", entry_type="support_stage"))
        self.assertEqual(self.route(list(reversed(rows))), "SC021")

    def test_support_and_retired_entries_are_skipped(self):
        rows = [self.row("SC020", "adjudicated"),
                self.row("SC021", entry_type="support_stage"),
                self.row("SC022", lifecycle="retired"), self.row("SC023")]
        self.assertEqual(self.route(rows), "SC023")

    def test_technical_markers_do_not_interrupt_historical_adjudication(self):
        rows = [self.row("SC037", "adjudicated"),
                self.row("SC038", entry_type="technical_marker"),
                self.row("SC039", "adjudicated"),
                self.row("SC040", "adjudicated"), self.row("SC041")]
        self.assertEqual(self.route(rows, start="SC037"), "SC041")
        rows[-1]["adjudication_status"] = "adjudicated"
        self.assertIsNone(self.route(rows, start="SC037"))

    def test_sequential_progress_and_pending_start(self):
        rows = [self.row("SC020"), self.row("SC021"), self.row("SC022")]
        self.assertEqual(self.route(rows), "SC020")
        rows[0]["adjudication_status"] = "adjudicated"
        self.assertEqual(self.route(rows), "SC021")
        rows[1]["adjudication_status"] = "adjudicated"
        self.assertEqual(self.route(rows), "SC022")

    def test_programme_start_excludes_backlog_without_changing_verdicts(self):
        rows = [self.row("SC001"), self.row("SC020"), self.row("SC021")]
        self.assertEqual(self.route(rows), "SC020")
        self.assertEqual(self.route(rows, start="SC021"), "SC021")
        self.assertTrue(all(r["adjudication_status"] == "unadjudicated" for r in rows))

    def test_exhausted_programme_does_not_fall_back_to_earlier_backlog(self):
        rows = [self.row("SC001"), self.row("SC020", "adjudicated"),
                self.row("SC105", entry_type="support_stage")]
        self.assertIsNone(self.route(rows))

    def test_invalid_policy_fails_explicitly(self):
        with tempfile.TemporaryDirectory() as directory:
            policy = Path(directory) / "programme.json"
            with patch.object(adjudicate, "PROGRAMME", policy), \
                    patch.object(adjudicate, "read_tsv",
                                 return_value=[self.row("SC020")]):
                with self.assertRaises(FileNotFoundError):
                    adjudicate.next_sc()
                for value in ([], {}, {"start_sc": 20}, {"start_sc": "SC020",
                              "extra": True}, {"start_sc": "SC999"}):
                    policy.write_text(json.dumps(value), encoding="utf-8")
                    with self.subTest(value=value), self.assertRaises(ValueError):
                        adjudicate.next_sc()

    def test_current_state_does_not_hardcode_next_sc(self):
        text = (REPO_ROOT / "Germanic/docs/CURRENT_STATE.md").read_text(encoding="utf-8")
        self.assertNotRegex(
            text,
            r"[Nn]ext SC in sequence:\s*SC\d",
            "CURRENT_STATE.md hard-codes the next SC; it must be derived "
            "via `adjudicate.py --next`",
        )


class ArchiveIsolationTests(unittest.TestCase):
    def test_no_generator_input_lives_in_an_archive(self):
        for path in views.DECLARED_INPUTS:
            for arch in ARCHIVE_DIRS:
                self.assertNotIn(str(arch), str(path))

    def test_navigation_docs_do_not_cite_archives_as_authoritative(self):
        docs = [
            REPO_ROOT / "Germanic/docs/README.md",
            REPO_ROOT / "Germanic/docs/CURRENT_STATE.md",
            SC_DIR / "README.md",
        ]
        for doc in docs:
            text = doc.read_text(encoding="utf-8")
            for stale in ("DEV_NOTES.md", "CANONICAL_STATE.md", "WORKFLOW.md"):
                for line in text.splitlines():
                    if stale in line:
                        self.assertRegex(
                            line.lower(),
                            r"archive|frozen|historical|tombstone|superseded",
                            f"{doc} cites {stale} without marking it archival: {line}",
                        )

    def test_tombstones_point_to_archive(self):
        for name in ("CANONICAL_STATE.md", "DEV_NOTES.md", "WORKFLOW.md"):
            tomb = REPO_ROOT / "Germanic/docs" / name
            self.assertTrue(tomb.exists(), name)
            text = tomb.read_text(encoding="utf-8")
            self.assertIn("archive/", text, name)
            self.assertLess(len(text), 2000, f"{name} tombstone is not small")


class FingerprintGuardTests(unittest.TestCase):
    def test_fingerprints_preserve_historical_and_candidate_transitions(self):
        historical = json.loads(
            (BASELINE / "cascade_baseline_summary_pre_sc112_expansion.json").read_text(
                encoding="utf-8"
            )
        )
        data = json.loads(BASELINE_SUMMARY.read_text(encoding="utf-8"))
        before_candidate = json.loads(
            (BASELINE / "cascade_baseline_summary_pre_sc042_final_nasal_candidate.json").read_text(
                encoding="utf-8"))
        # outputs_sha256 rebaselined 2026-09-06 for the sow/laewan
        # follow-up (memo §12.4): two corpus rows added (sow, betray);
        # every pre-existing output byte-identical (legacy sha unchanged).
        # Rebaselined again for `thought` (sc025-sc104 memo §12): one row
        # added as the live low-vowel witness of SC103 -> SC104; all 385
        # pre-existing outputs byte-identical, legacy sha still unchanged.
        # Rebaselined again for the SC010 *w-gemination follow-up: hay's
        # selected input was corrected from *xáwwją to *xáwją and row hue
        # (2332) was added. Every pre-existing OE output is byte-identical;
        # the legacy sha moves only because the legacy key file was repointed
        # to hay's corrected protoform, which the fingerprint hashes beside
        # the unchanged output.
        # SC034 later changes only straw's output and match flag with an exact
        # approval receipt; the pre-SC034 and immutable legacy archives remain.
        # SC015 subsequently changes only three learn targets/finals, retaining
        # every inherited input and the same eight mismatch identities.
        # Rebaselined again for the SC065 filth admission (row 2335), the live
        # medial-syncope witness (*fūliþō > fȳlþ): one row added with an exact
        # expansion receipt; every pre-existing output byte-identical and the
        # legacy sha unchanged (audits/sc065-adjudication.md).
        # SC040 adds only earthly (2336), with all previous 390 records and
        # the immutable380 conserved (test_earthly_2336_adoption.py).
        # Consolidation migrates only the two approved spindle/filth cells;
        # the earlier expansion archives and mismatch identities remain.
        self.assertEqual(
            historical["outputs_sha256"],
            "b85be7e765245d5fabc05f536b19a8e35f0ec2e4220e6f23237d81d83ceb42bb",
        )
        self.assertEqual(
            historical["lexical_outputs_sha256"],
            "e495ab40d4fb34f2117c6d8590ee11e18166271e01712755b99507bf9933aef2",
        )
        self.assertEqual(
            before_candidate["legacy_subset_sha256"],
            "a004ea461f76e5ca0c00d4ab407648247222a5123ccad31e2c6a89fe0223ed47",
        )
        self.assertEqual(
            before_candidate["outputs_sha256"],
            "43a57847b70b39ec130b4b52a17065be8cedd0e5fe7c6cc801ae1bcecae9fe2c",
        )
        # SC006 changes only the instrumental shoulder output. Keep the
        # preceding active fingerprint pinned independently of the live one.
        before_apocope = json.loads(
            (BASELINE / "cascade_baseline_summary_pre_sc006.json").read_text(
                encoding="utf-8"))
        self.assertEqual(before_apocope["legacy_subset_sha256"],
                         "1b53e382bb320caf05c795218fe626bf7d0fd8f4e19da3af7f4ef6190d7892ee")
        before_dative = json.loads(
            (BASELINE / "cascade_baseline_summary_pre_sc005_shoulder_dative.json").read_text(
                encoding="utf-8"))
        self.assertEqual(before_dative["legacy_subset_sha256"],
                         "8d6e29fde9586537d90ba04f99ab1b585d1373999de3f676e6d5711e9647407b")
        before_show = json.loads(
            (BASELINE / "cascade_baseline_summary_pre_sc034_show_geminate.json").read_text(
                encoding="utf-8"))
        self.assertEqual(before_show["legacy_subset_sha256"],
                         "943161d1f30a75707a6893cd7d31f5e08a507bf9f2284ba663d012a0386807d4")
        self.assertEqual(data["legacy_subset_sha256"],
                         "9fe482c605175b72de6424a5bfb829b85f57f9ac14bac8c253d0485c6f6478b3")
        before_medial = json.loads(
            (BASELINE / "cascade_baseline_summary_pre_sc083_call_admission.json").read_text(
                encoding="utf-8"))
        self.assertEqual(before_medial["outputs_sha256"],
                         "51953ed3a411b10bfa551de996053bc805ba87525180c4bf13f9b1ba46d4ee0e")
        before_west_saxon = json.loads(
            (BASELINE / "cascade_baseline_summary_pre_sc086_west_saxon_targets.json").read_text(
                encoding="utf-8"))
        self.assertEqual(before_west_saxon["outputs_sha256"],
                         "93f979f2986c8ebbdf8ddf2221510f8a301e970d357960356f96f6cdcde294e5")
        before_retirement = json.loads(
            (BASELINE / "cascade_baseline_summary_pre_sc083_call_retirement.json").read_text(
                encoding="utf-8"))
        self.assertEqual(before_retirement["outputs_sha256"],
                         "1e37648ef3b3b0ada431df5094f1a39abfd1711e7fb192d8687af6285261dc40")
        previous = {
            row["row_id"]: row
            for row in csv.DictReader(
                (BASELINE / "cascade_baseline_outputs_pre_sc112_expansion.tsv").open(
                    encoding="utf-8"
                ),
                delimiter="\t",
            )
        }
        current = {
            row["row_id"]: row
            for row in csv.DictReader(
                (BASELINE / "cascade_baseline_outputs_pre_sc036_world.tsv").open(
                    encoding="utf-8"), delimiter="\t"
            )
        }
        self.assertEqual(set(current) - set(previous), {"2333", "2334"})
        for row_id in previous:
            self.assertEqual(
                tuple(current[row_id][field] for field in (
                    "concept", "proto", "proto_norm", "fst_input",
                    "word_stress", "phonological_finality", "counterpart",
                    "outputs",
                )),
                tuple(previous[row_id][field] for field in (
                    "concept", "proto", "proto_norm", "fst_input",
                    "word_stress", "phonological_finality", "counterpart",
                    "outputs",
                )),
            )
        self.assertEqual(current["2333"]["outputs"], "þǣr")
        self.assertEqual(current["2334"]["outputs"], "hwǣr")


if __name__ == "__main__":
    unittest.main()
