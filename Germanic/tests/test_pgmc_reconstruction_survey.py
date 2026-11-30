from __future__ import annotations

import copy
import re
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import pgmc_reconstruction_survey as survey


class SurveyValidationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        holding = self.root / "docs/references/source.txt"
        holding.parent.mkdir(parents=True)
        holding.write_text("local held source", encoding="utf-8")
        self.sources = [{
            "source_key": "Source", "role": "reconstruction",
            "holding_paths": "docs/references/source.txt",
            "scope": "PGmc word reconstructions", "edition_status": "verified",
            "conventions_status": "verified", "notes": "actual held edition",
            "consultation_mode": "systematic_relevant", "priority": "1",
            "payoff": "addresses a specific reconstructed formation",
        }]
        self.corpus = [{"row_id": "1"}, {"row_id": "2"}]
        self.forms = [{
            "evidence_id": "form1", "row_ids": "1", "source_key": "Source",
            "printed_pages": "12-13", "locator": "s.v. source form",
            "diplomatic_form": "*éą", "asserted_stage": "unspecified_by_source",
            "form_kind": "word", "cell": "not specified",
            "comparison_form": "*éą", "normalization_basis": "identity",
            "argument": "actual source argument", "verification": "text_checked",
            "confidence": "low", "quoted_author": "",
            "basis": "docs/references/source.txt", "notes": "",
        }]
        self.reviews = [{
            "row_id": "1", "source_key": "Source", "status": "evidence_found",
            "evidence_ids": "form1", "search_basis": "full relevant source entry",
            "assessment": "source stage is not specified",
        }]

    def validate(self):
        survey.validate(self.sources, self.forms, self.reviews, self.corpus,
                        {"Source"}, self.root)

    def test_holding_preparation_is_reused_only_within_one_pass(self):
        self.forms.append(dict(self.forms[0], evidence_id="form2"))
        self.reviews[0]["evidence_ids"] = "form1;form2"
        original_open = Path.open
        with patch.object(Path, "open", autospec=True, side_effect=original_open) as opened:
            self.validate()
            self.assertEqual(opened.call_count, 1)
            self.validate()
            self.assertEqual(opened.call_count, 2)
        (self.root / self.forms[0]["basis"]).unlink()
        with self.assertRaisesRegex(survey.SurveyError, "missing.*holding"):
            self.validate()

    def test_reused_holding_does_not_skip_other_evidence_checks(self):
        self.forms.append(dict(self.forms[0], evidence_id="form2", printed_pages="invalid"))
        self.reviews[0]["evidence_ids"] = "form1;form2"
        with self.assertRaisesRegex(survey.SurveyError, "form2: printed pages"):
            self.validate()

    def test_missing_review_is_unchecked_not_absent(self):
        self.validate()
        checks = survey.coverage_rows(self.corpus, self.sources, self.reviews, [{
            "source_key": "Source", "row_id": "2", "selection_basis": "specific formation question",
        }])
        self.assertEqual([row["status"] for row in checks], ["evidence_found", "unchecked"])
        self.assertTrue(survey.incomplete(self.sources, checks))

    def test_portable_missing_declared_original_is_not_a_new_verification(self):
        self.sources[0]["holding_paths"] += ";docs/references/original.pdf"
        self.forms[0]["basis"] = "docs/references/original.pdf"
        self.forms[0]["verification"] = "page_image_checked"
        before = copy.deepcopy(self.forms)
        with patch.object(survey, "tracked_paths", return_value={"docs/references/source.txt"}):
            survey.validate(self.sources, self.forms, self.reviews, self.corpus,
                            {"Source"}, self.root, mode="portable")
        self.assertEqual(self.forms, before)
        with self.assertRaisesRegex(survey.SurveyError, "missing.*holding"):
            self.validate()

    def test_portable_still_requires_tracked_text_and_safe_original_paths(self):
        with patch.object(survey, "tracked_paths", return_value=set()):
            with self.assertRaisesRegex(survey.SurveyError, "must be tracked"):
                survey.validate(self.sources, self.forms, self.reviews, self.corpus,
                                {"Source"}, self.root, mode="portable")
            self.sources[0]["holding_paths"] = "../outside.pdf"
            with self.assertRaisesRegex(survey.SurveyError, "out-of-library"):
                survey.validate(self.sources, self.forms, self.reviews, self.corpus,
                                {"Source"}, self.root, mode="portable")

    def test_portable_declared_private_transcription_preserves_historical_evidence(self):
        private = "docs/references/local/source/complete.txt"
        self.sources[0]["holding_paths"] += ";" + private
        self.forms[0]["basis"] = private
        before = copy.deepcopy(self.forms)
        with patch.object(survey, "tracked_paths", return_value={"docs/references/source.txt"}):
            survey.validate(self.sources, self.forms, self.reviews, self.corpus,
                            {"Source"}, self.root, mode="portable")
        self.assertEqual(self.forms, before)
        with self.assertRaisesRegex(survey.SurveyError, "missing.*holding"):
            self.validate()

    def test_portable_private_basis_must_be_declared_and_tracked_holdings_cannot_disappear(self):
        private = "docs/references/local/source/complete.txt"
        self.forms[0]["basis"] = private
        with patch.object(survey, "tracked_paths", return_value={"docs/references/source.txt"}):
            with self.assertRaisesRegex(survey.SurveyError, "verification basis"):
                survey.validate(self.sources, self.forms, self.reviews, self.corpus,
                                {"Source"}, self.root, mode="portable")
        self.sources[0]["holding_paths"] += ";" + private
        with patch.object(survey, "tracked_paths",
                          return_value={"docs/references/source.txt", private}):
            with self.assertRaisesRegex(survey.SurveyError, "missing.*holding"):
                survey.validate(self.sources, self.forms, self.reviews, self.corpus,
                                {"Source"}, self.root, mode="portable")

    def test_full_missing_pdf_only_holding_fails_even_without_evidence(self):
        self.sources[0]["holding_paths"] = "docs/references/original.pdf"
        with self.assertRaisesRegex(survey.SurveyError, "missing.*holding"):
            survey.validate(self.sources, [], [], self.corpus, {"Source"}, self.root)
        with patch.object(survey, "tracked_paths", return_value=set()):
            survey.validate(self.sources, [], [], self.corpus, {"Source"}, self.root,
                            mode="portable")
        with patch.object(survey, "tracked_paths",
                          return_value={"docs/references/original.pdf"}):
            with self.assertRaisesRegex(survey.SurveyError, "missing.*holding"):
                survey.validate(self.sources, [], [], self.corpus, {"Source"}, self.root,
                                mode="portable")

    def test_reference_symlink_cannot_escape_library_in_either_mode(self):
        outside = self.root / "outside.txt"
        outside.write_text("outside library")
        (self.root / "docs/references/escape.txt").symlink_to(outside)
        self.sources[0]["holding_paths"] = "docs/references/escape.txt"
        with patch.object(survey, "tracked_paths", return_value=set()):
            for mode in ("full", "portable"):
                with self.subTest(mode=mode):
                    with self.assertRaisesRegex(survey.SurveyError, "out-of-library"):
                        survey.validate(self.sources, [], [], self.corpus,
                                        {"Source"}, self.root, mode=mode)

    def test_loader_rejects_duplicate_bibliography_keys(self):
        (self.root / "docs/refs.bib").write_text(
            "@book{Source,\n title = {One}\n}\n"
            "@book{Source,\n title = {Two}\n}\n")
        tables = {"sources.tsv": self.sources, "forms.tsv": self.forms,
                  "coverage.tsv": self.reviews}
        with patch.object(survey, "inventory", return_value=self.corpus), \
                patch.object(survey, "read_table",
                             side_effect=lambda path, columns: tables[path.name]):
            with self.assertRaisesRegex(survey.SurveyError, "duplicate bibliography"):
                survey.load(self.root, mode="full")

    def test_scoped_negative_needs_explicit_basis(self):
        self.reviews.append({
            "row_id": "2", "source_key": "Source", "status": "not_applicable",
            "evidence_ids": "", "search_basis": "", "assessment": "scope exclusion",
        })
        with self.assertRaisesRegex(survey.SurveyError, "search/assessment"):
            self.validate()
        self.reviews[-1]["search_basis"] = "source treats another formation exclusively"
        self.validate()
        self.assertFalse(survey.incomplete(
            self.sources, survey.coverage_rows(self.corpus, self.sources, self.reviews)))

    def test_duplicate_or_unknown_rows_fail(self):
        for links in ("1;1", "999"):
            with self.subTest(links=links):
                self.forms[0]["row_ids"] = links
                with self.assertRaisesRegex(survey.SurveyError, "row links"):
                    self.validate()

    def test_source_attribution_cannot_cross_review(self):
        self.reviews[0]["evidence_ids"] = "missing"
        with self.assertRaisesRegex(survey.SurveyError, "reciprocal"):
            self.validate()

    def test_process_evidence_is_not_a_whole_word(self):
        self.forms[0]["form_kind"] = "process"
        with self.assertRaisesRegex(survey.SurveyError, "not a quoted form"):
            self.validate()
        self.forms[0]["diplomatic_form"] = ""
        self.reviews[0]["status"] = "discussion_only"
        self.validate()

    def test_discussion_only_cannot_hide_authored_reconstruction(self):
        self.reviews[0]["status"] = "discussion_only"
        with self.assertRaisesRegex(survey.SurveyError, "hides a reconstruction"):
            self.validate()

    def test_printed_pages_and_normalization_are_required(self):
        for field, value, message in (
            ("printed_pages", "PAGE338", "printed pages"),
            ("normalization_basis", "", "normalization"),
            ("asserted_stage", "", "asserted_stage"),
            ("basis", "absent.txt", "verification basis"),
        ):
            with self.subTest(field=field):
                saved = copy.deepcopy(self.forms)
                self.forms[0][field] = value
                with self.assertRaisesRegex(survey.SurveyError, message):
                    self.validate()
                self.forms = saved

    def test_confidence_never_changes_source_stage_or_diplomatic_form(self):
        before = copy.deepcopy(self.forms)
        self.validate()
        self.forms[0]["confidence"] = "high"
        self.validate()
        self.assertEqual(self.forms[0]["asserted_stage"], before[0]["asserted_stage"])
        self.assertEqual(self.forms[0]["diplomatic_form"], "*éą")

    def test_unreviewed_source_convention_prevents_completion(self):
        self.sources[0]["conventions_status"] = "unreviewed"
        checks = survey.coverage_rows(self.corpus, self.sources, self.reviews, [{
            "source_key": "Source", "row_id": "1", "selection_basis": "selected formation",
        }])
        self.assertTrue(survey.incomplete(self.sources, checks))

    def test_opportunistic_evidence_is_retained_without_blanket_targets(self):
        self.sources[0]["consultation_mode"] = "opportunistic"
        self.validate()
        checks = survey.coverage_rows(self.corpus, self.sources, self.reviews)
        self.assertEqual(len(checks), 1)
        self.assertEqual(checks[0]["review_required"], "0")
        self.assertEqual(checks[0]["status"], "evidence_found")
        self.assertFalse(survey.incomplete(self.sources, checks))
        with self.assertRaisesRegex(survey.SurveyError, "consultation scope"):
            survey.coverage_rows(self.corpus, self.sources, self.reviews, [{
                "source_key": "Source", "row_id": "2", "selection_basis": "unjustified blanket obligation",
            }])

    def test_noncore_target_requires_known_row_and_explicit_selection(self):
        for row_id, basis in (("999", "specific case"), ("2", "")):
            with self.subTest(row_id=row_id):
                with self.assertRaisesRegex(survey.SurveyError, "selection basis"):
                    survey.validate_targets([{
                        "source_key": "Source", "row_id": row_id, "selection_basis": basis,
                    }], self.corpus, self.sources)

    def test_unknown_or_outside_library_holding_fails(self):
        self.sources[0]["holding_paths"] = "../outside.txt"
        with self.assertRaisesRegex(survey.SurveyError, "out-of-library"):
            self.validate()


class ReadingScopeTests(unittest.TestCase):
    def setUp(self):
        self.corpus = [{"row_id": "1"}, {"row_id": "2"}]
        self.sources = [{
            "source_key": key, "role": "reconstruction",
            "consultation_mode": "systematic_relevant",
            "edition_status": "verified", "conventions_status": "verified",
        } for key in survey.READING_SOURCES]
        self.scopes = []
        for key in survey.READING_SOURCES:
            for kind in ("screen", "method", "passage"):
                scope = dict.fromkeys(survey.SCOPE_COLUMNS, "")
                scope.update(
                    scope_id=f"{key}-{kind}", source_key=key, scope_kind=kind,
                    population_scope="source_general" if kind == "method" else "all_rows",
                    printed_pages="11-12", locator="actual relevant section",
                    selection_basis="named reconstruction question",
                    status="reviewed", search_basis="complete argument and index/alias screen",
                    assessment="bounded actual reading; no lexical absence inferred",
                    verification="text_checked",
                )
                self.scopes.append(scope)
        self.forms = []
        self.targets = []
        self.reviews = []

    def validate(self):
        survey.validate_scopes(
            self.scopes, self.corpus, self.sources, self.forms, self.targets)

    def require_complete(self):
        survey.require_reading_complete(
            self.corpus, self.sources, self.scopes, self.forms, self.targets, self.reviews)

    def test_actual_scoped_reading_does_not_manufacture_lexical_reviews(self):
        self.require_complete()
        self.assertEqual(survey.coverage_rows(
            self.corpus, self.sources, self.reviews, self.targets), [])
        self.assertEqual(len(self.reviews), 0)

    def test_empty_or_deleted_schedule_cannot_complete_named_programme(self):
        self.scopes = []
        with self.assertRaisesRegex(survey.SurveyError, "no screen scope"):
            self.require_complete()
        self.sources = []
        with self.assertRaisesRegex(survey.SurveyError, "missing systematic source"):
            self.require_complete()

    def test_empty_population_cannot_complete_programme(self):
        self.corpus = []
        with self.assertRaisesRegex(survey.SurveyError, "nonempty corpus"):
            self.require_complete()

    def test_pending_screen_does_not_certify_population_review(self):
        scope = self.scopes[0]
        scope.update(status="pending", verification="unreviewed")
        self.validate()
        with self.assertRaisesRegex(survey.SurveyError, "2 rows not applicability-screened"):
            self.require_complete()

    def test_grouped_screens_must_cover_the_exact_population(self):
        self.scopes[0].update(population_scope="named_rows", row_ids="1")
        with self.assertRaisesRegex(survey.SurveyError, "1 rows not applicability-screened"):
            self.require_complete()
        second = dict(self.scopes[0], scope_id="second-screen", row_ids="2")
        self.scopes.append(second)
        self.require_complete()

    def test_completed_pass_needs_methods_and_passage_reading(self):
        self.scopes = [scope for scope in self.scopes if scope["scope_kind"] != "passage"]
        with self.assertRaisesRegex(survey.SurveyError, "no passage scope"):
            self.require_complete()

    def test_unverified_source_conventions_prevent_complete_reading(self):
        self.sources[0]["conventions_status"] = "unreviewed"
        with self.assertRaisesRegex(survey.SurveyError, "conventions not verified"):
            self.require_complete()

    def test_reviewed_scope_needs_actual_printed_pages_and_assessment(self):
        for field, value, message in (
            ("printed_pages", "PAGE338", "printed pages"),
            ("printed_pages", "", "printed pages"),
            ("search_basis", "", "assessment"),
            ("assessment", "", "assessment"),
            ("verification", "unreviewed", "verification"),
        ):
            with self.subTest(field=field, value=value):
                saved = copy.deepcopy(self.scopes)
                self.scopes[0][field] = value
                with self.assertRaisesRegex(survey.SurveyError, message):
                    self.validate()
                self.scopes = saved

    def test_pending_scope_cannot_claim_verified_extraction(self):
        self.scopes[0]["status"] = "pending"
        with self.assertRaisesRegex(survey.SurveyError, "pending scope"):
            self.validate()

    def test_declared_gap_remains_visible_and_blocks_full_verification(self):
        self.scopes[0].update(status="verification_gap", verification="unreviewed",
                              printed_pages="", verification_limits="held excerpt lacks the index")
        self.validate()
        with self.assertRaisesRegex(survey.SurveyError, "verification_gap"):
            self.require_complete()
        progress = survey.reading_progress(
            self.corpus, self.sources, self.scopes, self.forms, self.targets, self.reviews)
        self.assertIn("held excerpt lacks the index", progress)
        self.scopes[0]["verification_limits"] = ""
        with self.assertRaisesRegex(survey.SurveyError, "verification limit"):
            self.validate()

    def test_target_needs_compatible_named_scope_and_actual_review(self):
        key = survey.READING_SOURCES[0]
        self.targets = [{"source_key": key, "row_id": "1",
                         "selection_basis": "actual formation", "scope_ids": ""}]
        with self.assertRaisesRegex(survey.SurveyError, "scope link"):
            self.validate()
        self.targets[0]["scope_ids"] = f"{key}-method"
        with self.assertRaisesRegex(survey.SurveyError, "incompatible target scope"):
            self.validate()
        self.targets[0]["scope_ids"] = f"{key}-passage"
        self.validate()
        with self.assertRaisesRegex(survey.SurveyError, "Ringe2017/1: unchecked"):
            self.require_complete()
        self.reviews = [{"source_key": key, "row_id": "1", "status": "verification_gap"}]
        with self.assertRaisesRegex(survey.SurveyError, "Ringe2017/1: verification_gap"):
            self.require_complete()
        self.reviews[0]["status"] = "discussion_only"
        self.require_complete()

    def test_source_and_row_links_cannot_be_crossed(self):
        self.scopes[0].update(population_scope="named_rows", row_ids="999")
        with self.assertRaisesRegex(survey.SurveyError, "population/row"):
            self.validate()
        self.scopes[0].update(population_scope="named_rows", row_ids="1")
        self.forms = [{"evidence_id": "e", "source_key": survey.READING_SOURCES[1],
                       "row_ids": "1"}]
        self.scopes[0]["evidence_ids"] = "e"
        with self.assertRaisesRegex(survey.SurveyError, "cross-source"):
            self.validate()
        self.forms[0]["source_key"] = survey.READING_SOURCES[0]
        self.forms[0]["row_ids"] = "2"
        with self.assertRaisesRegex(survey.SurveyError, "named scope"):
            self.validate()

    def test_live_dispatch_is_valid_but_not_completed_research(self):
        corpus, sources, forms, reviews = survey.load()
        targets = survey.read_table(
            survey.ROOT / survey.DIRECTORY / "review_targets.tsv", survey.TARGET_COLUMNS)
        scopes = survey.load_scopes(survey.ROOT, corpus, sources, forms, targets)
        for source, expected in (("Ringe2017", 6), ("Fulk2018", 9)):
            completed = [scope for scope in scopes if scope["source_key"] == source]
            self.assertEqual(len(completed), expected)
            self.assertTrue(all(scope["status"] == "reviewed" for scope in completed))
        self.assertEqual({scope["source_key"] for scope in scopes
                          if scope["status"] != "reviewed"}, {"RingeTaylor2014"})
        rt_scopes = [scope for scope in scopes if scope["source_key"] == "RingeTaylor2014"]
        self.assertEqual(len(rt_scopes), 7)
        self.assertEqual([scope["scope_id"] for scope in rt_scopes
                          if scope["status"] != "reviewed"], ["rt-conventions"])
        self.assertEqual(next(scope for scope in rt_scopes
                              if scope["scope_id"] == "rt-conventions")["status"],
                         "verification_gap")
        bounded_earthly = {"Campbell1959", "Toller1921", "HoggGrammar2011",
                          "Hogg1996", "Goering2023"}
        self.assertEqual({scope["source_key"] for scope in scopes},
                         set(survey.READING_SOURCES) | bounded_earthly)
        self.assertTrue(all(scope["status"] == "reviewed" for scope in scopes
                            if scope["source_key"] in bounded_earthly))
        with self.assertRaisesRegex(survey.SurveyError, "INCOMPLETE"):
            survey.require_reading_complete(corpus, sources, scopes, forms, targets, reviews)
        self.assertEqual(sum(review["source_key"] in survey.CORE_SOURCES
                             for review in reviews), 812)

    def test_scope_query_separates_scheduling_from_actual_consultations(self):
        corpus, sources, forms, reviews = survey.load()
        targets = survey.read_table(
            survey.ROOT / survey.DIRECTORY / "review_targets.tsv", survey.TARGET_COLUMNS)
        scopes = survey.load_scopes(survey.ROOT, corpus, sources, forms, targets)
        analysis = survey.load_analysis(survey.ROOT, corpus, forms)
        tables = {
            "corpus": (tuple(corpus[0]), corpus),
            "sources": (survey.SOURCE_COLUMNS, sources),
            "forms": (survey.FORM_COLUMNS, forms),
            "reviews": (survey.REVIEW_COLUMNS, reviews),
            "targets": (survey.TARGET_COLUMNS, targets),
            "reading_scopes": (survey.SCOPE_COLUMNS, scopes),
            **{name: (survey.analytical.TABLES[name], rows) for name, rows in analysis.items()},
        }
        result = survey.analytical.query(tables, """
            SELECT (SELECT count(*) FROM scope_rows
                    WHERE scope_id='ringe-corpus-screen') AS scheduled_rows,
                   (SELECT count(*) FROM reviews
                    WHERE source_key='Ringe2017') AS actual_reviews
        """)
        self.assertEqual(result, "scheduled_rows\tactual_reviews\n406\t194\n")
        result = survey.analytical.query(tables, """
            SELECT count(*) AS pending_evidence FROM scope_evidence se
            JOIN reading_scopes rs USING(scope_id)
            WHERE rs.status='pending'
        """)
        self.assertEqual(result, "pending_evidence\n0\n")

    def test_completed_readings_preserve_local_dates_quantity_and_cell_variants(self):
        _, _, forms, reviews = survey.load()
        evidence = {form["evidence_id"]: form for form in forms}
        for key, page in (("ringe-complete-fight-pgmc", "108"),
                          ("ringe-complete-fight-paradigm", "271")):
            self.assertEqual(evidence[key]["diplomatic_form"], "*fehtaną")
            self.assertEqual(evidence[key]["printed_pages"], page)
            self.assertEqual(evidence[key]["asserted_stage"], "PGmc")
        self.assertEqual(evidence["ringe-system-fight-wg"]["asserted_stage"], "pwgmc")
        for cell in ("nom", "acc"):
            name = evidence[f"ringe-complete-name-{cell}-image"]
            self.assertEqual(name["diplomatic_form"], "namō\u0304")
            self.assertEqual(name["printed_pages"], "312")
            self.assertEqual(name["verification"], "page_image_checked")
        sit = evidence["fulk-complete-sit-p43"]
        alternative = evidence["fulk-complete-sit-e-citation"]
        self.assertEqual((sit["diplomatic_form"], sit["asserted_stage"]),
                         ("*sit-j-anaⁿ", "pgmc"))
        self.assertEqual((alternative["diplomatic_form"], alternative["asserted_stage"]),
                         ("*setjanaⁿ", "not_explicitly_dated"))
        self.assertEqual(sum(row["source_key"] == "Fulk2018" for row in reviews), 150)

    def test_actual_applicability_manifests_preserve_the_full_population(self):
        corpus, _, _, reviews = survey.load()
        population = {row["row_id"] for row in corpus}
        directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"
        for source, filename, field, consulted, topical_consulted in (
            ("Ringe2017", "ringe-applicability.tsv", "disposition", "relevant_consulted",
             set()),
            ("Fulk2018", "fulk-applicability.tsv", "screen_disposition",
             "screened_actual_lexical_or_family_consultation", {"2015"}),
            ("RingeTaylor2014", "rt-applicability.tsv", "disposition",
             "consulted_applicable", set()),
        ):
            rows = survey.read_table(directory / filename)
            self.assertEqual(len(rows), 393)
            original_population = population - {
                "2333", "2334", "2335", "2336", "2337", "2338", "2339", "2340", "2341",
                "2342", "2343", "2344", "2345"}
            self.assertEqual({row["row_id"] for row in rows}, original_population)
            actual = {
                row["row_id"] for row in reviews
                if row["source_key"] == source and row["row_id"] in original_population
            }
            lexical = {row["row_id"] for row in rows
                       if row[field] in {consulted, "consulted_applicable"}}
            self.assertTrue(topical_consulted <= actual)
            self.assertEqual(lexical, actual - topical_consulted)
            self.assertTrue(topical_consulted <= {
                row["row_id"] for row in rows
                if row[field] == "screened_topical_process_only"
            })
            self.assertNotEqual(actual, population)

    def test_rt_occurrence_audit_removes_overlap_without_merging_repeated_positions(self):
        _, _, forms, reviews = survey.load()
        evidence = {row["evidence_id"]: row for row in forms}
        self.assertNotIn("rt-complete-1934-002", evidence)
        self.assertNotIn("rt-complete-1934-009", evidence)
        first, later = (evidence[f"rt-complete-1934-{suffix}"] for suffix in ("004", "006"))
        self.assertEqual(first["diplomatic_form"], later["diplomatic_form"])
        self.assertEqual(first["asserted_stage"], "pwgmc")
        self.assertEqual(later["asserted_stage"], "unspecified_local_endpoint")
        directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"
        remap = survey.read_table(directory / "rt-dedup_remap.tsv")
        self.assertEqual(len(remap), 31)
        occurrences = survey.read_table(directory / "rt-occurrence_accountability.tsv")
        retained = [row for row in occurrences
                    if row["evidence_id"] == "rt-complete-1934-006"
                    and row["disposition"] == "actual_source_occurrence_retained"]
        self.assertEqual({(row["start_char"], row["end_char"]) for row in retained},
                         {("66", "72"), ("85", "91")})
        self.assertEqual(sum(row["source_key"] == "RingeTaylor2014" for row in reviews), 267)
        self.assertTrue(all(row["verification"] == "text_checked"
                            for row in forms if row["evidence_id"].startswith("rt-complete-")))

    def test_source_explicit_ask_reason_does_not_certify_interauthor_explanation(self):
        corpus, _, forms, _ = survey.load()
        analytical = survey.load_analysis(survey.ROOT, corpus, forms)
        reason = next(row for row in analytical["rationales"]
                      if row["rationale_id"] == "r-1948-ringe-j-raising")
        self.assertEqual((reason["reason_target"], reason["support_mode"],
                          reason["conditioning_tags"]),
                         ("position_support", "source_explicit", "following_j"))
        argument = next(row for row in forms if row["evidence_id"] == "ringe-ask-raising-argument")
        self.assertEqual(argument["printed_pages"], "151-152,273")
        case = next(row for row in analytical["comparisons"]
                    if row["comparison_id"] == "core-1948")
        self.assertEqual(case["explanation_status"], "unestablished")
        self.assertEqual(case["alignment_status"], "bounded_limit")

    def test_ask_full_source_alignment_preserves_exact_limits_and_representations(self):
        corpus, _, forms, _ = survey.load()
        analytical = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {row["analysis_id"]: row for row in analytical["analyses"]}
        case = next(row for row in analytical["comparisons"]
                    if row["comparison_id"] == "core-1948")
        members = survey.analytical.ids(case["analysis_ids"])
        self.assertEqual(len(members), 20)
        self.assertEqual(set(members), {key for key, row in positions.items()
                                      if row["row_id"] == "1948"})
        self.assertEqual(set(survey.analytical.ids(case["alignment_evidence_ids"])),
                         {positions[key]["evidence_id"] for key in members})
        for premise in ("Kroonen", "wait etymon", "quantity", "target is absent"):
            self.assertIn(premise, case["alignment_limits"])
        self.assertEqual(case["explanation_status"], "unestablished")
        by_evidence = {row["evidence_id"]: row for row in positions.values()
                       if row["row_id"] == "1948"}
        underlying = by_evidence["rt-complete-1948-003"]
        self.assertEqual(underlying["analytical_form"], "*/bidjan/")
        self.assertEqual(underlying["attribution_status"], "endorsed")
        self.assertEqual(underlying["stage_interpretation"], "unspecified")
        self.assertEqual(by_evidence["rt-complete-1948-011"]["attribution_status"], "endorsed")
        for suffix in ("004", "005", "006", "007", "008", "009", "010"):
            position = by_evidence[f"rt-complete-1948-{suffix}"]
            self.assertEqual(position["attribution_status"], "illustrative")
            self.assertEqual(position["relation_to_row"], "same_etymon_other_cell")
        survey.analytical.require_alignment_complete(corpus, analytical["comparisons"])

    def test_fulk_cow_annotation_matches_the_selected_dative_not_a_surface_guess(self):
        corpus, _, forms, _ = survey.load()
        cow = next(row for row in corpus if row["row_id"] == "1980")
        self.assertEqual((cow["protoform"], cow["target"]), ("*kūi", "cȳ"))
        sidecar = survey.read_table(
            survey.ROOT / "Germanic/data/entry_stage_metadata.tsv")
        selected = next(row for row in sidecar if row["row_id"] == "1980")
        self.assertIn("dat.sg. cȳ < *kūi", selected["evidence"])
        evidence = {form["evidence_id"]: form for form in forms}
        self.assertIn("DAT.SG", evidence["fulk-complete-index-cow-stem"]["cell"])
        analytical = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {row["analysis_id"]: row for row in analytical["analyses"]}
        for key in ("a-1958-fulk-complete-both-cow",
                    "a-1980-fulk-complete-both-cow",
                    "a-1980-fulk-complete-index-cow-stem"):
            self.assertIn("DAT.SG", survey.analytical.feature_values(positions[key])["cell"])
        guards = survey.read_table(
            survey.ROOT / survey.DIRECTORY /
            "reading_accountability/fulk-selected_cell_guard_provenance.tsv")
        guard = next(row for row in guards if row["row_id"] == "1980")
        self.assertIn("Unsupported surface-form inference", guard["original_basis"])
        self.assertIn("DAT.SG", guard["current_guard"])

    def test_ask_bid_alignment_retains_rejection_and_derivational_quantity(self):
        corpus, _, forms, _ = survey.load()
        analytical = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {row["evidence_id"]: row for row in analytical["analyses"]
                     if row["row_id"] == "1948"}
        self.assertEqual(positions["kroonen-core-1948-1"]["attribution_status"], "endorsed")
        self.assertEqual(positions["kroonen-core-1948-2"]["attribution_status"], "rejected")
        self.assertEqual(positions["orel-core-1948-02"]["relation_to_row"], "same_family")
        antecedent = survey.analytical.feature_values(positions["orel-core-1948-02"])
        self.assertEqual(antecedent["quantity"], "long root ī")
        self.assertEqual(positions["orel-core-1948-02"]["analytical_form"], "*bīđanan")
        for key in ("orel-core-1948-01", "kroonen-core-1948-1"):
            self.assertEqual(positions[key]["stage_interpretation"], "unspecified")
        self.assertEqual(positions["ringe-system-bid-ask"]["stage_interpretation"], "pgmc")

    def test_rt_token_boundary_repairs_do_not_restore_native_corruption(self):
        _, _, forms, _ = survey.load()
        evidence = {row["evidence_id"]: row for row in forms}
        directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"
        receipt = survey.read_table(directory / "rt-token_boundary_review.tsv")
        repairs = [row for row in receipt if row["outcome"] == "proved extractor clip repaired"]
        self.assertEqual(len(repairs), 8)
        for row in receipt:
            self.assertEqual(evidence[row["evidence_id"]]["diplomatic_form"],
                             row["current_native_reading"])
            self.assertEqual(evidence[row["evidence_id"]]["printed_pages"], row["printed_pages"])
            self.assertEqual(evidence[row["evidence_id"]]["verification"], "text_checked")
        beard = evidence["rt-complete-1940-001"]
        self.assertEqual((beard["diplomatic_form"], beard["form_kind"]), ("*bar(z)da-", "stem"))
        occurrence = next(row for row in survey.read_table(
            directory / "rt-occurrence_accountability.tsv")
                          if row["evidence_id"] == "rt-complete-1940-001")
        self.assertEqual((occurrence["start_char"], occurrence["end_char"]), ("5", "11"))
        self.assertEqual((occurrence["retained_start_char"], occurrence["retained_end_char"]),
                         ("5", "15"))
        self.assertEqual(evidence["rt-complete-1948-002"]["diplomatic_form"], "*(bididan]")
        self.assertEqual(evidence["rt-complete-2254-004"]["diplomatic_form"], "priG)u")

    def test_initial_lexical_block_alignments_include_all_available_positions(self):
        corpus, _, forms, _ = survey.load()
        analytical = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {row["analysis_id"]: row for row in analytical["analyses"]}
        cases = {row["comparison_id"]: row for row in analytical["comparisons"]}
        for row_id in map(str, range(1933, 1941)):
            case = cases[f"core-{row_id}"]
            self.assertEqual(case["alignment_status"], "bounded_limit")
            members = set(survey.analytical.ids(case["analysis_ids"]))
            self.assertEqual(members, {key for key, row in positions.items()
                                       if row["row_id"] == row_id})
            self.assertEqual(set(survey.analytical.ids(case["alignment_evidence_ids"])),
                             {positions[key]["evidence_id"] for key in members})
        self.assertIn("shortening does not by itself turn ē into a",
                      cases["core-1933"]["alignment_limits"])
        self.assertIn("nominal genitive", cases["core-1936"]["alignment_limits"])
        self.assertIn("label/-az tension", cases["core-1938"]["alignment_limits"])
        self.assertIn("loan direction", cases["core-1940"]["alignment_limits"])

    def test_bake_supplement_retains_finite_cell_and_conditional_etymology(self):
        corpus, _, forms, reviews = survey.load()
        evidence = {row["evidence_id"]: row for row in forms}
        analytical = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {row["evidence_id"]: row for row in analytical["analyses"]
                     if row["row_id"] == "1934"}
        finite = evidence["rt-alignment-bake-second-singular"]
        self.assertEqual((finite["diplomatic_form"], finite["printed_pages"],
                          finite["form_kind"], finite["asserted_stage"]),
                         ("becst", "233", "attestation", "oe"))
        self.assertEqual(positions[finite["evidence_id"]]["relation_to_row"],
                         "same_etymon_other_cell")
        self.assertEqual(positions["ringe-complete-bake-stem"]["attribution_status"], "endorsed")
        self.assertIn("etymological premise remains conditional",
                      positions["ringe-complete-bake-stem"]["notes"])
        review = next(row for row in reviews if row["row_id"] == "1934"
                      and row["source_key"] == "RingeTaylor2014")
        self.assertIn(finite["evidence_id"], survey.analytical.ids(review["evidence_ids"]))
        self.assertEqual(sum(row["source_key"] == "RingeTaylor2014" for row in reviews), 267)

    def test_second_tranche_alignments_include_every_position_without_duplicate_evidence(self):
        corpus, _, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        cases = {row["comparison_id"]: row for row in tables["comparisons"]}
        for row_id in ("1941", "1942", "1943", "1944", "1945", "1946", "1947", "1949"):
            with self.subTest(row_id=row_id):
                members = [row for row in tables["analyses"] if row["row_id"] == row_id]
                case = cases["core-" + row_id]
                self.assertEqual(case["alignment_status"], "bounded_limit")
                self.assertEqual(set(survey.ids(case["analysis_ids"])),
                                 {row["analysis_id"] for row in members})
                linked = survey.ids(case["alignment_evidence_ids"])
                self.assertEqual(len(linked), len(set(linked)))
                self.assertEqual(set(linked), {row["evidence_id"] for row in members})
                self.assertEqual(case["explanation_status"], "unestablished")
                self.assertTrue(case["alignment_limits"])
        self.assertEqual(len({(row["row_id"], row["source_key"]) for row in reviews}),
                         len(reviews))
        self.assertEqual(sum(row["source_key"] == "RingeTaylor2014" for row in reviews), 267)
        self.assertEqual(sum(row["alignment_status"] == "bounded_limit"
                             for row in tables["comparisons"]
                             if row["scope"] == "core_triage"
                             and row["row_ids"] in {str(i) for i in range(1933, 1950)}), 17)
        survey.analytical.require_alignment_complete(corpus, tables["comparisons"])

    def test_tranche_source_repairs_preserve_local_stages_and_starred_comparison(self):
        corpus, _, forms, _ = survey.load()
        evidence = {row["evidence_id"]: row for row in forms}
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {row["evidence_id"]: row for row in tables["analyses"]
                     if row["row_id"] in {"1945", "1949"}}
        self.assertEqual(evidence["orel-core-1949-01"]["asserted_stage"], "WGmc")
        self.assertEqual(positions["orel-core-1949-01"]["stage_interpretation"], "wgmc")
        gothic = evidence["rt-complete-1945-015"]
        self.assertEqual((gothic["diplomatic_form"], gothic["form_kind"]), ("*balgs", "word"))
        self.assertEqual(positions[gothic["evidence_id"]]["stage_interpretation"], "other")
        self.assertEqual(positions[gothic["evidence_id"]]["relation_to_row"], "comparandum")
        self.assertEqual(gothic["verification"], "text_checked")

    def test_fulk_beaver_body_quote_does_not_backdate_index_or_oe_mutation(self):
        corpus, _, forms, _ = survey.load()
        evidence = {row["evidence_id"]: row for row in forms}
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {row["evidence_id"]: row for row in tables["analyses"]
                     if row["row_id"] == "1941" and row["comparison_unit"] != "lexical_identity"}
        self.assertEqual(evidence["fulk-alignment-beaver-pgmc"]["diplomatic_form"], "*bebruz")
        self.assertEqual(positions["fulk-alignment-beaver-pgmc"]["stage_interpretation"], "pgmc")
        self.assertEqual(evidence["fulk-complete-index-beaver"]["diplomatic_form"], "bebruz")
        self.assertEqual(positions["fulk-complete-index-beaver"]["stage_interpretation"], "unspecified")
        self.assertEqual(evidence["fulk-alignment-beaver-oe"]["diplomatic_form"], "beofor")
        self.assertEqual(positions["fulk-complete-beaver-stem"]["stage_interpretation"], "oe")
        reason = next(row for row in tables["rationales"]
                      if row["rationale_id"] == "r-1941-fulk-oe-back-mutation")
        self.assertEqual(reason["conditioning_tags"], "following_u")
        self.assertIn("not a claim of PGmc u-raising", reason["premises"])

    def test_beaver_direction_explanation_is_inferred_and_not_whole_case_resolution(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        cases = {row["comparison_id"]: row for row in tables["comparisons"]}
        focus = cases["beaver-colour-direction"]
        self.assertEqual(focus["comparability"], "substantive_difference")
        self.assertEqual(focus["explanation_status"], "analyst_inference")
        self.assertEqual(focus["alignment_status"], "bounded_limit")
        self.assertIn("Orel's independent grounds", focus["alignment_limits"])
        self.assertEqual(cases["core-1941"]["explanation_status"], "unestablished")
        reason = next(row for row in tables["rationales"]
                      if row["rationale_id"] == "r-1941-beaver-direction")
        self.assertEqual((reason["support_mode"], reason["reason_target"]),
                         ("analyst_inference", "divergence_explanation"))
        self.assertIn("no direct rebuttal of Orel", reason["premises"])

    def test_tranche_endpoints_preserve_dialects_compounds_and_late_finite_cells(self):
        corpus, _, forms, _ = survey.load()
        evidence = {row["evidence_id"]: row for row in forms}
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {row["evidence_id"]: row for row in tables["analyses"]
                     if row["row_id"] in {"1944", "1945", "1947"}}
        self.assertEqual(evidence["rt-alignment-believe-ws"]["diplomatic_form"], "geliefan")
        for page in ("243", "287"):
            record = evidence["rt-alignment-belly-ws-" + page]
            self.assertEqual((record["diplomatic_form"], record["printed_pages"]), ("bielg", page))
        for key in ("rt-complete-1945-007", "rt-complete-1945-013"):
            self.assertEqual(positions[key]["relation_to_row"], "compound_component")
        for literal in ("bebytst", "bebiet"):
            record = evidence["rt-alignment-offer-" + literal]
            self.assertEqual((record["diplomatic_form"], record["row_ids"]), (literal, "1947"))
        self.assertIn("second singular, explicitly late", evidence["rt-alignment-offer-bebytst"]["cell"])
        self.assertIn("third singular", evidence["rt-alignment-offer-bebiet"]["cell"])
        self.assertEqual(evidence["rt-complete-1947-001"]["asserted_stage"], "OE")
        self.assertEqual(positions["rt-complete-1947-002"]["attribution_status"], "endorsed")

    def test_tranche_supplement_receipts_point_to_exact_held_occurrences(self):
        import hashlib
        corpus, sources, forms, reviews = survey.load()
        evidence = {row["evidence_id"]: row for row in forms}
        receipts = survey.read_table(survey.ROOT / survey.DIRECTORY /
                                    "reading_accountability/alignment-1941-1949-occurrences.tsv")
        self.assertEqual(len(receipts), 7)
        for receipt in receipts:
            with self.subTest(evidence_id=receipt["evidence_id"]):
                record = evidence[receipt["evidence_id"]]
                text = (survey.ROOT / record["basis"]).read_text()
                sheet = int(receipt["holding_sheet"])
                marker = (rf"### PAGE {sheet}\s*\n" if receipt["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
                paragraphs = [part.strip() for part in re.split(r"\n\s*\n", block) if part.strip()]
                paragraph = paragraphs[int(receipt["paragraph"]) - 1]
                self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(),
                                 receipt["paragraph_sha256"])
                self.assertEqual(paragraph[int(receipt["start_char"]):int(receipt["end_char"])],
                                 record["diplomatic_form"])
                self.assertEqual(record["printed_pages"], receipt["printed_pages"])
                self.assertTrue(any(record["evidence_id"] in survey.ids(row["evidence_ids"])
                                    and row["source_key"] == record["source_key"]
                                    and row["row_id"] == record["row_ids"] for row in reviews))

    def test_tranche_reasons_do_not_turn_family_grade_or_accent_into_selected_cells(self):
        corpus, _, forms, _ = survey.load()
        evidence = {row["evidence_id"]: row for row in forms}
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {row["evidence_id"]: row for row in tables["analyses"]
                     if row["row_id"] in {"1942", "1943", "1944", "1946"}}
        self.assertEqual(positions["kroonen-core-1942-3"]["attribution_status"], "rejected")
        self.assertEqual(positions["kroonen-core-1944-3"]["attribution_status"], "conditional")
        for key in ("kroonen-core-1946-3", "kroonen-core-1946-4"):
            self.assertEqual(positions[key]["attribution_status"], "conditional")
            self.assertEqual(positions[key]["relation_to_row"], "same_etymon_other_cell")
        self.assertIn("no accented reconstructed cells", evidence["kroonen-core-1946-1"]["argument"])
        reasons = {row["rationale_id"]: row for row in tables["rationales"]}
        for key, tags in (
            ("r-1944-rt-dialect-mutation", "following_j"),
            ("r-1945-rt-dialect-and-trigger", "following_i;trigger_loss"),
            ("r-1947-rt-finite-history", "following_i;trigger_loss"),
        ):
            self.assertEqual(reasons[key]["reason_target"], "position_support")
            self.assertEqual(reasons[key]["conditioning_tags"], tags)
        self.assertFalse(any("1943" in row["rationale_id"] and row["conditioning_tags"] == "coda_nasal"
                             for row in tables["rationales"]))

    def test_new_position_and_descriptive_reasons_are_not_divergence_explanations(self):
        corpus, _, forms, _ = survey.load()
        analytical = survey.load_analysis(survey.ROOT, corpus, forms)
        reasons = {row["rationale_id"]: row for row in analytical["rationales"]}
        self.assertEqual(reasons["r-1934-rt-paradigm-position"]["reason_target"], "position_support")
        self.assertEqual(reasons["r-1934-rt-paradigm-position"]["conditioning_tags"],
                         "following_i;trigger_loss")
        self.assertEqual(reasons["r-1935-kroonen-secondary-u"]["reason_target"], "position_support")
        self.assertEqual(reasons["r-1940-rt-dated-optional-z"]["reason_target"], "descriptive_bridge")
        positions = {row["evidence_id"]: row for row in analytical["analyses"]
                     if row["row_id"] == "1935"}
        self.assertEqual(positions["kroonen-core-1935-4"]["stage_interpretation"], "north_germanic")
        self.assertEqual(positions["kroonen-core-1935-5"]["relation_to_row"],
                         "same_etymon_other_cell")

    def test_third_tranche_aligns_every_position_and_keeps_exact_limits(self):
        corpus, _, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        cases = {row["comparison_id"]: row for row in tables["comparisons"]}
        for row_id in map(str, range(1950, 1958)):
            with self.subTest(row_id=row_id):
                members = [row for row in tables["analyses"] if row["row_id"] == row_id]
                case = cases["core-" + row_id]
                self.assertEqual(case["alignment_status"], "bounded_limit")
                self.assertEqual(set(survey.ids(case["analysis_ids"])),
                                 {row["analysis_id"] for row in members})
                linked = survey.ids(case["alignment_evidence_ids"])
                self.assertEqual(len(linked), len(set(linked)))
                self.assertEqual(set(linked), {row["evidence_id"] for row in members})
                self.assertTrue(all(survey.analytical.feature_values(row) for row in members))
                self.assertTrue(all(row["attribution_status"] != "unclear" for row in members))
                self.assertEqual(case["explanation_status"], "unestablished")
                self.assertTrue(case["alignment_limits"])
        self.assertEqual(len({(row["row_id"], row["source_key"]) for row in reviews}),
                         len(reviews))
        survey.analytical.require_alignment_complete(corpus, tables["comparisons"])

    def test_bind_root_representation_does_not_absorb_endings_or_gothic_comparator(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {row["evidence_id"]: row for row in tables["analyses"]
                     if row["row_id"] == "1950"}
        reasons = {row["rationale_id"]: row for row in tables["rationales"]}
        self.assertEqual(positions["rt-complete-1950-006"]["analytical_form"], "*bindands")
        self.assertEqual(positions["rt-complete-1950-006"]["stage_interpretation"], "other")
        self.assertEqual(positions["rt-complete-1950-006"]["relation_to_row"], "comparandum")
        self.assertEqual(positions["ringe-system-bind-underlying"]["attribution_status"], "conditional")
        self.assertEqual(reasons["r-1950-coda-nasal-positions"]["conditioning_tags"], "coda_nasal")
        bridge = reasons["r-1950-representation-bridge"]
        self.assertEqual((bridge["reason_target"], bridge["support_mode"]),
                         ("descriptive_bridge", "analyst_inference"))
        self.assertIn("Orel's bind e", bridge["premises"])
        self.assertIn("unstressed a", next(row for row in forms
                                          if row["evidence_id"] == "rt-complete-1950-010")["argument"])

    def test_birth_finite_family_and_blood_datives_are_not_selected_nouns(self):
        corpus, _, forms, reviews = survey.load()
        evidence = {row["evidence_id"]: row for row in forms}
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {row["evidence_id"]: row for row in tables["analyses"]
                     if row["row_id"] in {"1951", "1952"}}
        self.assertEqual(evidence["rt-alignment-birth-verbal-endpoint"]["diplomatic_form"],
                         "(ge)byrede")
        self.assertEqual(positions["rt-alignment-birth-verbal-endpoint"]["relation_to_row"],
                         "same_family")
        self.assertIn("light root syllables", evidence["rt-complete-1951-003"]["argument"])
        for suffix in ("005", "007", "009", "011"):
            self.assertEqual(positions["rt-complete-1952-" + suffix]["relation_to_row"],
                             "same_etymon_other_cell")
        for suffix in ("004", "006", "008", "010"):
            self.assertEqual(positions["rt-complete-1952-" + suffix]["relation_to_row"],
                             "comparandum")
        self.assertEqual(positions["rt-complete-1952-003"]["stage_interpretation"], "pgmc")
        self.assertEqual(positions["rt-complete-1952-010"]["stage_interpretation"], "pgmc")
        self.assertEqual(positions["rt-complete-1952-011"]["stage_interpretation"], "oe")
        self.assertEqual(evidence["rt-complete-1952-007"]["diplomatic_form"], "*blédé")
        self.assertEqual(evidence["ringe-alignment-blood-lexicon"]["diplomatic_form"], "*blōþą")
        review = next(row for row in reviews if row["row_id"] == "1954"
                      and row["source_key"] == "Ringe2017")
        self.assertEqual(review["status"], "evidence_found")
        self.assertIn("ringe-alignment-bone-lexicon", survey.ids(review["evidence_ids"]))

    def test_board_diagnostic_and_bone_origin_do_not_manufacture_rebuttal(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        evidence = {row["evidence_id"]: row for row in forms}
        positions = {row["evidence_id"]: row for row in tables["analyses"]
                     if row["row_id"] == "1953"}
        self.assertEqual(evidence["kroonen-alignment-board-secondary-zero"]["diplomatic_form"],
                         "*bruzda-")
        self.assertEqual(positions["kroonen-alignment-board-secondary-zero"]["relation_to_row"],
                         "same_family")
        focus = next(row for row in tables["comparisons"]
                     if row["comparison_id"] == "bone-origin-premises")
        self.assertEqual((focus["comparability"], focus["explanation_status"]),
                         ("substantive_difference", "analyst_inference"))
        self.assertIn("Do not equate", focus["premises"])
        reason = next(row for row in tables["rationales"]
                      if row["rationale_id"] == "r-1954-bone-origin-premises")
        self.assertEqual(reason["reason_target"], "divergence_explanation")
        self.assertEqual(len(survey.ids(reason["analysis_ids"])), 2)

    def test_book_plural_dates_borrowed_suffix_and_native_corruption_stay_separate(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {row["evidence_id"]: row for row in tables["analyses"]
                     if row["row_id"] == "1955"}
        for suffix in ("005", "007", "009"):
            self.assertEqual(positions["rt-complete-1955-" + suffix]["stage_interpretation"],
                             "northwest_germanic")
            self.assertEqual(positions["rt-complete-1955-" + suffix]["relation_to_row"],
                             "same_etymon_other_cell")
        self.assertEqual(positions["rt-complete-1955-010"]["stage_interpretation"], "pwgmc")
        self.assertEqual(positions["rt-complete-1955-001"]["attribution_status"], "endorsed")
        self.assertEqual(positions["rt-complete-1955-001"]["stage_interpretation"], "pwgmc")
        for suffix in ("002", "003"):
            self.assertEqual(positions["rt-complete-1955-" + suffix]["relation_to_row"], "comparandum")
        self.assertEqual(positions["rt-complete-1955-004"]["relation_to_row"], "same_family")
        self.assertEqual(positions["rt-alignment-book-227-ws"]["analytical_form"], "béé")
        self.assertEqual(positions["fulk-alignment-book-nominative"]["analytical_form"], "bōc")
        self.assertEqual(positions["fulk-alignment-book-nominative"]["relation_to_row"], "selected_cell")
        self.assertEqual(positions["fulk-complete-book-plural-p64"]["stage_interpretation"], "pgmc")

    def test_shared_book_and_bore_links_survive_individual_alignment(self):
        _, _, forms, reviews = survey.load()
        evidence = {row["evidence_id"]: row for row in forms}
        for key, rows in (("orel-core-1942-01", {"1942", "1955"}),
                          ("orel-core-1942-04", {"1942", "1955"}),
                          ("orel-core-1956-01", {"1956", "2311", "2312"}),
                          ("kroonen-core-1956-1", {"1956", "2311", "2312"})):
            with self.subTest(evidence_id=key):
                self.assertTrue(rows <= set(survey.ids(evidence[key]["row_ids"])))
                for row_id in rows:
                    review = next(row for row in reviews if row["row_id"] == row_id
                                  and row["source_key"] == evidence[key]["source_key"])
                    self.assertIn(key, survey.ids(review["evidence_ids"]))

    def test_bosom_ownership_membership_compound_and_late_epenthesis_are_independent(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {row["evidence_id"]: row for row in tables["analyses"]
                     if row["row_id"] == "1957"}
        self.assertEqual(positions["kroonen-core-1957-1"]["attribution_status"], "endorsed")
        self.assertIn("conditional", survey.analytical.feature_values(
            positions["kroonen-core-1957-1"])["suffix"])
        self.assertEqual(positions["fulk-complete-bosom-stem-p114"]["attribution_status"], "illustrative")
        self.assertEqual(positions["fulk-complete-bosom-stem-p114"]["stage_interpretation"], "unspecified")
        self.assertEqual(positions["fulk-complete-bosom-counterexample"]["attribution_status"], "endorsed")
        self.assertEqual(positions["rt-complete-1957-004"]["relation_to_row"], "compound_component")
        self.assertEqual(positions["rt-complete-1957-001"]["analytical_form"], "*bésm")
        reason = next(row for row in tables["rationales"]
                      if row["rationale_id"] == "r-1957-fulk-sm-counterexample")
        self.assertEqual((reason["reason_target"], reason["conditioning_tags"]),
                         ("position_support", "counterexample"))

    def test_third_tranche_receipts_reproduce_literal_held_occurrences(self):
        import hashlib
        _, _, forms, _ = survey.load()
        evidence = {row["evidence_id"]: row for row in forms}
        receipts = survey.read_table(survey.ROOT / survey.DIRECTORY /
                                    "reading_accountability/alignment-1950-1957-occurrences.tsv")
        self.assertEqual(len(receipts), 13)
        for receipt in receipts:
            with self.subTest(evidence_id=receipt["evidence_id"]):
                record = evidence[receipt["evidence_id"]]
                text = (survey.ROOT / record["basis"]).read_text()
                if receipt["holding_sheet"]:
                    sheet = int(receipt["holding_sheet"])
                    marker = (rf"### PAGE {sheet}\s*\n"
                              if receipt["source_key"] == "RingeTaylor2014"
                              else rf"=== page {sheet:03d} ===\s*\n")
                    block = re.split(marker, text, maxsplit=1)[1]
                    block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
                    paragraphs = [part.strip() for part in re.split(r"\n\s*\n", block) if part.strip()]
                    paragraph = paragraphs[int(receipt["paragraph"]) - 1]
                else:
                    start = text.index("words of doubtful or unknown")
                    paragraph = text[start:text.index("Much more interesting", start)]
                self.assertEqual(paragraph, receipt["paragraph_text"])
                self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(),
                                 receipt["paragraph_sha256"])
                self.assertEqual(paragraph[int(receipt["start_char"]):int(receipt["end_char"])],
                                 record["diplomatic_form"])
                self.assertEqual(record["printed_pages"], receipt["printed_pages"])
        amendments = survey.read_table(survey.ROOT / survey.DIRECTORY /
                                      "reading_accountability/alignment-1950-1957-amendments.tsv")
        for amendment in amendments:
            self.assertEqual(evidence[amendment["evidence_id"]][amendment["field"]],
                             amendment["new_value"])

    def test_fourth_tranche_reconciles_all_inherited_and_added_units(self):
        corpus, _, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        cases = {row["comparison_id"]: row for row in tables["comparisons"]}
        for row_id in map(str, range(1958, 1966)):
            members = [row for row in tables["analyses"] if row["row_id"] == row_id]
            case = cases["core-" + row_id]
            with self.subTest(row_id=row_id):
                self.assertEqual(case["alignment_status"], "bounded_limit")
                self.assertEqual(set(survey.ids(case["analysis_ids"])),
                                 {row["analysis_id"] for row in members})
                self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])),
                                 {row["evidence_id"] for row in members})
                self.assertEqual(len(survey.ids(case["alignment_evidence_ids"])),
                                 len({row["evidence_id"] for row in members}))
                self.assertTrue(all(row["attribution_status"] != "unclear" for row in members))
                self.assertTrue(all(survey.analytical.feature_values(row) for row in members))
                self.assertEqual(case["explanation_status"], "unestablished")
                self.assertTrue(case["alignment_limits"])
        self.assertEqual(sum(row["scope"] == "core_triage" and
                             row["alignment_status"] == "bounded_limit"
                             for row in tables["comparisons"]), 406)
        self.assertEqual(len(reviews), 1452)
        survey.analytical.require_alignment_complete(corpus, tables["comparisons"])

    def test_both_neuter_does_not_absorb_other_genders_three_or_two(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {row["evidence_id"]: row for row in tables["analyses"]
                     if row["row_id"] == "1958"}
        self.assertEqual(positions["kroonen-core-1958-2"]["relation_to_row"], "selected_cell")
        for suffix in ("3", "4", "5", "6", "7"):
            self.assertEqual(positions["kroonen-core-1958-" + suffix]["relation_to_row"],
                             "same_etymon_other_cell")
        self.assertEqual(positions["rt-complete-1958-006"]["stage_interpretation"], "pwgmc")
        self.assertEqual(positions["rt-complete-1958-006"]["relation_to_row"], "comparandum")
        self.assertEqual(positions["fulk-complete-both-compound"]["attribution_status"], "reported")
        self.assertEqual(positions["fulk-complete-both-cow"]["attribution_status"], "conditional")
        argument = next(row for row in forms if row["evidence_id"] == "rt-complete-1958-007")["argument"]
        self.assertIn("cannot be attributed to both", argument)

    def test_bottom_genitive_missing_m_and_cluster_attestations_stay_distinct(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {row["evidence_id"]: row for row in tables["analyses"]
                     if row["row_id"] == "1959"}
        self.assertEqual(positions["kroonen-core-1959-4"]["analytical_form"], "*buttaz")
        self.assertIn("genitive", survey.analytical.feature_values(
            positions["kroonen-core-1959-4"])["cell"])
        self.assertEqual(positions["kroonen-core-1959-4"]["relation_to_row"],
                         "same_etymon_other_cell")
        for suffix in ("003", "006"):
            self.assertEqual(positions["rt-complete-1959-" + suffix]["stage_interpretation"], "oe")
        for suffix in ("004", "005"):
            self.assertEqual(positions["rt-complete-1959-" + suffix]["relation_to_row"], "process")

    def test_strong_preterite_is_not_ring_or_weak_past_and_fulk_review_is_real(self):
        corpus, _, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {row["evidence_id"]: row for row in tables["analyses"]
                     if row["row_id"] == "1962" and row["comparison_unit"] != "lexical_identity"}
        for eid in ("orel-core-1962-01", "ringe-complete-bow-ring", "rt-complete-1962-001",
                    "rt-complete-1962-002", "rt-complete-1962-003", "rt-complete-1962-004"):
            self.assertEqual(positions[eid]["relation_to_row"], "same_family")
        for eid in ("kroonen-core-1962-1", "kroonen-core-1962-2",
                    "fulk-alignment-strong-bend-present"):
            self.assertEqual(positions[eid]["relation_to_row"], "same_etymon_other_cell")
        self.assertEqual(positions["kroonen-core-1962-2"]["analytical_form"], "*būgan-")
        review = next(row for row in reviews if row["row_id"] == "1962"
                      and row["source_key"] == "Fulk2018")
        self.assertIn("fulk-alignment-strong-bend-present", survey.ids(review["evidence_ids"]))
        self.assertEqual(review["status"], "discussion_only")
        ring = next(row for row in forms if row["evidence_id"] == "ringe-complete-bow-ring")
        self.assertIn("singular verbal preterite", ring["argument"])
        case = next(row for row in tables["comparisons"] if row["comparison_id"] == "core-1962")
        self.assertIn("RT55", case["alignment_limits"])
        self.assertTrue(all(row["row_id"] == "1961" for row in tables["analyses"]
                            if row["evidence_id"].startswith("rt-alignment-causative-past")))

    def test_weak_finite_cells_keep_stages_and_native_signs_without_restoration(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {row["evidence_id"]: row for row in tables["analyses"]
                     if row["row_id"] == "1961"}
        for eid, form, stage in (
            ("rt-alignment-causative-present-nwg-3", "*baugipi", "northwest_germanic"),
            ("rt-alignment-causative-present-wg-3", "*baugibi", "pwgmc"),
            ("rt-alignment-causative-present-ws-3", "biegp", "oe"),
            ("rt-alignment-causative-present-kent-3", "ge-bégp", "oe"),
        ):
            self.assertEqual(positions[eid]["analytical_form"], form)
            self.assertEqual(positions[eid]["stage_interpretation"], stage)
            self.assertEqual(positions[eid]["relation_to_row"], "same_etymon_other_cell")
        self.assertEqual(positions["ringe-complete-bend"]["relation_to_row"], "same_family")

    def test_external_cognate_case_is_bounded_inference_not_direct_rebuttal(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        case = next(row for row in tables["comparisons"]
                    if row["comparison_id"] == "bend-external-cognates")
        reason = next(row for row in tables["rationales"]
                      if row["rationale_id"] == "r-bend-external-comparisons")
        self.assertEqual((case["comparability"], case["explanation_status"]),
                         ("substantive_difference", "analyst_inference"))
        self.assertEqual((reason["reason_target"], reason["support_mode"]),
                         ("divergence_explanation", "analyst_inference"))
        self.assertEqual(len(survey.ids(case["analysis_ids"])), 2)
        self.assertIn("not a direct rebuttal", case["conclusion"])
        self.assertIn("reason for rejection", reason["counterarguments"])

    def test_noun_bow_bower_gender_brand_homonyms_and_shared_links_are_preserved(self):
        corpus, _, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        evidence = {row["evidence_id"]: row for row in forms}
        positions = {row["evidence_id"]: row for row in tables["analyses"]
                     if row["row_id"] in {"1963", "1964", "1965"}}
        self.assertEqual(positions["rt-complete-1963-003"]["stage_interpretation"], "oe")
        self.assertEqual(positions["ringe-complete-bow-noun-family"]["relation_to_row"], "same_family")
        self.assertIn("n-stem noun", survey.analytical.feature_values(
            positions["kroonen-core-1963-1"])["stem_class"])
        self.assertIn("dwell", evidence["orel-core-1964-01"]["argument"])
        self.assertIn("neuter reconstruction", survey.analytical.feature_values(
            positions["kroonen-core-1964-1"])["gender"])
        self.assertEqual(evidence["orel-core-1965-01"]["diplomatic_form"],
                         evidence["orel-core-1965-02"]["diplomatic_form"])
        self.assertNotEqual(positions["orel-core-1965-01"]["relation_to_row"],
                            positions["orel-core-1965-02"]["relation_to_row"])
        self.assertEqual(positions["kroonen-core-1965-1"]["relation_to_row"], "same_family")
        for row_id in ("1963", "2148"):
            self.assertIn(row_id, survey.ids(evidence["orel-core-1963-01"]["row_ids"]))
            review = next(row for row in reviews if row["row_id"] == row_id
                          and row["source_key"] == "Orel2003")
            self.assertIn("orel-core-1963-01", survey.ids(review["evidence_ids"]))

    def test_fourth_tranche_receipts_reproduce_original_occurrences_and_amendments(self):
        import hashlib
        _, _, forms, _ = survey.load()
        evidence = {row["evidence_id"]: row for row in forms}
        receipts = survey.read_table(survey.ROOT / survey.DIRECTORY /
                                    "reading_accountability/alignment-1958-1965-occurrences.tsv")
        self.assertEqual(len(receipts), 20)
        for receipt in receipts:
            with self.subTest(evidence_id=receipt["evidence_id"]):
                record = evidence[receipt["evidence_id"]]
                text = (survey.ROOT / record["basis"]).read_text()
                if receipt["holding_sheet"]:
                    sheet = int(receipt["holding_sheet"])
                    marker = (rf"### PAGE {sheet}\s*\n"
                              if receipt["source_key"] == "RingeTaylor2014"
                              else rf"=== page {sheet:03d} ===\s*\n")
                    block = re.split(marker, text, maxsplit=1)[1]
                    block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
                    paragraph = [part.strip() for part in re.split(r"\n\s*\n", block)
                                 if part.strip()][int(receipt["paragraph"]) - 1]
                else:
                    start = text.index(receipt["begin_anchor"])
                    paragraph = text[start:text.index(receipt["end_anchor"], start)]
                self.assertEqual(paragraph, receipt["paragraph_text"])
                self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(),
                                 receipt["paragraph_sha256"])
                self.assertEqual(paragraph[int(receipt["start_char"]):int(receipt["end_char"])],
                                 record["diplomatic_form"])
                self.assertEqual(record["printed_pages"], receipt["printed_pages"])
        amendments = survey.read_table(survey.ROOT / survey.DIRECTORY /
                                      "reading_accountability/alignment-1958-1965-amendments.tsv")
        self.assertEqual(len(amendments), 7)
        for amendment in amendments:
            self.assertEqual(evidence[amendment["evidence_id"]][amendment["field"]],
                             amendment["new_value"])

    def test_fifth_tranche_aligns_every_position_without_new_consultations(self):
        corpus, _, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        cases = {row["comparison_id"]: row for row in tables["comparisons"]}
        for row_id in map(str, range(1966, 1974)):
            members = [p for p in tables["analyses"] if p["row_id"] == row_id]
            case = cases["core-" + row_id]
            with self.subTest(row_id=row_id):
                self.assertEqual(case["alignment_status"], "bounded_limit")
                self.assertEqual(set(survey.ids(case["analysis_ids"])),
                                 {p["analysis_id"] for p in members})
                self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])),
                                 {p["evidence_id"] for p in members})
                self.assertTrue(all(p["attribution_status"] != "unclear" for p in members))
                self.assertTrue(all(survey.analytical.feature_values(p) for p in members))
                self.assertEqual(case["explanation_status"], "unestablished")
                self.assertTrue(case["alignment_limits"])
        self.assertEqual(len(reviews), 1452)

    def test_break_expected_antecedent_is_not_an_author_opposition(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        evidence = {f["evidence_id"]: f for f in forms}
        positions = {p["evidence_id"]: p for p in tables["analyses"] if p["row_id"] == "1967"}
        self.assertEqual((evidence["alignment-break-expected-ur"]["diplomatic_form"],
                          evidence["alignment-break-expected-ur"]["printed_pages"]),
                         ("*burkanaz", "290"))
        self.assertIn("explicitly agrees", evidence["alignment-break-expected-ur"]["argument"])
        self.assertEqual(positions["alignment-break-possible-inaz"]["attribution_status"],
                         "conditional")
        for eid in ("alignment-break-past-sg", "alignment-break-past-pl",
                    "alignment-break-expected-ur", "rt-complete-1967-002"):
            self.assertEqual(positions[eid]["relation_to_row"], "same_etymon_other_cell")
        self.assertEqual(positions["rt-complete-1967-002"]["stage_interpretation"], "pgmc")
        self.assertEqual(positions["rt-complete-1967-003"]["relation_to_row"], "comparandum")
        self.assertEqual(evidence["rt-complete-1967-003"]["asserted_stage"], "Gothic")
        reason = next(r for r in tables["rationales"] if r["rationale_id"] == "r-1967-ur-ru-bridge")
        self.assertEqual(reason["reason_target"], "descriptive_bridge")
        self.assertFalse(any(c["scope"] == "focused_case" and c["row_ids"] == "1967"
                             and c["comparability"] == "substantive_difference"
                             for c in tables["comparisons"]))

    def test_breast_preferred_accounts_are_qualified_and_stage_scoped(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        evidence = {f["evidence_id"]: f for f in forms}
        case = next(c for c in tables["comparisons"]
                    if c["comparison_id"] == "breast-paradigm-derivation")
        self.assertEqual(case["explanation_status"], "analyst_inference")
        self.assertIn("both", case["alignment_limits"])
        self.assertEqual(evidence["rt-complete-1968-001"]["asserted_stage"], "PNWGmc")
        self.assertEqual(evidence["alignment-breast-root"]["diplomatic_form"], "*brust-")
        position = next(p for p in tables["analyses"]
                        if p["evidence_id"] == "alignment-breast-derivation"
                        and p["comparison_unit"] == "process")
        self.assertEqual(position["attribution_status"], "conditional")
        breast = next(r for r in corpus if r["row_id"] == "1968")
        self.assertEqual((breast["proto"], breast["protoform"]), ("*brústz", "*bréustą"))

    def test_breeches_plural_does_not_date_a_pgmc_whole_word(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"] if p["row_id"] == "1969"}
        for eid in ("rt-complete-1969-001", "rt-complete-1969-004"):
            self.assertEqual(positions[eid]["stage_interpretation"], "northwest_germanic")
            self.assertEqual(positions[eid]["relation_to_row"], "selected_cell")
        self.assertEqual(positions["orel-core-1969-01"]["relation_to_row"],
                         "same_etymon_other_cell")
        self.assertEqual(positions["kroonen-core-1969-1"]["relation_to_row"],
                         "same_etymon_citation")
        case = next(c for c in tables["comparisons"] if c["comparison_id"] == "core-1969")
        self.assertIn("PGmc date", case["alignment_limits"])

    def test_bride_citation_origin_and_native_corruptions_stay_separate(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        evidence = {f["evidence_id"]: f for f in forms}
        positions = {p["evidence_id"]: p for p in tables["analyses"] if p["row_id"] == "1970"}
        self.assertEqual(evidence["alignment-bride-gothic"]["diplomatic_form"], "*brūþiz")
        self.assertEqual(evidence["alignment-bride-gothic"]["asserted_stage"], "Gothic")
        self.assertEqual(evidence["rt-complete-1970-001"]["diplomatic_form"], "*bridiz")
        self.assertEqual(positions["orel-core-1970-01"]["attribution_status"], "endorsed")
        self.assertEqual(positions["kroonen-core-1970-1"]["attribution_status"], "endorsed")
        self.assertEqual(positions["alignment-bride-pgmc"]["stage_interpretation"], "pgmc")
        self.assertEqual(positions["rt-complete-1970-003"]["relation_to_row"], "selected_cell")

    def test_bring_comparanda_and_heavy_stem_endings_are_not_selected_inputs(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        evidence = {f["evidence_id"]: f for f in forms}
        positions = {p["evidence_id"]: p for p in tables["analyses"] if p["row_id"] == "1971"}
        for eid in ("rt-complete-1971-002", "rt-complete-1971-003", "rt-complete-1971-004"):
            self.assertEqual(positions[eid]["relation_to_row"], "comparandum")
        self.assertEqual(evidence["rt-complete-1971-002"]["asserted_stage"], "pre-OE")
        self.assertEqual(positions["kroonen-core-1971-2"]["attribution_status"], "conditional")
        self.assertIn("HEAVY-STEM", evidence["rt-complete-1971-007"]["argument"])
        self.assertEqual(evidence["alignment-bring-oe-3sg"]["diplomatic_form"], "bringd")
        self.assertEqual(evidence["alignment-bring-north"]["diplomatic_form"], "tobringed")
        self.assertEqual(evidence["alignment-bring-heavy-stems"]["printed_pages"], "349-350")

    def test_brook_weak_history_and_optional_finite_cell_preserve_negative(self):
        corpus, _, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        evidence = {f["evidence_id"]: f for f in forms}
        positions = {p["evidence_id"]: p for p in tables["analyses"] if p["row_id"] == "1972"}
        self.assertEqual(evidence["alignment-brook-pgmc-3sg"]["diplomatic_form"], "*brūki(j)iþ(i)")
        self.assertEqual(positions["alignment-brook-pgmc-3sg"]["relation_to_row"],
                         "same_etymon_other_cell")
        self.assertEqual(evidence["rt-complete-1972-002"]["asserted_stage"], "PGmc")
        self.assertEqual(positions["rt-complete-1972-002"]["relation_to_row"], "comparandum")
        review = next(r for r in reviews if r["row_id"] == "1972"
                      and r["source_key"] == "Kroonen2013")
        self.assertEqual((review["status"], review["evidence_ids"]), ("no_form_found", ""))
        case = next(c for c in tables["comparisons"] if c["comparison_id"] == "core-1972")
        self.assertEqual(case["explanation_status"], "unestablished")

    def test_buck_direction_is_inferred_without_merging_genitive_or_stage(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]
                     if p["row_id"] == "1973" and p["comparison_unit"] == "source_citation"}
        case = next(c for c in tables["comparisons"]
                    if c["comparison_id"] == "buck-borrowing-direction")
        self.assertEqual(case["comparability"], "substantive_difference")
        self.assertEqual(case["explanation_status"], "analyst_inference")
        self.assertEqual(positions["kroonen-core-1973-4"]["attribution_status"], "conditional")
        self.assertEqual(positions["kroonen-core-1973-4"]["relation_to_row"],
                         "same_etymon_other_cell")
        self.assertEqual(positions["ringe-complete-buck"]["stage_interpretation"],
                         "northwest_germanic")
        self.assertEqual(positions["alignment-buck-oe"]["relation_to_row"], "selected_cell")
        self.assertEqual(positions["alignment-buck-bucca"]["relation_to_row"],
                         "same_etymon_other_cell")

    def test_fifth_tranche_receipts_reproduce_literals_and_amendments(self):
        import hashlib
        _, _, forms, _ = survey.load()
        evidence = {f["evidence_id"]: f for f in forms}
        receipts = survey.read_table(survey.ROOT / survey.DIRECTORY /
                                    "reading_accountability/alignment-1966-1973-occurrences.tsv")
        self.assertEqual(len(receipts), 24)
        for receipt in receipts:
            with self.subTest(evidence_id=receipt["evidence_id"]):
                record = evidence[receipt["evidence_id"]]
                text = (survey.ROOT / record["basis"]).read_text()
                if receipt["holding_sheet"]:
                    sheet = int(receipt["holding_sheet"])
                    marker = (rf"### PAGE {sheet}\s*\n"
                              if receipt["source_key"] == "RingeTaylor2014"
                              else rf"=== page {sheet:03d} ===\s*\n")
                    block = re.split(marker, text, maxsplit=1)[1]
                    block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
                    paragraph = [p.strip() for p in re.split(r"\n\s*\n", block)
                                 if p.strip()][int(receipt["paragraph"]) - 1]
                else:
                    start = text.index(receipt["begin_anchor"])
                    end = text.index(receipt["end_anchor"], start) + len(receipt["end_anchor"])
                    paragraph = text[start:end]
                self.assertEqual(paragraph, receipt["paragraph_text"])
                self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(),
                                 receipt["paragraph_sha256"])
                self.assertEqual(paragraph[int(receipt["start_char"]):int(receipt["end_char"])],
                                 record["diplomatic_form"])
                self.assertEqual(record["printed_pages"], receipt["printed_pages"])
                self.assertEqual(record["verification"], "text_checked")
        amendments = survey.read_table(survey.ROOT / survey.DIRECTORY /
                                      "reading_accountability/alignment-1966-1973-amendments.tsv")
        self.assertEqual(len(amendments), 9)
        for amendment in amendments:
            self.assertEqual(evidence[amendment["evidence_id"]][amendment["field"]],
                             amendment["new_value"])

    def test_sixth_tranche_aligns_all_positions_and_preserves_actual_reviews(self):
        corpus, _, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        cases = {c["comparison_id"]: c for c in tables["comparisons"]}
        members = [p for p in tables["analyses"] if p["row_id"] in set(map(str, range(1974, 1982)))]
        self.assertEqual(len(members), 131)
        self.assertEqual(len(reviews), 1452)
        for row_id in map(str, range(1974, 1982)):
            positions = [p for p in members if p["row_id"] == row_id]
            case = cases["core-" + row_id]
            with self.subTest(row_id=row_id):
                self.assertEqual(case["alignment_status"], "bounded_limit")
                self.assertEqual(case["explanation_status"], "unestablished")
                self.assertEqual(set(survey.ids(case["analysis_ids"])),
                                 {p["analysis_id"] for p in positions})
                self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])),
                                 {p["evidence_id"] for p in positions})
                self.assertTrue(all(p["status"] == "reviewed"
                                    and p["attribution_status"] != "unclear" for p in positions))
                self.assertTrue(case["alignment_limits"])

    def test_calf_az_singular_does_not_infer_masculine_a_stem(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"] if p["row_id"] == "1975"}
        for eid in ("kroonen-core-1975-2", "ringe-complete-calf-a", "rt-complete-1975-001"):
            self.assertEqual(positions[eid]["relation_to_row"], "selected_cell")
            self.assertEqual(survey.analytical.feature_values(positions[eid])["gender"], "neuter")
            self.assertEqual(positions[eid]["analytical_form"], "*kalbaz")
        self.assertEqual(positions["kroonen-core-1975-3"]["relation_to_row"],
                         "same_etymon_other_cell")
        self.assertEqual(positions["rt-complete-1975-023"]["attribution_status"], "rejected")
        self.assertEqual(positions["rt-complete-1975-024"]["attribution_status"], "conditional")
        self.assertEqual(positions["rt-complete-1975-025"]["attribution_status"], "conditional")
        self.assertEqual(positions["rt-complete-1975-020"]["relation_to_row"], "comparandum")
        self.assertIn("egg", survey.analytical.feature_values(positions["rt-complete-1975-020"])["cell"])

    def test_identical_calf_genitive_plural_forms_keep_distinct_cells_and_occurrences(self):
        _, _, forms, _ = survey.load()
        evidence = {f["evidence_id"]: f for f in forms}
        for genitive, plural in (
            ("alignment-calf-merc-genitive", "alignment-calf-merc-plural-note"),
            ("alignment-calf-rt-genitive", "alignment-calf-rt-plural"),
        ):
            self.assertEqual(evidence[genitive]["diplomatic_form"], "calfur")
            self.assertEqual(evidence[plural]["diplomatic_form"], "calfur")
            self.assertIn("GEN.SG", evidence[genitive]["cell"])
            self.assertIn("NOM.-ACC.PL", evidence[plural]["cell"])
        receipts = {r["evidence_id"]: r for r in survey.read_table(
            survey.ROOT / survey.DIRECTORY / "reading_accountability/alignment-1974-1981-occurrences.tsv")}
        genitive = receipts["alignment-calf-rt-genitive"]
        plural = receipts["alignment-calf-rt-plural"]
        self.assertEqual(genitive["paragraph_sha256"], plural["paragraph_sha256"])
        self.assertNotEqual(genitive["start_char"], plural["start_char"])
        self.assertEqual((receipts["alignment-calf-merc-genitive"]["printed_pages"],
                          receipts["alignment-calf-merc-plural-note"]["printed_pages"]),
                         ("177", "178"))

    def test_calf_cognate_opposition_is_bounded_and_counterfactual_not_adopted(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        case = next(c for c in tables["comparisons"]
                    if c["comparison_id"] == "calf-greek-cognate-admissibility")
        reason = next(r for r in tables["rationales"] if r["rationale_id"] == "r-calf-greek-premises")
        self.assertEqual((case["comparability"], case["explanation_status"]),
                         ("substantive_difference", "analyst_inference"))
        self.assertEqual((reason["basis_type"], reason["reason_target"], reason["support_mode"]),
                         ("reflex_set", "divergence_explanation", "analyst_inference"))
        self.assertIn("not a direct rebuttal", case["conclusion"])
        self.assertFalse(any(f["diplomatic_form"] == "**kwalbiz-" for f in forms))
        process = next(f for f in forms if f["evidence_id"] == "alignment-calf-greek-rejection")
        self.assertEqual(process["printed_pages"], "278")
        self.assertIn("counterfactual **kwalbiz-", process["argument"])
        self.assertIn("probably PIE d", process["argument"])
        self.assertIn("before o", process["argument"])

    def test_chew_principal_parts_and_native_quantity_are_not_collapsed(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        evidence = {f["evidence_id"]: f for f in forms}
        positions = {p["evidence_id"]: p for p in tables["analyses"] if p["row_id"] == "1976"}
        for eid, literal in (
            ("alignment-chew-pgmc-inf", "*kewwaną"),
            ("alignment-chew-pgmc-past-sg", "*kaww"),
            ("alignment-chew-pgmc-past-pl", "*ku(w)un"),
            ("alignment-chew-pgmc-ptc", "*kuwanaz"),
        ):
            self.assertEqual((evidence[eid]["diplomatic_form"], evidence[eid]["printed_pages"]),
                             (literal, "268"))
            self.assertEqual(positions[eid]["stage_interpretation"], "pgmc")
        self.assertEqual(positions["orel-core-1976-2"]["attribution_status"], "conditional")
        self.assertEqual(positions["alignment-chew-oe-inf"]["relation_to_row"], "selected_cell")
        self.assertEqual(positions["rt-complete-1976-001"]["analytical_form"], "*kewwang")
        self.assertEqual(positions["rt-complete-1976-004"]["analytical_form"], "céowan")
        self.assertEqual(positions["rt-complete-1976-002"]["stage_interpretation"], "pwgmc")

    def test_climb_reported_proposal_and_explicit_membership_limit_are_independent(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        evidence = {f["evidence_id"]: f for f in forms}
        positions = {p["evidence_id"]: p for p in tables["analyses"] if p["row_id"] == "1977"}
        self.assertEqual(evidence["orel-core-1977-3"]["quoted_author"], "Onions")
        self.assertEqual(positions["orel-core-1977-3"]["attribution_status"], "reported")
        self.assertEqual(positions["kroonen-core-1977-2"]["analytical_form"], "*klimb/pan-")
        self.assertEqual(positions["rt-complete-1977-001"]["stage_interpretation"], "pwgmc")
        self.assertEqual(positions["rt-complete-1977-002"]["stage_interpretation"], "oe")
        method = next(r for r in tables["rationales"] if r["rationale_id"] == "r-1977-pwgmc-method")
        self.assertEqual(method["basis_type"], "method")
        self.assertIn("possible accidental Gothic/Norse gaps", method["statement"])

    def test_comb_derivatives_burst_table_label_and_corn_consultations_stay_scoped(self):
        corpus, _, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]
                     if p["row_id"] in {"1974", "1978"}}
        self.assertEqual(positions["rt-complete-1974-002"]["analytical_form"], "*Ih")
        self.assertEqual(positions["rt-complete-1974-002"]["relation_to_row"], "comparandum")
        for eid in ("rt-complete-1978-004", "rt-complete-1978-006",
                    "alignment-comb-factitive", "fulk-complete-index-comb-verb"):
            self.assertEqual(positions[eid]["relation_to_row"], "same_family")
        self.assertEqual(positions["rt-complete-1978-005"]["stage_interpretation"], "pgmc")
        self.assertEqual(positions["rt-complete-1978-006"]["stage_interpretation"], "other")
        preform = next(f for f in forms if f["evidence_id"] == "rt-complete-1978-006")
        self.assertEqual(preform["asserted_stage"], "pre-OE")
        self.assertEqual({r["source_key"] for r in reviews if r["row_id"] == "1979"},
                         {"Orel2003", "Kroonen2013", "Ringe2017"})

    def test_cow_selected_dative_dual_source_cell_and_origin_limits_are_preserved(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        cow = next(r for r in corpus if r["row_id"] == "1980")
        self.assertEqual((cow["proto"], cow["protoform"], cow["target"], cow["derivation_class"]),
                         ("*kōz", "*kūi", "cȳ", "late_analogy"))
        evidence = {f["evidence_id"]: f for f in forms}
        positions = {p["evidence_id"]: p for p in tables["analyses"] if p["row_id"] == "1980"}
        for eid in ("rt-complete-1980-007", "alignment-cow-rt-dative"):
            self.assertEqual(positions[eid]["relation_to_row"], "selected_cell")
            cell = survey.analytical.feature_values(positions[eid])["cell"]
            self.assertIn("DAT.SG", cell)
            self.assertIn("NOM.-ACC.PL", cell)
        self.assertEqual(positions["rt-complete-1980-003"]["relation_to_row"],
                         "same_etymon_other_cell")
        for eid in ("rt-complete-1980-005", "rt-complete-1980-006"):
            self.assertEqual(positions[eid]["relation_to_row"], "comparandum")
        for eid in ("rt-complete-1980-001", "rt-complete-1980-002", "rt-complete-1980-009"):
            self.assertEqual(positions[eid]["attribution_status"], "conditional")
        self.assertEqual(positions["ringe-complete-cow-u"]["stage_interpretation"], "unspecified")
        for eid in ("kroonen-core-1980-1", "kroonen-core-1980-3"):
            self.assertIn("DAT.SG", evidence[eid]["argument"])
            self.assertNotIn("selected OE plural is", evidence[eid]["argument"])
            self.assertNotIn("selected mutated plural is still", evidence[eid]["argument"])
        case = next(c for c in tables["comparisons"] if c["comparison_id"] == "cow-original-formation")
        self.assertEqual(case["explanation_status"], "analyst_inference")
        self.assertEqual(set(survey.ids(evidence["fulk-complete-both-cow"]["row_ids"])),
                         {"1958", "1980"})

    def test_craft_dictionary_stems_do_not_supply_selected_input_or_normalized_verb(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        craft = next(r for r in corpus if r["row_id"] == "1981")
        self.assertEqual((craft["proto"], craft["protoform"], craft["input_stage"], craft["derivation_class"]),
                         ("*kráftiz", "*kráftaz", "pgmc", "early_analogy"))
        positions = {p["evidence_id"]: p for p in tables["analyses"] if p["row_id"] == "1981"}
        self.assertEqual(positions["alignment-craft-demand-stative"]["analytical_form"], "*krabēn-")
        self.assertEqual(positions["orel-core-1981-3"]["analytical_form"], "*krafjanan")
        self.assertEqual(positions["alignment-craft-demand-stative"]["relation_to_row"], "same_family")
        self.assertFalse(any(p["relation_to_row"] == "selected_cell" for p in positions.values()))
        case = next(c for c in tables["comparisons"] if c["comparison_id"] == "core-1981")
        self.assertIn("stage", case["alignment_limits"])
        self.assertIn("kraftaz", case["alignment_limits"])

    def test_sixth_tranche_receipts_reproduce_literal_occurrences_and_annotations(self):
        import hashlib
        _, _, forms, _ = survey.load()
        evidence = {f["evidence_id"]: f for f in forms}
        receipts = survey.read_table(survey.ROOT / survey.DIRECTORY /
                                    "reading_accountability/alignment-1974-1981-occurrences.tsv")
        self.assertEqual(len(receipts), 24)
        for receipt in receipts:
            with self.subTest(evidence_id=receipt["evidence_id"]):
                record = evidence[receipt["evidence_id"]]
                text = (survey.ROOT / record["basis"]).read_text()
                if receipt["holding_sheet"]:
                    sheet = int(receipt["holding_sheet"])
                    marker = (rf"### PAGE {sheet}\s*\n"
                              if receipt["source_key"] == "RingeTaylor2014"
                              else rf"=== page {sheet:03d} ===\s*\n")
                    block = re.split(marker, text, maxsplit=1)[1]
                    block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
                    paragraph = [p.strip() for p in re.split(r"\n\s*\n", block)
                                 if p.strip()][int(receipt["paragraph"]) - 1]
                else:
                    start = text.index(receipt["begin_anchor"])
                    end = text.index(receipt["end_anchor"], start) + len(receipt["end_anchor"])
                    paragraph = text[start:end]
                self.assertEqual(paragraph, receipt["paragraph_text"])
                self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(),
                                 receipt["paragraph_sha256"])
                self.assertEqual(paragraph[int(receipt["start_char"]):int(receipt["end_char"])],
                                 record["diplomatic_form"])
                self.assertEqual(record["printed_pages"], receipt["printed_pages"])
                self.assertEqual(record["verification"], "text_checked")
        amendments = survey.read_table(survey.ROOT / survey.DIRECTORY /
                                      "reading_accountability/alignment-1974-1981-amendments.tsv")
        self.assertEqual(len(amendments), 12)
        for amendment in amendments:
            self.assertEqual(evidence[amendment["evidence_id"]][amendment["field"]],
                             amendment["new_value"])

    def test_seventh_tranche_aligns_every_position_without_settling_core_causes(self):
        corpus, _, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        members = [p for p in tables["analyses"]
                   if p["row_id"] in set(map(str, range(1982, 1990)))]
        self.assertEqual(len(members), 153)
        self.assertEqual(len({p["evidence_id"] for p in members}), 149)
        cases = {c["comparison_id"]: c for c in tables["comparisons"]}
        for row_id in map(str, range(1982, 1990)):
            positions = [p for p in members if p["row_id"] == row_id]
            case = cases["core-" + row_id]
            with self.subTest(row_id=row_id):
                self.assertEqual(case["alignment_status"], "bounded_limit")
                self.assertEqual(case["explanation_status"], "unestablished")
                self.assertTrue(case["alignment_limits"])
                self.assertEqual(set(survey.ids(case["analysis_ids"])),
                                 {p["analysis_id"] for p in positions})
                self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])),
                                 {p["evidence_id"] for p in positions})
                self.assertTrue(all(p["status"] == "reviewed"
                                    and p["attribution_status"] != "unclear" for p in positions))
        self.assertEqual(sum(r["source_key"] == "Ringe2017" for r in reviews), 194)
        self.assertEqual(sum(r["source_key"] == "Fulk2018" for r in reviews), 150)
        self.assertEqual(sum(r["source_key"] == "RingeTaylor2014" for r in reviews), 267)

    def test_cud_cognate_opposition_preserves_fulks_qualification_and_later_stage(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]
                     if p["row_id"] == "1983" and p["comparison_unit"] != "lexical_identity"}
        case = next(c for c in tables["comparisons"]
                    if c["comparison_id"] == "cud-e-cognate-admissibility")
        self.assertEqual(case["explanation_status"], "analyst_inference")
        self.assertEqual(positions["alignment-cud-fulk-u-limit"]["attribution_status"],
                         "conditional")
        self.assertEqual(positions["alignment-cud-fulk-pie"]["stage_interpretation"], "pie")
        self.assertEqual(positions["rt-complete-1983-001"]["stage_interpretation"], "pwgmc")
        self.assertEqual(positions["kroonen-core-1983-4"]["relation_to_row"], "process")
        for eid in ("rt-complete-1983-003", "rt-complete-1983-004",
                    "alignment-cud-fulk-epinal", "alignment-cud-fulk-rounded"):
            self.assertEqual(positions[eid]["relation_to_row"], "compound_component")
        reason = next(r for r in tables["rationales"]
                      if r["rationale_id"] == "r-cud-e-admission-premises")
        self.assertEqual(reason["reason_target"], "divergence_explanation")
        self.assertEqual(reason["support_mode"], "analyst_inference")
        self.assertIn("following_u", survey.ids(reason["conditioning_tags"]))
        self.assertIn("not a PGmc i noun", next(c for c in tables["comparisons"]
                                               if c["comparison_id"] == "core-1983")["conclusion"])

    def test_deal_competing_roots_do_not_merge_thematic_noun_or_verb(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]
                     if p["row_id"] == "1986" and p["comparison_unit"] != "stem_formation"}
        self.assertEqual(positions["kroonen-core-1986-1"]["relation_to_row"], "same_etymon_citation")
        for eid in ("alignment-deal-thematic", "alignment-deal-divide-verb",
                    "ringe-complete-deal-verb"):
            self.assertEqual(positions[eid]["relation_to_row"], "same_family")
        self.assertEqual(positions["ringe-complete-deal-noun"]["stage_interpretation"], "unspecified")
        self.assertEqual(positions["alignment-deal-fulk-explicit"]["stage_interpretation"], "pgmc")
        case = next(c for c in tables["comparisons"] if c["comparison_id"] == "deal-root-derivation")
        self.assertEqual((case["comparability"], case["explanation_status"]),
                         ("substantive_difference", "analyst_inference"))
        self.assertIn("lacks direct IE", case["conclusion"])

    def test_day_and_deed_paradigm_cells_uncertainty_and_source_dates_are_independent(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]}
        for eid in ("rt-complete-1985-019", "rt-complete-1985-020",
                    "rt-complete-1987-034", "fulk-complete-index-day-plural"):
            self.assertEqual(positions[eid]["attribution_status"], "conditional")
        for eid in ("rt-complete-1985-005", "rt-complete-1985-006"):
            self.assertEqual(positions[eid]["stage_interpretation"], "pgmc")
            self.assertEqual(positions[eid]["relation_to_row"], "same_etymon_other_cell")
        self.assertEqual(positions["fulk-complete-day-s-proposal"]["attribution_status"], "reported")
        self.assertEqual(positions["fulk-complete-deed-accented-stem"]["analytical_form"], "*dē-ðí-")
        self.assertEqual(positions["rt-complete-1987-019"]["analytical_form"], "*dé&di")
        self.assertEqual(positions["rt-complete-1987-019"]["stage_interpretation"], "oe")
        gen, plural = (positions[eid] for eid in
                       ("alignment-deed-ringe-genitive", "alignment-deed-ringe-plural"))
        self.assertEqual(gen["analytical_form"], plural["analytical_form"])
        self.assertNotEqual(survey.analytical.feature_values(gen)["cell"],
                            survey.analytical.feature_values(plural)["cell"])

    def test_deed_does_not_adopt_seed_or_conditional_do_as_its_selected_noun(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]}
        for suffix in ("012", "013", "016"):
            self.assertEqual(positions["rt-complete-1987-" + suffix]["relation_to_row"], "comparandum")
        self.assertEqual(positions["rt-complete-1987-012"]["stage_interpretation"], "northwest_germanic")
        for suffix in ("023", "024", "025"):
            self.assertEqual(positions["rt-complete-1987-" + suffix]["attribution_status"], "conditional")
            self.assertEqual(positions["rt-complete-1987-" + suffix]["relation_to_row"], "same_family")
        self.assertEqual(positions["rt-complete-1987-027"]["attribution_status"], "endorsed")
        self.assertEqual(positions["rt-complete-1987-027"]["relation_to_row"], "same_etymon_citation")

    def test_deer_retains_fulks_two_actual_animal_claims_and_ringes_adjective(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]}
        for eid in ("alignment-deer-fulk-loan", "alignment-deer-fulk-retained-i"):
            self.assertEqual(positions[eid]["analytical_form"], "*diuriz")
            self.assertEqual(positions[eid]["stage_interpretation"], "pgmc")
            self.assertEqual(positions[eid]["relation_to_row"], "same_etymon_citation")
        self.assertEqual(positions["fulk-complete-index-deer-finnish-comparandum"]["relation_to_row"],
                         "same_etymon_citation")
        self.assertEqual(survey.analytical.feature_values(positions["alignment-deer-fulk-eu"])["vocalism"], "eu")
        self.assertEqual(positions["alignment-deer-ringe-dear-adjective"]["relation_to_row"], "comparandum")
        self.assertIn("adjective", survey.analytical.feature_values(
            positions["alignment-deer-ringe-dear-adjective"])["stem_class"])
        case = next(c for c in tables["comparisons"] if c["comparison_id"] == "core-1988")
        self.assertIn("compatibility", case["alignment_limits"])
        self.assertEqual(case["explanation_status"], "unestablished")

    def test_crop_membership_dale_gender_and_dew_component_do_not_become_equivalence(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]}
        self.assertEqual(positions["ringe-complete-crop"]["stage_interpretation"], "northwest_germanic")
        self.assertEqual(survey.analytical.feature_values(positions["ringe-complete-crop"])["vocalism"], "o")
        self.assertEqual(positions["orel-core-1982-2"]["relation_to_row"], "same_family")
        self.assertEqual(positions["alignment-crop-iterative"]["relation_to_row"], "same_family")
        self.assertNotEqual(survey.analytical.feature_values(positions["orel-core-1984-1"])["gender"],
                            survey.analytical.feature_values(positions["orel-core-1984-2"])["gender"])
        self.assertEqual(positions["kroonen-core-1989-1"]["analytical_form"], "*dawwa/ō-")
        self.assertEqual(positions["ringe-complete-dew-honey-component"]["relation_to_row"],
                         "compound_component")

    def test_seventh_tranche_receipts_preserve_occurrences_and_amended_screen_history(self):
        import hashlib
        _, _, forms, _ = survey.load()
        evidence = {f["evidence_id"]: f for f in forms}
        directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"
        receipts = survey.read_table(directory / "alignment-1982-1989-occurrences.tsv")
        self.assertEqual(len(receipts), 21)
        for receipt in receipts:
            with self.subTest(evidence_id=receipt["evidence_id"]):
                record = evidence[receipt["evidence_id"]]
                text = (survey.ROOT / record["basis"]).read_text()
                if receipt["holding_sheet"]:
                    sheet = int(receipt["holding_sheet"])
                    marker = (rf"### PAGE {sheet}\s*\n" if receipt["source_key"] == "RingeTaylor2014"
                              else rf"=== page {sheet:03d} ===\s*\n")
                    block = re.split(marker, text, maxsplit=1)[1]
                    block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
                    paragraph = [p.strip() for p in re.split(r"\n\s*\n", block)
                                 if p.strip()][int(receipt["paragraph"]) - 1]
                else:
                    start = text.index(receipt["begin_anchor"])
                    end = text.index(receipt["end_anchor"], start) + len(receipt["end_anchor"])
                    paragraph = text[start:end]
                self.assertEqual(paragraph, receipt["paragraph_text"])
                self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), receipt["paragraph_sha256"])
                self.assertEqual(paragraph[int(receipt["start_char"]):int(receipt["end_char"])],
                                 record["diplomatic_form"])
                self.assertEqual(record["printed_pages"], receipt["printed_pages"])
                self.assertEqual(record["verification"], "text_checked")
        amendments = survey.read_table(directory / "alignment-1982-1989-amendments.tsv")
        self.assertEqual(len(amendments), 18)
        manifests = {
            "Fulk2018/1983 applicability": next(r for r in survey.read_table(
                directory / "fulk-applicability.tsv") if r["row_id"] == "1983"),
            "Ringe2017/1988 applicability": next(r for r in survey.read_table(
                directory / "ringe-applicability.tsv") if r["row_id"] == "1988"),
        }
        for amendment in amendments:
            record = manifests.get(amendment["evidence_id"], evidence.get(amendment["evidence_id"]))
            self.assertEqual(record[amendment["field"]], amendment["new_value"])
        self.assertIn("Historical initial extraction limit", manifests["Fulk2018/1983 applicability"]["limits"])
        self.assertIn("Historical initial screen", manifests["Ringe2017/1988 applicability"]["scope_assessment"])

    def test_twelfth_tranche_retains_individual_decisions_and_bounded_core_causes(self):
        corpus, _, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        members = [p for p in tables["analyses"] if 2022 <= int(p["row_id"]) <= 2029]
        self.assertEqual((len(members), len({p["evidence_id"] for p in members})), (129, 125))
        for row_id in map(str, range(2022, 2030)):
            case = next(c for c in tables["comparisons"] if c["comparison_id"] == "core-" + row_id)
            positions = [p for p in members if p["row_id"] == row_id]
            with self.subTest(row_id=row_id):
                self.assertEqual((case["alignment_status"], case["explanation_status"]),
                                 ("bounded_limit", "unestablished"))
                self.assertTrue(case["alignment_limits"])
                self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in positions})
                self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])),
                                 {p["evidence_id"] for p in positions})
                self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                    for p in positions))
        self.assertEqual(len(reviews), 1452)

    def test_fly_derivatives_insect_and_identity_limited_finite_remain_distinct(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"] if p["row_id"] == "2022"}
        evidence = {f["evidence_id"]: f for f in forms}
        self.assertEqual(positions["rt-complete-2022-003"]["stage_interpretation"], "northwest_germanic")
        for number, label in ((1, "flutter"), (4, "flight noun"), (10, "insect")):
            p = positions[f"rt-complete-2022-{number:03d}"]
            self.assertEqual(p["relation_to_row"], "same_family")
            self.assertIn(label, survey.analytical.feature_values(p)["cell"])
        self.assertEqual(positions["kroonen-core-2022-2"]["attribution_status"], "conditional")
        self.assertEqual(positions["kroonen-core-2022-4"]["stage_interpretation"], "pre_germanic")
        for eid in ("fulk-complete-index-fly-finite", "alignment-fly-fulk-finite-native"):
            self.assertEqual(positions[eid]["relation_to_row"], "unresolved")
            self.assertEqual(positions[eid]["stage_interpretation"], "unspecified")
        self.assertEqual(evidence["fulk-complete-index-fly-finite"]["diplomatic_form"], "fliuxiþ")
        self.assertEqual(evidence["alignment-fly-fulk-contracted-native"]["diplomatic_form"], "flieho")
        self.assertIn("not established", evidence["fulk-complete-index-fly-finite"]["cell"])
        self.assertEqual(positions["alignment-fly-fulk-norse-earlier"]["analytical_form"], "*flauz")
        self.assertEqual(positions["alignment-fly-fulk-norse-earlier"]["stage_interpretation"], "unspecified")

    def test_foal_optional_u_root_cells_and_neuter_ja_remain_independent(self):
        corpus, _, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]
                     if p["row_id"] == "2023" and p["comparison_unit"] == "source_citation"}
        masculine = survey.analytical.feature_values(positions["kroonen-core-2023-1"])
        neuter = survey.analytical.feature_values(positions["kroonen-core-2023-2"])
        self.assertEqual((masculine["gender"], neuter["gender"]), ("masculine", "neuter"))
        self.assertEqual(neuter["stem_class"], "ja-stem")
        optional = survey.analytical.feature_values(positions["alignment-foal-orel-o"])
        nominative = survey.analytical.feature_values(positions["alignment-foal-kroonen-nom"])
        genitive = survey.analytical.feature_values(positions["alignment-foal-kroonen-gen"])
        self.assertEqual(optional["segments"], "optional root u")
        self.assertIn("root u excluded", nominative["segments"])
        self.assertIn("nominative", nominative["cell"])
        self.assertIn("genitive", genitive["cell"])
        self.assertEqual(genitive["ablaut"], "zero-grade root")
        self.assertEqual({r["source_key"] for r in reviews if r["row_id"] == "2023"},
                         {"Orel2003", "Kroonen2013"})
        reason = next(r for r in tables["rationales"]
                      if r["rationale_id"] == "r-foal-comparative-root-analysis")
        self.assertEqual((reason["reason_target"], reason["support_mode"]),
                         ("divergence_explanation", "analyst_inference"))
        self.assertIn("not a direct rebuttal", reason["statement"])

    def test_fodder_sheath_comparanda_do_not_supply_selected_ancestry(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"] if p["row_id"] == "2024"}
        for number in (1, 2, 3):
            p = positions[f"rt-complete-2024-{number:03d}"]
            self.assertEqual(p["relation_to_row"], "comparandum")
            self.assertIn("sheath", survey.analytical.feature_values(p)["cell"])
        self.assertEqual(positions["alignment-fodder-orel-sheath"]["relation_to_row"], "comparandum")
        self.assertEqual(positions["alignment-fodder-kroonen-carry"]["relation_to_row"], "same_family")
        self.assertEqual(positions["orel-core-2024-3"]["relation_to_row"], "same_family")
        self.assertEqual(positions["kroonen-core-2024-3"]["attribution_status"], "conditional")
        self.assertEqual(positions["orel-core-2024-1"]["analytical_form"], "*fōđran")

    def test_fold_explicit_pgmc_parts_and_folk_membership_are_not_title_dates(self):
        corpus, _, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]
                     if p["row_id"] in {"2025", "2026"}}
        evidence = {f["evidence_id"]: f for f in forms}
        self.assertEqual(evidence["ringe-complete-fold"]["asserted_stage"], "PGmc")
        for label, literal in (("past-singular", "*fefalþ"), ("past-plural", "*fefaldun"),
                               ("participle", "*faldanaz")):
            p = positions["alignment-fold-ringe-" + label]
            self.assertEqual((p["analytical_form"], p["stage_interpretation"], p["relation_to_row"]),
                             (literal, "pgmc", "same_etymon_other_cell"))
        self.assertEqual(positions["rt-complete-2025-001"]["analytical_form"], "*falbang")
        self.assertEqual(positions["rt-complete-2025-003"]["stage_interpretation"], "unspecified")
        self.assertIn("northern", evidence["alignment-fold-dental-change-or-levelling"]["argument"])
        self.assertEqual(positions["rt-complete-2026-001"]["stage_interpretation"], "northwest_germanic")
        self.assertIn("do not prove later innovation",
                      next(c for c in tables["comparisons"] if c["comparison_id"] == "core-2026")["alignment_limits"])
        self.assertEqual(next(r for r in reviews if (r["source_key"], r["row_id"]) ==
                              ("Kroonen2013", "2026"))["status"], "no_form_found")

    def test_follow_admission_and_alternate_cells_preserve_qualified_scope(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]
                     if p["row_id"] == "2027" and p["comparison_unit"] == "source_citation"}
        evidence = {f["evidence_id"]: f for f in forms}
        self.assertEqual(positions["ringe-complete-follow"]["stage_interpretation"], "pgmc")
        self.assertEqual(evidence["ringe-complete-follow"]["asserted_stage"], "PGmc")
        self.assertEqual(positions["orel-core-2027-2"]["relation_to_row"], "comparandum")
        self.assertEqual(positions["orel-core-2027-2"]["stage_interpretation"], "other")
        self.assertEqual(positions["alignment-follow-rt-folgian"]["analytical_form"], "folgian")
        self.assertNotEqual(positions["alignment-follow-rt-folgian"]["relation_to_row"], "selected_cell")
        self.assertEqual(positions["alignment-follow-kroonen-go"]["relation_to_row"], "same_family")
        reason = next(r for r in tables["rationales"]
                      if r["rationale_id"] == "r-follow-slavic-cognate-admission")
        self.assertEqual(reason["reason_target"], "divergence_explanation")
        self.assertIn("exact Slavic derivational reconciliation", reason["statement"])

    def test_lose_prefix_cells_and_four_reported_routes_are_not_selected_words(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]
                     if p["row_id"] in {"2028", "2029"}}
        self.assertEqual(positions["ringe-complete-lose-prefixed"]["relation_to_row"], "compound_component")
        self.assertEqual(positions["ringe-complete-lose-fientive-no"]["relation_to_row"], "same_family")
        self.assertIn("past participle", survey.analytical.feature_values(
            positions["rt-complete-2028-004"])["cell"])
        self.assertNotEqual(positions["rt-complete-2028-004"]["relation_to_row"], "selected_cell")
        for number in (2, 3):
            self.assertEqual(positions[f"kroonen-core-2029-{number}"]["relation_to_row"],
                             "compound_component")
        for label in ("ie", "assimilated", "labial", "voiceless", "voiced"):
            self.assertEqual(positions["alignment-four-fulk-traditional-" + label]["attribution_status"],
                             "reported")
        self.assertEqual(positions["alignment-four-fulk-wgmc"]["stage_interpretation"], "wgmc")
        self.assertEqual(positions["alignment-four-fulk-dental"]["stage_interpretation"], "unspecified")
        for label in ("nomacc", "genitive", "dative"):
            self.assertEqual(positions["fulk-complete-four-stiles-" + label]["attribution_status"], "reported")
            self.assertEqual(positions["alignment-four-fulk-oe-" + label]["relation_to_row"],
                             "same_etymon_other_cell")
        self.assertEqual(positions["rt-complete-2029-002"]["stage_interpretation"], "unspecified")
        bridge = next(r for r in tables["rationales"] if r["rationale_id"] == "r-2029-relative-vowel-quantity")
        self.assertEqual(bridge["reason_target"], "descriptive_bridge")

    def test_twelfth_literal_receipts_and_exact_source_amendments(self):
        import hashlib
        _, _, forms, _ = survey.load()
        evidence = {f["evidence_id"]: f for f in forms}
        directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"
        receipts = survey.read_table(directory / "alignment-2022-2029-occurrences.tsv")
        self.assertEqual(len(receipts), 30)
        for receipt in receipts:
            with self.subTest(evidence_id=receipt["evidence_id"]):
                record = evidence[receipt["evidence_id"]]
                text = (survey.ROOT / record["basis"]).read_text()
                if receipt["holding_sheet"]:
                    sheet = int(receipt["holding_sheet"])
                    marker = (rf"### PAGE {sheet}\s*\n" if receipt["source_key"] == "RingeTaylor2014"
                              else rf"=== page {sheet:03d} ===\s*\n")
                    block = re.split(marker, text, maxsplit=1)[1]
                    block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
                    paragraph = [p.strip() for p in re.split(r"\n\s*\n", block)
                                 if p.strip()][int(receipt["paragraph"]) - 1]
                else:
                    start = text.index(receipt["begin_anchor"])
                    end = text.index(receipt["end_anchor"], start) + len(receipt["end_anchor"])
                    paragraph = text[start:end]
                self.assertEqual(paragraph, receipt["paragraph_text"])
                self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), receipt["paragraph_sha256"])
                self.assertEqual(paragraph[int(receipt["start_char"]):int(receipt["end_char"])],
                                 record["diplomatic_form"])
                self.assertEqual(record["verification"], "text_checked")
                self.assertEqual(record["printed_pages"], receipt["printed_pages"])
        amendments = survey.read_table(directory / "alignment-2022-2029-amendments.tsv")
        self.assertEqual(len(amendments), 8)
        for amendment in amendments:
            self.assertEqual(evidence[amendment["evidence_id"]][amendment["field"]],
                             amendment["new_value"])
            self.assertTrue(amendment["source_basis"])
            self.assertNotEqual(amendment["old_value"], amendment["new_value"])

    def test_seventeenth_tranche_individual_identities_and_independent_causes(self):
        corpus, sources, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        rows = set(map(str, range(2062, 2070)))
        members = [p for p in tables["analyses"] if p["row_id"] in rows]
        self.assertEqual((len(members), len({p["evidence_id"] for p in members})), (153, 149))
        inherited = [p for p in members if not p["evidence_id"].startswith("alignment-")
                     and not p["analysis_id"].endswith("-head-root-variation-history")]
        self.assertEqual(len(inherited), 101)
        cases = {c["comparison_id"]: c for c in tables["comparisons"]}
        for row in rows:
            case = cases["core-" + row]
            positions = [p for p in members if p["row_id"] == row]
            with self.subTest(row=row):
                self.assertEqual(case["alignment_status"], "bounded_limit")
                self.assertEqual(case["explanation_status"], "unestablished")
                self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in positions})
                self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in positions})
                self.assertTrue(case["alignment_limits"])
                self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                    for p in positions))
        self.assertEqual(cases["head-root-variation-history"]["explanation_status"], "unestablished")
        hearth = cases["hearth-comparative-derivation-warrant"]
        self.assertEqual((hearth["comparability"], hearth["explanation_status"]),
                         ("substantive_difference", "analyst_inference"))
        reason = next(r for r in tables["rationales"] if r["rationale_id"] == "r-hearth-comparative-derivation-warrant")
        self.assertEqual((reason["reason_target"], reason["support_mode"]),
                         ("divergence_explanation", "analyst_inference"))
        self.assertIn("No directly named rebuttal", reason["statement"])
        self.assertEqual(len(reviews), 1452)
        survey.require_core_complete(corpus, sources, reviews)

    def test_seventeenth_literal_receipts_and_exact_source_amendments(self):
        import hashlib
        corpus, _, forms, _ = survey.load()
        evidence = {f["evidence_id"]: f for f in forms}
        directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"
        receipts = survey.read_table(directory / "alignment-2062-2069-occurrences.tsv")
        self.assertEqual(len(receipts), 30)
        for receipt in receipts:
            record = evidence[receipt["evidence_id"]]
            text = (survey.ROOT / record["basis"]).read_text()
            with self.subTest(evidence_id=record["evidence_id"]):
                if receipt["holding_sheet"]:
                    sheet = int(receipt["holding_sheet"])
                    marker = (rf"### PAGE {sheet}\s*\n" if receipt["source_key"] == "RingeTaylor2014"
                              else rf"=== page {sheet:03d} ===\s*\n")
                    block = re.split(marker, text, maxsplit=1)[1]
                    block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
                    paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(receipt["paragraph"]) - 1]
                else:
                    start = text.index(receipt["begin_anchor"])
                    end = text.index(receipt["end_anchor"], start) + len(receipt["end_anchor"])
                    paragraph = text[start:end]
                self.assertEqual(paragraph, receipt["paragraph_text"])
                self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), receipt["paragraph_sha256"])
                self.assertEqual(paragraph[int(receipt["start_char"]):int(receipt["end_char"])],
                                 record["diplomatic_form"])
                self.assertEqual(record["printed_pages"], receipt["printed_pages"])
                self.assertEqual(record["verification"], "text_checked")
                self.assertRegex(receipt["printed_pages"], r"^\d")
        amendments = survey.read_table(directory / "alignment-2062-2069-amendments.tsv")
        self.assertEqual(len(amendments), 22)
        for amendment in amendments:
            with self.subTest(evidence_id=amendment["evidence_id"], field=amendment["field"]):
                self.assertEqual(evidence[amendment["evidence_id"]][amendment["field"]], amendment["new_value"])
                self.assertNotEqual(amendment["old_value"], amendment["new_value"])
                self.assertTrue(amendment["source_basis"])
        head = evidence["rt-complete-2063-024"]
        self.assertEqual(head["form_kind"], "word")
        self.assertEqual(evidence["rt-complete-2063-002"]["quoted_author"], "Hogg")
        self.assertNotIn("remains to be checked", evidence["orel-core-2063-1"]["argument"])
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        owners = {
            "forms.tsv": evidence,
            "analyses.tsv": {r["analysis_id"]: r for r in tables["analyses"]},
            "rationales.tsv": {r["rationale_id"]: r for r in tables["rationales"]},
        }
        corrections = survey.read_table(directory / "alignment-2062-2069-new-record-amendments.tsv")
        self.assertEqual(len(corrections), 8)
        for correction in corrections:
            with self.subTest(owner=correction["owner"], identity=correction["identity"],
                              field=correction["field"]):
                self.assertEqual(owners[correction["owner"]][correction["identity"]][correction["field"]],
                                 correction["new_value"])
                self.assertNotEqual(correction["old_value"], correction["new_value"])
                self.assertTrue(correction["source_basis"])
                self.assertRegex(correction["printed_pages"], r"^\d")
        heath = evidence["alignment-heath-formations-and-contact"]
        self.assertEqual(heath["printed_pages"], "202")
        self.assertEqual(heath["locator"], "Complete relevant argument; printed 202")
        self.assertIn("the same page prefers early Celtic/Germanic borrowing", heath["argument"])
        self.assertNotIn("203 prefers", heath["argument"])
        self.assertEqual(owners["rationales.tsv"]["r-2067-formations-and-contact"]["statement"],
                         heath["argument"])
        root = owners["analyses.tsv"]["a-2066-alignment-hearth-kroonen-root"]
        self.assertEqual(evidence["alignment-hearth-kroonen-root"]["asserted_stage"], "unspecified")
        self.assertEqual((root["stage_interpretation"], root["stage_basis"], root["stage_evidence_ids"]),
                         ("unspecified", "unknown", ""))
        self.assertEqual(evidence["alignment-hearth-kroonen-root"]["confidence"], "medium")

    def test_head_comparanda_conditional_dates_and_repeated_cells(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]
                     if p["row_id"] == "2063" and p["comparison_unit"] in {"source_citation", "process"}}
        for n in (1, 2, 8, 9, 10, 11, 12, 13, 14):
            self.assertEqual(positions[f"rt-complete-2063-{n:03d}"]["relation_to_row"], "comparandum")
        self.assertEqual(positions["rt-complete-2063-002"]["attribution_status"], "reported")
        self.assertEqual(positions["rt-complete-2063-004"]["stage_interpretation"], "pwgmc")
        self.assertEqual(positions["rt-complete-2063-004"]["attribution_status"], "conditional")
        self.assertEqual(positions["rt-complete-2063-005"]["stage_interpretation"], "pgmc")
        for n in (3, 18, 19):
            self.assertEqual(positions[f"rt-complete-2063-{n:03d}"]["stage_interpretation"], "unspecified")
        self.assertEqual(positions["rt-complete-2063-023"]["attribution_status"], "conditional")
        self.assertIn("singular", survey.analytical.feature_values(positions["rt-complete-2063-024"])["cell"])
        self.assertIn("plural model", survey.analytical.feature_values(positions["rt-complete-2063-025"])["cell"])
        self.assertEqual(positions["alignment-head-reported-substrate"]["attribution_status"], "reported")
        self.assertEqual(positions["alignment-head-substrate-method-limit"]["attribution_status"], "endorsed")
        evidence = {f["evidence_id"]: f for f in forms}
        self.assertEqual(evidence["alignment-head-reported-substrate"]["quoted_author"], "Boutkan")
        self.assertEqual(evidence["alignment-head-gen-sg-table"]["form_kind"], "word")
        self.assertEqual(evidence["alignment-head-plural-syncopated"]["form_kind"], "attestation")
        self.assertEqual(evidence["alignment-head-gen-syncope"]["diplomatic_form"],
                         evidence["alignment-head-gen-sg-table"]["diplomatic_form"])
        self.assertNotEqual(evidence["alignment-head-gen-syncope"]["printed_pages"],
                            evidence["alignment-head-gen-sg-table"]["printed_pages"])

    def test_actual_heart_consultation_preserves_initial_screen_and_scope(self):
        corpus, sources, forms, reviews = survey.load()
        directory = survey.ROOT / survey.DIRECTORY
        evidence = {f["evidence_id"]: f for f in forms}
        review = next(r for r in reviews if (r["row_id"], r["source_key"]) == ("2065", "Fulk2018"))
        self.assertEqual(review["status"], "evidence_found")
        self.assertEqual(set(survey.ids(review["evidence_ids"])),
                         {"alignment-heart-fulk-norse", "alignment-heart-fulk-gothic", "alignment-heart-quantity-and-cell"})
        targets = survey.read_table(directory / "review_targets.tsv", survey.TARGET_COLUMNS)
        target = next(t for t in targets if (t["row_id"], t["source_key"]) == ("2065", "Fulk2018"))
        self.assertEqual(target["scope_ids"], "fulk-corpus-screen")
        scopes = survey.load_scopes(survey.ROOT, corpus, sources, forms, targets)
        survey.validate_scopes(scopes, corpus, sources, forms, targets)
        manifest = next(r for r in survey.read_table(directory / "reading_accountability/fulk-applicability.tsv")
                        if r["row_id"] == "2065")
        self.assertEqual(manifest["screen_disposition"], "screened_actual_lexical_or_family_consultation")
        self.assertIn("Historical initial extraction limit", manifest["limits"])
        self.assertIn("Not inserted in coverage", manifest["limits"])
        self.assertEqual(set(survey.ids(manifest["evidence_ids"])), set(survey.ids(review["evidence_ids"])))
        receipts = survey.read_table(directory / "reading_accountability/alignment-2062-2069-owner-amendments.tsv")
        self.assertEqual(len(receipts), 8)
        successors = survey.read_table(directory / "reading_accountability/alignment-2086-2093-owner-amendments.tsv")
        successors += survey.read_table(directory / "reading_accountability/alignment-2110-2117-owner-amendments.tsv")
        successors += survey.read_table(directory / "reading_accountability/alignment-2118-2125-owner-amendments.tsv")
        successors += survey.read_table(directory / "reading_accountability/alignment-2206-2213-owner-amendments.tsv")
        successors += survey.read_table(directory / "reading_accountability/alignment-2254-2261-owner-amendments.tsv")
        for receipt in receipts:
            owner = next(r for r in (scopes if receipt["owner"] == "reading_scopes.tsv"
                                     else survey.read_table(directory / receipt["owner"]))
                         if r.get("scope_id", r.get("row_id")) == receipt["identity"])
            expected = receipt["new_value"]
            for successor in successors:
                if all(successor[field] == receipt[field] for field in ("owner", "identity", "field")):
                    self.assertEqual(successor["old_value"], expected)
                    expected = successor["new_value"]
            self.assertEqual(owner[receipt["field"]], expected)
        self.assertEqual(evidence["alignment-heart-fulk-norse"]["asserted_stage"], "proto_norse")
        self.assertEqual(evidence["alignment-heart-fulk-gothic"]["cell"], "Gothic neuter nominative singular")
        self.assertEqual(evidence["alignment-heart-fulk-gothic"]["form_kind"], "attestation")
        for row in ("2066", "2069"):
            self.assertFalse(any(r["row_id"] == row and r["source_key"] == "Fulk2018" for r in reviews))

    def test_heart_tongue_quantity_and_gender_axes_are_not_collapsed(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"] if p["row_id"] == "2065"}
        for n in (1, 3, 5):
            self.assertEqual(positions[f"rt-complete-2065-{n:03d}"]["relation_to_row"], "comparandum")
        self.assertEqual(positions["rt-complete-2065-002"]["stage_interpretation"], "northwest_germanic")
        self.assertEqual(positions["alignment-heart-fulk-norse"]["stage_interpretation"], "proto_norse")
        self.assertEqual(positions["alignment-heart-fulk-gothic"]["stage_interpretation"], "other")
        self.assertIn("bimoric", survey.analytical.feature_values(positions["rt-complete-2065-002"])["quantity"])
        self.assertIn("ancestral", survey.analytical.feature_values(positions["alignment-heart-fulk-gothic"])["quantity"])
        self.assertIn("feminine", survey.analytical.feature_values(positions["orel-core-2065-1"])["cell"])
        self.assertIn("neuter", survey.analytical.feature_values(positions["kroonen-core-2065-1"])["cell"])

    def test_heaven_expected_locative_remodeled_dative_and_actual_stem(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"] if p["row_id"] == "2068"}
        loc = positions["kroonen-core-2068-9"]
        dat = positions["kroonen-core-2068-6"]
        self.assertEqual((loc["analytical_form"], dat["analytical_form"]), ("*meni", "*hemeni"))
        self.assertIn("locative", survey.analytical.feature_values(loc)["cell"])
        self.assertIn("dative", survey.analytical.feature_values(dat)["cell"])
        self.assertEqual(loc["attribution_status"], "conditional")
        self.assertEqual(positions["kroonen-core-2068-3"]["attribution_status"], "endorsed")
        self.assertEqual(positions["rt-complete-2068-010"]["relation_to_row"], "same_etymon_citation")
        self.assertEqual(positions["rt-complete-2068-010"]["stage_interpretation"], "unspecified")
        for n in (4, 5, 6, 7, 8, 9, 11):
            self.assertEqual(positions[f"rt-complete-2068-{n:03d}"]["relation_to_row"], "comparandum")
        self.assertEqual(positions["alignment-heaven-pgmc-footnote"]["stage_interpretation"], "pgmc")
        self.assertEqual(positions["alignment-heaven-continental-footnote"]["stage_interpretation"], "pwgmc")
        self.assertEqual(positions["rt-complete-2068-002"]["stage_interpretation"], "other")
        selected = next(r for r in corpus if r["row_id"] == "2068")
        self.assertEqual((selected["protoform"], selected["input_stage"]), ("*xébun", "nsgmc"))
        evidence = {f["evidence_id"]: f for f in forms}
        self.assertEqual(evidence["alignment-heaven-northern-body"]["diplomatic_form"], "*hebun")
        self.assertEqual(evidence["rt-complete-2068-002"]["asserted_stage"], "northern_wgmc")
        self.assertEqual(evidence["alignment-heaven-dat-remodel-repeat"]["diplomatic_form"], "*hemeni")
        self.assertEqual(evidence["alignment-heaven-pie-loc"]["asserted_stage"], "pie")

    def test_hazel_heal_heath_and_hedge_keep_distinct_lexical_units(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {(p["row_id"], p["evidence_id"]): p for p in tables["analyses"]
                     if p["comparison_unit"] == "source_citation"}
        for eid in ("orel-core-2062-2", "orel-core-2062-3"):
            self.assertEqual(positions["2062", eid]["relation_to_row"], "comparandum")
            self.assertEqual(positions["2062", eid]["stage_interpretation"], "unspecified")
        for n in (1, 2, 3):
            self.assertEqual(positions["2064", f"kroonen-core-2064-{n}"]["relation_to_row"], "same_family")
        self.assertEqual(positions["2064", "ringe-complete-heal"]["stage_interpretation"], "unspecified")
        self.assertEqual(survey.analytical.feature_values(positions["2067", "kroonen-core-2067-2"])["gender"], "masculine/neuter")
        self.assertNotIn("gender", survey.analytical.feature_values(positions["2067", "kroonen-core-2067-3"]))
        self.assertEqual(positions["2069", "kroonen-core-2069-1"]["relation_to_row"], "same_family")
        self.assertEqual(survey.analytical.feature_values(positions["2069", "kroonen-core-2069-2"])["gender"], "feminine")
        self.assertEqual(positions["2069", "orel-core-2069-2"]["relation_to_row"], "comparandum")

    def test_sixteenth_tranche_identities_receipts_and_bounded_causes(self):
        import hashlib
        corpus, _, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        members = [p for p in tables["analyses"] if 2054 <= int(p["row_id"]) <= 2061]
        self.assertEqual((len(members), len({p["evidence_id"] for p in members})), (175, 170))
        for row, inherited in zip(map(str, range(2054, 2062)), (14, 11, 2, 10, 32, 7, 13, 27)):
            positions = [p for p in members if p["row_id"] == row]
            retained = [p for p in positions if not p["evidence_id"].startswith("alignment-")]
            self.assertEqual(len(retained), inherited)
            case = next(c for c in tables["comparisons"] if c["comparison_id"] == "core-" + row)
            self.assertEqual((case["alignment_status"], case["explanation_status"]),
                             ("bounded_limit", "unestablished"))
            self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in positions})
            self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in positions})
            self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                for p in positions))
        directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"
        receipts = survey.read_table(directory / "alignment-2054-2061-occurrences.tsv")
        self.assertEqual(len(receipts), 41)
        amendments = survey.read_table(directory / "alignment-2054-2061-amendments.tsv")
        self.assertEqual(len(amendments), 13)
        evidence = {f["evidence_id"]: f for f in forms}
        for receipt in receipts:
            record = evidence[receipt["evidence_id"]]
            text = (survey.ROOT / record["basis"]).read_text()
            if receipt["holding_sheet"]:
                sheet = int(receipt["holding_sheet"])
                marker = (rf"### PAGE {sheet}\s*\n" if receipt["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
                paragraph = [p.strip() for p in re.split(r"\n\s*\n", block)
                             if p.strip()][int(receipt["paragraph"]) - 1]
            else:
                start = text.index(receipt["begin_anchor"])
                end = text.index(receipt["end_anchor"], start) + len(receipt["end_anchor"])
                paragraph = text[start:end]
            self.assertEqual(paragraph, receipt["paragraph_text"])
            self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), receipt["paragraph_sha256"])
            start, end = int(receipt["start_char"]), int(receipt["end_char"])
            self.assertEqual(paragraph[start:end], record["diplomatic_form"])
            self.assertEqual((record["printed_pages"], record["verification"]),
                             (receipt["printed_pages"], "text_checked"))
        for amendment in amendments:
            self.assertEqual(evidence[amendment["evidence_id"]][amendment["field"]], amendment["new_value"])
            self.assertTrue(amendment["source_basis"])
        owners = survey.read_table(directory / "alignment-2054-2061-consultation-amendments.tsv")
        self.assertEqual([(r["row_id"], r["source_key"], r["field"], r["old_value"], r["new_value"])
                          for r in owners], [("2061", "Fulk2018", "status", "discussion_only", "evidence_found")])
        self.assertEqual(len(reviews), 1452)

    def test_hand_handle_shared_base_and_harm_homonyms(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        shared = [p for p in tables["analyses"] if p["evidence_id"] == "kroonen-core-2054-1"]
        self.assertEqual({p["row_id"]: p["relation_to_row"] for p in shared},
                         {"2054": "same_etymon_citation", "2055": "same_family"})
        positions = {p["evidence_id"]: p for p in tables["analyses"]}
        for key in ("orel-core-2055-2", "orel-core-2055-3"):
            self.assertEqual(positions[key]["relation_to_row"], "same_family")
        self.assertEqual(positions["ringe-complete-hand-derived"]["stage_interpretation"], "pgmc")
        self.assertEqual(positions["rt-complete-2054-005"]["stage_interpretation"], "pgmc")
        self.assertEqual(positions["rt-complete-2054-002"]["stage_basis"], "unknown")
        self.assertIn("homonym I", survey.analytical.feature_values(positions["orel-core-2056-1"])["cell"])
        self.assertIn("another etymon", survey.analytical.feature_values(positions["rt-complete-2054-008"])["cell"])

    def test_harvest_nonexclusive_stems_and_unexplained_nordic_admission(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]}
        self.assertEqual(survey.analytical.feature_values(positions["orel-core-2057-3"])["stem_class"], "a-stem")
        self.assertEqual(positions["rt-complete-2057-001"]["stage_interpretation"], "pwgmc")
        self.assertEqual(positions["rt-complete-2057-005"]["attribution_status"], "rejected")
        case = next(c for c in tables["comparisons"] if c["comparison_id"] == "harvest-nordic-reflex-membership")
        self.assertEqual((case["comparability"], case["explanation_status"]),
                         ("insufficient_evidence", "unestablished"))
        reason = next(r for r in tables["rationales"] if r["rationale_id"] == "r-harvest-nordic-reflex-membership")
        self.assertEqual(reason["reason_target"], "descriptive_bridge")
        self.assertIn("does not discuss haustr", reason["statement"])

    def test_have_finite_cells_native_body_index_and_analogy(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]}
        evidence = {f["evidence_id"]: f for f in forms}
        self.assertEqual(evidence["fulk-complete-index-have-3sg-pgmc-list"]["diplomatic_form"], "xabā(j)iþ(i)")
        self.assertEqual(evidence["alignment-have-fulk-3sg-body"]["diplomatic_form"], "*xaba(j)iþ(i)")
        self.assertEqual(evidence["alignment-have-fulk-ingvaeonic-table"]["diplomatic_form"], "*xab-aip")
        self.assertEqual(evidence["fulk-complete-have-ingvaeonic-3sg"]["diplomatic_form"], "*xab-aiþ")
        self.assertEqual(evidence["alignment-have-rt-past-3sg"]["diplomatic_form"], "_heefde")
        self.assertEqual(positions["rt-complete-2058-011"]["relation_to_row"], "same_etymon_citation")
        self.assertIn("not infinitive", survey.analytical.feature_values(positions["rt-complete-2058-011"])["cell"])
        self.assertEqual(positions["rt-complete-2058-005"]["attribution_status"], "conditional")
        for n in ("004", "007"):
            self.assertEqual(positions["rt-complete-2058-" + n]["attribution_status"], "conditional")
        self.assertEqual(positions["rt-complete-2058-008"]["attribution_status"], "reported")
        self.assertIn("plausible", evidence["alignment-have-finite-and-analogy"]["argument"])
        self.assertEqual(next(r for r in corpus if r["row_id"] == "2058")["target"], "hæfeþ")
        directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"
        receipts = {r["evidence_id"]: r for r in survey.read_table(directory / "alignment-2054-2061-occurrences.tsv")}
        imperative = receipts["alignment-have-fulk-imp-2sg"]
        preceding = imperative["paragraph_text"][:int(imperative["start_char"])]
        self.assertTrue(preceding.endswith("Imp.\n2 sg.\nhabái\nhafi\n"))
        for prefix, labels in (("subj", ("1sg", "2sg", "3sg")), ("ind", ("1pl", "2pl", "3pl"))):
            selected = [receipts[f"alignment-have-fulk-{prefix}-{label}"] for label in labels]
            self.assertEqual(len({(r["paragraph_sha256"], r["start_char"]) for r in selected}), 3)
        self.assertIn("not newly certified",
                      survey.analytical.feature_values(positions["alignment-have-fulk-past-subj-2pl"])["cell"])

    def test_haw_conditional_cells_and_hawk_comparative_warrant(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]
                     if not p["analysis_id"].endswith("hawk-comparative-inheritance-warrant")}
        for n in (3, 4):
            self.assertEqual(positions[f"kroonen-core-2059-{n}"]["attribution_status"], "conditional")
        self.assertEqual(positions["rt-complete-2060-005"]["relation_to_row"], "comparandum")
        dative = positions["rt-complete-2060-008"]
        self.assertEqual(dative["stage_interpretation"], "northwest_germanic")
        self.assertIn("dative", survey.analytical.feature_values(dative)["cell"])
        case = next(c for c in tables["comparisons"] if c["comparison_id"] == "hawk-comparative-inheritance-warrant")
        self.assertEqual(case["explanation_status"], "analyst_inference")
        reason = next(r for r in tables["rationales"] if r["rationale_id"] == "r-hawk-comparative-inheritance-warrant")
        self.assertEqual((reason["reason_target"], reason["support_mode"]),
                         ("divergence_explanation", "analyst_inference"))
        self.assertIn("expressly too late", reason["statement"])
        self.assertIn("not a named rebuttal", reason["statement"])

    def test_hay_repeated_direct_oblique_dates_and_qualified_gemination(self):
        corpus, _, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]}
        evidence = {f["evidence_id"]: f for f in forms}
        rt = [p for p in tables["analyses"] if p["row_id"] == "2061"
              and p["evidence_id"].startswith("rt-complete-")]
        self.assertEqual(len(rt), 20)
        for n in ("002", "009", "019"):
            self.assertEqual(positions["rt-complete-2061-" + n]["stage_interpretation"], "pwgmc")
        for n in ("004", "011"):
            self.assertEqual(positions["rt-complete-2061-" + n]["stage_basis"], "unknown")
        self.assertEqual(evidence["rt-complete-2061-003"]["form_kind"], "stem")
        self.assertEqual(positions["rt-complete-2061-003"]["relation_to_row"], "same_etymon_other_cell")
        self.assertEqual(positions["orel-core-2061-2"]["attribution_status"], "reported")
        self.assertEqual(evidence["alignment-hay-fulk-stem"]["diplomatic_form"], "*hauj-")
        self.assertIn("seeming exception", evidence["alignment-hay-gemination-qualification"]["argument"])
        self.assertEqual(next(r for r in reviews if (r["row_id"], r["source_key"]) ==
                             ("2061", "Fulk2018"))["status"], "evidence_found")

    def test_fifteenth_tranche_individual_identities_and_bounded_causes(self):
        corpus, _, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        members = [p for p in tables["analyses"] if 2046 <= int(p["row_id"]) <= 2053]
        self.assertEqual((len(members), len({p["evidence_id"] for p in members})), (133, 129))
        for row, inherited in zip(map(str, range(2046, 2054)), (4, 3, 9, 44, 4, 3, 12, 2)):
            positions = [p for p in members if p["row_id"] == row]
            retained = [p for p in positions if not p["evidence_id"].startswith("alignment-")
                        and not p["analysis_id"].endswith("ground-nasal-paradigm-prehistory")]
            self.assertEqual(len(retained), inherited)
            case = next(c for c in tables["comparisons"] if c["comparison_id"] == "core-" + row)
            self.assertEqual((case["alignment_status"], case["explanation_status"]),
                             ("bounded_limit", "unestablished"))
            self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in positions})
            self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in positions})
            self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                for p in positions))
        self.assertEqual(len(reviews), 1452)

    def test_grave_verb_root_and_gripe_iterative_do_not_manufacture_opposition(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]}
        self.assertEqual(positions["ringe-complete-grave-root"]["comparison_unit"], "root_vocalism")
        self.assertEqual(positions["ringe-complete-grave-gothic"]["relation_to_row"], "comparandum")
        self.assertIn("not certain", survey.analytical.feature_values(
            positions["ringe-complete-grave-root"])["ablaut"])
        self.assertEqual(positions["ringe-complete-gripe"]["stage_interpretation"], "pgmc")
        self.assertEqual(positions["alignment-gripe-kroonen-iterative-3pl"]["analytical_form"], "*gribunanpi")
        for label in ("iterative-3sg", "iterative-3pl"):
            self.assertEqual(positions["alignment-gripe-kroonen-" + label]["attribution_status"], "conditional")
        evidence = {f["evidence_id"]: f for f in forms}
        self.assertIn("Neither explicitly refutes", evidence["alignment-gripe-iterative-backformation"]["argument"])

    def test_ground_original_paradigm_retains_nd_and_selected_cell_boundary(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]
                     if not p["analysis_id"].endswith("ground-nasal-paradigm-prehistory")}
        self.assertEqual(survey.analytical.feature_values(positions["kroonen-core-2048-2"])["segments"], "nd")
        for label, literal in (("nominative", "*grumfpuz"), ("genitive", "*grundauz")):
            p = positions["alignment-ground-kroonen-" + label]
            self.assertEqual((p["analytical_form"], p["attribution_status"], p["relation_to_row"]),
                             (literal, "conditional", "same_etymon_other_cell"))
        reason = next(r for r in tables["rationales"] if r["rationale_id"] == "r-ground-nasal-paradigm-prehistory")
        self.assertEqual((reason["reason_target"], reason["support_mode"]),
                         ("divergence_explanation", "source_explicit"))
        self.assertIn("not categorical rejection of nd", reason["statement"])
        evidence = {f["evidence_id"]: f for f in forms}
        self.assertEqual(evidence["alignment-ground-nasal-paradigm"]["printed_pages"], "xxxi-xxxii,192,321,426")

    def test_guest_ringe_and_fulk_full_cells_and_attestation_caveat(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]}
        evidence = {f["evidence_id"]: f for f in forms}
        for prefix, count in (("alignment-guest-ringe-", 11), ("alignment-guest-fulk-", 10)):
            self.assertEqual(sum(f["evidence_id"].startswith(prefix) for f in forms), count)
        self.assertEqual(positions["alignment-guest-ringe-voc-sg"]["analytical_form"], "gastī?")
        self.assertEqual(positions["alignment-guest-ringe-voc-sg"]["attribution_status"], "conditional")
        for prefix, labels in (("alignment-guest-ringe-", ("gen-sg", "nom-voc-pl")),
                               ("alignment-guest-ringe-", ("dat-sg", "inst-sg")),
                               ("alignment-guest-fulk-", ("nom-sg", "acc-sg")),
                               ("alignment-guest-fulk-", ("nom-pl", "acc-pl"))):
            first, second = [positions[prefix + label] for label in labels]
            self.assertEqual(first["analytical_form"], second["analytical_form"])
            self.assertNotEqual(survey.analytical.feature_values(first)["cell"],
                                survey.analytical.feature_values(second)["cell"])
        for label in ("nom-sg", "acc-sg", "gen-sg", "dat-sg", "nom-pl", "acc-pl", "gen-pl", "dat-pl"):
            eid = "alignment-guest-fulk-" + label
            self.assertEqual((evidence[eid]["form_kind"], positions[eid]["attribution_status"]),
                             ("word", "illustrative"))
            self.assertIn("not every full form is attested", evidence[eid]["argument"])
        self.assertEqual(evidence["alignment-guest-ringe-gen-pl"]["diplomatic_form"], "gastijǭ̄")

    def test_guest_rt_cells_dates_and_body_index_glyphs_are_independent(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]}
        self.assertEqual(sum(p["evidence_id"].startswith("rt-complete-2049-")
                             for p in tables["analyses"]), 37)
        cells = [survey.analytical.feature_values(positions[f"rt-complete-2049-{n:03d}"])["cell"]
                 for n in range(28, 37)]
        self.assertEqual(len(set(cells)), 9)
        for n, stage in ((7, "pgmc"), (8, "pwgmc"), (17, "oe"), (20, "pgmc"), (25, "oe"), (26, "oe")):
            self.assertEqual(positions[f"rt-complete-2049-{n:03d}"]["stage_interpretation"], stage)
        for n in (11, 12, 15, 16, 22, 23):
            self.assertEqual(positions[f"rt-complete-2049-{n:03d}"]["stage_interpretation"], "unspecified")
        self.assertEqual(positions["rt-complete-2049-034"]["attribution_status"], "conditional")
        for eid, literal in (("alignment-guest-fulk-mutation-body", "*zastiz"),
                             ("alignment-guest-fulk-acc-body", "*zastinz"),
                             ("fulk-complete-index-guest", "ʒastiz"),
                             ("fulk-complete-index-guest-acc", "ʒast-inz")):
            self.assertEqual((positions[eid]["analytical_form"], positions[eid]["stage_interpretation"]),
                             (literal, "unspecified"))

    def test_guest_genitive_named_pointer_is_not_silently_corrected(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        reason = next(r for r in tables["rationales"] if r["rationale_id"] == "r-guest-genitive-quantity-history")
        self.assertEqual((reason["reason_target"], reason["support_mode"]),
                         ("divergence_explanation", "source_explicit"))
        for phrase in ("Ringe2017:311", "304", "305", "312", "not a resolved guest ancestry"):
            self.assertIn(phrase, reason["statement"])
        self.assertIn("short OHG i does not tell against", reason["statement"])
        case = next(c for c in tables["comparisons"] if c["comparison_id"] == "core-2049")
        self.assertEqual(case["explanation_status"], "unestablished")

    def test_hail_uncertain_gender_and_hair_report_and_alternative(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]}
        evidence = {f["evidence_id"]: f for f in forms}
        self.assertIn("m.?", evidence["kroonen-core-2050-1"]["cell"])
        self.assertEqual(survey.analytical.feature_values(positions["kroonen-core-2050-1"])["gender"],
                         "masculine uncertain")
        self.assertEqual(evidence["alignment-hail-kroonen-hoarfrost"]["printed_pages"], "226")
        self.assertEqual(positions["alignment-hail-kroonen-hoarfrost"]["relation_to_row"], "same_family")
        self.assertEqual(positions["kroonen-core-2051-2"]["attribution_status"], "reported")
        self.assertEqual(positions["alignment-hair-kroonen-lengthened"]["attribution_status"], "conditional")
        self.assertEqual(positions["alignment-hair-kroonen-lengthened"]["analytical_form"], "*kēs-ró-")

    def test_hall_sal_etymon_and_hammer_selected_nominative_remain_separate(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]}
        for eid in ("ringe-complete-hall-a", "ringe-complete-hall-i"):
            self.assertEqual((positions[eid]["relation_to_row"], positions[eid]["stage_interpretation"]),
                             ("comparandum", "pgmc"))
        for n, stage in ((1, "northwest_germanic"), (2, "unspecified"),
                          (3, "northwest_germanic"), (4, "unspecified")):
            self.assertEqual(positions[f"rt-complete-2052-{n:03d}"]["stage_interpretation"], stage)
        self.assertEqual(positions["kroonen-core-2052-2"]["relation_to_row"], "same_family")
        for eid in ("kroonen-core-2053-1", "orel-core-2053-1"):
            self.assertIn("nominative", survey.analytical.feature_values(positions[eid])["cell"])
        evidence = {f["evidence_id"]: f for f in forms}
        self.assertEqual(evidence["alignment-hammer-orel-preform"]["form_kind"], "word")
        hammer = next(r for r in corpus if r["row_id"] == "2053")
        self.assertEqual((hammer["proto"], hammer["protoform"], hammer["target"]),
                         ("*xámaraz", "*xámaraz", "hamer"))

    def test_fifteenth_literal_and_exact_source_annotation_receipts(self):
        import hashlib
        _, _, forms, _ = survey.load()
        evidence = {f["evidence_id"]: f for f in forms}
        directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"
        receipts = survey.read_table(directory / "alignment-2046-2053-occurrences.tsv")
        self.assertEqual(len(receipts), 36)
        for receipt in receipts:
            record = evidence[receipt["evidence_id"]]
            text = (survey.ROOT / record["basis"]).read_text()
            if receipt["holding_sheet"]:
                sheet = int(receipt["holding_sheet"])
                marker = rf"=== page {sheet:03d} ===\s*\n"
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"=== page \d+ ===", block, maxsplit=1)[0]
                paragraph = [p.strip() for p in re.split(r"\n\s*\n", block)
                             if p.strip()][int(receipt["paragraph"]) - 1]
            else:
                start = text.index(receipt["begin_anchor"])
                end = text.index(receipt["end_anchor"], start) + len(receipt["end_anchor"])
                paragraph = text[start:end]
            self.assertEqual(paragraph, receipt["paragraph_text"])
            self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), receipt["paragraph_sha256"])
            start, end = int(receipt["start_char"]), int(receipt["end_char"])
            self.assertEqual(paragraph[start:end], record["diplomatic_form"])
            self.assertEqual((record["printed_pages"], record["verification"]),
                             (receipt["printed_pages"], "text_checked"))
            if receipt["evidence_id"] in {"alignment-guest-ringe-dat-sg", "alignment-guest-ringe-inst-sg"}:
                self.assertNotEqual(paragraph[end:end + 1], "?")
        for labels in (("gen-sg", "nom-voc-pl"), ("dat-sg", "inst-sg")):
            pair = [next(r for r in receipts if r["evidence_id"] == "alignment-guest-ringe-" + label)
                    for label in labels]
            self.assertNotEqual((pair[0]["paragraph_sha256"], pair[0]["start_char"]),
                                (pair[1]["paragraph_sha256"], pair[1]["start_char"]))
        amendments = survey.read_table(directory / "alignment-2046-2053-amendments.tsv")
        self.assertEqual(len(amendments), 15)
        self.assertEqual({field: sum(r["field"] == field for r in amendments)
                          for field in ("asserted_stage", "cell", "argument")},
                         {"asserted_stage": 9, "cell": 3, "argument": 2})
        self.assertEqual([(r["evidence_id"], r["field"], r["old_value"], r["new_value"])
                          for r in amendments if r["field"] == "form_kind"],
                         [("alignment-hammer-orel-preform", "form_kind", "stem", "word")])
        for amendment in amendments:
            self.assertEqual(evidence[amendment["evidence_id"]][amendment["field"]], amendment["new_value"])
            self.assertTrue(amendment["source_basis"])
            self.assertNotEqual(amendment["old_value"], amendment["new_value"])
        self.assertFalse((directory / "alignment-2046-2053-consultations.tsv").exists())

    def test_fourteenth_tranche_individual_identities_and_bounded_causes(self):
        corpus, _, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        members = [p for p in tables["analyses"] if 2038 <= int(p["row_id"]) <= 2045]
        self.assertEqual((len(members), len({p["evidence_id"] for p in members})), (180, 171))
        for row in map(str, range(2038, 2046)):
            case = next(c for c in tables["comparisons"] if c["comparison_id"] == "core-" + row)
            positions = [p for p in members if p["row_id"] == row]
            self.assertEqual((case["alignment_status"], case["explanation_status"]),
                             ("bounded_limit", "unestablished"))
            self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in positions})
            self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in positions})
            self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                for p in positions))
        self.assertEqual(len(reviews), 1452)

    def test_gift_shared_evidence_units_and_velar_control_do_not_collapse(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = [p for p in tables["analyses"] if p["row_id"] == "2040"
                     and p["evidence_id"] == "gift-orel-headword"]
        self.assertEqual({p["analysis_id"] for p in positions},
                         {"a-2040-gift-orel-headword", "a-2040-notation-diplomatic-sign",
                          "a-2040-notation-comparison-sign"})
        self.assertEqual([p["comparison_unit"] for p in positions].count("printed_representation"), 2)
        case = next(c for c in tables["comparisons"] if c["comparison_id"] == "notation-gift-velar")
        self.assertEqual(case["comparability"], "equivalent")
        self.assertEqual(set(survey.ids(case["analysis_ids"])),
                         {"a-2040-notation-diplomatic-sign", "a-2040-notation-comparison-sign"})

    def test_gift_genitive_quantity_is_direct_and_family_scoped(self):
        corpus, _, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        evidence = {f["evidence_id"]: f for f in forms}
        reason = next(r for r in tables["rationales"] if r["rationale_id"] == "r-gift-o-family-genitive-history")
        self.assertEqual((reason["reason_target"], reason["support_mode"]),
                         ("divergence_explanation", "source_explicit"))
        self.assertIn("not selected ġift", reason["statement"])
        for suffix, literal in (("trimoric-genitive", "*-ôz"), ("reported-bimoric", "*-ōz")):
            self.assertEqual(evidence["alignment-gift-fulk-" + suffix]["diplomatic_form"], literal)
        self.assertEqual(evidence["alignment-gift-fulk-reported-bimoric"]["quoted_author"],
                         "Ringe & Taylor2014 p59")
        review = next(r for r in reviews if (r["row_id"], r["source_key"]) == ("2040", "Fulk2018"))
        self.assertEqual(review["status"], "evidence_found")
        p = next(p for p in tables["analyses"] if p["evidence_id"] == "alignment-gift-fulk-giefu")
        self.assertEqual(p["relation_to_row"], "same_family")

    def test_gift_homographic_table_cells_and_explicit_dates_remain_distinct(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]
                     if p["row_id"] == "2040" and p["comparison_unit"] == "source_citation"}
        cells = [survey.analytical.feature_values(positions[f"rt-complete-2040-{n:03d}"])["cell"]
                 for n in range(33, 42)]
        self.assertEqual(len(set(cells)), 9)
        for n in (17, 18, 19, 25):
            self.assertEqual(positions[f"rt-complete-2040-{n:03d}"]["stage_interpretation"], "pgmc")
        for n in (30, 32):
            self.assertEqual(positions[f"rt-complete-2040-{n:03d}"]["stage_interpretation"], "unspecified")
        p = next(p for p in tables["analyses"] if p["row_id"] == "2040"
                 and p["evidence_id"] == "rt-complete-2040-024")
        self.assertEqual((p["comparison_unit"], p["relation_to_row"]), ("printed_representation", "process"))

    def test_give_formal_rejection_report_and_principal_parts_are_independent(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]
                     if p["row_id"] == "2041" and not p["analysis_id"].endswith("give-irish-cognate-admission")}
        self.assertEqual(positions["kroonen-core-2041-2"]["attribution_status"], "reported")
        reason = next(r for r in tables["rationales"] if r["rationale_id"] == "r-give-irish-cognate-admission")
        self.assertEqual(reason["support_mode"], "analyst_inference")
        self.assertIn("laryngeal", reason["statement"])
        for n in (6, 7):
            self.assertEqual(positions[f"rt-complete-2041-{n:03d}"]["stage_interpretation"], "pgmc")
        for n, literal in ((8, "*seban"), (9, "*geeb"), (10, "*gebun")):
            self.assertEqual((positions[f"rt-complete-2041-{n:03d}"]["analytical_form"],
                              positions[f"rt-complete-2041-{n:03d}"]["stage_interpretation"]),
                             (literal, "unspecified"))
        self.assertIn("second singular", survey.analytical.feature_values(positions["ringe-system-give-past"])["cell"])
        self.assertEqual(positions["alignment-give-ringe-participle"]["analytical_form"], "*gebanaz")

    def test_ghost_god_and_gold_do_not_manufacture_exclusive_accounts(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]
                     if not p["analysis_id"].endswith("gold-collective-accent")}
        self.assertEqual(positions["rt-complete-2039-003"]["stage_interpretation"], "pwgmc")
        self.assertIn("unattested", survey.analytical.feature_values(positions["orel-core-2039-3"])["cell"])
        evidence = {f["evidence_id"]: f for f in forms}
        self.assertIn("does not assert the opposite", evidence["alignment-ghost-kroonen-do-preform"]["argument"])
        self.assertEqual(positions["alignment-god-kroonen-revere-preform"]["attribution_status"], "conditional")
        self.assertIn("technically possible", evidence["alignment-god-qualified-origins"]["argument"])
        for n in (3, 4):
            p = positions[f"rt-complete-2043-{n:03d}"]
            self.assertEqual((p["comparison_unit"], p["relation_to_row"]), ("printed_representation", "process"))
        reason = next(r for r in tables["rationales"] if r["rationale_id"] == "r-gold-collective-accent")
        self.assertEqual(reason["support_mode"], "analyst_inference")
        self.assertIn("decisive archaic gold collective", reason["statement"])

    def test_goose_plural_and_grass_counterfactual_collective_and_native_cells(self):
        corpus, _, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]}
        plural = positions["alignment-goose-fulk-plural"]
        self.assertEqual((plural["analytical_form"], plural["stage_interpretation"], plural["relation_to_row"]),
                         ("*zansiz", "pgmc", "same_etymon_other_cell"))
        self.assertEqual(positions["alignment-goose-kroonen-genitive"]["attribution_status"], "conditional")
        self.assertEqual(positions["rt-complete-2045-005"]["stage_interpretation"], "pgmc")
        for label, literal, rel in (("collective-plural", "grasu", "same_etymon_other_cell"),
                                    ("metathesized", "gers", "selected_cell")):
            p = positions["alignment-grass-rt-" + label]
            self.assertEqual((p["analytical_form"], p["relation_to_row"]), (literal, rel))
        self.assertEqual(positions["alignment-grass-kroonen-counterfactual"]["attribution_status"], "illustrative")
        self.assertEqual(positions["rt-complete-2045-010"]["stage_interpretation"], "unspecified")
        self.assertEqual(next(r for r in reviews if (r["row_id"], r["source_key"]) ==
                              ("2044", "Fulk2018"))["status"], "evidence_found")

    def test_fourteenth_literal_annotation_and_consultation_receipts(self):
        import hashlib
        _, _, forms, _ = survey.load()
        evidence = {f["evidence_id"]: f for f in forms}
        directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"
        receipts = survey.read_table(directory / "alignment-2038-2045-occurrences.tsv")
        self.assertEqual(len(receipts), 23)
        for receipt in receipts:
            record = evidence[receipt["evidence_id"]]
            text = (survey.ROOT / record["basis"]).read_text()
            if receipt["holding_sheet"]:
                sheet = int(receipt["holding_sheet"])
                marker = (rf"### PAGE {sheet}\s*\n" if receipt["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
                paragraph = [p.strip() for p in re.split(r"\n\s*\n", block)
                             if p.strip()][int(receipt["paragraph"]) - 1]
            else:
                start = text.index(receipt["begin_anchor"])
                end = text.index(receipt["end_anchor"], start) + len(receipt["end_anchor"])
                paragraph = text[start:end]
            self.assertEqual(paragraph, receipt["paragraph_text"])
            self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), receipt["paragraph_sha256"])
            self.assertEqual(paragraph[int(receipt["start_char"]):int(receipt["end_char"])],
                             record["diplomatic_form"])
            self.assertEqual((record["printed_pages"], record["verification"]),
                             (receipt["printed_pages"], "text_checked"))
        amendments = survey.read_table(directory / "alignment-2038-2045-amendments.tsv")
        self.assertEqual(len(amendments), 15)
        for amendment in amendments:
            self.assertEqual(evidence[amendment["evidence_id"]][amendment["field"]], amendment["new_value"])
            self.assertTrue(amendment["source_basis"])
            self.assertNotEqual(amendment["old_value"], amendment["new_value"])
        owners = survey.read_table(directory / "alignment-2038-2045-consultations.tsv")
        self.assertEqual({(r["row_id"], r["old_value"], r["new_value"]) for r in owners},
                         {("2040", "discussion_only", "evidence_found"), ("2044", "discussion_only", "evidence_found")})

    def test_thirteenth_tranche_individual_decisions_and_independent_causes(self):
        corpus, _, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        members = [p for p in tables["analyses"] if 2030 <= int(p["row_id"]) <= 2037]
        self.assertEqual((len(members), len({p["evidence_id"] for p in members})), (131, 126))
        for row_id in map(str, range(2030, 2038)):
            case = next(c for c in tables["comparisons"] if c["comparison_id"] == "core-" + row_id)
            positions = [p for p in members if p["row_id"] == row_id]
            with self.subTest(row_id=row_id):
                self.assertEqual((case["alignment_status"], case["explanation_status"]),
                                 ("bounded_limit", "unestablished"))
                self.assertTrue(case["alignment_limits"])
                self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in positions})
                self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])),
                                 {p["evidence_id"] for p in positions})
                self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                    for p in positions))
        self.assertEqual(len(reviews), 1452)

    def test_fowl_comparanda_and_explicit_pwgmc_variant_do_not_collapse(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"] if p["row_id"] == "2030"}
        for number in (9, 10, 11, 12, 14, 15, 16):
            self.assertEqual(positions[f"rt-complete-2030-{number:03d}"]["relation_to_row"], "comparandum")
        self.assertEqual(positions["rt-complete-2030-007"]["stage_interpretation"], "pwgmc")
        self.assertEqual(positions["rt-complete-2030-014"]["analytical_form"], "*weeter-")
        self.assertEqual(positions["alignment-fowl-rt-genitive"]["relation_to_row"], "same_etymon_other_cell")
        self.assertEqual(positions["orel-core-2030-2"]["attribution_status"], "endorsed")

    def test_fox_tail_and_feminine_are_not_selected_noun_or_nordic_loan(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"] if p["row_id"] == "2031"}
        self.assertEqual(positions["orel-core-2031-2"]["relation_to_row"], "same_family")
        tail = positions["alignment-fox-kroonen-tail-preform"]
        self.assertEqual((tail["analytical_form"], tail["relation_to_row"]), ("*puk-sk-o-", "comparandum"))
        argument = next(f for f in forms if f["evidence_id"] == "alignment-fox-tail-and-loan-identity")["argument"]
        self.assertIn("Iranian loan", argument)
        self.assertIn("rather than state opposite loan directions", argument)

    def test_freeze_frost_shared_receipt_and_qualified_z_date_are_independent(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        shared = [p for p in tables["analyses"] if p["evidence_id"] == "alignment-freeze-frost-kroonen-to"]
        self.assertEqual({p["row_id"]: p["relation_to_row"] for p in shared},
                         {"2032": "same_family", "2035": "same_etymon_other_cell"})
        positions = {p["evidence_id"]: p for p in tables["analyses"] if p["row_id"] in {"2032", "2035"}}
        self.assertEqual(positions["alignment-freeze-fulk-native"]["analytical_form"], '*freusana"')
        self.assertEqual(positions["alignment-freeze-fulk-native"]["stage_interpretation"], "pgmc")
        self.assertEqual(positions["fulk-complete-index-freeze"]["stage_interpretation"], "unspecified")
        self.assertEqual(positions["ringe-complete-frost-family"]["stage_interpretation"], "unspecified")
        for label, literal in (("z", "*fruzan"), ("s", "*freusan")):
            self.assertEqual(positions[f"alignment-frost-orel-{label}-derivative"]["analytical_form"], literal)
        for number, cell in ((4, "present"), (5, "singular"), (6, "plural"), (7, "participle")):
            self.assertIn(cell, survey.analytical.feature_values(positions[f"rt-complete-2032-{number:03d}"])["cell"])

    def test_friend_direct_rebuttal_is_not_meter_or_whole_row_cause(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]
                     if p["row_id"] == "2033" and not p["analysis_id"].endswith("friend-pgmc-noun-lexicalization")}
        cases = {c["comparison_id"]: c for c in tables["comparisons"]}
        self.assertEqual(cases["friend-pgmc-noun-lexicalization"]["explanation_status"], "source_explicit")
        self.assertEqual(cases["core-2033"]["explanation_status"], "unestablished")
        reason = next(r for r in tables["rationales"] if r["rationale_id"] == "r-friend-pgmc-noun-lexicalization")
        self.assertEqual((reason["reason_target"], reason["support_mode"]),
                         ("divergence_explanation", "source_explicit"))
        self.assertIn("Ringe2017 p224", next(f for f in forms if
                      f["evidence_id"] == "alignment-friend-direct-noun-lexicalization-rebuttal")["argument"])
        self.assertEqual(positions["orel-core-2033-3"]["attribution_status"], "reported")
        self.assertEqual(positions["ringe-complete-friend-loving-image"]["stage_interpretation"], "pgmc")
        for eid in ("ringe-complete-friend-noun-image-228", "ringe-complete-friend-noun-image-315",
                    "fulk-complete-index-friend-stem", "alignment-friend-fulk-body-stem"):
            self.assertEqual(positions[eid]["stage_interpretation"], "unspecified")
        self.assertEqual((positions["rt-complete-2033-004"]["comparison_unit"],
                          positions["rt-complete-2033-004"]["relation_to_row"]),
                         ("printed_representation", "process"))
        self.assertEqual(positions["rt-complete-2033-005"]["stage_interpretation"], "oe")
        self.assertIn("double-macron", survey.analytical.feature_values(
                      positions["ringe-complete-friend-noun-image-228"])["quantity"])
        self.assertIn("single-macron", survey.analytical.feature_values(
                      positions["ringe-complete-friend-noun-image-315"])["quantity"])
        self.assertEqual(positions["alignment-friend-fulk-dative"]["analytical_form"], "friend")
        bridge = next(r for r in tables["rationales"] if r["rationale_id"] == "r-2033-meter-is-not-noun-date")
        self.assertEqual(bridge["reason_target"], "descriptive_bridge")

    def test_fright_formations_and_genitive_mapping_remain_bounded(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"] if p["row_id"] == "2034"}
        self.assertEqual(survey.analytical.feature_values(positions["orel-core-2034-1"])["suffix"], "īn")
        self.assertEqual(survey.analytical.feature_values(positions["kroonen-core-2034-1"])["suffix"], "ō")
        for eid in ("ringe-complete-fright-adjective", "alignment-fright-kroonen-verb",
                    "alignment-fright-ringe-verb"):
            self.assertEqual(positions[eid]["relation_to_row"], "same_family")
        self.assertEqual(positions["alignment-fright-orel-nominative"]["relation_to_row"], "same_etymon_other_cell")
        case = next(c for c in tables["comparisons"] if c["comparison_id"] == "fright-citation-formation")
        self.assertEqual((case["comparability"], case["explanation_status"]),
                         ("substantive_difference", "unestablished"))
        self.assertIn("genitive", case["alignment_limits"])

    def test_furrow_root_cells_celtic_date_and_compound_are_separate(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"] if p["row_id"] == "2036"}
        for number in (2, 11):
            self.assertEqual(positions[f"rt-complete-2036-{number:03d}"]["stage_interpretation"], "pre_germanic")
        self.assertEqual((positions["rt-complete-2036-003"]["stage_interpretation"],
                          positions["rt-complete-2036-003"]["relation_to_row"]), ("other", "comparandum"))
        self.assertEqual(positions["rt-complete-2036-004"]["stage_interpretation"], "unspecified")
        self.assertEqual(positions["rt-complete-2036-008"]["relation_to_row"], "compound_component")
        self.assertEqual(positions["rt-complete-2036-008"]["stage_interpretation"], "other")
        self.assertEqual(positions["ringe-complete-furrow"]["stage_interpretation"], "pgmc")
        self.assertEqual(positions["rt-complete-2036-013"]["stage_interpretation"], "pwgmc")
        self.assertEqual(positions["alignment-furrow-kroonen-oe-dative"]["analytical_form"], "fyrh")
        for label, literal in (("early", "furhum"), ("later", "furum")):
            p = positions[f"alignment-furrow-rt-{label}-dative-plural"]
            self.assertEqual((p["analytical_form"], p["stage_interpretation"], p["relation_to_row"]),
                             (literal, "oe", "same_etymon_other_cell"))
        self.assertIn("OE root-stem", survey.analytical.feature_values(positions["orel-core-2036-1"])["cell"])

    def test_gall_bile_skin_and_qualified_admission_are_not_exclusive(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"] if p["row_id"] == "2037"}
        evidence = {f["evidence_id"]: f for f in forms}
        self.assertIn("Nordic neuter bile", evidence["kroonen-core-2037-2"]["cell"])
        self.assertEqual(survey.analytical.feature_values(positions["kroonen-core-2037-2"])["gender"], "neuter")
        self.assertIn("not categorical exclusion", evidence["alignment-gall-color-and-latin-initial"]["argument"])
        reason = next(r for r in tables["rationales"] if r["rationale_id"] == "r-2037-bile-homonym-and-admission")
        self.assertEqual(reason["reason_target"], "position_support")
        self.assertNotIn("gall-latin", {c["comparison_id"] for c in tables["comparisons"]})

    def test_thirteenth_literal_receipts_and_exact_annotation_amendments(self):
        import hashlib
        _, _, forms, _ = survey.load()
        evidence = {f["evidence_id"]: f for f in forms}
        directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"
        receipts = survey.read_table(directory / "alignment-2030-2037-occurrences.tsv")
        self.assertEqual(len(receipts), 29)
        for receipt in receipts:
            with self.subTest(evidence_id=receipt["evidence_id"]):
                record = evidence[receipt["evidence_id"]]
                text = (survey.ROOT / record["basis"]).read_text()
                if receipt["holding_sheet"]:
                    sheet = int(receipt["holding_sheet"])
                    marker = (rf"### PAGE {sheet}\s*\n" if receipt["source_key"] == "RingeTaylor2014"
                              else rf"=== page {sheet:03d} ===\s*\n")
                    block = re.split(marker, text, maxsplit=1)[1]
                    block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
                    paragraph = [p.strip() for p in re.split(r"\n\s*\n", block)
                                 if p.strip()][int(receipt["paragraph"]) - 1]
                else:
                    start = text.index(receipt["begin_anchor"])
                    end = text.index(receipt["end_anchor"], start) + len(receipt["end_anchor"])
                    paragraph = text[start:end]
                self.assertEqual(paragraph, receipt["paragraph_text"])
                self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), receipt["paragraph_sha256"])
                start, end = int(receipt["start_char"]), int(receipt["end_char"])
                self.assertEqual(paragraph[start:end], record["diplomatic_form"])
                self.assertEqual(record["verification"], "text_checked")
                self.assertEqual(record["printed_pages"], receipt["printed_pages"])
                if receipt["evidence_id"] == "alignment-friend-fulk-dative":
                    self.assertIn("dat.\nfrijōnd bónda ", paragraph[start - 20:start])
        amendments = survey.read_table(directory / "alignment-2030-2037-amendments.tsv")
        self.assertEqual(len(amendments), 12)
        for amendment in amendments:
            self.assertEqual(evidence[amendment["evidence_id"]][amendment["field"]], amendment["new_value"])
            self.assertTrue(amendment["source_basis"])
            self.assertNotEqual(amendment["old_value"], amendment["new_value"])

    def test_eleventh_tranche_retains_individual_decisions_and_bounded_core_causes(self):
        corpus, _, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        members = [p for p in tables["analyses"] if 2014 <= int(p["row_id"]) <= 2021]
        self.assertEqual((len(members), len({p["evidence_id"] for p in members})), (105, 99))
        for row_id in map(str, range(2014, 2022)):
            case = next(c for c in tables["comparisons"] if c["comparison_id"] == "core-" + row_id)
            positions = [p for p in members if p["row_id"] == row_id]
            with self.subTest(row_id=row_id):
                self.assertEqual(case["alignment_status"], "bounded_limit")
                self.assertEqual(case["explanation_status"], "unestablished")
                self.assertTrue(case["alignment_limits"])
                self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in positions})
                self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in positions})
                self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                    for p in positions))
        self.assertEqual(len(reviews), 1452)

    def test_fish_plural_and_cluster_label_do_not_supply_a_singular(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"] if p["row_id"] == "2014"}
        evidence = {f["evidence_id"]: f for f in forms}
        label = positions["rt-complete-2014-001"]
        self.assertEqual((label["analytical_form"], label["comparison_unit"], label["relation_to_row"]),
                         ("*hs", "printed_representation", "process"))
        self.assertIn("not a fish word", evidence[label["evidence_id"]]["cell"])
        for plural in ("fiscas", "fixas"):
            p = positions["alignment-fish-rt-" + plural]
            self.assertEqual((p["relation_to_row"], p["stage_interpretation"]),
                             ("same_etymon_other_cell", "oe"))
        self.assertEqual(evidence["alignment-fish-ringe-precursor"]["diplomatic_form"], "*pisk-")
        self.assertEqual(evidence["alignment-fish-ringe-precursor"]["asserted_stage"], "post-PIE")
        self.assertEqual(positions["orel-core-2014-2"]["stage_interpretation"], "unspecified")
        self.assertIn("not an independently endorsed Orel cognate",
                      evidence["alignment-fish-orel-attribution"]["argument"])

    def test_fulk_damp_index_and_body_are_not_fist_reconstructions(self):
        corpus, _, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"] if p["row_id"] == "2015"}
        evidence = {f["evidence_id"]: f for f in forms}
        for eid, literal in (("fulk-complete-index-fist", "fuŋxtaz"),
                             ("fulk-complete-index-fist-nasal", "fūⁿxtaz")):
            with self.subTest(evidence_id=eid):
                self.assertEqual(evidence[eid]["diplomatic_form"], literal)
                self.assertEqual(positions[eid]["relation_to_row"], "comparandum")
                self.assertEqual(positions[eid]["stage_interpretation"], "unspecified")
                self.assertIn("damp", evidence[eid]["cell"])
                self.assertIn("not fist", evidence[eid]["cell"])
        body = positions["alignment-fist-fulk-damp-earlier"]
        self.assertEqual((body["analytical_form"], body["stage_interpretation"], body["relation_to_row"]),
                         ("*fuŋxtaz", "pgmc", "comparandum"))
        self.assertEqual(evidence["alignment-fist-fulk-damp-later-native"]["diplomatic_form"], '*fu"xtaz')
        self.assertEqual(evidence["alignment-fist-fulk-damp-oe"]["diplomatic_form"], "fūht")
        process = positions["fulk-complete-fist-nasal"]
        self.assertEqual((process["analytical_form"], process["relation_to_row"]), ("", "process"))
        review = next(r for r in reviews if (r["source_key"], r["row_id"]) == ("Fulk2018", "2015"))
        self.assertIn("former fist index match", review["assessment"])
        directory = survey.ROOT / survey.DIRECTORY
        manifest = next(r for r in survey.read_table(directory / "reading_accountability/fulk-applicability.tsv")
                        if r["row_id"] == "2015")
        self.assertEqual(manifest["screen_disposition"], "screened_topical_process_only")
        self.assertIn("Historical initial screen", manifest["limits"])
        target = next(r for r in survey.read_table(directory / "review_targets.tsv")
                      if (r["source_key"], r["row_id"]) == ("Fulk2018", "2015"))
        self.assertIn("Actual topical consultation", target["selection_basis"])

    def test_fist_shared_five_evidence_is_curated_per_row_without_glyph_restoration(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {(p["row_id"], p["evidence_id"]): p for p in tables["analyses"]}
        for row_id in ("2012", "2015"):
            for number in (2, 3):
                p = positions[row_id, f"orel-core-2012-{number}"]
                self.assertEqual(p["relation_to_row"], "same_family")
                self.assertEqual(p["status"], "reviewed")
        self.assertEqual(positions["2015", "rt-complete-2015-001"]["analytical_form"], "*fasti")
        self.assertEqual(positions["2015", "rt-complete-2015-003"]["analytical_form"], "*fasti")
        self.assertIn("not restored to ū", survey.analytical.feature_values(
            positions["2015", "rt-complete-2015-001"])["cell"])
        self.assertEqual(positions["2015", "rt-complete-2015-004"]["stage_interpretation"], "unspecified")
        self.assertEqual(survey.analytical.feature_values(
            positions["2015", "kroonen-core-2015-1"])["segments"], "nhst")
        self.assertEqual(survey.analytical.feature_values(
            positions["2015", "orel-core-2015-1"])["segments"], "nxwst")

    def test_flask_n_cells_and_reported_origin_are_not_flax(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"] if p["row_id"] in {"2016", "2017"}}
        evidence = {f["evidence_id"]: f for f in forms}
        self.assertEqual(evidence["rt-complete-2016-001"]["asserted_stage"], "northwest_germanic")
        self.assertEqual(positions["rt-complete-2016-001"]["stage_interpretation"], "northwest_germanic")
        self.assertEqual(positions["rt-complete-2016-003"]["relation_to_row"], "same_etymon_other_cell")
        self.assertEqual(positions["rt-complete-2016-004"]["stage_interpretation"], "unspecified")
        self.assertEqual(positions["orel-core-2016-2"]["attribution_status"], "conditional")
        self.assertEqual(positions["orel-core-2016-3"]["attribution_status"], "reported")
        self.assertEqual(positions["alignment-flask-rt-flaxe"]["row_id"], "2016")
        self.assertEqual(positions["rt-complete-2017-004"]["analytical_form"], "fleax")
        self.assertEqual(positions["rt-complete-2017-004"]["row_id"], "2017")
        self.assertIn("equally attractive", evidence["alignment-flax-kroonen-alternatives"]["argument"])
        self.assertIn("distinct entries", evidence["alignment-flax-kroonen-beat-family"]["argument"])

    def test_flea_formation_difference_does_not_inherit_an_explanation(self):
        corpus, _, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]
                     if p["row_id"] == "2018" and p["comparison_unit"] == "source_citation"}
        case = next(c for c in tables["comparisons"] if c["comparison_id"] == "flea-citation-formation")
        self.assertEqual((case["comparability"], case["explanation_status"]),
                         ("substantive_difference", "unestablished"))
        self.assertEqual(survey.analytical.feature_values(positions["kroonen-core-2018-1"])["stem_class"],
                         "ō-stem")
        self.assertNotIn("stem_class", survey.analytical.feature_values(positions["orel-core-2018-1"]))
        self.assertEqual({r["source_key"] for r in reviews if r["row_id"] == "2018"},
                         {"Orel2003", "Kroonen2013"})
        reason = next(r for r in tables["rationales"] if r["rationale_id"] == "r-flea-citation-formation")
        self.assertEqual(reason["reason_target"], "position_support")

    def test_flee_present_finite_cells_gothic_and_past_participle_remain_separate(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]
                     if p["row_id"] == "2019" and p["comparison_unit"] == "source_citation"}
        evidence = {f["evidence_id"]: f for f in forms}
        for number, stage in ((2, "pgmc"), (6, "pwgmc"), (9, "unspecified"), (12, "oe")):
            p = positions[f"rt-complete-2019-{number:03d}"]
            self.assertEqual(p["stage_interpretation"], stage)
            self.assertIn("indicative 3PL", survey.analytical.feature_values(p)["cell"])
        subjunctive = positions["rt-complete-2019-004"]
        self.assertEqual((subjunctive["analytical_form"], subjunctive["stage_interpretation"],
                          subjunctive["attribution_status"]), ("*pliuhai", "other", "conditional"))
        self.assertEqual(evidence["rt-complete-2019-002"]["asserted_stage"], "pgmc")
        self.assertEqual(evidence["alignment-flee-rt-participle"]["diplomatic_form"], "flogen")
        self.assertEqual(evidence["alignment-flee-rt-indicative-3pl"]["diplomatic_form"], "fléop")
        self.assertEqual(evidence["alignment-flee-rt-subjunctive-3sg"]["diplomatic_form"], "fléo")
        self.assertEqual(positions["alignment-flee-kroonen-fly-expected"]["relation_to_row"], "comparandum")
        self.assertEqual(positions["alignment-flee-kroonen-fly-expected"]["attribution_status"], "conditional")
        self.assertEqual(positions["alignment-flee-kroonen-flood-counterexample"]["relation_to_row"],
                         "comparandum")

    def test_flesh_reports_and_membership_restraint_are_not_endorsed_pgmc_alternatives(self):
        corpus, _, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"] if p["row_id"] == "2020"}
        self.assertEqual(positions["orel-core-2020-2"]["attribution_status"], "conditional")
        self.assertEqual(positions["orel-core-2020-3"]["attribution_status"], "reported")
        self.assertEqual(positions["orel-core-2020-3"]["analytical_form"], "*þlaiskiz")
        self.assertEqual(positions["orel-core-2020-1"]["stage_interpretation"], "unspecified")
        self.assertEqual(positions["rt-complete-2020-001"]["stage_interpretation"], "pwgmc")
        self.assertEqual(positions["rt-complete-2020-002"]["analytical_form"], "fl@sc")
        self.assertEqual(next(r for r in reviews if (r["source_key"], r["row_id"]) == ("Kroonen2013", "2020"))["status"],
                         "no_form_found")

    def test_flood_root_vowel_suffix_accent_and_family_are_independent(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"] if p["row_id"] == "2021"}
        accented = positions["fulk-complete-flood-accented-stem"]
        features = survey.analytical.feature_values(accented)
        self.assertEqual((accented["analytical_form"], accented["stage_interpretation"]), ("*flō-ðú-", "pgmc"))
        self.assertEqual(features["vocalism"], "ō")
        self.assertEqual(features["suffix"], "-ðú-")
        self.assertIn("suffix ú", features["stress"])
        self.assertEqual(positions["orel-core-2021-3"]["relation_to_row"], "same_etymon_other_cell")
        self.assertEqual(positions["orel-core-2021-4"]["relation_to_row"], "same_family")
        self.assertEqual(positions["ringe-complete-flood"]["stage_interpretation"], "unspecified")
        self.assertEqual(positions["alignment-flood-kroonen-preform"]["analytical_form"], "*plohз-tú-")

    def test_eleventh_tranche_literal_receipts_and_all_annotation_owners(self):
        import hashlib
        _, _, forms, reviews = survey.load()
        evidence = {f["evidence_id"]: f for f in forms}
        directory = survey.ROOT / survey.DIRECTORY
        receipts = survey.read_table(directory / "reading_accountability/alignment-2014-2021-occurrences.tsv")
        self.assertEqual(len(receipts), 26)
        for receipt in receipts:
            with self.subTest(evidence_id=receipt["evidence_id"]):
                record = evidence[receipt["evidence_id"]]
                text = (survey.ROOT / record["basis"]).read_text()
                if receipt["holding_sheet"]:
                    sheet = int(receipt["holding_sheet"])
                    marker = (rf"### PAGE {sheet}\s*\n" if receipt["source_key"] == "RingeTaylor2014"
                              else rf"=== page {sheet:03d} ===\s*\n")
                    block = re.split(marker, text, maxsplit=1)[1]
                    block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
                    paragraph = [p.strip() for p in re.split(r"\n\s*\n", block)
                                 if p.strip()][int(receipt["paragraph"]) - 1]
                else:
                    start = text.index(receipt["begin_anchor"])
                    end = text.index(receipt["end_anchor"], start) + len(receipt["end_anchor"])
                    paragraph = text[start:end]
                self.assertEqual(paragraph, receipt["paragraph_text"])
                self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), receipt["paragraph_sha256"])
                self.assertEqual(paragraph[int(receipt["start_char"]):int(receipt["end_char"])],
                                 record["diplomatic_form"])
                self.assertEqual(record["verification"], "text_checked")
                self.assertEqual(record["printed_pages"], receipt["printed_pages"])
        owners = {
            "Fulk2018/2015 applicability": next(r for r in survey.read_table(
                directory / "reading_accountability/fulk-applicability.tsv") if r["row_id"] == "2015"),
            "Fulk2018/2015 target": next(r for r in survey.read_table(directory / "review_targets.tsv")
                                      if (r["source_key"], r["row_id"]) == ("Fulk2018", "2015")),
            "Fulk2018/2015 consultation": next(r for r in reviews
                                             if (r["source_key"], r["row_id"]) == ("Fulk2018", "2015")),
        }
        amendments = survey.read_table(directory / "reading_accountability/alignment-2014-2021-amendments.tsv")
        self.assertEqual(len(amendments), 29)
        self.assertEqual(sum(r["evidence_id"] in evidence for r in amendments), 23)
        for amendment in amendments:
            record = owners.get(amendment["evidence_id"], evidence.get(amendment["evidence_id"]))
            self.assertEqual(record[amendment["field"]], amendment["new_value"])
            self.assertTrue(amendment["source_basis"])
            self.assertNotEqual(amendment["old_value"], amendment["new_value"])

    def test_tenth_tranche_retains_all_individual_decisions_and_scoped_causes(self):
        corpus, _, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        members = [p for p in tables["analyses"] if 2006 <= int(p["row_id"]) <= 2013]
        self.assertEqual((len(members), len({p["evidence_id"] for p in members})), (149, 143))
        for row_id in map(str, range(2006, 2014)):
            case = next(c for c in tables["comparisons"] if c["comparison_id"] == "core-" + row_id)
            positions = [p for p in members if p["row_id"] == row_id]
            with self.subTest(row_id=row_id):
                self.assertEqual(case["alignment_status"], "bounded_limit")
                self.assertEqual(case["explanation_status"], "unestablished")
                self.assertTrue(case["alignment_limits"])
                self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in positions})
                self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in positions})
                self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                    for p in positions))
        self.assertEqual(len(reviews), 1452)
        self.assertEqual(next(c for c in tables["comparisons"]
                             if c["comparison_id"] == "core-2008")["comparability"], "substantive_difference")

    def test_fee_same_strings_keep_distinct_cases_and_qualified_paradigm(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]}
        evidence = {f["evidence_id"]: f for f in forms}
        cells = []
        for number in (8, 9, 12):
            eid = f"rt-complete-2006-{number:03d}"
            p = positions[eid]
            self.assertEqual(evidence[eid]["diplomatic_form"], "fehu")
            self.assertEqual((p["stage_interpretation"], p["attribution_status"]), ("pwgmc", "conditional"))
            cells.append(survey.analytical.feature_values(p)["cell"])
        self.assertEqual(len(set(cells)), 3)
        self.assertEqual(evidence["rt-complete-2006-011"]["diplomatic_form"], "fehiwi, -6")
        self.assertEqual(positions["rt-complete-2006-002"]["stage_interpretation"], "pgmc")
        self.assertEqual(evidence["alignment-fee-ringe-instrumental"]["diplomatic_form"], "fehū")
        self.assertEqual(positions["alignment-fee-rt-genitive"]["relation_to_row"], "same_etymon_other_cell")
        self.assertIn("no n-stem inference",
                      survey.analytical.feature_values(positions["orel-core-2006-2"])["ending"])

    def test_fell_body_index_and_fern_gender_remain_independent(self):
        corpus, _, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]}
        self.assertEqual(positions["fulk-complete-index-fell-infix"]["stage_interpretation"], "unspecified")
        self.assertEqual(positions["alignment-fell-fulk-germanic-nasal"]["stage_interpretation"], "pgmc")
        self.assertEqual(positions["alignment-fell-fulk-pie-nasal"]["stage_interpretation"], "pie")
        self.assertEqual(positions["ringe-complete-fell"]["attribution_status"], "conditional")
        self.assertEqual(survey.analytical.feature_values(positions["kroonen-core-2008-1"])["gender"],
                         "masculine")
        self.assertEqual(survey.analytical.feature_values(positions["orel-core-2008-1"])["gender"],
                         "neuter")
        self.assertEqual({r["source_key"] for r in reviews if r["row_id"] == "2008"},
                         {"Orel2003", "Kroonen2013"})

    def test_field_overlap_clusters_and_gold_are_not_exclusive_ancestors(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]}
        evidence = {f["evidence_id"]: f for f in forms}
        for number, literal in ((1, "*Ip"), (2, "*Id")):
            p = positions[f"rt-complete-2009-{number:03d}"]
            self.assertEqual(p["comparison_unit"], "printed_representation")
            self.assertEqual(p["relation_to_row"], "process")
            self.assertEqual(evidence[p["evidence_id"]]["diplomatic_form"], literal)
            self.assertIn("not a field word", evidence[p["evidence_id"]]["cell"])
        for number in (3, 4):
            self.assertEqual(positions[f"rt-complete-2009-{number:03d}"]["relation_to_row"], "comparandum")
        self.assertEqual(survey.analytical.feature_values(positions["orel-core-2009-2"])["stem_class"],
                         "a-stem")
        case = next(c for c in tables["comparisons"] if c["comparison_id"] == "field-formation-pathway")
        self.assertEqual(case["explanation_status"], "analyst_inference")
        self.assertIn("not mutually exclusive", case["conclusion"])
        self.assertEqual(evidence["alignment-field-kroonen-preform"]["diplomatic_form"], "*pélth2-0-")
        self.assertIn("rejects a pan-PWGmc", evidence["alignment-field-rt-regional-law"]["argument"])

    def test_fight_body_glyph_membership_and_analogical_past_are_separate(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]}
        evidence = {f["evidence_id"]: f for f in forms}
        self.assertEqual(evidence["alignment-fight-fulk-body"]["diplomatic_form"], '*fextana"')
        self.assertEqual(evidence["fulk-complete-index-fight"]["diplomatic_form"], "fextanaⁿ")
        self.assertEqual(positions["fulk-complete-index-fight"]["stage_interpretation"], "unspecified")
        self.assertEqual(positions["ringe-system-fight-wg"]["stage_interpretation"], "pwgmc")
        self.assertEqual(positions["ringe-complete-fight-pgmc"]["stage_interpretation"], "pgmc")
        self.assertEqual(positions["orel-core-2010-2"]["attribution_status"], "reported")
        self.assertEqual(positions["alignment-fight-ringe-participle"]["relation_to_row"],
                         "same_etymon_other_cell")
        self.assertIn("extends CR-class zero-grade u analogically",
                      evidence["alignment-fight-ringe-analogy"]["argument"])
        self.assertEqual(survey.analytical.feature_values(positions["fulk-complete-index-fight"])["vocalism"],
                         "e")

    def test_find_infinitive_participle_stem_alternant_and_weak_past_do_not_merge(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]}
        for eid in ("find-orel-headword", "find-kroonen-stem",
                    "ringe-complete-find-selected-participle", "alignment-find-rt-weak-past"):
            self.assertEqual(positions[eid]["relation_to_row"], "same_etymon_other_cell")
        self.assertEqual(positions["find-orel-headword"]["stage_interpretation"], "unspecified")
        self.assertEqual(positions["rt-complete-2011-003"]["comparison_unit"], "segment_interpretation")
        self.assertIn("not a suffix", next(f for f in forms
                                           if f["evidence_id"] == "rt-complete-2011-003")["cell"])
        reason = next(r for r in tables["rationales"] if r["rationale_id"] == "r-2011-nasal-and-cell")
        self.assertEqual((reason["reason_target"], reason["conditioning_tags"]),
                         ("position_support", "coda_nasal"))

    def test_finger_numeral_formation_and_later_ending_loss_remain_separate(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"] if p["row_id"] == "2012"}
        for number in (2, 3):
            self.assertEqual(positions[f"orel-core-2012-{number}"]["relation_to_row"], "same_family")
        self.assertEqual(positions["rt-complete-2012-001"]["stage_interpretation"], "pgmc")
        self.assertEqual(positions["rt-complete-2012-002"]["stage_interpretation"], "pwgmc")
        self.assertEqual(positions["kroonen-core-2012-1"]["stage_interpretation"], "unspecified")
        self.assertIn("before Verner", next(f for f in forms
                      if f["evidence_id"] == "alignment-finger-kroonen-chronology")["argument"])

    def test_fire_rejected_preform_doubtful_dative_and_comparanda_are_not_inputs(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]}
        evidence = {f["evidence_id"]: f for f in forms}
        self.assertEqual(positions["kroonen-core-2013-9"]["attribution_status"], "rejected")
        self.assertEqual(positions["kroonen-core-2013-10"]["attribution_status"], "conditional")
        self.assertEqual(positions["rt-complete-2013-008"]["attribution_status"], "conditional")
        self.assertIn("doubtful", evidence["rt-complete-2013-008"]["argument"])
        for number in (1, 2, 3, 9, 11, 12, 13):
            self.assertEqual(positions[f"rt-complete-2013-{number:03d}"]["relation_to_row"], "comparandum")
        self.assertEqual(evidence["rt-complete-2013-007"]["diplomatic_form"], "*funin-?")
        self.assertEqual(evidence["alignment-fire-ringe-collective-preform"]["diplomatic_form"], "*ph2uōŕ")
        self.assertEqual(evidence["alignment-fire-ringe-post-pgmc-n"]["asserted_stage"], "post-PGmc")
        self.assertEqual(positions["alignment-fire-ringe-post-pgmc-n"]["attribution_status"], "conditional")
        self.assertEqual(positions["alignment-fire-rt-intermediate"]["attribution_status"], "conditional")
        self.assertEqual(evidence["alignment-fire-rt-oe"]["diplomatic_form"], "fyr")
        self.assertEqual(positions["fulk-complete-fire-oe-citation"]["relation_to_row"],
                         "same_etymon_other_cell")
        self.assertIn("root-stem", survey.analytical.feature_values(
            positions["fulk-complete-fire-heteroclisis"])["stem_class"])

    def test_tenth_tranche_literal_receipts_and_annotation_amendments(self):
        import hashlib
        _, _, forms, _ = survey.load()
        evidence = {f["evidence_id"]: f for f in forms}
        directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"
        receipts = survey.read_table(directory / "alignment-2006-2013-occurrences.tsv")
        self.assertEqual(len(receipts), 18)
        for receipt in receipts:
            with self.subTest(evidence_id=receipt["evidence_id"]):
                record = evidence[receipt["evidence_id"]]
                text = (survey.ROOT / record["basis"]).read_text()
                if receipt["holding_sheet"]:
                    sheet = int(receipt["holding_sheet"])
                    marker = (rf"### PAGE {sheet}\s*\n" if receipt["source_key"] == "RingeTaylor2014"
                              else rf"=== page {sheet:03d} ===\s*\n")
                    block = re.split(marker, text, maxsplit=1)[1]
                    block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
                    paragraph = [p.strip() for p in re.split(r"\n\s*\n", block)
                                 if p.strip()][int(receipt["paragraph"]) - 1]
                else:
                    start = text.index(receipt["begin_anchor"])
                    end = text.index(receipt["end_anchor"], start) + len(receipt["end_anchor"])
                    paragraph = text[start:end]
                self.assertEqual(paragraph, receipt["paragraph_text"])
                self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), receipt["paragraph_sha256"])
                self.assertEqual(paragraph[int(receipt["start_char"]):int(receipt["end_char"])],
                                 record["diplomatic_form"])
                self.assertEqual(record["verification"], "text_checked")
                self.assertEqual(record["printed_pages"], receipt["printed_pages"])
        amendments = survey.read_table(directory / "alignment-2006-2013-amendments.tsv")
        self.assertEqual(len(amendments), 17)
        for amendment in amendments:
            self.assertEqual(evidence[amendment["evidence_id"]][amendment["field"]], amendment["new_value"])
            self.assertTrue(amendment["source_basis"])
            self.assertNotEqual(amendment["old_value"], amendment["new_value"])

    def test_ninth_tranche_retains_all_members_and_bounded_whole_row_causes(self):
        corpus, _, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        members = [p for p in tables["analyses"]
                   if 1998 <= int(p["row_id"]) <= 2005]
        self.assertEqual((len(members), len({p["evidence_id"] for p in members})), (176, 172))
        for row_id in map(str, range(1998, 2006)):
            case = next(c for c in tables["comparisons"] if c["comparison_id"] == "core-" + row_id)
            positions = [p for p in members if p["row_id"] == row_id]
            with self.subTest(row_id=row_id):
                self.assertEqual(case["alignment_status"], "bounded_limit")
                self.assertEqual(case["explanation_status"], "unestablished")
                self.assertTrue(case["alignment_limits"])
                self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in positions})
                self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in positions})
                self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                    for p in positions))
        self.assertEqual(len(reviews), 1452)
        self.assertEqual(next(c for c in tables["comparisons"]
                             if c["comparison_id"] == "core-2004")["comparability"], "different_units")

    def test_drive_intensive_is_not_causative_and_finite_cells_are_not_infinitives(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]
                     if p["row_id"] == "1998" and p["comparison_unit"] != "lexical_identity"}
        derived = positions["ringe-complete-drive-causative"]
        self.assertEqual(derived["stage_interpretation"], "unspecified")
        self.assertEqual(derived["relation_to_row"], "same_family")
        self.assertIn("intensive/iterative", survey.analytical.feature_values(derived)["cell"])
        evidence = {f["evidence_id"]: f for f in forms}
        self.assertEqual(evidence["ringe-complete-drive-causative"]["cell"], "intensive/iterative infinitive")
        self.assertIn("intensive/iterative", evidence["ringe-complete-drive"]["argument"])
        self.assertEqual(positions["ringe-complete-drive"]["stage_interpretation"], "pgmc")
        for eid in ("alignment-drive-rt-2sg", "alignment-drive-rt-3sg"):
            self.assertEqual(positions[eid]["relation_to_row"], "same_etymon_other_cell")
            self.assertEqual(positions[eid]["stage_interpretation"], "oe")
        self.assertIn("not offer", survey.analytical.feature_values(positions["rt-complete-1998-012"])["cell"])

    def test_earth_coordinated_stage_does_not_date_dictionary_or_selected_accusative(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]}
        self.assertEqual(positions["rt-complete-1999-004"]["stage_interpretation"], "pwgmc")
        self.assertEqual(positions["kroonen-core-1999-1"]["stage_interpretation"], "unspecified")
        self.assertEqual(positions["ringe-complete-earth-material"]["relation_to_row"], "same_family")
        self.assertEqual(positions["alignment-earth-fulk-accusative"]["relation_to_row"], "same_etymon_other_cell")
        self.assertIn("galgu", next(f for f in forms
                                   if f["evidence_id"] == "alignment-earth-fulk-accusative")["argument"])

    def test_eat_long_preterite_and_eel_awl_do_not_become_selected_present_ancestors(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]}
        past = positions["alignment-eat-fulk-preterite"]
        self.assertEqual((past["stage_interpretation"], past["relation_to_row"]),
                         ("pgmc", "same_etymon_other_cell"))
        self.assertEqual(survey.analytical.feature_values(positions["fulk-complete-eat-infinitive"])["quantity"],
                         "short")
        self.assertIn("not feed/grow", survey.analytical.feature_values(positions["kroonen-core-2001-1"])["cell"])
        eel = next(f for f in forms if f["evidence_id"] == "alignment-eel-kroonen-awl-crossreferences")
        self.assertEqual(eel["form_kind"], "process")
        self.assertEqual(eel["printed_pages"], "19,116-117")
        self.assertIn("problematic", eel["argument"])

    def test_fall_gemination_explanation_is_inferred_not_direct_rebuttal(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        case = next(c for c in tables["comparisons"] if c["comparison_id"] == "fall-segmentation-gemination")
        self.assertEqual(case["explanation_status"], "analyst_inference")
        self.assertIn("not evidence that Orel explicitly denies", case["conclusion"])
        positions = {p["evidence_id"]: p for p in tables["analyses"]}
        self.assertEqual(positions["rt-complete-2002-005"]["relation_to_row"], "comparandum")
        self.assertEqual(positions["rt-complete-2002-005"]["stage_interpretation"], "unspecified")
        self.assertEqual(positions["rt-complete-2002-005"]["comparison_unit"], "printed_representation")
        self.assertIn("metalinguistic", survey.analytical.feature_values(positions["rt-complete-2002-005"])["cell"])
        evidence = {f["evidence_id"]: f for f in forms}
        self.assertEqual(evidence["rt-complete-2002-005"]["form_kind"], "attestation")
        self.assertEqual(evidence["alignment-fall-kroonen-nasal-preform"]["diplomatic_form"], "*pehзl-né-")
        self.assertEqual(evidence["alignment-fall-fulk-preterite"]["diplomatic_form"], "feol(1)")

    def test_fare_expected_cells_gothic_and_metalinguistic_forms_remain_separate(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]}
        for number in range(1, 7):
            self.assertEqual(positions[f"rt-complete-2003-{number:03d}"]["attribution_status"], "conditional")
        for number in (24, 25, 26):
            p = positions[f"rt-complete-2003-{number:03d}"]
            self.assertEqual((p["relation_to_row"], p["stage_interpretation"]), ("comparandum", "other"))
            self.assertIn("Gothic", survey.analytical.feature_values(p)["cell"])
        self.assertEqual(positions["orel-core-2003-2"]["attribution_status"], "reported")
        self.assertEqual(positions["rt-complete-2003-008"]["relation_to_row"], "process")
        self.assertEqual(positions["rt-complete-2003-008"]["comparison_unit"], "printed_representation")
        self.assertEqual(positions["rt-complete-2003-034"]["relation_to_row"], "comparandum")
        self.assertIn("groan", survey.analytical.feature_values(positions["rt-complete-2003-034"])["cell"])
        self.assertEqual(positions["rt-complete-2003-043"]["attribution_status"], "conditional")

    def test_fasting_and_calf_suffixes_do_not_quote_fastening_or_father_cells(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]}
        fast = positions["ringe-complete-fast"]
        self.assertEqual((fast["relation_to_row"], fast["stage_interpretation"]), ("same_family", "pgmc"))
        self.assertIn("stative", survey.analytical.feature_values(fast)["stem_class"])
        self.assertEqual(positions["rt-complete-2004-005"]["relation_to_row"], "selected_cell")
        self.assertEqual(positions["rt-complete-2004-003"]["attribution_status"], "conditional")
        self.assertIn("uncertainty independent", survey.analytical.feature_values(positions["rt-complete-2004-003"])["cell"])
        for number in range(9, 13):
            p = positions[f"rt-complete-2005-{number:03d}"]
            self.assertEqual(p["relation_to_row"], "comparandum")
            self.assertIn("calf", survey.analytical.feature_values(p)["cell"])
        self.assertEqual(positions["rt-complete-2005-011"]["attribution_status"], "rejected")
        self.assertEqual(positions["rt-complete-2005-012"]["attribution_status"], "rejected")
        self.assertIn("GEN.SG", survey.analytical.feature_values(positions["alignment-father-fulk-anglian-genitive"])["cell"])
        self.assertEqual(positions["alignment-father-rt-donor"]["stage_interpretation"], "oe")
        self.assertIn("mechanism unexplained", next(f for f in forms
                        if f["evidence_id"] == "alignment-father-rt-donor")["argument"])

    def test_ninth_tranche_literal_receipts_and_annotation_amendments(self):
        import hashlib
        _, _, forms, _ = survey.load()
        evidence = {f["evidence_id"]: f for f in forms}
        directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"
        receipts = survey.read_table(directory / "alignment-1998-2005-occurrences.tsv")
        self.assertEqual(len(receipts), 23)
        for receipt in receipts:
            with self.subTest(evidence_id=receipt["evidence_id"]):
                record = evidence[receipt["evidence_id"]]
                text = (survey.ROOT / record["basis"]).read_text()
                sheet = int(receipt["holding_sheet"])
                marker = (rf"### PAGE {sheet}\s*\n" if receipt["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
                paragraph = [p.strip() for p in re.split(r"\n\s*\n", block)
                             if p.strip()][int(receipt["paragraph"]) - 1]
                self.assertEqual(paragraph, receipt["paragraph_text"])
                self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), receipt["paragraph_sha256"])
                self.assertEqual(paragraph[int(receipt["start_char"]):int(receipt["end_char"])],
                                 record["diplomatic_form"])
                self.assertEqual(record["verification"], "text_checked")
                self.assertEqual(record["printed_pages"], receipt["printed_pages"])
        amendments = survey.read_table(directory / "alignment-1998-2005-amendments.tsv")
        self.assertEqual(len(amendments), 20)
        for amendment in amendments:
            self.assertEqual(evidence[amendment["evidence_id"]][amendment["field"]], amendment["new_value"])
            self.assertTrue(amendment["source_basis"])
            self.assertNotEqual(amendment["old_value"], amendment["new_value"])

    def test_eighth_tranche_has_all_individual_positions_and_bounded_core_causes(self):
        corpus, _, forms, reviews = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        members = [p for p in tables["analyses"]
                   if p["row_id"] in set(map(str, range(1990, 1998)))]
        self.assertEqual((len(members), len({p["evidence_id"] for p in members})),
                         (138, 133))
        for row_id in map(str, range(1990, 1998)):
            case = next(c for c in tables["comparisons"]
                        if c["comparison_id"] == "core-" + row_id)
            positions = [p for p in members if p["row_id"] == row_id]
            with self.subTest(row_id=row_id):
                self.assertEqual(case["alignment_status"], "bounded_limit")
                self.assertEqual(case["explanation_status"], "unestablished")
                self.assertTrue(case["alignment_limits"])
                self.assertEqual(set(survey.ids(case["analysis_ids"])),
                                 {p["analysis_id"] for p in positions})
                self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])),
                                 {p["evidence_id"] for p in positions})
                self.assertTrue(all(p["status"] == "reviewed"
                                    and p["attribution_status"] != "unclear" for p in positions))
        self.assertEqual(len(reviews), 1452)

    def test_do_direct_rebuttal_is_later_present_history_not_pgmc_root_verdict(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        case = next(c for c in tables["comparisons"]
                    if c["comparison_id"] == "do-present-metrical-history")
        reason = next(r for r in tables["rationales"]
                      if r["rationale_id"] == "r-do-direct-metrical-rebuttal")
        self.assertEqual((case["comparability"], case["explanation_status"]),
                         ("substantive_difference", "source_explicit"))
        self.assertEqual((reason["reason_target"], reason["support_mode"]),
                         ("divergence_explanation", "source_explicit"))
        self.assertIn("metrical", reason["statement"])
        self.assertIn("not a resolved PGmc root", case["conclusion"])
        positions = {p["evidence_id"]: p for p in tables["analyses"]
                     if p["row_id"] == "1991" and p["comparison_unit"] != "process"}
        self.assertEqual(positions["alignment-do-fulk-thematic-2sg"]["stage_interpretation"], "other")
        self.assertEqual(positions["alignment-do-fulk-thematic-2sg"]["attribution_status"], "conditional")
        self.assertEqual(positions["alignment-do-fulk-past-du"]["stage_interpretation"], "unspecified")
        evidence = {f["evidence_id"]: f for f in forms}
        self.assertEqual(evidence["alignment-do-fulk-thematic-2sg"]["asserted_stage"], "pre-OE")
        self.assertEqual(evidence["alignment-do-fulk-explicit-infinitive"]["diplomatic_form"],
                         '*dō-ana"')
        self.assertEqual(evidence["fulk-complete-index-do-infinitive"]["diplomatic_form"], "dō-anaⁿ")

    def test_do_edition_cells_homonyms_and_rejected_proposals_are_separate(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]
                     if p["row_id"] == "1991"}
        evidence = {f["evidence_id"]: f for f in forms}
        table = positions["rt-complete-1991-001"]
        self.assertEqual((table["stage_interpretation"], table["attribution_status"]),
                         ("pwgmc", "endorsed"))
        self.assertIn("subjunctive3PL", survey.analytical.feature_values(table)["cell"])
        self.assertEqual(evidence["rt-complete-1991-001"]["form_kind"], "attestation")
        self.assertIn("Original extractor", evidence["rt-complete-1991-001"]["argument"])
        self.assertEqual(positions["rt-complete-1991-015"]["relation_to_row"], "comparandum")
        self.assertIn("DEEM", survey.analytical.feature_values(positions["rt-complete-1991-015"])["cell"])
        for number in (14, 20, 21, 42, 43, 44):
            self.assertEqual(positions[f"rt-complete-1991-{number:03d}"]["attribution_status"], "rejected")
        for number in (29, 30):
            p = positions[f"rt-complete-1991-{number:03d}"]
            self.assertEqual(p["attribution_status"], "reported")
            self.assertIn("not 2017", survey.analytical.feature_values(p)["cell"])
        self.assertEqual(positions["rt-complete-1991-028"]["attribution_status"], "endorsed")
        self.assertEqual(positions["alignment-do-ringe-done-preferred"]["analytical_form"], "*dēnaz")
        self.assertEqual(positions["alignment-do-ringe-segmented"]["analytical_form"], "*dō- ną?")
        self.assertEqual(positions["alignment-do-ringe-present-participle-rival"]["analytical_form"], "*dōnþ-??")
        self.assertEqual(positions["alignment-do-ringe-done-less-likely"]["attribution_status"], "conditional")
        self.assertNotEqual(survey.analytical.feature_values(positions["rt-complete-1991-036"])["cell"],
                            survey.analytical.feature_values(positions["rt-complete-1991-038"])["cell"])

    def test_dream_roots_and_reported_g_rival_are_not_one_notational_difference(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]
                     if p["row_id"] == "1995"}
        case = next(c for c in tables["comparisons"] if c["comparison_id"] == "dream-root-derivation")
        self.assertEqual(case["explanation_status"], "analyst_inference")
        for eid in ("orel-core-1995-3", "orel-core-1995-4"):
            self.assertEqual(positions[eid]["attribution_status"], "reported")
        self.assertEqual(positions["orel-core-1995-2"]["attribution_status"], "endorsed")
        self.assertEqual(positions["alignment-dream-kroonen-verb"]["analytical_form"], "*dreugan-")
        self.assertIn("not specified", survey.analytical.feature_values(
            positions["alignment-dream-kroonen-verb"])["cell"])
        self.assertNotIn("notation", survey.ids(case["type_tags"]))

    def test_drink_family_keeps_selected_noun_finite_cells_and_cluster_labels_separate(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {(p["row_id"], p["evidence_id"]): p for p in tables["analyses"]}
        self.assertEqual(positions["1996", "kroonen-core-1997-1"]["relation_to_row"], "same_family")
        self.assertEqual(positions["1997", "kroonen-core-1997-1"]["relation_to_row"], "same_etymon_citation")
        causal = positions["1996", "ringe-complete-drench-causative"]
        self.assertEqual((causal["stage_interpretation"], causal["relation_to_row"]), ("pgmc", "same_family"))
        self.assertIn("causative infinitive", survey.analytical.feature_values(causal)["cell"])
        self.assertEqual(positions["1997", "orel-core-1997-2"]["attribution_status"], "conditional")
        self.assertEqual(positions["1997", "rt-complete-1997-001"]["relation_to_row"], "process")
        self.assertEqual(positions["1997", "rt-complete-1997-008"]["relation_to_row"], "comparandum")
        self.assertIn("feolan", survey.analytical.feature_values(
            positions["1997", "rt-complete-1997-008"])["cell"])
        self.assertEqual(positions["1997", "rt-complete-1997-011"]["relation_to_row"], "selected_cell")
        self.assertEqual(positions["1997", "alignment-drink-rt-3sg"]["analytical_form"], "drincb")
        self.assertEqual(positions["1997", "alignment-drink-ringe-past-plural"]["stage_interpretation"], "pgmc")
        case = next(c for c in tables["comparisons"] if c["comparison_id"] == "core-1996")
        self.assertIn("attestation", case["alignment_limits"])

    def test_dill_door_dough_and_research_only_dove_keep_qualifications(self):
        corpus, _, forms, _ = survey.load()
        tables = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {p["evidence_id"]: p for p in tables["analyses"]}
        for eid in ("dill-kroonen-original-nominative", "dill-kroonen-original-genitive",
                    "dill-kroonen-rounded-i-stem", "dill-kroonen-rounded-ja-stem"):
            self.assertEqual(positions[eid]["attribution_status"], "conditional")
        self.assertIn("ACC.SG", survey.analytical.feature_values(positions["alignment-dill-fulk-accusative"])["cell"])
        self.assertEqual(positions["alignment-door-kroonen-i-stem"]["attribution_status"], "conditional")
        self.assertEqual(positions["alignment-door-kroonen-o-stem"]["attribution_status"], "endorsed")
        self.assertEqual(positions["rt-complete-1992-002"]["relation_to_row"], "same_family")
        self.assertNotEqual(survey.analytical.feature_values(positions["kroonen-core-1993-1"])["gender"],
                            survey.analytical.feature_values(positions["orel-core-1993-1"])["gender"])
        dove = next(r for r in corpus if r["row_id"] == "1994")
        self.assertEqual((dove["runnable"], dove["target"]), ("0", "-"))
        case = next(c for c in tables["comparisons"] if c["comparison_id"] == "core-1994")
        self.assertIn("onomatopoeia", case["alignment_limits"])
        self.assertIn("pelican", survey.analytical.feature_values(positions["orel-core-1994-1"])["cell"])

    def test_eighth_tranche_primary_occurrences_and_source_amendments(self):
        import hashlib
        _, _, forms, _ = survey.load()
        evidence = {f["evidence_id"]: f for f in forms}
        directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"
        receipts = survey.read_table(directory / "alignment-1990-1997-occurrences.tsv")
        self.assertEqual(len(receipts), 27)
        for receipt in receipts:
            with self.subTest(evidence_id=receipt["evidence_id"]):
                record = evidence[receipt["evidence_id"]]
                text = (survey.ROOT / record["basis"]).read_text()
                if receipt["holding_sheet"]:
                    sheet = int(receipt["holding_sheet"])
                    marker = (rf"### PAGE {sheet}\s*\n" if receipt["source_key"] == "RingeTaylor2014"
                              else rf"=== page {sheet:03d} ===\s*\n")
                    block = re.split(marker, text, maxsplit=1)[1]
                    block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
                    paragraph = [p.strip() for p in re.split(r"\n\s*\n", block)
                                 if p.strip()][int(receipt["paragraph"]) - 1]
                else:
                    start = text.index(receipt["begin_anchor"])
                    end = text.index(receipt["end_anchor"], start) + len(receipt["end_anchor"])
                    paragraph = text[start:end]
                self.assertEqual(paragraph, receipt["paragraph_text"])
                self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), receipt["paragraph_sha256"])
                self.assertEqual(paragraph[int(receipt["start_char"]):int(receipt["end_char"])],
                                 record["diplomatic_form"])
                self.assertEqual(record["printed_pages"], receipt["printed_pages"])
                self.assertEqual(record["verification"], "text_checked")
        amendments = survey.read_table(directory / "alignment-1990-1997-amendments.tsv")
        self.assertEqual(len(amendments), 5)
        for amendment in amendments:
            self.assertEqual(evidence[amendment["evidence_id"]][amendment["field"]], amendment["new_value"])
            self.assertNotIn(amendment["field"], {"diplomatic_form", "comparison_form", "form_kind", "verification"})

    def test_family_and_conditional_belief_forms_do_not_become_selected_verbs(self):
        corpus, _, forms, _ = survey.load()
        analytical = survey.load_analysis(survey.ROOT, corpus, forms)
        positions = {row["evidence_id"]: row for row in analytical["analyses"]
                     if row["row_id"] == "1944"}
        for key in ("kroonen-core-1944-1", "kroonen-core-1944-2",
                    "kroonen-core-1944-3", "kroonen-core-1944-4",
                    "kroonen-core-1944-5"):
            self.assertEqual(positions[key]["relation_to_row"], "same_family")
        self.assertEqual(positions["kroonen-core-1944-3"]["attribution_status"], "conditional")
        self.assertEqual(positions["orel-core-1944-01"]["analytical_form"], "*laubjanan")
        self.assertEqual(positions["orel-core-1944-01"]["attribution_status"], "endorsed")

    def test_both_selected_input_annotation_does_not_substitute_a_masculine_cell(self):
        corpus, _, forms, _ = survey.load()
        both = next(row for row in corpus if row["row_id"] == "1958")
        self.assertEqual((both["proto"], both["protoform"], both["target"]),
                         ("*bō", "*bō", "bū"))
        formation = next(form for form in forms if form["evidence_id"] == "orel-core-1958-02")
        self.assertEqual((formation["diplomatic_form"], formation["printed_pages"]),
                         ("*bō-jenō", "52"))
        self.assertIn("selected neuter *bō", formation["argument"])
        self.assertNotIn("selected *báiðai", formation["argument"])

    def test_ringe_extraction_preserves_surface_underlying_and_other_cells(self):
        _, _, forms, reviews = survey.load()
        evidence = {form["evidence_id"]: form for form in forms}
        self.assertEqual(evidence["ringe-system-sit"]["diplomatic_form"], "*sitjaną")
        self.assertEqual(evidence["ringe-system-sit-root"]["diplomatic_form"], "*set-")
        self.assertEqual(evidence["ringe-system-bind-underlying"]["diplomatic_form"], "*/bend-/")
        self.assertEqual(evidence["ringe-system-bind-1"]["diplomatic_form"], "*bindaną")
        self.assertIn("possibility", evidence["ringe-system-bind-1"]["argument"])
        self.assertEqual(evidence["ringe-system-fight-wg"]["asserted_stage"], "pwgmc")
        self.assertEqual(evidence["ringe-system-fight-wg"]["diplomatic_form"], "*fehtan")
        self.assertEqual(evidence["ringe-system-sup"]["confidence"], "medium")
        self.assertIn("Perhaps", evidence["ringe-system-sup"]["argument"])
        self.assertEqual(evidence["ringe-system-wool-nom"]["diplomatic_form"], "*wullō")
        self.assertEqual(evidence["ringe-system-wool-acc"]["diplomatic_form"], "*wullǭ")
        self.assertEqual(evidence["ringe-system-do-past-pl"]["row_ids"], "1991")
        self.assertEqual(evidence["ringe-system-deed"]["row_ids"], "1987")
        self.assertEqual(evidence["ringe-system-bid-ask"]["row_ids"], "1948")
        self.assertEqual(evidence["ringe-system-learn-no"]["row_ids"], "2095;2313;2314")
        sit = next(r for r in reviews if r["row_id"] == "2193" and r["source_key"] == "Ringe2017")
        self.assertEqual(sit["status"], "evidence_found")
        self.assertIn("raising-ringe-high-front", sit["evidence_ids"])
        self.assertIn("ringe-system-sit", sit["evidence_ids"])
        self.assertIn("no whole-word PGmc sit", sit["assessment"])
        batch = [form for form in forms if form["evidence_id"].startswith("ringe-system-")]
        self.assertEqual(len(batch), 49)
        self.assertTrue(all(not set(survey.ids(form["row_ids"])) &
                            {"1947", "2122", "2161", "2292", "2293"} for form in batch))


class CoreCompletionTests(unittest.TestCase):
    def setUp(self):
        self.corpus = [{"row_id": "1"}, {"row_id": "2"}]
        self.sources = [{
            "source_key": key, "role": "reconstruction",
            "edition_status": "verified", "conventions_status": "verified",
            "consultation_mode": "core_dictionary",
        } for key in survey.CORE_SOURCES]
        self.reviews = [{
            "row_id": row["row_id"], "source_key": source["source_key"],
            "status": status,
        } for source in self.sources
          for row, status in zip(self.corpus, ("evidence_found", "no_form_found"))]

    def test_complete_dispositions_do_not_require_all_positive_evidence(self):
        survey.require_core_complete(self.corpus, self.sources, self.reviews)
        self.reviews[0]["status"] = "verification_gap"
        self.reviews[1]["status"] = "discussion_only"
        survey.require_core_complete(self.corpus, self.sources, self.reviews)

    def test_missing_review_identifies_the_actual_source_and_row(self):
        self.reviews.pop()
        with self.assertRaisesRegex(survey.SurveyError, "Kroonen2013/2"):
            survey.require_core_complete(self.corpus, self.sources, self.reviews)

    def test_deleted_or_excluded_core_source_cannot_make_completion_vacuous(self):
        self.sources[-1]["role"] = "excluded"
        with self.assertRaisesRegex(survey.SurveyError, "missing included.*Kroonen2013"):
            survey.require_core_complete(self.corpus, self.sources, self.reviews)

    def test_unreviewed_core_method_prevents_completion(self):
        self.sources[0]["conventions_status"] = "unreviewed"
        with self.assertRaisesRegex(survey.SurveyError, "conventions remain unreviewed"):
            survey.require_core_complete(self.corpus, self.sources, self.reviews)


class LiveSurveyTests(unittest.TestCase):
    def test_complete_population_includes_seven_nonrunnable_rows(self):
        corpus, sources, forms, reviews = survey.load()
        self.assertEqual(len(corpus), 406)
        self.assertEqual({row["row_id"] for row in corpus if row["runnable"] == "0"},
                         {"1935", "1947", "1948", "1994", "2156", "2218", "2342"})
        self.assertEqual(sum(row["stage_basis"] == "explicit_sidecar" for row in corpus), 97)
        self.assertFalse(survey.incomplete(
            sources, survey.coverage_rows(corpus, sources, reviews)))
        ledger = survey.ledger_text(
            corpus, sources, forms, survey.coverage_rows(corpus, sources, reviews))
        self.assertTrue(ledger.endswith("\n"))
        self.assertFalse(ledger.endswith("\n\n"))

    def test_cud_folios_stage_and_morphology_are_not_harmonized(self):
        _, _, forms, _ = survey.load()
        evidence = {row["evidence_id"]: row for row in forms}
        self.assertEqual(evidence["cud-kroonen-stem"]["printed_pages"], "315")
        self.assertEqual(evidence["cud-orel-formation"]["printed_pages"], "227")
        self.assertEqual(evidence["cud-orel-formation"]["diplomatic_form"], "*kweđwō(n)")
        self.assertEqual(evidence["cud-ringe-taylor-wgmc"]["printed_pages"], "323")
        self.assertEqual(evidence["cud-ringe-taylor-wgmc"]["asserted_stage"], "PWGmc")
        self.assertEqual(evidence["cud-clark-hall-variants"]["printed_pages"], "69")

    def test_correct_kluge_edition_is_the_active_searchable_holding(self):
        _, sources, _, _ = survey.load()
        source = next(row for row in sources if row["source_key"] == "KlugeSeebold2011")
        self.assertIn("kluge_seebold_2011_25th.txt", source["holding_paths"])
        self.assertNotIn("kluge_seebold_etymologisches_woerterbuch.txt",
                         source["holding_paths"])

    def test_older_kluge_and_appended_review_are_separate_unreviewed_sources(self):
        corpus, sources, _, reviews = survey.load()
        by_key = {row["source_key"]: row for row in sources}
        older = by_key["KlugeSeebold2002"]
        self.assertEqual(older["role"], "reconstruction")
        self.assertEqual(older["holding_paths"],
                         "docs/references/kluge_seebold_etymologisches_woerterbuch.txt")
        self.assertIn("No matching older original", older["notes"])
        review = by_key["Kuiper1991"]
        self.assertEqual(review["role"], "context")
        self.assertIn("sheets998-1013", review["notes"])
        self.assertIn("not Mayrhofer", by_key["Mayrhofer1992"]["notes"])
        checks = survey.coverage_rows(corpus, sources, reviews)
        for key in ("KlugeSeebold2002", "Kuiper1991"):
            selected = [row for row in checks if row["source_key"] == key]
            self.assertEqual(selected, [])
            self.assertEqual(by_key[key]["consultation_mode"], "opportunistic")
            self.assertEqual(by_key[key]["conventions_status"], "unreviewed")

    def test_catalogue_limits_are_not_full_source_or_convention_certificates(self):
        _, sources, _, _ = survey.load()
        by_key = {row["source_key"]: row for row in sources}
        for key in ("Pokorny1959", "Stiles1985", "Ringe1984", "NeriRingeReview"):
            self.assertEqual(by_key[key]["edition_status"], "verification_gap")
            self.assertEqual(by_key[key]["conventions_status"], "unreviewed")
        self.assertIn("688 nonempty", by_key["Pokorny1959"]["notes"])
        self.assertIn("152-155 are missing", by_key["Ringe1984"]["notes"])
        self.assertIn("Venue/year are not established", by_key["NeriRingeReview"]["notes"])
        howell = by_key["HowellSalmons1988"]
        self.assertEqual(howell["edition_status"], "verified")
        self.assertIn("1997", howell["notes"])
        self.assertIn("byte-identical", howell["notes"])
        self.assertEqual(howell["conventions_status"], "unreviewed")

    def test_source_policy_preserves_catalogue_without_cartesian_obligations(self):
        _, sources, _, _ = survey.load()
        readme = (survey.ROOT / survey.DIRECTORY / "README.md").read_text(
            encoding="utf-8")
        self.assertIn("sources.tsv", readme)
        self.assertIn("consultation mode", readme)
        self.assertIn("review_targets.tsv", readme)
        self.assertIn("Cartesian workload is obsolete", readme)
        # Bounded source additions do not create Cartesian obligations.
        self.assertEqual(len(sources), 108)
        self.assertEqual(len({row["source_key"] for row in sources}), 108)
        self.assertEqual(sum(row["role"] != "excluded" for row in sources), 99)
        self.assertTrue(all(row["consultation_mode"] and row["payoff"] for row in sources))
        self.assertEqual(
            {row["source_key"] for row in sources if row["consultation_mode"] == "core_dictionary"},
            set(survey.CORE_SOURCES))

    def test_orel_opening_preserves_adder_alternatives_and_explicit_wgmc_bier(self):
        _, _, forms, _ = survey.load()
        evidence = {row["evidence_id"]: row for row in forms}
        for suffix, form in (("01", "*nēđrōn"), ("02", "*nađrōn"),
                             ("03", "*nađraz")):
            record = evidence[f"orel-core-1933-{suffix}"]
            self.assertEqual(record["printed_pages"], "286")
            self.assertEqual(record["diplomatic_form"], form)
            self.assertEqual(record["comparison_form"], form)
            self.assertEqual(record["verification"], "page_image_checked")
        bier = evidence["orel-core-1949-01"]
        self.assertEqual(bier["diplomatic_form"], "*bērō")
        self.assertEqual(bier["asserted_stage"], "WGmc")
        self.assertIn("'wave'", bier["notes"])
        self.assertNotEqual(bier["diplomatic_form"],
                            evidence["orel-core-1949-02"]["diplomatic_form"])

    def test_orel_bid_bow_and_book_links_do_not_collapse_senses_or_cells(self):
        _, _, forms, reviews = survey.load()
        evidence = {row["evidence_id"]: row for row in forms}
        for row_id, form in (
            ("1947", "*beuđanan"), ("1948", "*biđjanan"),
            ("1961", "*bauʒjanan"), ("1962", "*bauʒaz"), ("1963", "*buʒōn"),
        ):
            record = evidence[f"orel-core-{row_id}-01"]
            self.assertIn(row_id, survey.ids(record["row_ids"]))
            self.assertEqual(record["diplomatic_form"], form)
            self.assertTrue(any(
                review["row_id"] == row_id
                and record["evidence_id"] in survey.ids(review["evidence_ids"])
                for review in reviews))
        self.assertEqual(evidence["orel-core-1948-02"]["diplomatic_form"], "*bīđanan")
        shared = evidence["orel-core-1942-04"]
        self.assertEqual(set(survey.ids(shared["row_ids"])), {"1942", "1955"})
        self.assertIn("OE 'book'", shared["notes"])
        self.assertIn("'beech'", shared["argument"])
        self.assertEqual(evidence["orel-core-1942-02"]["row_ids"], "1942")

    def test_completed_kroonen_reviews_cover_the_exact_population(self):
        corpus, sources, forms, reviews = survey.load()
        selected = [row for row in reviews if row["source_key"] == "Kroonen2013"]
        self.assertEqual(len(selected), len(corpus))
        self.assertEqual({row["row_id"] for row in selected},
                         {row["row_id"] for row in corpus})
        by_row = {row["row_id"]: row for row in selected}
        for row_id in ("1996", "2148", "2271", "2302", "2327"):
            self.assertEqual(by_row[row_id]["status"], "evidence_found")
        for row_id in ("2217", "2218", "2250"):
            self.assertEqual(by_row[row_id]["status"], "no_form_found")
            self.assertTrue(by_row[row_id]["search_basis"])
            self.assertTrue(by_row[row_id]["assessment"])
        self.assertFalse(survey.incomplete(
            sources, survey.coverage_rows(corpus, sources, reviews)))

    def test_kroonen_family_components_do_not_invent_selected_inflections(self):
        _, _, forms, reviews = survey.load()
        evidence = {row["evidence_id"]: row for row in forms}
        for key, form in (
            ("kroonen-core-1996-1", "*drankjan-"),
            ("kroonen-core-1996-2", "*drunki-"),
            ("kroonen-core-2271-1", "*warza-"),
            ("kroonen-core-2327-1", "*wunda-"),
            ("kroonen-core-2327-2", "*wundō-"),
        ):
            self.assertEqual(evidence[key]["diplomatic_form"], form)
            self.assertEqual(evidence[key]["form_kind"], "stem")
        for row_id in ("2148", "2302", "2327"):
            review = next(row for row in reviews
                          if row["source_key"] == "Kroonen2013"
                          and row["row_id"] == row_id)
            quoted = [evidence[key]["diplomatic_form"]
                      for key in survey.ids(review["evidence_ids"])]
            self.assertTrue(quoted)
            self.assertFalse(any(form in quoted for form in (
                "*regnabugan-", "*wiraldu-", "*wúndōdē")))
        self.assertIn("component", evidence["kroonen-core-2302-1"]["argument"])

    def test_kroonen_adder_folios_and_syllabic_laryngeal_are_diplomatic(self):
        _, _, forms, _ = survey.load()
        evidence = {row["evidence_id"]: row for row in forms}
        for key, form, page in (
            ("kroonen-core-1933-1", "*nēdrōn-", "386"),
            ("kroonen-core-1933-2", "*nēdra-", "386"),
            ("kroonen-core-1933-3", "*nadra-", "381"),
            ("kroonen-core-1933-4", "*nh̥₁tr-ó-", "381"),
        ):
            record = evidence[key]
            self.assertEqual(record["diplomatic_form"], form)
            self.assertEqual(record["comparison_form"], form)
            self.assertEqual(record["printed_pages"], page)
            self.assertEqual(record["verification"], "page_image_checked")
        self.assertEqual(evidence["kroonen-core-1933-2"]["asserted_stage"],
                         "germanic_reconstruction_date_unspecified")

    def test_kroonen_quantity_plural_cells_and_later_stage_stay_separate(self):
        _, _, forms, _ = survey.load()
        evidence = {row["evidence_id"]: row for row in forms}
        hue = evidence["kroonen-core-2332-1"]
        self.assertEqual(hue["diplomatic_form"], "*hīwa-")
        self.assertEqual(hue["printed_pages"], "224")
        self.assertEqual(hue["asserted_stage"], "germanic_derivation_context")
        self.assertIn("Nordic", hue["cell"])
        liver = evidence["kroonen-core-2108-4"]
        self.assertEqual(liver["diplomatic_form"], "*leurini")
        self.assertEqual(liver["asserted_stage"], "proto_norse")
        self.assertIn("locative", liver["cell"])
        for key, form in (
            ("kroonen-core-2119-7", "*mannaniz"),
            ("kroonen-core-2119-8", "*manniz"),
        ):
            self.assertEqual(evidence[key]["diplomatic_form"], form)
            self.assertIn("plural", evidence[key]["cell"])
            self.assertNotIn("genitive", evidence[key]["cell"])

    def test_cercignani_forms_preserve_notation_cells_and_endings(self):
        _, _, forms, _ = survey.load()
        evidence = {row["evidence_id"]: row for row in forms}
        self.assertEqual(evidence["seven-cercignani-citation"]["diplomatic_form"],
                         "*/seƀun/")
        self.assertEqual(evidence["milk-cercignani-citation"]["diplomatic_form"],
                         "*/meluks/")
        for suffix, form in (("earlier", "*/melukez/"), ("later", "*/melukiz/")):
            record = evidence[f"milk-cercignani-genitive-{suffix}"]
            self.assertEqual(record["diplomatic_form"], form)
            self.assertEqual(record["asserted_stage"], "early_germanic_unspecified")
            self.assertIn("genitive singular", record["cell"])
        self.assertEqual(evidence["horn-cercignani-citation"]["comparison_form"],
                         "*hurnan")
        self.assertEqual(evidence["nest-cercignani-citation"]["comparison_form"],
                         "*nistaz")

    def test_homonymous_glosses_do_not_supply_false_whole_word_evidence(self):
        corpus, _, forms, reviews = survey.load()
        rows = {row["row_id"]: row for row in corpus}
        self.assertEqual(rows["2294"]["target"], "windan")
        self.assertEqual(rows["2119"]["target"], "mannes")
        for row_id in ("2294", "2119"):
            linked = [form for form in forms
                      if form["source_key"] == "Cercignani1980"
                      and row_id in survey.ids(form["row_ids"])]
            self.assertTrue(linked)
            self.assertTrue(all(form["form_kind"] == "process"
                                and not form["diplomatic_form"] for form in linked))
            review = next(row for row in reviews
                          if row["row_id"] == row_id
                          and row["source_key"] == "Cercignani1980")
            self.assertEqual(review["status"], "discussion_only")

    def test_sit_and_three_keep_source_vowels_quantity_and_citation_cells(self):
        corpus, _, forms, _ = survey.load()
        evidence = {row["evidence_id"]: row for row in forms}
        for key, form in (
            ("sit-orel-headword", "*setjanan"),
            ("sit-kroonen-stem", "*set(j)an-"),
            ("three-orel-headword", "*þrejez"),
            ("three-kroonen-nominative", "*þrīz"),
            ("three-ringe-pgmc", "*þrīz"),
        ):
            with self.subTest(key=key):
                self.assertEqual(evidence[key]["diplomatic_form"], form)
                self.assertEqual(evidence[key]["comparison_form"], form)
        self.assertEqual(evidence["sit-kroonen-stem"]["form_kind"], "stem")
        self.assertIn("s.v. *þri-", evidence["three-kroonen-nominative"]["locator"])
        self.assertIn("OE adds strong-adjective nominative plural ending", evidence["three-ringe-pgmc"]["cell"])
        rows = {row["row_id"]: row for row in corpus}
        self.assertEqual(rows["2193"]["protoform"], "*sétjaną")
        self.assertEqual(rows["2254"]["protoform"], "*θréjez")

    def test_method_and_dating_evidence_do_not_fabricate_whole_words(self):
        _, _, forms, _ = survey.load()
        evidence = {row["evidence_id"]: row for row in forms}
        for key in (
            "orel-e-i-convention", "kroonen-e-i-inventory",
            "raising-ringe-high-front", "raising-fulk-conditioners",
            "raising-ringe-taylor-oe-boundary",
        ):
            with self.subTest(key=key):
                self.assertEqual(evidence[key]["form_kind"], "process")
                self.assertEqual(evidence[key]["diplomatic_form"], "")
        self.assertEqual(evidence["orel-e-i-convention"]["printed_pages"], "xi-xiii")
        self.assertEqual(evidence["kroonen-e-i-inventory"]["printed_pages"], "xix")
        self.assertEqual(evidence["raising-ringe-high-front"]["asserted_stage"],
                         "pgmc_probable")

    def test_candidate_cohort_keeps_alternatives_glyphs_and_actual_folios(self):
        _, _, forms, _ = survey.load()
        evidence = {row["evidence_id"]: row for row in forms}
        self.assertEqual(evidence["dill-orel-headword"]["diplomatic_form"], "*đeljaz")
        self.assertEqual(evidence["hind-orel-headword"]["diplomatic_form"], "*xenđjō(n)")
        self.assertEqual(evidence["hind-kroonen-stem"]["printed_pages"], "226")
        self.assertEqual(evidence["light-orel-verb"]["printed_pages"], "243")
        for key, expected in (
            ("stilt-orel-e-form", "*steltjōn"),
            ("stilt-orel-a-form", "*staltjōn"),
            ("dill-kroonen-original-nominative", "*deliz"),
            ("dill-kroonen-original-genitive", "*duljaz"),
        ):
            self.assertEqual(evidence[key]["diplomatic_form"], expected)
        self.assertEqual(evidence["dill-kroonen-original-nominative"]["asserted_stage"],
                         "germanic_paradigm_date_unspecified")
        for author in ("orel", "kroonen"):
            self.assertEqual(evidence[f"will-{author}-verb"]["row_ids"], "2292")
            self.assertEqual(evidence[f"will-{author}-noun"]["row_ids"], "2293")
        self.assertEqual(evidence["smear-kroonen-verb-stem"]["form_kind"], "stem")
        self.assertEqual(evidence["smear-kroonen-verb-stem"]["diplomatic_form"],
                         "*smerwjan-")

    def test_luehr_article_is_not_omitted_or_merged_with_the_ewa_entry(self):
        _, sources, _, _ = survey.load()
        source = next(row for row in sources if row["source_key"] == "Luehr1993")
        self.assertEqual(source["role"], "reconstruction")
        self.assertIn("docs/references/luehr_article.pdf", source["holding_paths"])
        self.assertEqual(source["conventions_status"], "unreviewed")

    def test_nasal_controls_preserve_author_vowels_signs_and_cells(self):
        _, _, forms, reviews = survey.load()
        evidence = {row["evidence_id"]: row for row in forms}
        for key, row_id, form, page in (
            ("gift-orel-headword", "2040", "*ʒeftiz", "130"),
            ("give-orel-headword", "2041", "*ʒebanan", "130"),
            ("bind-orel-headword", "1950", "*benđanan", "41"),
            ("bind-kroonen-stem", "1950", "*bindan-", "64"),
            ("find-orel-headword", "2011", "*fenþanan", "99"),
            ("find-kroonen-stem", "2011", "*finþan-", "142"),
            ("spin-orel-headword", "2207", "*spennanan", "364"),
            ("spin-kroonen-stem", "2207", "*spinnan-", "467"),
            ("wind-orel-verb", "2294", "*wenđanan", "454"),
            ("wind-kroonen-verb-stem", "2294", "*windan-", "587"),
        ):
            with self.subTest(key=key):
                self.assertEqual(evidence[key]["row_ids"], row_id)
                self.assertEqual(evidence[key]["diplomatic_form"], form)
                self.assertEqual(evidence[key]["printed_pages"], page)
                self.assertTrue(any(key in survey.ids(review["evidence_ids"])
                                    and review["row_id"] == row_id
                                    for review in reviews))
        self.assertEqual(evidence["gift-orel-headword"]["comparison_form"], "*geftiz")
        self.assertIn("participle", evidence["find-kroonen-stem"]["cell"])
        self.assertEqual(evidence["wind-kroonen-verb-stem"]["form_kind"], "stem")
        self.assertIn("omit OE", evidence["wind-kroonen-verb-stem"]["notes"])

    def test_diagnostic_snapshot_covers_marked_high_front_and_nasal_leads(self):
        corpus, _, _, _ = survey.load()
        high_front = {
            row["row_id"] for row in corpus
            if any(re.search(r"[eé].*[iíīįj]", row[field])
                   for field in ("proto", "protoform"))
        }
        commentary = (survey.ROOT / survey.DIRECTORY / "commentary.md").read_text(
            encoding="utf-8")
        screen = commentary.split("## Whole-population diagnostic screen", 1)[1]
        screen = screen.split("\n## ", 1)[0]
        listed = set(re.findall(r"\| [a-z]+(\d+) \|", screen))
        self.assertEqual(high_front, listed)
        nasal = {
            row["row_id"] for row in corpus
            if any(re.search(r"[eé][mnŋ][^aāąáeéēiíīįoóōǫuúūųyǭâêîôû]", row[field])
                   for field in ("proto", "protoform"))
        }
        self.assertEqual(nasal, {"2075", "2208"})

    def test_wrong_edition_and_author_aliases_are_excluded_not_surveyed(self):
        _, sources, _, _ = survey.load()
        by_key = {row["source_key"]: row for row in sources}
        for old, actual in (
            ("Kaluza1906", "Kaluza1900"),
            ("Wright1925", "WrightWuelcker1884"),
            ("BrightCassidyRingler1971", "Bright1917"),
            ("Sweet1953", "Sweet1893"),
            ("BosworthToller1898", "Toller1921"),
        ):
            with self.subTest(old=old):
                self.assertEqual(by_key[old]["role"], "excluded")
                self.assertNotEqual(by_key[actual]["role"], "excluded")
                self.assertEqual(by_key[actual]["edition_status"], "verified")
                self.assertIn(actual, by_key[old]["notes"])

    def test_graph_declares_research_outputs_not_canonical_owners(self):
        import artifact_graph
        declared = artifact_graph.declared_outputs()["pgmc_reconstruction_survey"]
        self.assertEqual({path.name for path in declared}, set(survey.PROJECTION_FILES))
        self.assertFalse(any(path in artifact_graph.ARCHIVE_PATHS for path in declared))


class EighteenthAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.rows = set(map(str, range(2070, 2078)))
        cls.members = [p for p in cls.tables["analyses"] if p["row_id"] in cls.rows]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_all_inherited_identities_and_independent_core_causes(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (154, 147))
        inherited = [p for p in self.members if not p["evidence_id"].startswith("alignment-")]
        self.assertEqual(len(inherited), 102)
        for row in self.rows:
            case = self.cases["core-" + row]
            members = [p for p in self.members if p["row_id"] == row]
            with self.subTest(row=row):
                self.assertEqual((case["alignment_status"], case["explanation_status"]),
                                 ("bounded_limit", "unestablished"))
                self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
                self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])),
                                 {p["evidence_id"] for p in members})
                self.assertTrue(case["alignment_limits"])
                self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                    for p in members))
        survey.require_core_complete(self.corpus, self.sources, self.reviews)

    def test_literal_source_and_position_receipts(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2070-2077-occurrences.tsv")
        self.assertEqual(len(receipts), 32)
        for receipt in receipts:
            record = self.evidence[receipt["evidence_id"]]
            text = (survey.ROOT / record["basis"]).read_text()
            with self.subTest(evidence_id=record["evidence_id"]):
                if receipt["holding_sheet"]:
                    sheet = int(receipt["holding_sheet"])
                    marker = (rf"### PAGE {sheet}\s*\n" if receipt["source_key"] == "RingeTaylor2014"
                              else rf"=== page {sheet:03d} ===\s*\n")
                    block = re.split(marker, text, maxsplit=1)[1]
                    block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
                    paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(receipt["paragraph"]) - 1]
                else:
                    start = text.index(receipt["begin_anchor"])
                    end = text.index(receipt["end_anchor"], start) + len(receipt["end_anchor"])
                    paragraph = text[start:end]
                self.assertEqual(paragraph, receipt["paragraph_text"])
                self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), receipt["paragraph_sha256"])
                self.assertEqual(paragraph[int(receipt["start_char"]):int(receipt["end_char"])],
                                 record["diplomatic_form"])
                self.assertEqual(record["printed_pages"], receipt["printed_pages"])
                self.assertEqual(record["verification"], "text_checked")
        precursor = next(r for r in receipts if r["evidence_id"] == "alignment-hoard-kroonen-precursor")
        self.assertIn("can be reconstructed", precursor["paragraph_text"][:int(precursor["start_char"])])
        amendments = survey.read_table(self.directory / "alignment-2070-2077-amendments.tsv")
        self.assertEqual(len(amendments), 24)
        for amendment in amendments:
            self.assertEqual(self.evidence[amendment["evidence_id"]][amendment["field"]], amendment["new_value"])
            self.assertNotEqual(amendment["old_value"], amendment["new_value"])
            self.assertTrue(amendment["source_basis"])
        positions = {p["analysis_id"]: p for p in self.members}
        corrections = survey.read_table(self.directory / "alignment-2070-2077-position-amendments.tsv")
        self.assertEqual(len(corrections), 2)
        for correction in corrections:
            self.assertEqual(positions[correction["identity"]][correction["field"]], correction["new_value"])
            self.assertEqual(correction["printed_pages"], "56")
            self.assertTrue(correction["source_basis"])

    def test_help_finite_noun_metalinguistic_and_generic_ending_units(self):
        for n in (3, 4, 5, 6, 7, 25):
            p = self.position("2072", f"rt-complete-2072-{n:03d}")
            self.assertEqual(p["relation_to_row"], "same_family")
            self.assertIn("verb", survey.analytical.feature_values(p)["cell"])
        for n in (8, 11, 14, 23, 24, 26, 27, 28, 29):
            self.assertEqual(self.position("2072", f"rt-complete-2072-{n:03d}")["relation_to_row"], "comparandum")
        self.assertEqual(self.position("2072", "orel-core-2072-2")["stage_interpretation"], "other")
        self.assertIn("Burgundian", survey.analytical.feature_values(self.position("2072", "orel-core-2072-2"))["cell"])
        label = self.position("2071", "rt-complete-2071-001")
        self.assertEqual((label["comparison_unit"], label["relation_to_row"]),
                         ("printed_representation", "comparandum"))
        self.assertEqual(self.evidence["rt-complete-2071-001"]["diplomatic_form"], "*Ih")
        self.assertEqual(self.evidence["rt-complete-2071-001"]["form_kind"], "stem")
        ending = self.position("2072", "rt-complete-2072-029")
        self.assertEqual(ending["attribution_status"], "endorsed")
        self.assertIn("no specific person/number", survey.analytical.feature_values(ending)["cell"])
        self.assertEqual(self.evidence["alignment-help-noun-finite-3sg"]["diplomatic_form"], "hilpp")
        for eid in ("kroonen-core-2072-1", "kroonen-core-2072-2"):
            self.assertEqual(self.position("2072", eid)["attribution_status"], "conditional")
            self.assertEqual(self.position("2072", eid)["relation_to_row"], "same_family")
        self.assertEqual(self.position("2072", "ringe-complete-help-noun")["stage_basis"], "unknown")

    def test_helmet_and_herd_derivatives_do_not_supply_selected_words(self):
        for eid in ("alignment-helm-cover-verb", "alignment-helm-sanskrit-precursor"):
            self.assertNotEqual(self.position("2070", eid)["relation_to_row"], "selected_cell")
        self.assertEqual(self.position("2073", "alignment-herd-skin-derivative")["stage_interpretation"], "wgmc")
        herdsman = self.position("2073", "alignment-herd-herdsman")
        self.assertEqual(herdsman["relation_to_row"], "same_family")
        self.assertIn("masculine", survey.analytical.feature_values(herdsman)["cell"])
        self.assertIn("feminine", survey.analytical.feature_values(self.position("2073", "kroonen-core-2073-1"))["gender"])

    def test_hew_regional_past_and_illustrative_principal_parts(self):
        for n in (5, 7, 9, 11):
            p = self.position("2074", f"rt-complete-2074-{n:03d}")
            self.assertEqual(p["relation_to_row"], "same_etymon_other_cell")
            self.assertIn("past3sg", survey.analytical.feature_values(p)["cell"])
            self.assertEqual(p["stage_basis"], "unknown")
        self.assertIn("Norse", survey.analytical.feature_values(self.position("2074", "rt-complete-2074-006"))["cell"])
        self.assertIn("West Germanic", survey.analytical.feature_values(self.position("2074", "rt-complete-2074-010"))["cell"])
        for eid in ("alignment-help-fulk-infinitive", "alignment-help-fulk-past-sg",
                    "alignment-help-fulk-past-pl", "alignment-help-fulk-participle"):
            self.assertEqual(self.evidence[eid]["form_kind"], "word")
            self.assertEqual(self.position("2071", eid)["attribution_status"], "illustrative")
        for eid in ("alignment-hew-norse-past-sg", "alignment-hew-norse-past-pl"):
            self.assertEqual(self.evidence[eid]["form_kind"], "word")
            self.assertEqual(self.position("2074", eid)["stage_interpretation"], "other")
        self.assertEqual(self.position("2074", "alignment-hew-oe-past")["relation_to_row"], "same_etymon_other_cell")

    def test_hind_hoard_ownership_dates_and_bounded_warrants(self):
        self.assertEqual(self.position("2075", "alignment-hind-reported-hornless")["attribution_status"], "reported")
        self.assertEqual(self.evidence["alignment-hind-reported-hornless"]["quoted_author"], "Pokorny")
        self.assertEqual(self.position("2075", "alignment-hind-hornless-root")["stage_interpretation"], "pie")
        self.assertEqual(self.evidence["alignment-hind-hornless-warrant"]["printed_pages"], "206,226")
        self.assertEqual(self.evidence["orel-core-2076-2"]["quoted_author"], "Brugmann")
        self.assertEqual(self.evidence["orel-core-2076-3"]["quoted_author"], "Pokorny")
        self.assertEqual(self.evidence["kroonen-core-2076-1"]["printed_pages"], "260")
        precursor = self.position("2076", "alignment-hoard-kroonen-precursor")
        self.assertEqual((precursor["attribution_status"], precursor["stage_basis"]),
                         ("conditional", "unknown"))
        self.assertEqual(self.position("2076", "alignment-hoard-ringe-precursor")["stage_interpretation"], "pie")
        self.assertEqual(self.position("2076", "alignment-hoard-house-root")["stage_basis"], "unknown")
        for case_id in ("hind-comparative-semantic-warrant", "hoard-cluster-formation-warrant"):
            self.assertEqual(self.cases[case_id]["explanation_status"], "analyst_inference")
            reason = next(r for r in self.tables["rationales"] if r["rationale_id"] == "r-" + case_id)
            self.assertEqual((reason["reason_target"], reason["support_mode"]),
                             ("divergence_explanation", "analyst_inference"))
            self.assertIn("No directly named rebuttal", reason["statement"])

    def test_hold_body_index_dialect_and_actual_finite_cells(self):
        body = self.evidence["alignment-hold-fulk-body-citation"]
        self.assertEqual((body["diplomatic_form"], body["asserted_stage"], body["printed_pages"]),
                         ('xalðana"', "pgmc", "270"))
        self.assertEqual(self.position("2077", "alignment-hold-fulk-present3sg")["relation_to_row"],
                         "same_etymon_other_cell")
        self.assertEqual(self.evidence["rt-complete-2077-008"]["asserted_stage"], "oe")
        self.assertNotIn("beodan", self.evidence["rt-complete-2077-009"]["argument"])
        for suffix, word, dialect in (("ws-present2sg", "hyltst", "late WS"),
                                     ("ws-present3sg", "hielt", "WS"),
                                     ("merc-present2sg", "gehaldes", "Mercian"),
                                     ("merc-present3sg", "halded", "Mercian"),
                                     ("north-present2sg", "haldes", "Northumbrian"),
                                     ("north-present3sg", "gehalded", "Northumbrian")):
            eid = "alignment-hold-" + suffix
            self.assertEqual(self.evidence[eid]["diplomatic_form"], word)
            self.assertIn(dialect, survey.analytical.feature_values(self.position("2077", eid))["cell"])
            self.assertEqual(self.position("2077", eid)["stage_interpretation"], "oe")
        negative = next(r for r in self.reviews if (r["row_id"], r["source_key"]) == ("2077", "Kroonen2013"))
        self.assertEqual(negative["status"], "no_form_found")

    def test_existing_consultation_status_changes_have_exact_owners(self):
        receipts = survey.read_table(self.directory / "alignment-2070-2077-owner-amendments.tsv")
        self.assertEqual(len(receipts), 2)
        self.assertEqual({r["identity"] for r in receipts}, {"2071:Fulk2018", "2074:Fulk2018"})
        for receipt in receipts:
            row, source = receipt["identity"].split(":")
            review = next(r for r in self.reviews if (r["row_id"], r["source_key"]) == (row, source))
            self.assertEqual((receipt["old_value"], review["status"], receipt["new_value"]),
                             ("discussion_only", "evidence_found", "evidence_found"))
        self.assertEqual(len(self.reviews), 1452)
        self.assertEqual(sum(r["source_key"] == "Fulk2018" for r in self.reviews), 150)
        self.assertEqual(sum(f["source_key"] in survey.CORE_SOURCES for f in self.forms), 2516)


class NineteenthAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.rows = set(map(str, range(2078, 2086)))
        cls.members = [p for p in cls.tables["analyses"] if p["row_id"] in cls.rows]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_individual_identities_and_independent_core_causes(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (136, 130))
        inherited = [p for p in self.members if not p["evidence_id"].startswith("alignment-")
                     and p["evidence_id"] != "horn-cercignani-citation"]
        self.assertEqual(len(inherited), 82)
        for row in self.rows:
            case = self.cases["core-" + row]
            members = [p for p in self.members if p["row_id"] == row]
            with self.subTest(row=row):
                self.assertEqual((case["alignment_status"], case["explanation_status"]),
                                 ("bounded_limit", "unestablished"))
                self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
                self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])),
                                 {p["evidence_id"] for p in members})
                self.assertTrue(case["alignment_limits"])
                self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                    for p in members))
        survey.require_core_complete(self.corpus, self.sources, self.reviews)

    def test_exact_literal_and_amendment_receipts(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2078-2085-occurrences.tsv")
        self.assertEqual(len(receipts), 28)
        for receipt in receipts:
            record = self.evidence[receipt["evidence_id"]]
            text = (survey.ROOT / record["basis"]).read_text()
            sheet = int(receipt["holding_sheet"])
            marker = (rf"### PAGE {sheet}\s*\n" if receipt["source_key"] == "RingeTaylor2014"
                      else rf"=== page {sheet:03d} ===\s*\n")
            block = re.split(marker, text, maxsplit=1)[1]
            block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(receipt["paragraph"]) - 1]
            with self.subTest(evidence_id=record["evidence_id"]):
                self.assertEqual(paragraph, receipt["paragraph_text"])
                self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), receipt["paragraph_sha256"])
                self.assertEqual(paragraph[int(receipt["start_char"]):int(receipt["end_char"])],
                                 record["diplomatic_form"])
                self.assertEqual(record["printed_pages"], receipt["printed_pages"])
                self.assertEqual(record["verification"], "text_checked")
        amendments = survey.read_table(self.directory / "alignment-2078-2085-amendments.tsv")
        self.assertEqual(len(amendments), 38)
        self.assertEqual({field: sum(r["field"] == field for r in amendments)
                          for field in ("asserted_stage", "printed_pages", "cell", "argument")},
                         {"asserted_stage": 9, "printed_pages": 4, "cell": 24, "argument": 1})
        for amendment in amendments:
            self.assertEqual(self.evidence[amendment["evidence_id"]][amendment["field"]], amendment["new_value"])
            self.assertNotEqual(amendment["old_value"], amendment["new_value"])
            self.assertTrue(amendment["source_basis"])

    def test_home_citation_instrumental_and_other_etymon_endings(self):
        for n, stage in ((1, "northwest_germanic"), (7, "pwgmc")):
            p = self.position("2078", f"rt-complete-2078-{n:03d}")
            self.assertEqual((p["relation_to_row"], p["attribution_status"], p["stage_interpretation"]),
                             ("same_etymon_other_cell", "conditional", stage))
            self.assertIn("instrumental", survey.analytical.feature_values(p)["cell"])
        for n in (4, 5, 6):
            self.assertEqual(self.position("2078", f"rt-complete-2078-{n:03d}")["relation_to_row"],
                             "comparandum")
        self.assertEqual(self.position("2078", "rt-complete-2078-002")["stage_interpretation"], "pgmc")
        self.assertEqual(self.position("2078", "alignment-home-precursor")["stage_basis"], "unknown")
        self.assertEqual(self.position("2078", "alignment-home-lie-root")["stage_interpretation"], "pie")
        self.assertEqual(self.position("2078", "alignment-home-household")["relation_to_row"], "same_family")
        receipt = next(r for r in survey.read_table(self.directory / "alignment-2078-2085-occurrences.tsv")
                       if r["evidence_id"] == "alignment-home-household")
        self.assertTrue(receipt["paragraph_text"][int(receipt["end_char"]):].startswith(" n. 'married couple"))

    def test_honey_gender_other_etymon_and_duplicate_occurrences(self):
        citation = self.position("2079", "kroonen-core-2079-1")
        self.assertEqual((citation["stage_interpretation"],
                          survey.analytical.feature_values(citation)["gender"]), ("pgmc", "masculine"))
        other = self.position("2079", "ringe-complete-honey-comparandum")
        self.assertIn("separate mili/milid", survey.analytical.feature_values(other)["cell"])
        self.assertEqual(other["relation_to_row"], "process")
        for n in (4, 14):
            self.assertEqual(self.evidence[f"rt-complete-2079-{n:03d}"]["asserted_stage"], "pwgmc")
        for n in (10, 11, 12):
            self.assertEqual(self.position("2079", f"rt-complete-2079-{n:03d}")["relation_to_row"],
                             "comparandum")
        for eid, page in (("alignment-honey-palatal-second", "212"),
                          ("alignment-honey-late-vowel-second", "335")):
            receipt = next(r for r in survey.read_table(self.directory / "alignment-2078-2085-occurrences.tsv")
                           if r["evidence_id"] == eid)
            start = int(receipt["start_char"])
            self.assertIn("*huneg", receipt["paragraph_text"][:start])
            self.assertEqual((self.evidence[eid]["diplomatic_form"], self.evidence[eid]["printed_pages"]),
                             ("*huneg", page))
            self.assertEqual(self.position("2079", eid)["stage_basis"], "unknown")

    def test_hood_stage_and_hoof_metathesis_do_not_manufacture_pgmc(self):
        self.assertEqual((self.evidence["orel-core-2080-1"]["asserted_stage"],
                          self.position("2080", "orel-core-2080-1")["stage_interpretation"]), ("wgmc_explicit", "wgmc"))
        self.assertEqual(self.evidence["orel-core-2080-1"]["diplomatic_form"], "*xōđaz")
        for eid in ("alignment-hood-guard-verb", "alignment-hood-causative-rival"):
            self.assertEqual(self.position("2080", eid)["attribution_status"], "conditional")
        for eid in ("alignment-hoof-germanic-precursor", "alignment-hoof-indoiranian-precursor",
                    "alignment-hoof-heap-precursor", "alignment-hoof-iranian-metathesis"):
            self.assertEqual(self.position("2081", eid)["stage_basis"], "unknown")
            self.assertNotEqual(self.position("2081", eid)["relation_to_row"], "selected_cell")
        self.assertIn("may be primary", self.evidence["alignment-hoof-metathesis-warrant"]["argument"])

    def test_horn_qualified_date_reused_verified_evidence_and_derivatives(self):
        middle = self.position("2082", "rt-complete-2082-003")
        self.assertEqual(self.evidence[middle["evidence_id"]]["asserted_stage"], "qualified (post-)PNWGmc")
        self.assertEqual((middle["stage_interpretation"], middle["stage_basis"]), ("mixed", "explicit_statement"))
        horn = self.position("2082", "horn-cercignani-citation")
        self.assertEqual((horn["stage_interpretation"], self.evidence[horn["evidence_id"]]["verification"]),
                         ("pgmc", "page_image_checked"))
        self.assertEqual(self.evidence[horn["evidence_id"]]["diplomatic_form"], "*/hurnan/")
        self.assertEqual(horn["analytical_form"], "*hurnan")
        self.assertEqual(horn["normalization_evidence_ids"], horn["evidence_id"])
        for eid in ("alignment-horn-deer", "alignment-horn-brain"):
            self.assertEqual(self.position("2082", eid)["relation_to_row"], "same_family")
        self.assertEqual(self.position("2082", "ringe-complete-horn-runic")["relation_to_row"],
                         "same_etymon_other_cell")
        self.assertFalse(any((r["row_id"], r["source_key"]) == ("2083", "Cercignani1980")
                             for r in self.reviews))

    def test_hound_conditional_paradigm_and_scoped_cause(self):
        for suffix, cell in (("nominative", "nominative"), ("genitive", "genitive"),
                             ("accusative", "accusative")):
            p = self.position("2083", "alignment-hound-dental-" + suffix)
            self.assertEqual((p["relation_to_row"], p["attribution_status"], p["stage_basis"]),
                             ("same_etymon_other_cell", "conditional", "unknown"))
            self.assertIn(cell, survey.analytical.feature_values(p)["cell"])
        self.assertEqual(self.evidence["alignment-hound-dental-genitive"]["diplomatic_form"], "*Ku-nt-ós")
        for cid in ("home-baltic-admission", "honey-suffix-n-origin"):
            self.assertEqual(self.cases[cid]["explanation_status"], "unestablished")
            self.assertFalse(any(r["reason_target"] == "divergence_explanation"
                                 and cid in survey.ids(r["comparison_ids"]) for r in self.tables["rationales"]))
        cid = "hound-dental-formation-warrant"
        self.assertEqual(self.cases[cid]["explanation_status"], "analyst_inference")
        reason = next(r for r in self.tables["rationales"] if r["rationale_id"] == "r-" + cid)
        self.assertEqual((reason["reason_target"], reason["support_mode"]),
                         ("divergence_explanation", "analyst_inference"))
        self.assertIn("No directly named rebuttal", reason["statement"])

    def test_knead_finite_cells_actual_pages_and_body_index_distinction(self):
        for n in range(1, 5):
            self.assertEqual(self.evidence[f"kroonen-core-2084-{n}"]["printed_pages"], "295")
        for n in (3, 4):
            p = self.position("2084", f"kroonen-core-2084-{n}")
            self.assertEqual(p["relation_to_row"], "same_etymon_other_cell")
            self.assertIn("first plural", survey.analytical.feature_values(p)["cell"])
        for n in (1, 3, 5, 6):
            self.assertEqual(self.position("2084", f"rt-complete-2084-{n:03d}")["relation_to_row"],
                             "comparandum")
        self.assertEqual(self.evidence["rt-complete-2084-002"]["asserted_stage"], "pgmc")
        self.assertEqual(self.evidence["rt-complete-2084-004"]["asserted_stage"], "pwgmc")
        body = self.evidence["alignment-knead-fulk-body"]
        self.assertEqual((body["diplomatic_form"], body["asserted_stage"], body["printed_pages"]),
                         ('*knuðana"', "pgmc", "264"))
        index = self.evidence["fulk-complete-index-knead-weak"]
        self.assertEqual((index["diplomatic_form"], index["printed_pages"]), ("knuðanaⁿ", "387"))
        self.assertIn("does not assert a PGmc weak", index["argument"])
        for eid in ("alignment-knead-full-present1sg", "alignment-knead-zero-present1pl"):
            self.assertEqual(self.position("2084", eid)["stage_basis"], "unknown")

    def test_knee_plural_singular_short_stem_and_no_selected_dative_quote(self):
        for eid, cell in (("rt-complete-2085-001", "plural"), ("rt-complete-2085-007", "singular"),
                          ("alignment-knee-plural-kneu", "plural")):
            p = self.position("2085", eid)
            self.assertEqual(p["relation_to_row"], "same_etymon_other_cell")
            self.assertIn(cell, survey.analytical.feature_values(p)["cell"])
        short = self.position("2085", "alignment-knee-short-stem")
        self.assertEqual(survey.analytical.feature_values(short)["quantity"], "short eo")
        for suffix, literal, cell in (("gothic-singular", "kniu", "singular"),
                                     ("gothic-plural", "kniwa", "plural"),
                                     ("saxon-datpl", "kneohon", "dative plural")):
            eid = "alignment-knee-fulk-" + suffix
            self.assertEqual(self.evidence[eid]["diplomatic_form"], literal)
            p = self.position("2085", eid)
            self.assertEqual((p["relation_to_row"], p["attribution_status"]),
                             ("same_etymon_other_cell", "illustrative"))
            self.assertIn(cell, survey.analytical.feature_values(p)["cell"])
        for n in (13, 14):
            self.assertIn("custom", survey.analytical.feature_values(
                self.position("2085", f"rt-complete-2085-{n:03d}"))["cell"])
        knee = next(r for r in self.corpus if r["row_id"] == "2085")
        self.assertEqual((knee["proto"], knee["protoform"], knee["target"]), ("*knéwą", "*knéwai", "cneowe"))
        self.assertFalse(any(p["relation_to_row"] == "selected_cell" for p in self.members if p["row_id"] == "2085"))

    def test_actual_existing_knee_consultation_status_receipt(self):
        receipts = survey.read_table(self.directory / "alignment-2078-2085-owner-amendments.tsv")
        self.assertEqual(len(receipts), 1)
        self.assertEqual((receipts[0]["owner"], receipts[0]["identity"], receipts[0]["field"]),
                         ("coverage.tsv", "2085:Fulk2018", "status"))
        review = next(r for r in self.reviews if (r["row_id"], r["source_key"]) == ("2085", "Fulk2018"))
        self.assertEqual((receipts[0]["old_value"], receipts[0]["new_value"], review["status"]),
                         ("discussion_only", "evidence_found", "evidence_found"))
        self.assertEqual(len(self.reviews), 1452)
        self.assertEqual(sum(r["source_key"] in survey.CORE_SOURCES for r in self.reviews), 812)


class TwentiethAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.rows = set(map(str, range(2086, 2094)))
        cls.members = [p for p in cls.tables["analyses"] if p["row_id"] in cls.rows]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_individual_identities_and_bounded_core_causes(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (141, 136))
        self.assertEqual(sum(not p["evidence_id"].startswith("alignment-") for p in self.members), 83)
        for row in self.rows:
            case = self.cases["core-" + row]
            members = [p for p in self.members if p["row_id"] == row]
            with self.subTest(row=row):
                self.assertEqual((case["alignment_status"], case["explanation_status"]),
                                 ("bounded_limit", "unestablished"))
                self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
                self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in members})
                self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                    for p in members))
                self.assertTrue(case["alignment_limits"])

    def test_literal_hashes_and_exact_source_amendments(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2086-2093-occurrences.tsv")
        self.assertEqual(len(receipts), 28)
        for receipt in receipts:
            form = self.evidence[receipt["evidence_id"]]
            text = (survey.ROOT / form["basis"]).read_text()
            sheet = int(receipt["holding_sheet"])
            if receipt["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if receipt["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(receipt["paragraph"]) - 1]
            with self.subTest(evidence=receipt["evidence_id"]):
                self.assertEqual(paragraph, receipt["paragraph_text"])
                self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), receipt["paragraph_sha256"])
                self.assertEqual(paragraph[int(receipt["start_char"]):int(receipt["end_char"])],
                                 form["diplomatic_form"])
                self.assertEqual((form["printed_pages"], form["verification"]),
                                 (receipt["printed_pages"], "text_checked"))
        amendments = survey.read_table(self.directory / "alignment-2086-2093-amendments.tsv")
        self.assertEqual(len(amendments), 55)
        self.assertEqual({field: sum(r["field"] == field for r in amendments) for field in
                          ("cell", "asserted_stage", "printed_pages", "quoted_author", "form_kind")},
                         {"cell": 39, "asserted_stage": 7, "printed_pages": 5, "quoted_author": 3, "form_kind": 1})
        for amendment in amendments:
            self.assertEqual(self.evidence[amendment["evidence_id"]][amendment["field"]], amendment["new_value"])
            self.assertNotEqual(amendment["old_value"], amendment["new_value"])
            self.assertTrue(amendment["source_basis"])

    def test_knight_branch_membership_reported_origins_and_later_cells(self):
        self.assertEqual(self.position("2086", "orel-core-2086-1")["stage_interpretation"], "wgmc")
        for n, author in ((5, "Torp-Falk"), (6, "Holthausen")):
            p = self.position("2086", f"orel-core-2086-{n}")
            self.assertEqual(p["attribution_status"], "reported")
            self.assertIn(author, self.evidence[p["evidence_id"]]["quoted_author"])
        plural = self.position("2086", "rt-complete-2086-005")
        self.assertEqual((plural["stage_interpretation"], plural["relation_to_row"]),
                         ("oe", "same_etymon_other_cell"))
        self.assertIn("nominative plural", survey.analytical.feature_values(plural)["cell"])
        self.assertEqual(self.evidence["alignment-knight-fulk-reflex"]["printed_pages"], "75")
        self.assertIn("absolute finality", self.evidence["alignment-knight-final-xc-raising"]["argument"])
        for row in ("2086", "2090"):
            review = next(r for r in self.reviews if (r["row_id"], r["source_key"]) == (row, "Kroonen2013"))
            self.assertEqual(review["status"], "no_form_found")

    def test_knob_does_not_manufacture_a_u_identity(self):
        for n in range(1, 7):
            p = self.position("2087", f"kroonen-core-2087-{n}")
            self.assertEqual(p["relation_to_row"], "comparandum")
            self.assertEqual(survey.analytical.feature_values(p)["vocalism"], "a")
        for suffix in ("b", "pp"):
            p = self.position("2087", "alignment-knob-fulk-" + suffix)
            self.assertEqual((p["relation_to_row"], p["attribution_status"], p["stage_basis"]),
                             ("comparandum", "reported", "unknown"))
        for eid in ("alignment-knob-pre-nom", "alignment-knob-pre-gen"):
            self.assertEqual(self.position("2087", eid)["stage_interpretation"], "pre_germanic")
        self.assertEqual(self.position("2087", "orel-core-2087-1")["relation_to_row"], "same_etymon_citation")

    def test_lade_actual_pgmc_governance_finite_cells_and_nominal_family(self):
        self.assertEqual(self.evidence["ringe-complete-lade"]["asserted_stage"], "pgmc")
        for eid, cell in (("alignment-lade-past-sg", "past singular"),
                          ("alignment-lade-past-pl", "past plural"),
                          ("alignment-lade-participle", "participle"),
                          ("alignment-lade-rt-2sg", "second singular"),
                          ("alignment-lade-rt-3sg", "third singular")):
            p = self.position("2088", eid)
            self.assertEqual((p["stage_interpretation"], p["relation_to_row"]),
                             ("pgmc", "same_etymon_other_cell"))
            self.assertIn(cell, survey.analytical.feature_values(p)["cell"])
        for eid in ("alignment-lade-fulk-burden", "alignment-lade-fulk-band"):
            self.assertEqual(self.position("2088", eid)["relation_to_row"], "same_family")
            self.assertEqual(self.evidence[eid]["printed_pages"], "53")
        row = next(r for r in self.corpus if r["row_id"] == "2088")
        self.assertEqual((row["proto"], row["protoform"]), ("*laθōjaną", "*xláðaną"))

    def test_land_plural_and_hypothetical_gothic_not_instrumental_or_arrow(self):
        for n in (1, 2, 4, 5):
            p = self.position("2089", f"rt-complete-2089-{n:03d}")
            self.assertEqual(p["relation_to_row"], "same_etymon_other_cell")
            self.assertIn("plural", survey.analytical.feature_values(p)["cell"])
            self.assertNotIn("instrumental", survey.analytical.feature_values(p)["cell"].replace("not instrumental", ""))
        hypothetical = self.position("2089", "rt-complete-2089-003")
        self.assertEqual((hypothetical["stage_interpretation"], hypothetical["attribution_status"]),
                         ("other", "illustrative"))
        self.assertEqual(self.evidence[hypothetical["evidence_id"]]["asserted_stage"], "Gothic hypothetical")
        self.assertEqual(self.evidence["rt-complete-2089-002"]["diplomatic_form"], "*lando")

    def test_lap_dialect_and_last_commitment_do_not_create_full_ancestors(self):
        for eid, literal in (("rt-complete-2090-001", "lappa"), ("alignment-lap-mercian", "leappa")):
            self.assertEqual(self.evidence[eid]["diplomatic_form"], literal)
            self.assertEqual(self.position("2090", eid)["stage_interpretation"], "oe")
        self.assertEqual(self.evidence["alignment-lap-fulk-noun"]["printed_pages"], "115")
        for eid in ("ringe-complete-last", "alignment-last-ringe-base"):
            self.assertEqual(self.position("2091", eid)["stage_basis"], "unknown")
        self.assertEqual(self.position("2091", "orel-core-2091-5")["attribution_status"], "conditional")
        self.assertEqual(self.cases["last-know-family-warrant"]["explanation_status"], "unestablished")

    def test_laugh_underlying_surface_component_and_missing_participle(self):
        for n in (2, 3):
            p = self.position("2092", f"rt-complete-2092-{n:03d}")
            self.assertEqual((p["relation_to_row"], p["stage_interpretation"]),
                             ("same_etymon_citation", "pwgmc"))
        self.assertEqual(self.evidence["rt-complete-2092-015"]["form_kind"], "stem")
        for eid in ("ringe-system-laugh", "ringe-complete-laugh", "alignment-laugh-ringe-causative"):
            self.assertEqual(self.position("2092", eid)["stage_interpretation"], "pgmc")
        self.assertEqual(self.position("2092", "alignment-laugh-ringe-causative")["relation_to_row"], "same_family")
        self.assertFalse(any(p["evidence_id"] == "alignment-laugh-participle" for p in self.members))
        self.assertIn("r/z are exempt", self.evidence["alignment-laugh-surface-underlying"]["argument"])
        self.assertEqual((self.evidence["alignment-laugh-fulk-earlier"]["diplomatic_form"],
                          self.position("2092", "alignment-laugh-fulk-earlier")["stage_interpretation"]),
                         ("*hliehhan", "oe"))

    def test_lead_reported_nominal_is_not_owned_causative_opposition(self):
        p = self.position("2093", "orel-core-2093-3")
        self.assertEqual(p["attribution_status"], "reported")
        self.assertIn("Onions", self.evidence[p["evidence_id"]]["quoted_author"])
        focused = self.cases["lead-causative-versus-reported-nominal"]
        members = [p for p in self.members if p["analysis_id"] in survey.ids(focused["analysis_ids"])]
        self.assertEqual({p["attribution_status"] for p in members}, {"endorsed", "reported"})
        self.assertEqual(focused["explanation_status"], "unestablished")
        for eid in ("alignment-lead-fulk-later", "alignment-lead-fulk-earlier"):
            self.assertEqual(self.position("2093", eid)["stage_basis"], "unknown")
            self.assertEqual(self.evidence[eid]["printed_pages"], "52")
        self.assertEqual(self.evidence["alignment-lead-fulk-earlier"]["diplomatic_form"], '*laiþjána"')
        for cid in ("last-know-family-warrant", "lead-causative-versus-reported-nominal"):
            self.assertFalse(any(r["reason_target"] == "divergence_explanation"
                                 and cid in survey.ids(r["comparison_ids"]) for r in self.tables["rationales"]))

    def test_actual_consultations_and_reversible_owner_fields(self):
        receipts = survey.read_table(self.directory / "alignment-2086-2093-owner-amendments.tsv")
        successors = survey.read_table(self.directory / "alignment-2110-2117-owner-amendments.tsv")
        successors += survey.read_table(self.directory / "alignment-2118-2125-owner-amendments.tsv")
        successors += survey.read_table(self.directory / "alignment-2158-2165-owner-amendments.tsv")
        successors += survey.read_table(self.directory / "alignment-2206-2213-owner-amendments.tsv")
        successors += survey.read_table(self.directory / "alignment-2246-2253-owner-amendments.tsv")
        successors += survey.read_table(self.directory / "alignment-2254-2261-owner-amendments.tsv")
        self.assertEqual(len(receipts), 43)
        self.assertEqual(len({(r["owner"], r["identity"], r["field"]) for r in receipts}), 43)
        for receipt in receipts:
            key = "scope_id" if receipt["owner"] == "reading_scopes.tsv" else "row_id"
            records = survey.read_table(survey.ROOT / survey.DIRECTORY / receipt["owner"])
            record = next(r for r in records if r[key] == receipt["identity"])
            expected = receipt["new_value"]
            for successor in successors:
                if all(successor[field] == receipt[field] for field in ("owner", "identity", "field")):
                    self.assertEqual(successor["old_value"], expected)
                    expected = successor["new_value"]
            self.assertEqual(record[receipt["field"]], expected)
            self.assertNotEqual(receipt["old_value"], receipt["new_value"])
        new_pairs = {("2086", "Fulk2018"), ("2087", "Fulk2018"), ("2088", "Fulk2018"),
                     ("2090", "Fulk2018"), ("2092", "Fulk2018"), ("2093", "Fulk2018"),
                     ("2088", "RingeTaylor2014")}
        targets = survey.read_table(survey.ROOT / survey.DIRECTORY / "review_targets.tsv")
        for pair in new_pairs:
            self.assertEqual(sum((r["row_id"], r["source_key"]) == pair for r in targets), 1)
            self.assertEqual(sum((r["row_id"], r["source_key"]) == pair for r in self.reviews), 1)
        knight = next(r for r in self.reviews if (r["row_id"], r["source_key"]) == ("2086", "Fulk2018"))
        self.assertEqual(knight["status"], "discussion_only")
        laugh_pages = next(r for r in receipts if (r["identity"], r["field"]) == ("2092", "read_printed_pages"))
        self.assertEqual((laugh_pages["old_value"], laugh_pages["new_value"]), ("245-291", "245-291,294-295,301-303"))
        survey.require_core_complete(self.corpus, self.sources, self.reviews)


class TwentyFirstAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.rows = set(map(str, range(2094, 2102)))
        cls.members = [p for p in cls.tables["analyses"] if p["row_id"] in cls.rows]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_individual_identities_and_separate_completion_limits(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (130, 126))
        self.assertEqual(sum(not p["evidence_id"].startswith("alignment-") for p in self.members), 80)
        for row in self.rows:
            case = self.cases["core-" + row]
            members = [p for p in self.members if p["row_id"] == row]
            with self.subTest(row=row):
                self.assertEqual((case["alignment_status"], case["explanation_status"]),
                                 ("bounded_limit", "unestablished"))
                self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
                self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in members})
                self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                    for p in members))
                self.assertTrue(case["alignment_limits"])
        survey.analytical.require_alignment_complete(self.corpus, self.tables["comparisons"])

    def test_literal_receipts_resolve_actual_paragraphs_and_whole_tokens(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2094-2101-occurrences.tsv")
        self.assertEqual(len(receipts), 25)
        for receipt in receipts:
            form = self.evidence[receipt["evidence_id"]]
            text = (survey.ROOT / form["basis"]).read_text()
            sheet = int(receipt["holding_sheet"])
            if receipt["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if receipt["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(receipt["paragraph"]) - 1]
            start, end = int(receipt["start_char"]), int(receipt["end_char"])
            with self.subTest(evidence=receipt["evidence_id"]):
                self.assertEqual(paragraph, receipt["paragraph_text"])
                self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), receipt["paragraph_sha256"])
                self.assertEqual(paragraph[start:end], form["diplomatic_form"])
                self.assertIn((start, end), {(m.start(), m.end()) for m in
                    re.finditer(rf"(?<![\w*]){re.escape(form['diplomatic_form'])}(?!\w)", paragraph)})
                self.assertEqual((form["printed_pages"], form["verification"]),
                                 (receipt["printed_pages"], "text_checked"))
        amendments = survey.read_table(self.directory / "alignment-2094-2101-amendments.tsv")
        self.assertEqual(len(amendments), 48)
        self.assertEqual({field: sum(r["field"] == field for r in amendments)
                          for field in ("cell", "asserted_stage", "argument")},
                         {"cell": 41, "asserted_stage": 3, "argument": 4})
        for amendment in amendments:
            self.assertEqual(self.evidence[amendment["evidence_id"]][amendment["field"]],
                             amendment["new_value"])
            self.assertNotEqual(amendment["old_value"], amendment["new_value"])

    def test_leaf_gender_and_foliage_date_are_not_collapsed(self):
        foliage = self.position("2094", "rt-complete-2094-002")
        self.assertEqual((foliage["stage_interpretation"], self.evidence[foliage["evidence_id"]]["asserted_stage"]),
                         ("pgmc", "pgmc"))
        self.assertEqual(survey.analytical.feature_values(foliage)["gender"], "neuter")
        leaf = self.position("2094", "rt-complete-2094-001")
        self.assertEqual(survey.analytical.feature_values(leaf)["gender"], "masculine")
        self.assertEqual(self.position("2094", "orel-core-2094-2")["relation_to_row"], "comparandum")
        self.assertEqual(self.position("2094", "rt-complete-2094-003")["relation_to_row"], "selected_cell")

    def test_learn_retains_fulk_countercontext_and_teach_family(self):
        stem = self.position("2095", "fulk-complete-learn-stem-p114")
        self.assertEqual((stem["stage_interpretation"], stem["attribution_status"]), ("wgmc", "conditional"))
        self.assertIn("both contexts", self.evidence["fulk-complete-learn-endpoint"]["argument"])
        self.assertEqual(self.evidence["fulk-complete-index-learn-stem-alternant"]["diplomatic_form"], "liznō-")
        self.assertEqual(self.evidence["alignment-learn-fulk-verner-stem"]["diplomatic_form"], "*liznō-")
        for n in (3, 5, 10, 13):
            self.assertEqual(self.position("2095", f"rt-complete-2095-{n:03d}")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2095", "orel-core-2095-3")["attribution_status"], "rejected")
        self.assertEqual(self.cases["learn-fientive-membership"]["explanation_status"], "unestablished")
        argument = self.evidence["alignment-learn-lost-looking-trigger"]["argument"]
        self.assertIn("not proof of an active earlier trigger", argument)
        self.assertIn("different weak formation", self.evidence["rt-complete-2095-020"]["argument"])

    def test_leather_glyphs_and_leek_homonym_limit(self):
        self.assertEqual(self.evidence["kroonen-core-2096-1"]["diplomatic_form"], "*leþra-")
        self.assertEqual(self.evidence["orel-core-2096-1"]["diplomatic_form"], "*leþran")
        self.assertIn("Celtic loan", survey.analytical.feature_values(
            self.position("2096", "kroonen-core-2096-1"))["cell"])
        self.assertIn("does not uniquely identify one", self.evidence["orel-core-2097-1"]["argument"])
        self.assertIn("explicitly neuter OE", survey.analytical.feature_values(
            self.position("2097", "orel-core-2097-1"))["cell"])

    def test_let_actual_expected_default_and_read_cells_are_separate(self):
        for eid, literal, stage in (
            ("alignment-let-ringe-past-sg", "*lelōt", "pgmc"),
            ("alignment-let-ringe-past-pl", "*leltun", "pgmc"),
            ("alignment-let-pre-perfect-zero", "*le-lh1d-´", "pre_germanic"),
            ("alignment-let-fulk-expected", "*leolt", "oe"),
        ):
            self.assertEqual(self.evidence[eid]["diplomatic_form"], literal)
            self.assertEqual(self.position("2098", eid)["stage_interpretation"], stage)
        self.assertEqual(self.evidence["alignment-let-fulk-expected"]["form_kind"], "word")
        self.assertEqual(self.evidence["alignment-let-fulk-relic"]["form_kind"], "attestation")
        for n in (14, 16, 18, 20):
            self.assertEqual(self.position("2098", f"rt-complete-2098-{n:03d}")["relation_to_row"], "comparandum")
        for n in (15, 17, 19):
            self.assertEqual(self.position("2098", f"rt-complete-2098-{n:03d}")["attribution_status"], "conditional")
        focused = self.cases["let-type2-formation-warrants"]
        self.assertEqual(focused["explanation_status"], "analyst_inference")
        reason = next(r for r in self.tables["rationales"] if r["rationale_id"] == "r-let-type2-formation-warrants-cause")
        self.assertEqual((reason["reason_target"], reason["support_mode"]),
                         ("divergence_explanation", "analyst_inference"))
        self.assertIn("partial overlap", reason["statement"])

    def test_lick_lid_and_life_do_not_borrow_other_cells_or_dates(self):
        self.assertEqual(self.evidence["rt-complete-2099-001"]["diplomatic_form"], "*li/ekk6n")
        self.assertIn("homonym1", survey.analytical.feature_values(
            self.position("2099", "kroonen-core-2099-1"))["cell"])
        self.assertEqual(self.position("2100", "orel-core-2100-2")["relation_to_row"], "same_family")
        live = self.position("2101", "ringe-complete-life-live")
        self.assertEqual((live["relation_to_row"], live["stage_interpretation"]), ("same_family", "pgmc"))
        self.assertEqual(self.evidence["ringe-complete-life-live"]["asserted_stage"], "pgmc")
        self.assertEqual(self.evidence["rt-complete-2101-001"]["diplomatic_form"], "*liba")
        self.assertEqual(self.evidence["rt-complete-2101-001"]["asserted_stage"], "northwest_germanic")
        self.assertEqual(self.position("2101", "rt-complete-2101-002")["stage_interpretation"], "pwgmc")

    def test_existing_fulk_status_upgrades_do_not_invent_consultations(self):
        receipts = survey.read_table(self.directory / "alignment-2094-2101-owner-amendments.tsv")
        self.assertEqual(len(receipts), 2)
        for receipt in receipts:
            source, row = receipt["identity"].split(":")
            review = next(r for r in self.reviews if (r["row_id"], r["source_key"]) == (row, source))
            self.assertEqual((receipt["old_value"], receipt["new_value"], review["status"]),
                             ("discussion_only", "evidence_found", "evidence_found"))
        self.assertEqual(len(self.reviews), 1452)
        self.assertEqual(sum(r["source_key"] in survey.CORE_SOURCES for r in self.reviews), 812)
        self.assertEqual(sum(f["source_key"] in survey.CORE_SOURCES for f in self.forms), 2516)


class TwentySecondAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.rows = set(map(str, range(2102, 2110)))
        cls.members = [p for p in cls.tables["analyses"] if p["row_id"] in cls.rows]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_individual_identities_and_separate_completion_limits(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (138, 134))
        self.assertEqual(sum(not p["evidence_id"].startswith("alignment-") for p in self.members), 77)
        for row in self.rows:
            case = self.cases["core-" + row]
            members = [p for p in self.members if p["row_id"] == row]
            with self.subTest(row=row):
                self.assertEqual((case["alignment_status"], case["explanation_status"]),
                                 ("bounded_limit", "unestablished"))
                self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
                self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in members})
                self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                    for p in members))
                self.assertTrue(case["alignment_limits"])
        survey.analytical.require_alignment_complete(self.corpus, self.tables["comparisons"])

    def test_literal_receipts_resolve_native_paragraphs_and_whole_tokens(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2102-2109-occurrences.tsv")
        self.assertEqual(len(receipts), 35)
        for receipt in receipts:
            form = self.evidence[receipt["evidence_id"]]
            text = (survey.ROOT / form["basis"]).read_text()
            sheet = int(receipt["holding_sheet"])
            if receipt["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if receipt["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(receipt["paragraph"]) - 1]
            start, end = int(receipt["start_char"]), int(receipt["end_char"])
            with self.subTest(evidence=receipt["evidence_id"]):
                self.assertEqual(paragraph, receipt["paragraph_text"])
                self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), receipt["paragraph_sha256"])
                self.assertEqual(paragraph[start:end], form["diplomatic_form"])
                self.assertIn((start, end), {(m.start(), m.end()) for m in
                    re.finditer(rf"(?<![\w*]){re.escape(form['diplomatic_form'])}(?!\w)", paragraph)})
                self.assertEqual((form["printed_pages"], form["verification"]),
                                 (receipt["printed_pages"], "text_checked"))

    def test_exact_source_repairs_preserve_stage_confidence_independence(self):
        amendments = survey.read_table(self.directory / "alignment-2102-2109-amendments.tsv")
        self.assertEqual(len(amendments), 56)
        self.assertEqual({field: sum(r["field"] == field for r in amendments) for field in
                          ("cell", "asserted_stage", "argument", "printed_pages", "quoted_author")},
                         {"cell": 41, "asserted_stage": 8, "argument": 5, "printed_pages": 1, "quoted_author": 1})
        for amendment in amendments:
            self.assertEqual(self.evidence[amendment["evidence_id"]][amendment["field"]],
                             amendment["new_value"])
            self.assertNotEqual(amendment["old_value"], amendment["new_value"])
            self.assertTrue(amendment["source_basis"])
        self.assertEqual(self.evidence["ringe-complete-live"]["asserted_stage"], "pgmc")
        self.assertEqual(self.evidence["orel-core-2102-1"]["printed_pages"], "242-243")
        self.assertEqual(self.evidence["orel-core-2107-2"]["quoted_author"], "Collitz")
        for eid in ("alignment-liver-pie-conditional", "alignment-loam-smear-root"):
            self.assertEqual(self.evidence[eid]["confidence"], "medium")
        self.assertEqual(self.position("2108", "alignment-liver-pie-conditional")["stage_interpretation"], "pie")
        self.assertEqual(self.position("2109", "alignment-loam-smear-root")["stage_interpretation"], "unspecified")

    def test_identical_light_intermediates_do_not_merge_different_verbs(self):
        self.assertEqual(self.position("2102", "orel-core-2102-1")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2102", "kroonen-core-2102-5")["relation_to_row"], "same_family")
        for n in (6, 7, 8, 9):
            p = self.position("2102", f"rt-complete-2102-{n:03d}")
            self.assertEqual(p["relation_to_row"], "comparandum")
            self.assertIn("light-weight", survey.analytical.feature_values(p)["cell"])
        self.assertEqual(self.evidence["rt-complete-2102-002"]["diplomatic_form"],
                         self.evidence["rt-complete-2102-007"]["diplomatic_form"])
        self.assertEqual(self.position("2102", "rt-complete-2102-002")["relation_to_row"], "same_etymon_citation")
        self.assertEqual(self.evidence["alignment-light-fulk-gothic-body"]["diplomatic_form"], '*liuxtijana"')
        self.assertEqual(self.evidence["alignment-light-fulk-umlaut-body"]["diplomatic_form"], '*liuxtijana"')
        self.assertEqual(self.evidence["fulk-complete-index-light-verb"]["diplomatic_form"], "liuxtijanaⁿ")
        self.assertEqual(self.position("2102", "alignment-light-fulk-umlaut-body")["stage_interpretation"], "pgmc")
        self.assertEqual(self.position("2102", "fulk-complete-index-light-verb")["stage_interpretation"], "unspecified")

    def test_line_linen_border_and_bounded_negatives_stay_separate(self):
        self.assertEqual(self.position("2105", "orel-core-2105-1")["relation_to_row"], "same_family")
        self.assertEqual(self.evidence["orel-core-2105-2"]["diplomatic_form"], "līnea")
        self.assertEqual(self.position("2105", "orel-core-2105-2")["stage_interpretation"], "other")
        self.assertEqual(self.evidence["alignment-line-latin-linen"]["diplomatic_form"], "līnum")
        self.assertNotIn("*līnōn", {p["analytical_form"] for p in self.members if p["row_id"] == "2105"})
        self.assertEqual(self.evidence["orel-core-2106-1"]["diplomatic_form"], "*līstōn")
        self.assertEqual(self.position("2106", "alignment-list-track-i")["relation_to_row"], "same_family")
        for row in ("2105", "2106"):
            self.assertEqual(next(r for r in self.reviews if (r["row_id"], r["source_key"]) ==
                                  (row, "Kroonen2013"))["status"], "no_form_found")
            self.assertFalse(any(r["row_id"] == row and r["source_key"] in
                                 ("Ringe2017", "Fulk2018", "RingeTaylor2014") for r in self.reviews))

    def test_live_finite_cells_and_generic_ending_are_not_an_assembled_quote(self):
        ending = self.evidence["alignment-live-ringe-third-ending"]
        self.assertEqual(ending["diplomatic_form"], "-ai-þi")
        self.assertIn("generic", ending["cell"])
        self.assertEqual(self.position("2107", ending["evidence_id"])["relation_to_row"], "process")
        self.assertEqual(self.position("2107", "ringe-complete-live")["relation_to_row"], "same_etymon_other_cell")
        self.assertEqual(self.position("2107", "rt-complete-2107-006")["comparison_unit"], "source_citation")
        self.assertIn("not complete infinitive", survey.analytical.feature_values(
            self.position("2107", "rt-complete-2107-006"))["cell"])
        self.assertEqual(self.position("2107", "rt-complete-2107-007")["stage_interpretation"], "wgmc")
        third = self.position("2107", "rt-complete-2107-008")
        self.assertEqual((third["relation_to_row"], third["stage_interpretation"]), ("selected_cell", "wgmc"))
        self.assertEqual(self.evidence["fulk-complete-live-oe-3sg"]["diplomatic_form"], "leofað")
        self.assertIn("not literal selected lifeþ", survey.analytical.feature_values(
            self.position("2107", "fulk-complete-live-oe-3sg"))["cell"])
        for eid in ("alignment-live-fulk-second", "alignment-live-fulk-imperative",
                    "alignment-live-rt-first", "alignment-live-rt-plural", "alignment-live-rt-kentish-genitive"):
            self.assertEqual(self.position("2107", eid)["relation_to_row"], "same_etymon_other_cell")
        for n in (13, 14, 15):
            self.assertEqual(self.position("2107", f"rt-complete-2107-{n:03d}")["relation_to_row"], "comparandum")

    def test_repeated_live_occurrences_and_revised_argument_keep_their_contexts(self):
        receipts = {r["evidence_id"]: r for r in survey.read_table(
            self.directory / "alignment-2102-2109-occurrences.tsv")}
        first, second = (receipts[eid] for eid in ("alignment-live-rt-relic-table", "alignment-live-rt-north-third"))
        self.assertEqual((first["diplomatic_form"], second["diplomatic_form"]), ("lifed", "lifed"))
        self.assertEqual((first["printed_pages"], second["printed_pages"]), ("93", "364"))
        self.assertNotEqual(first["paragraph_sha256"], second["paragraph_sha256"])
        argument = self.evidence["alignment-live-relic-stative"]["argument"]
        self.assertIn("Goering", argument)
        self.assertIn("revised edition", argument)
        self.assertIn("not a printed complete", argument)
        self.assertIn("separate", self.evidence["rt-complete-2107-021"]["argument"])
        self.assertEqual(self.evidence["ringe-complete-live-gothic"]["diplomatic_form"], "libaid")
        self.assertEqual(self.position("2107", "ringe-complete-live-gothic")["stage_interpretation"], "other")

    def test_linden_report_and_conditional_liver_warrants_do_not_settle_whole_rows(self):
        reported = self.position("2104", "alignment-linden-reported-soft")
        self.assertEqual((reported["attribution_status"], reported["stage_interpretation"]), ("reported", "unspecified"))
        self.assertEqual(self.evidence[reported["evidence_id"]]["quoted_author"], "Heidermanns")
        self.assertEqual(self.cases["linden-soft-connection"]["explanation_status"], "unestablished")
        for n in (2, 3, 4):
            p = self.position("2108", f"kroonen-core-2108-{n}")
            self.assertEqual(p["attribution_status"], "conditional")
            self.assertTrue(self.evidence[p["evidence_id"]]["argument"].startswith("Possibly"))
        self.assertEqual(self.position("2108", "kroonen-core-2108-2")["stage_interpretation"], "unspecified")
        self.assertEqual(self.position("2108", "kroonen-core-2108-4")["stage_interpretation"], "proto_norse")
        self.assertEqual(self.cases["liver-inheritance-warrants"]["explanation_status"], "analyst_inference")
        self.assertEqual(self.cases["core-2108"]["explanation_status"], "unestablished")

    def test_attestations_do_not_manufacture_reconstructions_or_new_consultations(self):
        self.assertEqual(len(self.reviews), 1452)
        self.assertEqual(sum(r["source_key"] in survey.CORE_SOURCES for r in self.reviews), 812)
        self.assertEqual(sum(f["source_key"] in survey.CORE_SOURCES for f in self.forms), 2516)
        for row in ("2107", "2108", "2109"):
            self.assertEqual(next(r for r in self.reviews if (r["row_id"], r["source_key"]) ==
                                  (row, "Fulk2018"))["status"], "discussion_only")
        loam = next(r for r in self.corpus if r["row_id"] == "2109")
        self.assertEqual(loam["input_stage"], "preoe")
        self.assertEqual(self.position("2109", "kroonen-core-2109-1")["stage_interpretation"], "unspecified")
        self.assertEqual(survey.analytical.feature_values(
            self.position("2109", "kroonen-core-2109-1"))["gender"], "masculine")
        survey.require_core_complete(self.corpus, self.sources, self.reviews)
        for row in ("2096", "2097", "2100"):
            self.assertFalse(any(r["row_id"] == row and r["source_key"] in
                                 ("Ringe2017", "Fulk2018", "RingeTaylor2014")
                                 for r in self.reviews))


class FortyEighthAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.members = [p for p in cls.tables["analyses"] if 2310 <= int(p["row_id"]) <= 2317]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_individual_finite_rows_and_shared_denominators(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (152, 108))
        self.assertEqual(sum(not p["evidence_id"].startswith("alignment48-") for p in self.members), 92)
        self.assertEqual((len(self.forms), len(self.reviews)), (6620, 1452))
        self.assertEqual(tuple(len(self.tables[n]) for n in survey.analytical.TABLES), (6948, 506, 1278))
        for row in map(str, range(2310, 2318)):
            members = [p for p in self.members if p["row_id"] == row]
            case = self.cases["core-" + row]
            self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
            self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in members})
            self.assertEqual((case["alignment_status"], case["explanation_status"]), ("bounded_limit", "unestablished"))
            self.assertTrue(case["alignment_limits"])
            self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                and survey.analytical.feature_values(p) for p in members))
        survey.analytical.require_alignment_complete(self.corpus, self.tables["comparisons"])

    def test_receipts_cannot_modify_shared_outside_source(self):
        from collections import Counter
        receipts = survey.read_table(self.directory / "alignment-2310-2317-amendments.tsv")
        self.assertEqual((len(receipts), len({(r["evidence_id"], r["field"]) for r in receipts})), (79, 79))
        self.assertEqual(Counter(r["field"] for r in receipts), dict(cell=53, argument=25, asserted_stage=1))
        for r in receipts:
            self.assertEqual(self.evidence[r["evidence_id"]][r["field"]], r["new_value"])
            self.assertNotEqual(r["old_value"], r["new_value"])
            self.assertTrue(set(survey.ids(self.evidence[r["evidence_id"]]["row_ids"])) <=
                            set(map(str, range(2310, 2318))))
            self.assertTrue(r["printed_pages"] and r["source_basis"])
        dates = [r for r in receipts if r["field"] == "asserted_stage"]
        self.assertEqual([(r["evidence_id"], r["new_value"]) for r in dates],
                         [("rt-complete-2310-003", "oe")])
        self.assertEqual(self.position("2310", "rt-complete-2310-003")["stage_interpretation"], "oe")
        self.assertEqual(self.position("2313", "fulk-complete-index-learn-stem-alternant")["stage_basis"], "unknown")

    def test_native_shared_occurrences_and_piecewise_bore_folio(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2310-2317-occurrences.tsv")
        self.assertEqual(len(receipts), 9)
        self.assertEqual({r["evidence_id"] for r in receipts}, {
            f["evidence_id"] for f in self.forms
            if f["evidence_id"].startswith("alignment48-") and f["form_kind"] != "process"})
        coordinates = set()
        for r in receipts:
            f = self.evidence[r["evidence_id"]]
            text = (survey.ROOT / f["basis"]).read_text()
            sheet = int(r["holding_sheet"])
            if f["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                block = re.split(rf"=== page {sheet:03d} ===\s*\n", text, maxsplit=1)[1]
                block = re.split(r"=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(r["paragraph"]) - 1]
            start, end = int(r["start_char"]), int(r["end_char"])
            self.assertEqual(paragraph, r["paragraph_text"])
            self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), r["paragraph_sha256"])
            self.assertEqual(paragraph[start:end], f["diplomatic_form"])
            self.assertIn((start, end), {(m.start(), m.end()) for m in re.finditer(
                rf"(?<![\w*]){re.escape(f['diplomatic_form'])}(?!\w)", paragraph)})
            coordinate = f["source_key"], sheet, r["paragraph"], start, end
            self.assertNotIn(coordinate, coordinates)
            coordinates.add(coordinate)
            self.assertEqual(f["verification"], "text_checked")
            self.assertEqual(set(survey.ids(f["row_ids"])), {"2311", "2312"} if "bore" in r["evidence_id"]
                             else {"2313", "2314"})
        bore = next(r for r in receipts if r["evidence_id"] == "alignment48-bore-kroonen-native")
        self.assertEqual((bore["printed_pages"], bore["holding_sheet"]), ("85", "123"))
        self.assertEqual(self.evidence[bore["evidence_id"]]["diplomatic_form"], "*burojan-")
        self.assertEqual(self.evidence["kroonen-core-1956-1"]["diplomatic_form"], "*burōjan-")

    def test_make_infinitives_are_not_third_singular_or_plural(self):
        for eid in ("orel-core-2117-1", "kroonen-core-2117-1",
                    "rt-complete-2310-001", "rt-complete-2310-002", "rt-complete-2310-003"):
            self.assertEqual(self.position("2310", eid)["relation_to_row"], "same_etymon_other_cell")
        self.assertIn("present PLURAL", self.evidence["alignment48-make-rt-finite"]["argument"])
        self.assertEqual(self.cases["make-origin-and-direction"]["row_ids"], "2117")
        self.assertEqual(sum(c["comparison_id"] == "make-origin-and-direction"
                             for c in self.tables["comparisons"]), 1)

    def test_bore_bases_and_strike_are_not_bore_cells(self):
        for row in ("2311", "2312"):
            self.assertEqual(self.position(row, "orel-core-1956-01")["relation_to_row"], "same_etymon_other_cell")
            self.assertEqual(self.position(row, "orel-core-2311-1")["relation_to_row"], "same_family")
            self.assertEqual(self.position(row, "alignment48-bore-kroonen-short-base")["attribution_status"], "conditional")
        self.assertEqual(self.evidence["orel-core-2311-1"]["printed_pages"], "64")
        self.assertEqual(self.evidence["alignment48-bore-orel-barjan-body"]["printed_pages"], "37")

    def test_learn_generic_ending_never_becomes_full_word_or_imperative(self):
        f = self.evidence["alignment48-learn-ringe-generic-third"]
        self.assertEqual((f["diplomatic_form"], f["form_kind"], f["printed_pages"]), ("*-nōþi", "stem", "203"))
        for row in ("2313", "2314"):
            p = self.position(row, f["evidence_id"])
            self.assertEqual(p["relation_to_row"], "comparandum")
            self.assertIn("generic fientive third singular", survey.analytical.feature_values(p)["ending"])
            self.assertEqual(self.position(row, "rt-complete-" + row + "-003")["relation_to_row"], "same_family")
            self.assertEqual(self.position(row, "rt-complete-" + row + "-007")["relation_to_row"], "same_etymon_other_cell")
            self.assertEqual(self.position(row, "orel-core-2095-3")["attribution_status"], "rejected")
            self.assertIn("declines a full class-IV table", self.evidence["alignment48-learn-ringe-classii-control"]["argument"])
            self.assertIn("probably", self.evidence["fulk-complete-learn-stem-p114"]["argument"])
            self.assertIn("root acute", self.evidence["alignment48-learn-ringe-accent"]["argument"])
        self.assertIn("not additional learn", self.position("2313", "rt-complete-2313-020")["features"])

    def test_lick_short_long_stems_and_discussion_status(self):
        for row in ("2315", "2316"):
            self.assertEqual(next(r for r in self.reviews if (r["row_id"], r["source_key"]) ==
                                  (row, "Fulk2018"))["status"], "discussion_only")
            self.assertEqual(self.position(row, "rt-complete-" + row + "-001")["relation_to_row"], "same_etymon_other_cell")
            self.assertEqual(self.evidence["rt-complete-" + row + "-001"]["diplomatic_form"], "*li/ekk6n")
            self.assertIn("short weak-II", survey.analytical.feature_values(
                self.position(row, "alignment48-lick-rt-short-suffix"))["suffix"])
        self.assertIn("Note6 on308", self.evidence["alignment48-lick-fulk-classii-control"]["argument"])
        self.assertIn("not selected lick attestations", self.evidence["alignment48-lick-fulk-classii-control"]["argument"])

    def test_show_family_and_dictionary_only_scope_preserved(self):
        self.assertEqual(self.position("2317", "kroonen-core-2186-1")["relation_to_row"], "same_etymon_other_cell")
        self.assertEqual(self.position("2317", "orel-core-2186-2")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2317", "orel-core-2186-3")["relation_to_row"], "same_family")
        for row in ("2311", "2312", "2317"):
            self.assertFalse(any(r["row_id"] == row and r["source_key"] in
                                 {"Ringe2017", "Fulk2018", "RingeTaylor2014"} for r in self.reviews))
        reasons = [r for r in self.tables["rationales"] if r["rationale_id"].startswith("r48-")]
        self.assertEqual(len(reasons), 42)
        self.assertEqual({r["reason_target"] for r in reasons}, {"position_support"})


class FortySeventhAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.members = [p for p in cls.tables["analyses"] if 2302 <= int(p["row_id"]) <= 2309]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_individual_identity_and_completion_denominators(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (174, 170))
        self.assertEqual(sum(not p["evidence_id"].startswith("alignment47-") for p in self.members), 95)
        self.assertEqual((len(self.forms), len(self.reviews)), (6620, 1452))
        self.assertEqual(tuple(len(self.tables[name]) for name in survey.analytical.TABLES), (6948, 506, 1278))
        for row in map(str, range(2302, 2310)):
            members = [p for p in self.members if p["row_id"] == row]
            case = self.cases["core-" + row]
            self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
            self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in members})
            self.assertEqual((case["alignment_status"], case["explanation_status"]), ("bounded_limit", "unestablished"))
            self.assertTrue(case["alignment_limits"])
            self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                and survey.analytical.feature_values(p) for p in members))
        survey.analytical.require_alignment_complete(self.corpus, self.tables["comparisons"])

    def test_exact_reversible_fields_and_independent_dates(self):
        from collections import Counter
        receipts = survey.read_table(self.directory / "alignment-2302-2309-amendments.tsv")
        self.assertEqual((len(receipts), len({(r["evidence_id"], r["field"]) for r in receipts})), (102, 102))
        self.assertEqual(Counter(r["field"] for r in receipts), dict(cell=92, asserted_stage=3, argument=7))
        for r in receipts:
            self.assertEqual(self.evidence[r["evidence_id"]][r["field"]], r["new_value"])
            self.assertNotEqual(r["old_value"], r["new_value"])
            self.assertTrue(r["source_basis"] and r["printed_pages"])
        dates = {r["evidence_id"]: r["new_value"] for r in receipts if r["field"] == "asserted_stage"}
        self.assertEqual(dates, {"rt-complete-2302-013": "pgmc",
                                "kroonen-core-2308-2": "wgmc_explicit", "rt-complete-2309-003": "oe"})
        self.assertEqual(self.position("2302", "rt-complete-2302-013")["attribution_status"], "conditional")
        for row, eid in (("2306", "fulk-complete-index-year"), ("2307", "fulk-complete-index-yoke"),
                         ("2308", "fulk-complete-index-youth-stem")):
            self.assertEqual(self.position(row, eid)["stage_basis"], "unknown")

    def test_native_occurrences_and_piecewise_folios(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2302-2309-occurrences.tsv")
        self.assertEqual(len(receipts), 44)
        self.assertEqual({r["evidence_id"] for r in receipts}, {
            f["evidence_id"] for f in self.forms
            if f["evidence_id"].startswith("alignment47-") and f["form_kind"] != "process"})
        coordinates = set()
        for r in receipts:
            f = self.evidence[r["evidence_id"]]
            text = (survey.ROOT / f["basis"]).read_text()
            sheet = int(r["holding_sheet"])
            if f["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if f["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(r["paragraph"]) - 1]
            start, end = int(r["start_char"]), int(r["end_char"])
            self.assertEqual(paragraph, r["paragraph_text"])
            self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), r["paragraph_sha256"])
            self.assertEqual(paragraph[start:end], f["diplomatic_form"])
            self.assertIn((start, end), {(m.start(), m.end()) for m in re.finditer(
                rf"(?<![\w*]){re.escape(f['diplomatic_form'])}(?!\w)", paragraph)})
            coordinate = f["source_key"], sheet, r["paragraph"], start, end
            self.assertNotIn(coordinate, coordinates)
            coordinates.add(coordinate)
            self.assertEqual(f["verification"], "text_checked")
        age = next(r for r in receipts if r["evidence_id"] == "alignment47-world-age-native")
        self.assertEqual((age["printed_pages"], age["holding_sheet"]), ("20", "58"))

    def test_world_compound_components_and_sister_are_distinct(self):
        self.assertEqual(self.position("2302", "kroonen-core-2302-3")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2302", "orel-core-2302-3")["relation_to_row"], "compound_component")
        for n in range(1, 10):
            self.assertEqual(self.position("2302", f"rt-complete-2302-{n:03d}")["relation_to_row"],
                             "same_etymon_citation")
        self.assertIn("sister is a separate", self.evidence["rt-complete-2302-016"]["argument"])
        self.assertEqual(self.evidence["alignment47-world-orel-man"]["printed_pages"], "463")
        self.assertEqual(self.evidence["kroonen-core-2302-6"]["diplomatic_form"], "*alþīn-")
        self.assertEqual(self.evidence["alignment47-world-age-native"]["diplomatic_form"], "*alþin-")

    def test_worm_and_wring_family_and_conditional_roots(self):
        self.assertEqual(self.position("2303", "rt-complete-2303-002")["relation_to_row"], "same_etymon_citation")
        self.assertEqual(self.position("2303", "alignment47-worm-kroonen-female")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2304", "kroonen-core-2304-2")["attribution_status"], "conditional")
        self.assertEqual(self.position("2304", "alignment47-wring-kroonen-tear")["relation_to_row"], "comparandum")
        self.assertEqual(self.evidence["alignment47-wring-orel-native"]["diplomatic_form"], "*wrenzanan")
        self.assertEqual(next(r for r in self.reviews if (r["row_id"], r["source_key"]) ==
                              ("2304", "Fulk2018"))["status"], "discussion_only")

    def test_yarn_gut_and_year_ancestral_cells(self):
        self.assertEqual(self.position("2305", "orel-core-2305-2")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2305", "rt-complete-2305-001")["stage_interpretation"],
                         "northwest_germanic")
        self.assertIn("second palatal", self.evidence["alignment47-yarn-rt-breaking"]["argument"])
        self.assertEqual(self.position("2306", "alignment47-year-kroonen-gen")["relation_to_row"],
                         "same_etymon_other_cell")
        self.assertEqual(self.evidence["alignment47-year-fulk-body"]["diplomatic_form"], '*jēra"')
        self.assertFalse(any(r["row_id"] == "2306" and r["source_key"] == "Ringe2017" for r in self.reviews))

    def test_yoke_actual_cases_and_repeated_table_sites(self):
        self.assertIn("accusative singular", self.evidence["fulk-complete-index-yoke"]["cell"])
        self.assertIn("genitive plural", self.evidence["fulk-complete-index-yoke-oblique"]["cell"])
        self.assertEqual(self.position("2307", "rt-complete-2307-003")["relation_to_row"], "selected_cell")
        self.assertEqual(self.position("2307", "rt-complete-2307-004")["relation_to_row"], "same_etymon_other_cell")
        receipts = survey.read_table(self.directory / "alignment-2302-2309-occurrences.tsv")
        repeated = [r for r in receipts if r["evidence_id"] in {
            "alignment47-yoke-ringe-nom", "alignment47-yoke-ringe-voc", "alignment47-yoke-ringe-acc"}]
        self.assertEqual(len(repeated), 3)
        self.assertEqual({r["diplomatic_form"] for r in repeated}, {"juką"})
        self.assertEqual(len({(r["paragraph"], r["start_char"]) for r in repeated}), 3)
        case = self.cases["yoke-case-conditioned-lowering-warrants"]
        self.assertEqual((case["comparability"], case["explanation_status"]), ("different_units", "unestablished"))

    def test_youth_related_adjective_ghost_dative_and_stage(self):
        self.assertEqual(self.position("2308", "orel-core-2308-2")["relation_to_row"], "same_family")
        for n in (1, 2, 3):
            self.assertEqual(self.position("2308", f"rt-complete-2308-{n:03d}")["relation_to_row"],
                             "same_etymon_citation")
        self.assertEqual(self.position("2308", "alignment47-youth-kroonen-ghost")["attribution_status"], "rejected")
        self.assertEqual(self.evidence["alignment47-youth-kroonen-dative"]["diplomatic_form"], "jundai")
        self.assertEqual(next(c for c in self.corpus if c["row_id"] == "2308")["input_stage"], "pwgmc")
        case = self.cases["youth-velar-origin-warrants"]
        self.assertEqual((case["comparability"], case["explanation_status"]),
                         ("substantive_difference", "unestablished"))

    def test_make_shared_source_other_cells_and_existing_case(self):
        for eid in ("kroonen-core-2117-1", "orel-core-2117-1", "rt-complete-2309-001"):
            self.assertEqual(self.position("2309", eid)["relation_to_row"], "same_etymon_other_cell")
        self.assertEqual(self.evidence["kroonen-core-2117-1"]["cell"],
                         "incidental weak make verb, not adjective headword")
        receipts = survey.read_table(self.directory / "alignment-2302-2309-amendments.tsv")
        self.assertFalse(any(r["evidence_id"] in {"kroonen-core-2117-1", "orel-core-2117-1"} for r in receipts))
        self.assertEqual(self.position("2309", "rt-complete-2309-003")["stage_interpretation"], "oe")
        case = self.cases["make-origin-and-direction"]
        self.assertEqual((case["row_ids"], case["explanation_status"]), ("2117", "analyst_inference"))
        self.assertEqual(sum(c["comparison_id"] == "make-origin-and-direction"
                             for c in self.tables["comparisons"]), 1)
        new = [r for r in self.tables["rationales"] if r["rationale_id"].startswith("r47-")]
        self.assertEqual(len(new), 35)
        self.assertEqual({r["reason_target"] for r in new}, {"position_support"})


class FortySixthAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.members = [p for p in cls.tables["analyses"] if 2294 <= int(p["row_id"]) <= 2301]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_all_individual_identities_and_precise_core_limits(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (126, 124))
        self.assertEqual(sum(not p["evidence_id"].startswith("alignment46-") for p in self.members), 55)
        self.assertEqual((len(self.forms), len(self.reviews)), (6620, 1452))
        self.assertEqual(tuple(len(self.tables[name]) for name in survey.analytical.TABLES), (6948, 506, 1278))
        for row in map(str, range(2294, 2302)):
            members = [p for p in self.members if p["row_id"] == row]
            case = self.cases["core-" + row]
            self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
            self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in members})
            self.assertEqual((case["alignment_status"], case["explanation_status"]), ("bounded_limit", "unestablished"))
            self.assertTrue(case["alignment_limits"])
            self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                and survey.analytical.feature_values(p) for p in members))
        survey.analytical.require_alignment_complete(self.corpus, self.tables["comparisons"])

    def test_reversible_fields_and_body_backed_dates(self):
        from collections import Counter
        receipts = survey.read_table(self.directory / "alignment-2294-2301-amendments.tsv")
        self.assertEqual((len(receipts), len({(r["evidence_id"], r["field"]) for r in receipts})), (58, 58))
        self.assertEqual(Counter(r["field"] for r in receipts), dict(cell=55, asserted_stage=3))
        for r in receipts:
            self.assertEqual(self.evidence[r["evidence_id"]][r["field"]], r["new_value"])
            self.assertNotEqual(r["old_value"], r["new_value"])
            self.assertTrue(r["source_basis"] and r["printed_pages"])
        dates = {r["evidence_id"]: r["new_value"] for r in receipts if r["field"] == "asserted_stage"}
        self.assertEqual(dates, dict.fromkeys((
            "fulk-complete-index-wind-participle", "fulk-complete-index-wolf",
            "fulk-complete-index-wool-infix"), "pgmc"))
        for row, eid in (("2299", "fulk-complete-index-wonder"), ("2300", "fulk-complete-index-wool-stem")):
            self.assertEqual(self.position(row, eid)["stage_basis"], "unknown")
        self.assertEqual(self.evidence["fulk-complete-index-wolf"]["diplomatic_form"], "wulfaz")
        self.assertEqual(self.evidence["alignment46-wolf-fulk-body"]["diplomatic_form"], "*wulfaz")

    def test_native_occurrences_are_unique_whole_token_coordinates(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2294-2301-occurrences.tsv")
        self.assertEqual(len(receipts), 37)
        self.assertEqual({r["evidence_id"] for r in receipts}, {
            f["evidence_id"] for f in self.forms
            if f["evidence_id"].startswith("alignment46-") and f["form_kind"] != "process"})
        coordinates = set()
        for r in receipts:
            f = self.evidence[r["evidence_id"]]
            text = (survey.ROOT / f["basis"]).read_text()
            sheet = int(r["holding_sheet"])
            if f["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if f["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(r["paragraph"]) - 1]
            start, end = int(r["start_char"]), int(r["end_char"])
            self.assertEqual(paragraph, r["paragraph_text"])
            self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), r["paragraph_sha256"])
            self.assertEqual(paragraph[start:end], f["diplomatic_form"])
            self.assertIn((start, end), {(m.start(), m.end()) for m in re.finditer(
                rf"(?<![\w*]){re.escape(f['diplomatic_form'])}(?!\w)", paragraph)})
            coordinate = f["source_key"], sheet, r["paragraph"], start, end
            self.assertNotIn(coordinate, coordinates)
            coordinates.add(coordinate)
            self.assertEqual(f["verification"], "text_checked")

    def test_wind_weather_causative_and_participle_are_distinct(self):
        self.assertEqual(self.position("2294", "ringe-complete-wind-causative")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2294", "alignment46-wind-fulk-participle")["relation_to_row"],
                         "same_etymon_other_cell")
        self.assertEqual(self.position("2294", "alignment46-wind-ringe-verb")["stage_basis"], "unknown")
        self.assertIn("Weather noun", self.evidence["alignment46-wind-kroonen-family"]["argument"])
        self.assertEqual(next(r for r in self.reviews if (r["row_id"], r["source_key"]) ==
                              ("2294", "Cercignani1980"))["status"], "discussion_only")
        winter = self.position("2295", "rt-complete-2295-004")
        self.assertEqual((winter["relation_to_row"], winter["stage_interpretation"]), ("same_etymon_citation", "oe"))
        self.assertEqual(next(r for r in self.reviews if (r["row_id"], r["source_key"]) ==
                              ("2295", "Fulk2018"))["status"], "discussion_only")
        self.assertEqual(self.evidence["alignment46-winter-fulk-plural"]["form_kind"], "attestation")

    def test_withy_wold_families_and_dictionary_only_scope(self):
        for n in (1, 2, 3, 4):
            self.assertEqual(self.position("2296", f"kroonen-core-2296-{n}")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2296", "orel-core-2296-3")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2296", "kroonen-core-2296-4")["attribution_status"], "conditional")
        self.assertEqual(self.evidence["kroonen-core-2296-4"]["diplomatic_form"], "*ueh₁i-mon-(?)")
        for row in ("2296", "2297"):
            self.assertFalse(any(r["row_id"] == row and r["source_key"] in
                                 ("Ringe2017", "Fulk2018", "RingeTaylor2014") for r in self.reviews))
        withy = next(c for c in self.corpus if c["row_id"] == "2296")
        self.assertEqual((withy["proto"], withy["protoform"]), ("*wáiθiz", "*wḯθagą"))
        self.assertEqual(self.evidence["alignment46-wold-kroonen-native"]["diplomatic_form"], "*walpu-")
        self.assertEqual(self.evidence["kroonen-core-2297-1"]["diplomatic_form"], "*walþu-")

    def test_wolf_counterfactual_and_scoped_source_explicit_warrant(self):
        self.assertEqual(self.evidence["alignment46-wolf-kroonen-expected"]["diplomatic_form"], "**wulhwaz")
        self.assertEqual(self.position("2298", "alignment46-wolf-kroonen-expected")["attribution_status"], "rejected")
        self.assertEqual(self.position("2298", "alignment46-wolf-kroonen-female")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2298", "alignment46-wolf-ringe-vocative")["relation_to_row"],
                         "same_etymon_other_cell")
        case = self.cases["wolf-labialization-regularity-warrants"]
        self.assertEqual((case["comparability"], case["explanation_status"]),
                         ("substantive_difference", "source_explicit"))
        reasons = [r for r in self.tables["rationales"] if r["rationale_id"].startswith("r46-")]
        self.assertEqual(len(reasons), 35)
        explanations = [r for r in reasons if r["reason_target"] == "divergence_explanation"]
        self.assertEqual(len(explanations), 1)
        self.assertEqual(explanations[0]["comparison_ids"], case["comparison_id"])
        self.assertEqual(len(survey.ids(explanations[0]["analysis_ids"])), 2)
        self.assertIn("not a named Kroonen2013 rebuttal", case["conclusion"])
        self.assertEqual(self.cases["core-2298"]["explanation_status"], "unestablished")
        self.assertIn("xxxii-xxxiii", self.evidence["alignment46-wolf-kroonen-female-chronology"]["printed_pages"])

    def test_wonder_membership_and_wool_cells_do_not_merge_dates(self):
        self.assertEqual(next(r for r in self.reviews if (r["row_id"], r["source_key"]) ==
                              ("2299", "Kroonen2013"))["status"], "no_form_found")
        self.assertEqual(self.position("2299", "orel-core-2299-2")["relation_to_row"], "same_family")
        self.assertEqual(self.evidence["alignment46-wonder-fulk-body"]["diplomatic_form"], "*wundraz")
        self.assertEqual(self.position("2299", "alignment46-wonder-fulk-body")["stage_basis"], "unknown")
        self.assertEqual(self.position("2299", "rt-complete-2299-001")["stage_interpretation"], "northwest_germanic")
        self.assertEqual(self.position("2300", "kroonen-core-2300-2")["relation_to_row"], "same_etymon_citation")
        self.assertEqual(self.position("2300", "kroonen-core-2300-3")["relation_to_row"], "same_etymon_other_cell")
        for eid in ("ringe-system-wool-acc", "ringe-complete-wool-acc"):
            self.assertEqual(self.evidence[eid]["diplomatic_form"], "*wullǭ")
            self.assertEqual(self.position("2300", eid)["relation_to_row"], "same_etymon_other_cell")
        self.assertEqual(self.position("2300", "alignment46-wool-ringe-pnwgmc")["stage_interpretation"],
                         "northwest_germanic")
        self.assertEqual(self.position("2300", "rt-complete-2300-003")["stage_basis"], "unknown")
        for n in (1, 2, 4, 5):
            self.assertEqual(self.position("2300", f"rt-complete-2300-{n:03d}")["relation_to_row"], "comparandum")
        self.assertEqual(self.evidence["alignment46-wool-fulk-ancestor"]["diplomatic_form"], "*h₂ulh₂-n-eh₂")

    def test_word_conditional_laryngeal_and_dictionary_preservation(self):
        p = self.position("2301", "alignment46-word-kroonen-ancestor")
        self.assertEqual((p["attribution_status"], p["stage_basis"]), ("conditional", "unknown"))
        self.assertEqual(self.position("2301", "ringe-complete-word")["stage_interpretation"], "pgmc")
        self.assertIn("fate separate", self.evidence["alignment46-word-kroonen-laryngeal"]["argument"])
        self.assertEqual(sum(r["source_key"] in survey.CORE_SOURCES for r in self.reviews), 812)
        self.assertEqual(sum(f["source_key"] in survey.CORE_SOURCES for f in self.forms), 2516)


class FortyFifthAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.members = [p for p in cls.tables["analyses"] if 2286 <= int(p["row_id"]) <= 2293]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_individual_identities_and_bounded_limits(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (174, 168))
        self.assertEqual(sum(not p["evidence_id"].startswith("alignment45-") for p in self.members), 92)
        self.assertEqual((len(self.forms), len(self.reviews)), (6620, 1452))
        self.assertEqual(tuple(len(self.tables[name]) for name in survey.analytical.TABLES), (6948, 506, 1278))
        for row in map(str, range(2286, 2294)):
            case = self.cases["core-" + row]
            members = [p for p in self.members if p["row_id"] == row]
            self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
            self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in members})
            self.assertEqual((case["alignment_status"], case["explanation_status"]),
                             ("bounded_limit", "unestablished"))
            self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                and survey.analytical.feature_values(p) for p in members))

    def test_exact_reversible_fields_and_explicit_dates(self):
        from collections import Counter
        receipts = survey.read_table(self.directory / "alignment-2286-2293-amendments.tsv")
        self.assertEqual((len(receipts), len({(r["evidence_id"], r["field"]) for r in receipts})), (102, 102))
        self.assertEqual(Counter(r["field"] for r in receipts), dict(cell=91, asserted_stage=10, argument=1))
        for r in receipts:
            self.assertEqual(self.evidence[r["evidence_id"]][r["field"]], r["new_value"])
            self.assertNotEqual(r["old_value"], r["new_value"])
            self.assertTrue(r["source_basis"] and r["printed_pages"])
        self.assertFalse(any(r["field"] in ("confidence", "verification", "diplomatic_form", "row_ids")
                             for r in receipts))
        self.assertEqual(self.position("2292", "ringe-complete-will-verb")["stage_interpretation"], "pgmc")
        for eid in ("rt-complete-2292-002", "rt-complete-2292-006", "rt-complete-2292-007",
                    "rt-complete-2292-008", "rt-complete-2292-010", "rt-complete-2292-013"):
            self.assertEqual(self.position("2292", eid)["stage_interpretation"], "pwgmc")

    def test_native_occurrences_are_independent_whole_token_spans(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2286-2293-occurrences.tsv")
        self.assertEqual(len(receipts), 48)
        self.assertEqual({r["evidence_id"] for r in receipts}, {
            f["evidence_id"] for f in self.forms
            if f["evidence_id"].startswith("alignment45-") and f["form_kind"] != "process"})
        coordinates = set()
        for r in receipts:
            f = self.evidence[r["evidence_id"]]
            text = (survey.ROOT / f["basis"]).read_text()
            sheet = int(r["holding_sheet"])
            if f["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if f["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(r["paragraph"]) - 1]
            start, end = int(r["start_char"]), int(r["end_char"])
            self.assertEqual(paragraph, r["paragraph_text"])
            self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), r["paragraph_sha256"])
            self.assertEqual(paragraph[start:end], f["diplomatic_form"])
            self.assertIn((start, end), {(m.start(), m.end()) for m in re.finditer(
                rf"(?<![\w*]){re.escape(f['diplomatic_form'])}(?!\w)", paragraph)})
            coordinate = f["source_key"], sheet, r["paragraph"], start, end
            self.assertNotIn(coordinate, coordinates)
            coordinates.add(coordinate)

    def test_whine_whore_and_wield_families_are_not_selected_cells(self):
        for row, eid in (("2286", "rt-complete-2286-002"), ("2287", "orel-core-2287-2"),
                         ("2289", "rt-complete-2289-001"), ("2289", "rt-complete-2289-002")):
            self.assertEqual(self.position(row, eid)["relation_to_row"], "same_family")
        self.assertEqual(self.position("2289", "kroonen-core-2289-2")["relation_to_row"], "same_etymon_other_cell")
        self.assertFalse(any(r["row_id"] == "2287" and r["source_key"] in
                             ("Ringe2017", "Fulk2018", "RingeTaylor2014") for r in self.reviews))
        whine = next(c for c in self.corpus if c["row_id"] == "2286")
        self.assertEqual((whine["proto"], whine["protoform"]), ("*wainōjaną", "*xwḯnaną"))

    def test_widow_ancestral_cells_and_wife_plural(self):
        for eid in ("alignment45-widow-ringe-pie-citation", "alignment45-widow-ringe-pie-alternant"):
            self.assertEqual(self.position("2288", eid)["stage_interpretation"], "pie")
        self.assertEqual(self.position("2288", "alignment45-widow-kroonen-widower")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2288", "rt-complete-2288-002")["stage_basis"], "unknown")
        self.assertEqual(self.position("2290", "kroonen-core-2290-1")["relation_to_row"], "same_etymon_citation")
        self.assertEqual(self.position("2290", "rt-complete-2290-001")["relation_to_row"], "same_etymon_other_cell")
        self.assertIn("plural", self.evidence["alignment45-wife-rt-plural"]["cell"])

    def test_wight_date_does_not_resolve_weight_identity(self):
        for eid in ("fulk-complete-index-wight-identity-question", "alignment45-wight-fulk-body"):
            p = self.position("2291", eid)
            self.assertEqual((p["relation_to_row"], p["stage_interpretation"]), ("unresolved", "pgmc"))
            self.assertIn("weight", self.evidence[eid]["cell"])
        self.assertEqual(self.evidence["fulk-complete-index-wight-identity-question"]["diplomatic_form"], "wixtiz")
        self.assertEqual(self.evidence["alignment45-wight-fulk-body"]["diplomatic_form"], "*wixtiz")
        self.assertEqual(self.position("2291", "rt-complete-2291-004")["stage_interpretation"], "oe")

    def test_will_paradigm_uncertainty_and_nominal_shared_evidence(self):
        f = self.evidence["alignment45-will-ringe-first-sg"]
        self.assertEqual(f["diplomatic_form"], "wiljų")
        self.assertEqual(self.evidence["alignment45-will-ringe-first-sg-ending"]["diplomatic_form"], "-į̄?")
        self.assertIn("(?)", self.evidence["alignment45-will-ringe-second-dual"]["cell"])
        self.assertFalse(any("third-dual" in f["evidence_id"] for f in self.forms))
        for row, relation in (("2292", "same_etymon_other_cell"), ("2293", "same_family")):
            p = self.position(row, "ringe-complete-will-optative")
            self.assertEqual((p["relation_to_row"], p["stage_interpretation"]), (relation, "pgmc"))
        for n in (15, 16):
            self.assertEqual(self.position("2292", f"rt-complete-2292-{n:03d}")["relation_to_row"], "comparandum")
        self.assertEqual(next(r for r in self.reviews if (r["row_id"], r["source_key"]) ==
                              ("2293", "Fulk2018"))["status"], "discussion_only")

    def test_focused_warrants_do_not_claim_exclusive_opposition_or_cause(self):
        reasons = [r for r in self.tables["rationales"] if r["rationale_id"].startswith("r45-")]
        self.assertEqual(len(reasons), 34)
        self.assertEqual({r["reason_target"] for r in reasons}, {"position_support"})
        for cid in ("will-past-formation-warrants", "will-anglian-warrants"):
            self.assertEqual((self.cases[cid]["comparability"], self.cases[cid]["explanation_status"]),
                             ("substantive_difference", "unestablished"))
        self.assertIn("possible choose mixture", self.evidence["alignment45-will-fulk-anglian-warrant"]["argument"])
        self.assertEqual(sum(r["source_key"] in survey.CORE_SOURCES for r in self.reviews), 812)
        self.assertEqual(sum(f["source_key"] in survey.CORE_SOURCES for f in self.forms), 2516)


class FortyFourthAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.members = [p for p in cls.tables["analyses"] if 2278 <= int(p["row_id"]) <= 2285]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_individual_identities_and_bounded_core_limits(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (124, 120))
        self.assertEqual(sum(not p["evidence_id"].startswith("alignment44-") for p in self.members), 56)
        self.assertEqual((len(self.forms), len(self.reviews)), (6620, 1452))
        self.assertEqual(tuple(len(self.tables[name]) for name in survey.analytical.TABLES), (6948, 506, 1278))
        for row in map(str, range(2278, 2286)):
            case = self.cases["core-" + row]
            members = [p for p in self.members if p["row_id"] == row]
            self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
            self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in members})
            self.assertEqual((case["alignment_status"], case["explanation_status"]),
                             ("bounded_limit", "unestablished"))
            self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                and survey.analytical.feature_values(p) for p in members))
        whale = next(c for c in self.corpus if c["row_id"] == "2284")
        self.assertEqual((whale["proto"], whale["protoform"], whale["input_stage"]),
                         ("*wálaz", "*xwálaz", "pgmc"))
        survey.analytical.require_alignment_complete(self.corpus, self.tables["comparisons"])

    def test_exact_source_fields_and_local_dates(self):
        from collections import Counter
        receipts = survey.read_table(self.directory / "alignment-2278-2285-amendments.tsv")
        self.assertEqual((len(receipts), len({(r["evidence_id"], r["field"]) for r in receipts})), (60, 60))
        self.assertEqual(Counter(r["field"] for r in receipts), dict(cell=56, asserted_stage=3, argument=1))
        for r in receipts:
            self.assertEqual(self.evidence[r["evidence_id"]][r["field"]], r["new_value"])
            self.assertNotEqual(r["old_value"], r["new_value"])
            self.assertTrue(r["printed_pages"] and r["source_basis"])
        self.assertFalse(any(r["field"] in ("confidence", "verification", "diplomatic_form", "row_ids")
                             for r in receipts))
        dates = {r["evidence_id"]: r["new_value"] for r in receipts if r["field"] == "asserted_stage"}
        self.assertEqual(dates, {"rt-complete-2278-002": "pgmc", "rt-complete-2278-006": "pgmc",
                                 "rt-complete-2284-005": "northwest_germanic"})
        for eid in ("rt-complete-2278-002", "rt-complete-2278-006"):
            self.assertEqual(self.position("2278", eid)["stage_interpretation"], "pgmc")
            self.assertEqual(self.position("2278", eid)["relation_to_row"], "same_etymon_other_cell")

    def test_native_paragraph_hashes_and_unicode_whole_token_spans(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2278-2285-occurrences.tsv")
        self.assertEqual(len(receipts), 41)
        self.assertEqual({r["evidence_id"] for r in receipts}, {
            f["evidence_id"] for f in self.forms
            if f["evidence_id"].startswith("alignment44-") and f["form_kind"] != "process"})
        for r in receipts:
            f = self.evidence[r["evidence_id"]]
            text = (survey.ROOT / f["basis"]).read_text()
            sheet = int(r["holding_sheet"])
            if f["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if f["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(r["paragraph"]) - 1]
            start, end = int(r["start_char"]), int(r["end_char"])
            self.assertEqual(paragraph, r["paragraph_text"])
            self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), r["paragraph_sha256"])
            self.assertEqual(paragraph[start:end], f["diplomatic_form"])
            self.assertIn((start, end), {(m.start(), m.end()) for m in re.finditer(
                rf"(?<![\w*]){re.escape(f['diplomatic_form'])}(?!\w)", paragraph)})
            self.assertEqual((f["verification"], f["printed_pages"]), ("text_checked", r["printed_pages"]))

    def test_weapon_focused_rejection_is_not_named_rebuttal_or_whole_row_cause(self):
        reasons = [r for r in self.tables["rationales"] if r["rationale_id"].startswith("r44-")]
        self.assertEqual(len(reasons), 28)
        divergence = [r for r in reasons if r["reason_target"] == "divergence_explanation"]
        self.assertEqual(len(divergence), 1)
        r = divergence[0]
        self.assertEqual((r["comparison_ids"], r["support_mode"]), ("weapon-n-stem-warrants", "source_explicit"))
        self.assertIn("unattested n-stem", r["statement"])
        self.assertIn("not a direct named rebuttal", r["statement"])
        positions = {p["analysis_id"]: p for p in self.members}
        self.assertEqual({self.evidence[positions[mid]["evidence_id"]]["source_key"]
                          for mid in survey.ids(r["analysis_ids"])}, {"Kroonen2013", "Ringe2017"})
        self.assertEqual(self.cases["weapon-n-stem-warrants"]["explanation_status"], "source_explicit")
        self.assertEqual(self.cases["weather-cognate-warrants"]["explanation_status"], "unestablished")
        self.assertEqual(self.cases["core-2278"]["explanation_status"], "unestablished")

    def test_actual_fulk_weapon_plural_and_reversible_owner(self):
        owners = survey.read_table(self.directory / "alignment-2278-2285-owner-amendments.tsv")
        self.assertEqual(len(owners), 1)
        self.assertEqual(tuple(owners[0][k] for k in
                               ("row_id", "source_key", "field", "old_value", "new_value", "printed_pages")),
                         ("2278", "Fulk2018", "status", "discussion_only", "evidence_found", "93"))
        self.assertEqual(next(r for r in self.reviews if (r["row_id"], r["source_key"]) ==
                              ("2278", "Fulk2018"))["status"], "evidence_found")
        f = self.evidence["alignment44-weapon-fulk-plural"]
        self.assertEqual((f["diplomatic_form"], f["printed_pages"]), ("*wēpnu", "93"))
        p = self.position("2278", f["evidence_id"])
        self.assertEqual((p["stage_interpretation"], p["stage_basis"]), ("unspecified", "unknown"))
        self.assertIn("Nuclearization", self.evidence["fulk-complete-weapon-metre"]["argument"])
        self.assertEqual(self.position("2278", "alignment44-weapon-fulk-facen")["relation_to_row"], "comparandum")
        self.assertEqual(sum(r["source_key"] in survey.CORE_SOURCES for r in self.reviews), 812)
        self.assertEqual(sum(f["source_key"] in survey.CORE_SOURCES for f in self.forms), 2516)

    def test_weasel_adjective_and_weather_ancestral_cells(self):
        self.assertEqual(self.position("2279", "orel-core-2279-2")["relation_to_row"], "same_family")
        self.assertEqual(next(r for r in self.reviews if (r["row_id"], r["source_key"]) ==
                              ("2279", "Kroonen2013"))["status"], "no_form_found")
        for n, relation in ((3, "same_etymon_citation"), (4, "same_etymon_other_cell")):
            p = self.position("2280", f"kroonen-core-2280-{n}")
            self.assertEqual((p["relation_to_row"], p["stage_interpretation"], p["attribution_status"]),
                             (relation, "pre_germanic", "conditional"))
        for row in ("2279", "2282", "2283"):
            self.assertFalse(any(r["row_id"] == row and r["source_key"] in
                                 ("Ringe2017", "Fulk2018", "RingeTaylor2014") for r in self.reviews))

    def test_weave_dialects_west_formation_and_wether_are_distinct(self):
        self.assertEqual(self.position("2281", "rt-complete-2281-003")["relation_to_row"], "same_etymon_citation")
        self.assertIn("Mercian", self.evidence["rt-complete-2281-003"]["cell"])
        self.assertEqual(self.position("2281", "rt-complete-2281-004")["relation_to_row"], "selected_cell")
        self.assertEqual(self.position("2282", "kroonen-core-2282-1")["relation_to_row"], "same_family")
        self.assertIn("not exact selected", self.evidence["kroonen-core-2282-1"]["cell"])
        self.assertIn("native adv.", self.evidence["kroonen-core-2283-1"]["cell"])
        self.assertIn("year-root", self.evidence["alignment44-wether-kroonen-year-warrant"]["argument"])

    def test_whale_quasi_date_and_while_family_do_not_contaminate_each_other(self):
        p = self.position("2284", "alignment44-whale-kroonen-skin")
        self.assertEqual((p["stage_interpretation"], p["stage_basis"], p["attribution_status"]),
                         ("unspecified", "unknown", "conditional"))
        self.assertEqual(self.evidence[p["evidence_id"]]["diplomatic_form"], "*hwaljōn-")
        self.assertEqual(self.position("2284", "rt-complete-2284-005")["stage_interpretation"], "northwest_germanic")
        self.assertEqual(self.position("2284", "rt-complete-2284-008")["stage_basis"], "unknown")
        self.assertEqual(self.position("2285", "alignment44-while-kroonen-stay")["relation_to_row"], "same_family")
        self.assertNotIn("quasi", self.evidence["alignment44-while-kroonen-ancestry"]["argument"])
        while_row = next(c for c in self.corpus if c["row_id"] == "2285")
        self.assertEqual((while_row["proto"], while_row["protoform"]), ("*xwī́lō", "*xwḯlō"))


class FortyThirdAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.members = [p for p in cls.tables["analyses"] if 2270 <= int(p["row_id"]) <= 2277]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_all_identities_have_individual_cells_without_adopting_science(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (184, 179))
        self.assertEqual(sum(not p["evidence_id"].startswith("alignment43-") for p in self.members), 111)
        self.assertEqual((len(self.forms), len(self.reviews)), (6620, 1452))
        self.assertEqual(tuple(len(self.tables[name]) for name in survey.analytical.TABLES), (6948, 506, 1278))
        for row in map(str, range(2270, 2278)):
            case = self.cases["core-" + row]
            members = [p for p in self.members if p["row_id"] == row]
            self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
            self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in members})
            self.assertEqual((case["alignment_status"], case["explanation_status"]),
                             ("bounded_limit", "unestablished"))
            self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                and survey.analytical.feature_values(p) for p in members))
        water = next(c for c in self.corpus if c["row_id"] == "2274")
        self.assertEqual((water["proto"], water["protoform"], water["input_stage"]),
                         ("*wátną", "*wátōr", "pgmc"))

    def test_exact_annotation_receipts_preserve_shared_source_and_certification(self):
        from collections import Counter
        receipts = survey.read_table(self.directory / "alignment-2270-2277-amendments.tsv")
        self.assertEqual((len(receipts), len({(r["evidence_id"], r["field"]) for r in receipts})), (113, 113))
        self.assertEqual(Counter(r["field"] for r in receipts),
                         dict(cell=108, argument=3, form_kind=1, asserted_stage=1))
        for r in receipts:
            self.assertEqual(self.evidence[r["evidence_id"]][r["field"]], r["new_value"])
            self.assertNotEqual(r["old_value"], r["new_value"])
            self.assertTrue(r["printed_pages"] and r["source_basis"])
        self.assertFalse(any(r["field"] in ("confidence", "verification", "diplomatic_form", "row_ids")
                             or r["evidence_id"] == "kroonen-core-2270-1" for r in receipts))
        outside = next(p for p in self.tables["analyses"]
                       if (p["row_id"], p["evidence_id"]) == ("2269", "kroonen-core-2270-1"))
        self.assertEqual(outside["relation_to_row"], "same_family")
        self.assertEqual(self.position("2270", "kroonen-core-2270-1")["relation_to_row"], "same_etymon_citation")

    def test_native_receipts_are_exact_whole_token_occurrences(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2270-2277-occurrences.tsv")
        self.assertEqual(len(receipts), 39)
        self.assertEqual({r["evidence_id"] for r in receipts}, {
            f["evidence_id"] for f in self.forms
            if f["evidence_id"].startswith("alignment43-") and f["form_kind"] != "process"})
        for r in receipts:
            f = self.evidence[r["evidence_id"]]
            text = (survey.ROOT / f["basis"]).read_text()
            sheet = int(r["holding_sheet"])
            if f["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if f["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(r["paragraph"]) - 1]
            start, end = int(r["start_char"]), int(r["end_char"])
            self.assertEqual(paragraph, r["paragraph_text"])
            self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), r["paragraph_sha256"])
            self.assertEqual(paragraph[start:end], f["diplomatic_form"])
            self.assertIn((start, end), {(m.start(), m.end()) for m in re.finditer(
                rf"(?<![\w*]){re.escape(f['diplomatic_form'])}(?!\w)", paragraph)})
            self.assertEqual((f["verification"], f["printed_pages"]), ("text_checked", r["printed_pages"]))

    def test_throw_become_and_metalinguistic_label_are_distinct(self):
        for n, relation in ((3, "comparandum"), (5, "same_etymon_citation"), (6, "comparandum")):
            self.assertEqual(self.position("2270", f"rt-complete-2270-{n:03d}")["relation_to_row"], relation)
        self.assertEqual(self.evidence["rt-complete-2270-003"]["form_kind"], "stem")
        self.assertIn("feolan", self.evidence["rt-complete-2270-003"]["cell"])
        for n, grade in ((1, "e"), (2, "i"), (3, "a"), (4, "u")):
            p = self.position("2270", f"ringe-system-warp-{n}")
            self.assertEqual(survey.analytical.feature_values(p)["vocalism"], grade)
            self.assertEqual(p["stage_interpretation"], "pgmc")
        self.assertEqual(self.evidence["alignment43-throw-rt-ws-third"]["diplomatic_form"], "towierpd")
        self.assertIn("suspending", self.evidence["alignment43-throw-ringe-law-warrant"]["argument"])
        self.assertFalse(any(r["row_id"] == "2270" and r["source_key"] == "Fulk2018" for r in self.reviews))

    def test_wart_callus_and_wasp_gender_keep_dictionary_limits(self):
        self.assertEqual(self.position("2271", "alignment43-wart-kroonen-callus")["relation_to_row"], "same_family")
        self.assertEqual(self.evidence["alignment43-wart-orel-oe"]["diplomatic_form"], "wearte")
        self.assertEqual(self.position("2273", "alignment43-wasp-orel-weave")["relation_to_row"], "same_family")
        self.assertIn("transferred", self.evidence["alignment43-wasp-ringe-oe"]["cell"])
        self.assertEqual(next(r for r in self.reviews if (r["row_id"], r["source_key"]) ==
                              ("2273", "Kroonen2013"))["status"], "no_form_found")
        for row in ("2271", "2275"):
            self.assertFalse(any(r["row_id"] == row and r["source_key"] in
                                 ("Ringe2017", "Fulk2018", "RingeTaylor2014") for r in self.reviews))

    def test_actual_wash_quotation_has_one_reversible_status_upgrade(self):
        owners = survey.read_table(self.directory / "alignment-2270-2277-owner-amendments.tsv")
        self.assertEqual(len(owners), 1)
        self.assertEqual(tuple(owners[0][k] for k in
                               ("row_id", "source_key", "field", "old_value", "new_value", "printed_pages")),
                         ("2272", "Fulk2018", "status", "discussion_only", "evidence_found", "249"))
        self.assertEqual(next(r for r in self.reviews if (r["row_id"], r["source_key"]) ==
                              ("2272", "Fulk2018"))["status"], "evidence_found")
        f = self.evidence["alignment43-wash-fulk-pgmc"]
        self.assertEqual((f["diplomatic_form"], f["printed_pages"]), ('*waskana"', "249"))
        self.assertIn("Bammesberger", f["quoted_author"])
        self.assertEqual(self.position("2272", f["evidence_id"])["attribution_status"], "reported")
        self.assertEqual(self.position("2272", "alignment43-wash-fulk-base")["stage_interpretation"], "pie")
        self.assertIn("schwa secundum", self.evidence["alignment43-wash-fulk-derivation"]["argument"])
        for row in ("2272", "2274"):
            self.assertEqual(self.position(row, "fulk-complete-wash-water-proposal")["attribution_status"], "reported")
        self.assertEqual(sum(r["source_key"] in survey.CORE_SOURCES for r in self.reviews), 812)
        self.assertEqual(sum(f["source_key"] in survey.CORE_SOURCES for f in self.forms), 2516)

    def test_water_cases_collective_and_qualified_final_r_are_independent(self):
        self.assertEqual(self.position("2274", "alignment43-water-ringe-collective")["stage_interpretation"], "pie")
        self.assertEqual(self.position("2274", "alignment43-water-ringe-plural-stem")["attribution_status"], "conditional")
        self.assertEqual(self.position("2274", "alignment43-water-fulk-body-long")["stage_basis"], "unknown")
        self.assertIn("perhaps", self.evidence["alignment43-water-fulk-body-long"]["cell"])
        for label, literal in (("gen-syncopated", "weetres"), ("gen-leveled", "weeteres"),
                               ("pl-short", "wetru"), ("pl-leveled", "weeteru")):
            eid = "alignment43-water-rt-" + label
            self.assertEqual(self.evidence[eid]["diplomatic_form"], literal)
            self.assertEqual(self.position("2274", eid)["relation_to_row"], "same_etymon_other_cell")
        self.assertIn("unattested", self.evidence["alignment43-water-fulk-paradigm"]["argument"])
        self.assertIn("not his assumption", self.evidence["alignment43-water-fulk-paradigm"]["argument"])

    def test_wax_alternatives_and_grow_priority_do_not_merge_homographs(self):
        self.assertIn("intra-author", self.evidence["alignment43-wax-kroonen-formation"]["argument"])
        weak = self.position("2276", "alignment43-grow-orel-weak-wax")
        self.assertEqual(weak["relation_to_row"], "comparandum")
        self.assertIn("Second homograph II", self.evidence[weak["evidence_id"]]["cell"])
        intensive = self.position("2276", "alignment43-grow-ringe-intensive")
        self.assertEqual((intensive["stage_interpretation"], intensive["attribution_status"]), ("other", "conditional"))
        self.assertEqual(self.position("2276", "alignment43-grow-ringe-thematic")["attribution_status"], "rejected")
        self.assertIn("Mailhammer", self.evidence["alignment43-grow-fulk-actual-stem"]["quoted_author"])
        for label in ("mercian-third", "ws-second", "ws-third"):
            self.assertEqual(self.position("2276", "alignment43-grow-rt-" + label)["relation_to_row"],
                             "same_etymon_other_cell")

    def test_way_noun_is_not_carry_or_long_vowel_wave(self):
        self.assertEqual(self.position("2277", "alignment43-way-kroonen-carry")["relation_to_row"], "same_family")
        self.assertEqual(self.evidence["alignment43-way-orel-native"]["diplomatic_form"], "*wezaz")
        self.assertIn("not wave", self.evidence["rt-complete-2277-002"]["cell"])
        self.assertEqual(self.position("2277", "rt-complete-2277-002")["stage_interpretation"], "pwgmc")

    def test_focused_warrants_are_not_whole_row_causes(self):
        reasons = [r for r in self.tables["rationales"] if r["rationale_id"].startswith("r43-")]
        self.assertEqual((len(reasons), {r["reason_target"] for r in reasons}), (34, {"position_support"}))
        for cid in ("wash-membership-warrants", "grow-derivational-priority"):
            self.assertEqual((self.cases[cid]["comparability"], self.cases[cid]["explanation_status"]),
                             ("substantive_difference", "unestablished"))
        survey.analytical.require_alignment_complete(self.corpus, self.tables["comparisons"])


class FortySecondAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.members = [p for p in cls.tables["analyses"] if 2262 <= int(p["row_id"]) <= 2269]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_all_inherited_identities_are_reviewed_without_scientific_adoption(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (176, 172))
        self.assertEqual(sum(not p["evidence_id"].startswith("alignment42-") for p in self.members), 84)
        self.assertEqual((len(self.forms), len(self.reviews)), (6620, 1452))
        self.assertEqual(tuple(len(self.tables[name]) for name in survey.analytical.TABLES), (6948, 506, 1278))
        for row in map(str, range(2262, 2270)):
            case = self.cases["core-" + row]
            members = [p for p in self.members if p["row_id"] == row]
            self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
            self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in members})
            self.assertEqual((case["alignment_status"], case["explanation_status"]),
                             ("bounded_limit", "unestablished"))
            self.assertTrue(case["alignment_limits"])
            self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                and survey.analytical.feature_values(p) for p in members))
        wake = next(c for c in self.corpus if c["row_id"] == "2268")
        self.assertEqual((wake["proto"], wake["protoform"], wake["input_stage"]),
                         ("*wakēną", "*wákaną", "pgmc"))

    def test_reversible_annotation_receipts_preserve_certification_and_shared_source(self):
        from collections import Counter
        receipts = survey.read_table(self.directory / "alignment-2262-2269-amendments.tsv")
        self.assertEqual((len(receipts), len({(r["evidence_id"], r["field"]) for r in receipts})), (99, 99))
        self.assertEqual(Counter(r["field"] for r in receipts), dict(cell=83, asserted_stage=10, argument=6))
        for r in receipts:
            self.assertEqual(self.evidence[r["evidence_id"]][r["field"]], r["new_value"])
            self.assertNotEqual(r["old_value"], r["new_value"])
            self.assertTrue(r["printed_pages"] and r["source_basis"])
        self.assertFalse(any(r["field"] in ("confidence", "verification", "diplomatic_form", "row_ids")
                             or r["evidence_id"] == "kroonen-core-2270-1" for r in receipts))
        self.assertFalse((self.directory / "alignment-2262-2269-owner-amendments.tsv").exists())
        self.assertEqual(sum(r["source_key"] in survey.CORE_SOURCES for r in self.reviews), 812)
        self.assertEqual(sum(f["source_key"] in survey.CORE_SOURCES for f in self.forms), 2516)
        outside = next(p for p in self.tables["analyses"]
                       if (p["row_id"], p["evidence_id"]) == ("2270", "kroonen-core-2270-1"))
        self.assertEqual(outside["status"], "reviewed")
        self.assertEqual(self.cases["core-2270"]["alignment_status"], "bounded_limit")
        self.assertEqual(outside["relation_to_row"], "same_etymon_citation")
        self.assertFalse(any(r["evidence_id"] == "kroonen-core-2270-1" for r in survey.read_table(
            self.directory / "alignment-2270-2277-amendments.tsv")))

    def test_native_receipts_resolve_whole_tokens_without_new_image_claims(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2262-2269-occurrences.tsv")
        self.assertEqual(len(receipts), 57)
        self.assertEqual({r["evidence_id"] for r in receipts}, {
            f["evidence_id"] for f in self.forms
            if f["evidence_id"].startswith("alignment42-") and f["form_kind"] != "process"})
        for r in receipts:
            f = self.evidence[r["evidence_id"]]
            text = (survey.ROOT / f["basis"]).read_text()
            sheet = int(r["holding_sheet"])
            if f["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if f["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(r["paragraph"]) - 1]
            start, end = int(r["start_char"]), int(r["end_char"])
            self.assertEqual(paragraph, r["paragraph_text"])
            self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), r["paragraph_sha256"])
            self.assertEqual(paragraph[start:end], f["diplomatic_form"])
            self.assertIn((start, end), {(m.start(), m.end()) for m in re.finditer(
                rf"(?<![\w*]){re.escape(f['diplomatic_form'])}(?!\w)", paragraph)})
            self.assertEqual((f["verification"], f["printed_pages"]), ("text_checked", r["printed_pages"]))

    def test_tongue_cells_have_independent_coordinates_and_unknown_nominative(self):
        receipts = {r["evidence_id"]: r for r in survey.read_table(
            self.directory / "alignment-2262-2269-occurrences.tsv")}
        for prefix, labels in (
            ("tongue-fulk-", ("acc", "gen", "dat", "pl-nom", "pl-acc")),
            ("tongue-rt-table-", ("acc", "gen", "dat", "pl-nom-acc")),
        ):
            ids = ["alignment42-" + prefix + label for label in labels]
            self.assertEqual({self.evidence[eid]["diplomatic_form"] for eid in ids}, {"tungan"})
            self.assertEqual(len({(receipts[eid]["paragraph"], receipts[eid]["start_char"]) for eid in ids}),
                             len(ids))
        self.assertEqual(self.evidence["alignment42-tongue-ringe-pl-gen"]["diplomatic_form"], "tungōnǭ̄")
        self.assertEqual(self.position("2262", "rt-complete-2262-008")["relation_to_row"], "comparandum")
        self.assertEqual(self.position("2262", "rt-complete-2262-008")["stage_interpretation"], "pwgmc")
        self.assertEqual(self.position("2262", "rt-complete-2262-009")["stage_basis"], "unknown")
        self.assertIn("unknown", self.evidence["alignment42-tongue-ringe-remodeling"]["argument"])
        self.assertIn("ō-stem", self.evidence["fulk-complete-tongue-on"]["argument"])
        self.assertIn("not", self.evidence["alignment42-tongue-fulk-body-dat"]["cell"])

    def test_town_borrowing_is_not_reversed_donor_and_tread_is_conditional(self):
        self.assertEqual(self.position("2263", "ringe-complete-town-loan-lead")["stage_interpretation"], "pgmc")
        self.assertEqual(self.position("2263", "ringe-complete-town-loan-lead")["attribution_status"], "conditional")
        self.assertIn("might or might not", self.evidence["alignment42-town-ringe-admission"]["argument"])
        self.assertEqual(self.position("2263", "orel-core-2263-3")["relation_to_row"], "same_etymon_other_cell")
        self.assertEqual(self.position("2264", "rt-complete-2264-005")["relation_to_row"], "comparandum")
        self.assertEqual(self.position("2264", "rt-complete-2264-007")["stage_interpretation"], "pwgmc")
        self.assertIn("If", self.evidence["alignment42-tread-fulk-conditional"]["argument"])
        self.assertEqual(next(r for r in self.reviews
                             if (r["row_id"], r["source_key"]) == ("2264", "Fulk2018"))["status"],
                         "discussion_only")
        self.assertFalse(any(f["row_ids"] == "2264" and f["source_key"] == "Fulk2018"
                             and f["form_kind"] in ("word", "stem", "root") for f in self.forms))

    def test_trough_and_wade_keep_formation_separate_from_paradigm(self):
        self.assertEqual(self.evidence["alignment42-trough-kroonen-base"]["printed_pages"], "523")
        self.assertEqual(self.position("2265", "alignment42-trough-kroonen-base")["stage_interpretation"], "pie")
        self.assertFalse(any(r["row_id"] == "2265" and r["source_key"] in
                             ("Ringe2017", "Fulk2018", "RingeTaylor2014") for r in self.reviews))
        self.assertEqual(self.position("2266", "ringe-complete-wade")["stage_interpretation"], "pgmc")
        for label, literal in (("past-sg", "*wōd"), ("past-pl", "*wōdun"), ("participle", "*wadanaz")):
            eid = "alignment42-wade-ringe-" + label
            self.assertEqual(self.evidence[eid]["diplomatic_form"], literal)
            self.assertEqual(self.position("2266", eid)["stage_interpretation"], "pgmc")
        self.assertIn("does not uniquely", self.evidence["alignment42-wade-ringe-formation"]["argument"])

    def test_wain_actual_body_is_frisian_and_carry_is_not_selected_noun(self):
        self.assertEqual(self.evidence["alignment42-wain-fulk-body"]["printed_pages"], "75")
        self.assertEqual(self.position("2267", "alignment42-wain-fulk-intermediate")["stage_basis"], "unknown")
        self.assertEqual(self.position("2267", "alignment42-wain-fulk-frisian")["stage_interpretation"], "other")
        self.assertEqual(self.evidence["alignment42-wain-orel-carry"]["printed_pages"], "452")
        self.assertEqual(self.position("2267", "alignment42-wain-orel-carry")["relation_to_row"], "same_family")
        self.assertIn("cradle", self.evidence["alignment42-wain-orel-bases"]["argument"])

    def test_wake_stative_causative_fientive_and_strong_are_not_merged(self):
        self.assertIn("stative", self.evidence["rt-complete-2268-002"]["cell"])
        self.assertIn("not causative", self.evidence["rt-complete-2268-002"]["cell"])
        self.assertEqual(self.position("2268", "ringe-complete-wake-stative")["stage_interpretation"], "pgmc")
        self.assertEqual(self.position("2268", "rt-complete-2268-003")["attribution_status"], "conditional")
        self.assertEqual(self.position("2268", "rt-complete-2268-003")["stage_interpretation"], "pgmc")
        self.assertEqual(self.position("2268", "rt-complete-2268-007")["relation_to_row"], "comparandum")
        self.assertEqual(self.position("2268", "rt-complete-2268-012")["stage_basis"], "unknown")
        self.assertFalse(any(f["row_ids"] == "2268" and f["source_key"] == "Fulk2018"
                             and f["form_kind"] in ("word", "stem", "root") for f in self.forms))

    def test_warp_first_chain_is_become_second_throw_neither_textile_noun(self):
        for i in range(1, 7):
            p = self.position("2269", f"rt-complete-2269-{i:03d}")
            self.assertEqual(p["relation_to_row"], "comparandum" if i <= 3 else "same_family")
            self.assertRegex(self.evidence[p["evidence_id"]]["cell"], "became" if i <= 3 else "throw|threw")
        self.assertIn("not throw", self.evidence["rt-complete-2269-001"]["argument"])
        self.assertIn("not beard", self.evidence["rt-complete-2269-007"]["cell"])
        self.assertEqual(self.position("2269", "kroonen-core-2270-1")["relation_to_row"], "same_family")
        self.assertEqual(self.evidence["alignment42-warp-orel-native-noun"]["diplomatic_form"], "*warpan")

    def test_reasons_do_not_promote_focused_or_whole_row_causes(self):
        reasons = [r for r in self.tables["rationales"] if r["rationale_id"].startswith("r42-")]
        self.assertEqual((len(reasons), {r["reason_target"] for r in reasons}), (35, {"position_support"}))
        for cid in ("tongue-raising-warrants", "town-borrowing-warrants"):
            self.assertEqual((self.cases[cid]["comparability"], self.cases[cid]["explanation_status"]),
                             ("substantive_difference", "unestablished"))
        survey.analytical.require_alignment_complete(self.corpus, self.tables["comparisons"])


class FortyFirstAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.members = [p for p in cls.tables["analyses"] if 2254 <= int(p["row_id"]) <= 2261]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_all_inherited_identities_and_whole_row_limits_survive(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (200, 194))
        self.assertEqual(sum(not p["evidence_id"].startswith("alignment41-") for p in self.members), 93)
        self.assertEqual((len(self.forms), len(self.reviews)), (6620, 1452))
        self.assertEqual(tuple(len(self.tables[name]) for name in survey.analytical.TABLES), (6948, 506, 1278))
        for row in map(str, range(2254, 2262)):
            case = self.cases["core-" + row]
            members = [p for p in self.members if p["row_id"] == row]
            self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
            self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in members})
            self.assertEqual((case["alignment_status"], case["explanation_status"]), ("bounded_limit", "unestablished"))
            self.assertTrue(case["alignment_limits"])
            self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                and survey.analytical.feature_values(p) for p in members))
        survey.analytical.require_alignment_complete(self.corpus, self.tables["comparisons"])

    def test_exact_receipts_do_not_change_scientific_or_certification_fields(self):
        from collections import Counter
        receipts = survey.read_table(self.directory / "alignment-2254-2261-amendments.tsv")
        self.assertEqual((len(receipts), len({(r["evidence_id"], r["field"]) for r in receipts})), (89, 89))
        self.assertEqual(Counter(r["field"] for r in receipts), dict(cell=87, asserted_stage=2))
        for r in receipts:
            self.assertEqual(self.evidence[r["evidence_id"]][r["field"]], r["new_value"])
            self.assertNotEqual(r["old_value"], r["new_value"])
            self.assertTrue(r["printed_pages"] and r["source_basis"])
        self.assertFalse(any(r["field"] in ("confidence", "verification", "diplomatic_form", "row_ids") for r in receipts))
        self.assertEqual(sum(r["source_key"] in survey.CORE_SOURCES for r in self.reviews), 812)
        self.assertEqual(sum(f["source_key"] in survey.CORE_SOURCES for f in self.forms), 2516)

    def test_every_native_receipt_resolves_an_exact_whole_token(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2254-2261-occurrences.tsv")
        self.assertEqual(len(receipts), 72)
        self.assertEqual({r["evidence_id"] for r in receipts}, {
            f["evidence_id"] for f in self.forms
            if f["evidence_id"].startswith("alignment41-") and f["form_kind"] != "process"})
        for r in receipts:
            f = self.evidence[r["evidence_id"]]
            text = (survey.ROOT / f["basis"]).read_text()
            sheet = int(r["holding_sheet"])
            if f["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if f["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(r["paragraph"]) - 1]
            start, end = int(r["start_char"]), int(r["end_char"])
            self.assertEqual(paragraph, r["paragraph_text"])
            self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), r["paragraph_sha256"])
            self.assertEqual(paragraph[start:end], f["diplomatic_form"])
            self.assertIn((start, end), {(m.start(), m.end()) for m in re.finditer(
                rf"(?<![\w*]){re.escape(f['diplomatic_form'])}(?!\w)", paragraph)})
            self.assertEqual((f["verification"], f["printed_pages"]), ("text_checked", r["printed_pages"]))

    def test_three_cells_keep_quantity_duplicates_and_local_stage_separate(self):
        receipts = {r["evidence_id"]: r for r in survey.read_table(
            self.directory / "alignment-2254-2261-occurrences.tsv")}
        ids = ["alignment41-three-fulk-ohg-" + label for label in
               ("feminine", "feminine-accusative", "genitive")]
        self.assertEqual({self.evidence[eid]["diplomatic_form"] for eid in ids}, {"drīo"})
        self.assertEqual(len({(receipts[eid]["paragraph"], receipts[eid]["start_char"]) for eid in ids}), 3)
        self.assertEqual(self.evidence["alignment41-three-ringe-genitive"]["diplomatic_form"], "þrijǭ̄")
        for eid in ("rt-complete-2254-001", "rt-complete-2254-002"):
            p = self.position("2254", eid)
            self.assertEqual((p["relation_to_row"], p["stage_interpretation"]), ("comparandum", "pwgmc"))
        self.assertIn("expected equivalent", self.evidence["alignment41-three-fulk-genitive"]["argument"])
        self.assertIn("apparently reformed", self.evidence["alignment41-three-rt-paradigm"]["argument"])
        row = next(r for r in self.corpus if r["row_id"] == "2254")
        self.assertEqual((row["proto"], row["protoform"]), ("*θréjez", "*θréjez"))

    def test_thunder_ambiguous_scope_and_actual_fulk_consultation(self):
        p = self.position("2255", "rt-complete-2255-003")
        self.assertEqual((p["stage_interpretation"], p["stage_basis"], p["stage_evidence_ids"]),
                         ("unspecified", "unknown", ""))
        review = next(r for r in self.reviews if (r["row_id"], r["source_key"]) == ("2255", "Fulk2018"))
        self.assertEqual(review["status"], "discussion_only")
        self.assertEqual(set(survey.ids(review["evidence_ids"])), {
            "alignment41-thunder-fulk-attestation", "alignment41-thunder-fulk-note"})
        self.assertFalse(any(f["row_ids"] == "2255" and f["source_key"] == "Fulk2018"
                             and f["form_kind"] in ("word", "stem", "root") for f in self.forms))
        owners = survey.read_table(self.directory / "alignment-2254-2261-owner-amendments.tsv")
        self.assertEqual(len(owners), 6)
        for r in owners:
            key = "scope_id" if r["owner"] == "reading_scopes.tsv" else "row_id"
            records = survey.read_table(survey.ROOT / survey.DIRECTORY / r["owner"])
            actual = next(x for x in records if x[key] == r["identity"])
            self.assertEqual(actual[r["field"]], r["new_value"])
            self.assertNotEqual(r["old_value"], r["new_value"])
            self.assertEqual(r["printed_pages"], "121-122")
        targets = survey.read_table(survey.ROOT / survey.DIRECTORY / "review_targets.tsv")
        target = next(t for t in targets if (t["row_id"], t["source_key"]) == ("2255", "Fulk2018"))
        self.assertEqual(target["scope_ids"], "fulk-phonology")

    def test_tick_rejection_and_oe_emendations_are_not_certified_ancestry(self):
        self.assertEqual(self.position("2256", "alignment41-tick-kroonen-rejected-root")["attribution_status"], "rejected")
        for label, form in (("long", "*tiica"), ("geminate", "*ticca")):
            eid = "alignment41-tick-kroonen-emendation-" + label
            p = self.position("2256", eid)
            self.assertEqual((p["attribution_status"], p["stage_interpretation"]), ("reported", "oe"))
            self.assertEqual(self.evidence[eid]["diplomatic_form"], form)
        self.assertIn("ticia", self.cases["core-2256"]["alignment_limits"])

    def test_tide_explicit_pgmc_time_and_suffix_stress_stay_independent(self):
        p = self.position("2257", "alignment41-tide-fulk-time")
        self.assertEqual((p["relation_to_row"], p["stage_interpretation"]), ("same_family", "pgmc"))
        p = self.position("2257", "fulk-complete-tide-accented-stem")
        self.assertEqual(survey.analytical.feature_values(p)["stress"], "suffix accented")
        self.assertEqual(self.evidence[p["evidence_id"]]["diplomatic_form"], "*tī-ðá-")

    def test_timber_b_is_not_backdated_and_build_is_not_noun(self):
        self.assertEqual(self.position("2258", "rt-complete-2258-001")["stage_interpretation"], "pgmc")
        self.assertEqual(self.position("2258", "rt-complete-2258-002")["stage_interpretation"], "pwgmc")
        self.assertEqual(self.position("2258", "rt-complete-2258-003")["stage_interpretation"], "unspecified")
        self.assertEqual(self.position("2258", "ringe-complete-timber-build")["relation_to_row"], "same_family")
        row = next(r for r in self.corpus if r["row_id"] == "2258")
        self.assertEqual((row["proto"], row["protoform"], row["input_stage"]), ("*tímrą", "*tímbrą", "pgmc"))

    def test_toe_twig_and_actual_pointing_root_are_not_clipped_headers(self):
        self.assertEqual(self.position("2259", "alignment41-toe-kroonen-twig")["relation_to_row"], "comparandum")
        self.assertEqual(self.position("2259", "kroonen-core-2259-4")["attribution_status"], "rejected")
        self.assertEqual(self.evidence["alignment41-toe-kroonen-pointing-root"]["diplomatic_form"], "*déik-e-")
        self.assertFalse(any(f["evidence_id"].startswith("alignment41-") and f["diplomatic_form"] == "*tihan-"
                             for f in self.forms))

    def test_token_gender_and_tongs_allocations_remain_distinct(self):
        self.assertEqual(survey.analytical.feature_values(self.position("2260", "kroonen-core-2260-2"))["gender"],
                         "feminine")
        self.assertEqual(self.evidence["alignment41-token-orel-base"]["diplomatic_form"], "*tixanan")
        self.assertEqual(self.position("2261", "alignment41-tongs-kroonen-blade")["relation_to_row"], "comparandum")
        self.assertEqual(self.evidence["alignment41-tongs-kroonen-base"]["diplomatic_form"], "*donk-éh₂-")
        self.assertEqual(self.evidence["alignment41-tongs-kroonen-blade-base"]["diplomatic_form"], "*dongh-on-")

    def test_position_reasons_do_not_promote_three_focused_causes(self):
        reasons = [r for r in self.tables["rationales"] if r["rationale_id"].startswith("r41-")]
        self.assertEqual(len(reasons), 35)
        self.assertEqual({r["reason_target"] for r in reasons}, {"position_support"})
        for cid in ("three-genitive-warrants", "three-ohg-genitive-warrants", "tongs-tang-allocation"):
            self.assertEqual((self.cases[cid]["comparability"], self.cases[cid]["explanation_status"]),
                             ("substantive_difference", "unestablished"))


class FortiethAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.members = [p for p in cls.tables["analyses"] if 2246 <= int(p["row_id"]) <= 2253]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_every_inherited_identity_has_independent_review_and_exact_limits(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (131, 125))
        self.assertEqual(sum(not p["evidence_id"].startswith("alignment40-") for p in self.members), 57)
        for row in map(str, range(2246, 2254)):
            case = self.cases["core-" + row]
            members = [p for p in self.members if p["row_id"] == row]
            self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
            self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in members})
            self.assertEqual((case["alignment_status"], case["explanation_status"]), ("bounded_limit", "unestablished"))
            self.assertTrue(case["alignment_limits"])
            self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                and survey.analytical.feature_values(p) for p in members))
        self.assertEqual((len(self.forms), len(self.reviews)), (6620, 1452))
        self.assertEqual(tuple(len(self.tables[name]) for name in survey.analytical.TABLES), (6948, 506, 1278))
        survey.analytical.require_alignment_complete(self.corpus, self.tables["comparisons"])

    def test_exact_source_receipts_preserve_certification_and_shared_owners(self):
        from collections import Counter
        receipts = survey.read_table(self.directory / "alignment-2246-2253-amendments.tsv")
        self.assertEqual((len(receipts), len({(r["evidence_id"], r["field"]) for r in receipts})), (56, 56))
        self.assertEqual(Counter(r["field"] for r in receipts), dict(cell=53, asserted_stage=3))
        for r in receipts:
            self.assertEqual(self.evidence[r["evidence_id"]][r["field"]], r["new_value"])
            self.assertNotEqual(r["old_value"], r["new_value"])
            self.assertTrue(r["printed_pages"] and r["source_basis"])
        self.assertFalse(any(r["field"] in ("confidence", "verification", "row_ids", "diplomatic_form")
                             for r in receipts))
        self.assertFalse(any(r["evidence_id"] in ("kroonen-core-2248-1", "ringe-complete-think",
                                                 "ringe-complete-thought-participle") for r in receipts))
        self.assertEqual(self.evidence["kroonen-core-2248-1"]["row_ids"], "2248;2330")
        self.assertEqual(sum(r["source_key"] in survey.CORE_SOURCES for r in self.reviews), 812)
        self.assertEqual(sum(f["source_key"] in survey.CORE_SOURCES for f in self.forms), 2516)

    def test_native_occurrences_are_complete_tokens_in_actual_held_paragraphs(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2246-2253-occurrences.tsv")
        self.assertEqual(len(receipts), 41)
        self.assertEqual({r["evidence_id"] for r in receipts}, {
            f["evidence_id"] for f in self.forms
            if f["evidence_id"].startswith("alignment40-") and f["form_kind"] != "process"})
        for r in receipts:
            form = self.evidence[r["evidence_id"]]
            text = (survey.ROOT / form["basis"]).read_text()
            sheet = int(r["holding_sheet"])
            if form["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if form["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(r["paragraph"]) - 1]
            start, end = int(r["start_char"]), int(r["end_char"])
            self.assertEqual(paragraph, r["paragraph_text"])
            self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), r["paragraph_sha256"])
            self.assertEqual(paragraph[start:end], form["diplomatic_form"])
            self.assertIn((start, end), {(m.start(), m.end()) for m in re.finditer(
                rf"(?<![\w*]){re.escape(form['diplomatic_form'])}(?!\w)", paragraph)})
            self.assertEqual((form["verification"], form["printed_pages"]), ("text_checked", r["printed_pages"]))

    def test_thief_feminine_is_not_neuter_theft_or_iu_conditioning(self):
        self.assertEqual(self.position("2246", "alignment40-thief-orel-theft")["relation_to_row"], "same_family")
        for label in ("f", "b"):
            eid = "alignment40-thief-kroonen-feminine-" + label
            self.assertEqual(self.position("2246", eid)["relation_to_row"], "same_etymon_other_cell")
            self.assertIn("Feminine", self.evidence[eid]["cell"] if label == "f" else self.evidence[
                "alignment40-thief-kroonen-feminine-f"]["cell"])
        self.assertEqual(self.evidence["alignment40-thief-kroonen-native"]["diplomatic_form"], "*peuba-")
        self.assertEqual(self.evidence["kroonen-core-2246-1"]["diplomatic_form"], "*þeuba-")
        self.assertEqual(survey.analytical.feature_values(self.position("2246", "rt-complete-2246-001"))["vocalism"], "eu")
        self.assertIn("not a variant", self.evidence["alignment40-thief-rt-tensing"]["argument"])

    def test_thing_local_dates_do_not_erase_formation_or_semantic_comparanda(self):
        for eid in ("ringe-complete-thing-time", "ringe-complete-thing-oblique", "rt-complete-2247-003"):
            p = self.position("2247", eid)
            self.assertEqual((p["stage_interpretation"], p["stage_basis"], p["attribution_status"]),
                             ("pgmc", "explicit_statement", "conditional"))
            self.assertTrue(p["stage_evidence_ids"])
        self.assertEqual(self.evidence["rt-complete-2247-003"]["asserted_stage"], "PGmc (?)")
        self.assertEqual(self.evidence["rt-complete-2247-003"]["confidence"], "medium")
        for eid in ("rt-complete-2247-006", "rt-complete-2247-008"):
            self.assertEqual(self.position("2247", eid)["relation_to_row"], "comparandum")
        self.assertEqual(self.position("2247", "alignment40-thing-orel-thrive")["relation_to_row"], "same_family")
        self.assertIn("z-stem", self.cases["core-2247"]["alignment_limits"])

    def test_think_present_participle_nouns_and_spelling_remain_distinct(self):
        self.assertEqual(self.position("2248", "ringe-complete-thought-participle")["relation_to_row"], "same_etymon_other_cell")
        for eid in ("rt-complete-2248-001", "rt-complete-2248-002"):
            self.assertEqual(self.position("2248", eid)["relation_to_row"], "same_family")
        for eid in ("rt-complete-2248-004", "rt-complete-2248-005"):
            self.assertEqual(self.position("2248", eid)["relation_to_row"], "same_etymon_citation")
        self.assertIn("not an extra phonological vowel", self.evidence["alignment40-think-rt-spelling"]["argument"])
        self.assertEqual(self.position("2248", "alignment40-think-ringe-root")["stage_interpretation"], "other")
        self.assertEqual(self.position("2248", "alignment40-think-kroonen-native")["attribution_status"], "conditional")
        self.assertFalse(any(f["evidence_id"].startswith("alignment40-think") and f["diplomatic_form"] == "*þanhtē"
                             for f in self.forms))

    def test_thirst_stem_transfers_and_reported_adjective_do_not_become_noun_cells(self):
        self.assertEqual(self.position("2249", "orel-core-2249-3")["attribution_status"], "reported")
        self.assertEqual(self.position("2249", "orel-core-2249-3")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2249", "kroonen-core-2249-2")["relation_to_row"], "same_etymon_other_cell")
        self.assertEqual(self.evidence["orel-core-2249-4"]["diplomatic_form"], "*þurstīn")
        self.assertEqual(self.evidence["alignment40-thirst-orel-native-feminine"]["diplomatic_form"], "*burstin")
        self.assertEqual(self.evidence["orel-core-2249-9"]["printed_pages"], "430")
        self.assertEqual(self.evidence["alignment40-thirst-orel-dry-body"]["printed_pages"], "421")
        self.assertEqual(self.position("2249", "ringe-complete-thirst-family")["relation_to_row"], "same_family")
        self.assertIn("after syllabic-sonorant resolution", self.evidence["alignment40-thirst-ringe-sievers"]["argument"])
        self.assertEqual(self.position("2249", "alignment40-thirst-kroonen-rejected-participle")["attribution_status"], "reported")

    def test_thistle_selected_genitive_and_bounded_negative_are_preserved(self):
        row = next(r for r in self.corpus if r["row_id"] == "2250")
        self.assertEqual((row["target"], row["proto"], row["protoform"]), ("þistles", "*θéstilaz", "*θístilas"))
        self.assertEqual(self.evidence["thistle-orel-headword"]["diplomatic_form"], "*þe(x)stilaz")
        negative = next(r for r in self.reviews if (r["row_id"], r["source_key"]) == ("2250", "Kroonen2013"))
        self.assertEqual((negative["status"], negative["evidence_ids"]), ("no_form_found", ""))
        self.assertFalse(any(r["row_id"] == "2250" and r["source_key"] in survey.READING_SOURCES for r in self.reviews))

    def test_thorn_secondary_u_and_thousand_input_do_not_derive_from_confidence(self):
        self.assertEqual(self.position("2251", "kroonen-core-2251-2")["relation_to_row"], "same_etymon_other_cell")
        self.assertEqual(self.position("2251", "alignment40-thorn-kroonen-thicket")["relation_to_row"], "same_family")
        row = next(r for r in self.corpus if r["row_id"] == "2252")
        self.assertEqual((row["proto"], row["protoform"], row["input_stage"]), ("*θūs-undī", "*θūs-èndi", "preoe"))
        self.assertEqual(self.position("2252", "fulk-complete-thousand-stem")["stage_interpretation"], "pgmc")
        self.assertEqual(self.position("2252", "alignment40-thousand-fulk-native-index")["stage_interpretation"], "unspecified")
        self.assertEqual(self.position("2252", "alignment40-thousand-fulk-prefix")["stage_interpretation"], "pie")
        self.assertIn("Prussian m", self.evidence["alignment40-thousand-kroonen-objections"]["argument"])

    def test_thrash_every_principal_part_and_actual_missed_consultation(self):
        for label, literal in (("past", "*þrask"), ("plural", "*þruskun"), ("participle", "*þruskanaz"),
                               ("oe-past", "þærsc"), ("oe-plural", "þurscon"), ("oe-participle", "þorscen")):
            eid = "alignment40-thrash-ringe-" + label
            self.assertEqual(self.evidence[eid]["diplomatic_form"], literal)
            self.assertEqual(self.position("2253", eid)["relation_to_row"], "same_etymon_other_cell")
        owners = survey.read_table(self.directory / "alignment-2246-2253-owner-amendments.tsv")
        self.assertEqual(len(owners), 6)
        for r in owners:
            self.assertEqual(r["printed_pages"], "6,340-341")
            self.assertNotEqual(r["old_value"], r["new_value"])
        app = next(r for r in survey.read_table(self.directory / "rt-applicability.tsv") if r["row_id"] == "2253")
        self.assertEqual(app["disposition"], "consulted_applicable")
        self.assertIn("swangijan", app["assessment"])
        self.assertEqual(app["actual_consulted_pages"], "6,340-341")
        rt = next(r for r in self.reviews if (r["row_id"], r["source_key"]) == ("2253", "RingeTaylor2014"))
        self.assertEqual(rt["status"], "evidence_found")
        self.assertEqual(set(survey.ids(rt["evidence_ids"])), {
            "alignment40-thrash-rt-metathesis", "alignment40-thrash-rt-contrast", "alignment40-thrash-rt-metathesis-history"})
        fulk = next(r for r in self.reviews if (r["row_id"], r["source_key"]) == ("2253", "Fulk2018"))
        self.assertEqual(fulk["status"], "discussion_only")
        self.assertFalse(any(f["row_ids"] == "2253" and f["source_key"] == "Fulk2018"
                             and f["form_kind"] in ("word", "stem", "root") for f in self.forms))

    def test_position_support_does_not_certify_focused_or_whole_row_causes(self):
        reasons = [r for r in self.tables["rationales"] if r["rationale_id"].startswith("r40-")]
        self.assertEqual(len(reasons), 33)
        self.assertEqual({r["reason_target"] for r in reasons}, {"position_support"})
        for cid in ("thief-etymological-warrants", "thirst-derivational-base", "thousand-compound-warrants"):
            case = self.cases[cid]
            self.assertEqual((case["comparability"], case["explanation_status"]), ("substantive_difference", "unestablished"))
            self.assertIn("no invented exclusivity", case["premises"])


class ThirtyNinthAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.members = [p for p in cls.tables["analyses"] if 2238 <= int(p["row_id"]) <= 2245]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_all_individual_identities_and_bounded_whole_row_causes(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (122, 116))
        self.assertEqual(sum(not p["evidence_id"].startswith("alignment39-") for p in self.members), 52)
        for row in map(str, range(2238, 2246)):
            case = self.cases["core-" + row]
            members = [p for p in self.members if p["row_id"] == row]
            self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
            self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in members})
            self.assertEqual((case["alignment_status"], case["explanation_status"]),
                             ("bounded_limit", "unestablished"))
            self.assertTrue(case["alignment_limits"])
            self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                and survey.analytical.feature_values(p) for p in members))
        self.assertEqual((len(self.forms), len(self.reviews)), (6620, 1452))
        self.assertEqual(tuple(len(self.tables[name]) for name in survey.analytical.TABLES),
                         (6948, 506, 1278))
        survey.analytical.require_alignment_complete(self.corpus, self.tables["comparisons"])

    def test_exact_reversible_receipts_and_unchanged_consultation_owners(self):
        from collections import Counter
        receipts = survey.read_table(self.directory / "alignment-2238-2245-amendments.tsv")
        self.assertEqual(len(receipts), 60)
        self.assertEqual(Counter(r["field"] for r in receipts),
                         dict(cell=52, argument=3, asserted_stage=2, form_kind=1,
                              diplomatic_form=1, comparison_form=1))
        self.assertEqual(len({(r["evidence_id"], r["field"]) for r in receipts}), 60)
        for r in receipts:
            self.assertEqual(self.evidence[r["evidence_id"]][r["field"]], r["new_value"])
            self.assertNotEqual(r["old_value"], r["new_value"])
            self.assertTrue(r["printed_pages"] and r["source_basis"])
        self.assertFalse((self.directory / "alignment-2238-2245-owner-amendments.tsv").exists())
        self.assertEqual(sum(r["source_key"] in survey.CORE_SOURCES for r in self.reviews), 812)
        self.assertEqual(sum(f["source_key"] in survey.CORE_SOURCES for f in self.forms), 2516)
        self.assertFalse(any(r["field"] in ("confidence", "verification", "row_ids") for r in receipts))

    def test_native_paragraph_hashes_and_whole_token_spans_resolve(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2238-2245-occurrences.tsv")
        self.assertEqual(len(receipts), 37)
        self.assertEqual({r["evidence_id"] for r in receipts}, {
            f["evidence_id"] for f in self.forms
            if f["evidence_id"].startswith("alignment39-") and f["form_kind"] != "process"})
        for r in receipts:
            form = self.evidence[r["evidence_id"]]
            text = (survey.ROOT / form["basis"]).read_text()
            sheet = int(r["holding_sheet"])
            if form["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if form["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(r["paragraph"]) - 1]
            start, end = int(r["start_char"]), int(r["end_char"])
            self.assertEqual(paragraph, r["paragraph_text"])
            self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), r["paragraph_sha256"])
            self.assertEqual(paragraph[start:end], form["diplomatic_form"])
            self.assertIn((start, end), {(m.start(), m.end()) for m in re.finditer(
                rf"(?<![\w*]){re.escape(form['diplomatic_form'])}(?!\w)", paragraph)})
            self.assertEqual((form["verification"], form["printed_pages"]), ("text_checked", r["printed_pages"]))

    def test_swine_quantity_and_formation_warrants_are_not_erased(self):
        for eid, literal in (("kroonen-core-2238-1", "*swīna-"),
                             ("alignment39-swine-kroonen-native", "*swina-"),
                             ("orel-core-2238-1", "*swīnan"),
                             ("alignment39-swine-orel-native", "*swinan")):
            self.assertEqual(self.evidence[eid]["diplomatic_form"], literal)
        self.assertEqual(self.position("2238", "orel-core-2238-2")["relation_to_row"], "same_family")
        self.assertEqual(survey.analytical.feature_values(
            self.position("2238", "kroonen-core-2238-1"))["suffix"], "ina")
        self.assertIn("only indirectly", self.evidence["alignment39-swine-kroonen-formation"]["argument"])
        self.assertIn("substantivizes", self.evidence["alignment39-swine-ringe-glide"]["argument"])
        self.assertEqual(self.cases["swine-formation-pedigree"]["explanation_status"], "unestablished")
        row = next(r for r in self.corpus if r["row_id"] == "2238")
        self.assertEqual((row["proto"], row["protoform"], row["input_stage"]), ("*swī́ną", "*swḯną", "pgmc"))

    def test_sword_conditional_precursor_is_not_rejected_nikolaev_output(self):
        p = self.position("2239", "kroonen-core-2239-2")
        self.assertEqual((p["relation_to_row"], p["attribution_status"], p["stage_interpretation"]),
                         ("same_etymon_citation", "conditional", "unspecified"))
        self.assertEqual(self.evidence[p["evidence_id"]]["diplomatic_form"], "*swerdra-")
        rejected = self.position("2239", "alignment39-sword-kroonen-rejected")
        self.assertEqual(rejected["attribution_status"], "rejected")
        self.assertEqual(self.evidence[rejected["evidence_id"]]["diplomatic_form"], "**sawerda-")
        for eid in ("kroonen-core-2239-1", "kroonen-core-2239-2"):
            self.assertIn("**sawerda", self.evidence[eid]["argument"])
        self.assertEqual(self.evidence["alignment39-sword-kroonen-proposal"]["quoted_author"], "Nikolaev")
        self.assertEqual(self.position("2239", "rt-complete-2239-002")["relation_to_row"], "same_etymon_citation")

    def test_tap_dictionary_only_negative_is_not_source_dissent(self):
        review = next(r for r in self.reviews if (r["row_id"], r["source_key"]) == ("2240", "Kroonen2013"))
        self.assertEqual((review["status"], review["evidence_ids"]), ("no_form_found", ""))
        self.assertFalse(any(r["row_id"] == "2240" and r["source_key"] in
                             ("Fulk2018", "Ringe2017", "RingeTaylor2014") for r in self.reviews))
        self.assertEqual(self.evidence["alignment39-tap-orel-native"]["diplomatic_form"], "tappa")
        self.assertEqual(self.position("2240", "alignment39-tap-orel-verb")["relation_to_row"], "same_family")
        self.assertIn("questioned", self.evidence["alignment39-tap-orel-formation"]["argument"])

    def test_team_original_g_and_actual_body_do_not_merge_translation(self):
        self.assertIn("original", self.position("2241", "kroonen-core-2241-2")["features"])
        self.assertEqual(self.evidence["orel-core-2241-2"]["printed_pages"], "403")
        self.assertEqual(self.evidence["alignment39-team-orel-verb-body"]["printed_pages"], "405")
        self.assertEqual(self.evidence["orel-core-2241-1"]["diplomatic_form"], "*tauxmaz")
        for eid in ("rt-complete-2241-001", "rt-complete-2241-002", "alignment39-team-rt-of"):
            self.assertEqual(self.position("2241", eid)["relation_to_row"], "comparandum")
        self.assertEqual(self.position("2241", "rt-complete-2241-001")["attribution_status"], "conditional")

    def test_ten_explicit_conditional_date_and_actual_cells_are_independent(self):
        p = self.position("2242", "rt-complete-2242-001")
        self.assertEqual((p["stage_interpretation"], p["stage_basis"], p["attribution_status"]),
                         ("pwgmc", "explicit_statement", "conditional"))
        self.assertEqual(self.evidence[p["evidence_id"]]["asserted_stage"], "PWGmc (?)")
        self.assertEqual(self.position("2242", "ringe-complete-ten-cardinal")["stage_interpretation"],
                         "unspecified")
        self.assertEqual(self.position("2242", "rt-complete-2242-002")["stage_interpretation"], "unspecified")
        self.assertEqual(self.position("2242", "alignment39-ten-fulk-compound")["relation_to_row"],
                         "compound_component")
        self.assertEqual(self.evidence["alignment39-ten-rt-ws"]["diplomatic_form"], "tien")
        self.assertEqual(self.evidence["alignment39-ten-ringe-pie"]["diplomatic_form"], "*déḱm̥ d")
        review = next(r for r in self.reviews if (r["row_id"], r["source_key"]) == ("2242", "Fulk2018"))
        self.assertEqual(review["status"], "discussion_only")
        self.assertFalse(any(f["row_ids"] == "2242" and f["source_key"] == "Fulk2018"
                             and f["form_kind"] in ("word", "stem", "root") for f in self.forms))
        self.assertEqual(self.cases["ten-inflection-dating"]["explanation_status"], "unestablished")

    def test_thane_rejection_warrant_does_not_promote_whole_genealogy(self):
        case = self.cases["thane-child-cognate-admission"]
        self.assertEqual((case["comparability"], case["explanation_status"]),
                         ("substantive_difference", "source_explicit"))
        reasons = [r for r in self.tables["rationales"] if r["rationale_id"].startswith("r39-")]
        self.assertEqual(len(reasons), 34)
        divergence = [r for r in reasons if r["reason_target"] == "divergence_explanation"]
        self.assertEqual(len(divergence), 1)
        self.assertEqual(divergence[0]["comparison_ids"], "thane-child-cognate-admission")
        self.assertIn("not a named rebuttal", divergence[0]["statement"])
        self.assertIn("counterexample", divergence[0]["counterarguments"])
        self.assertEqual(self.cases["core-2243"]["explanation_status"], "unestablished")
        for eid, literal in (("alignment39-thane-kroonen-output-h", "**behna-"),
                             ("alignment39-thane-kroonen-output-kk", "**þekka-"),
                             ("alignment39-thane-orel-native", "*þeznaz"),
                             ("alignment39-thane-rt-late", "begen")):
            self.assertEqual(self.evidence[eid]["diplomatic_form"], literal)
        self.assertEqual(self.position("2243", "ringe-complete-thane")["attribution_status"], "conditional")
        self.assertIn("rare", self.evidence["rt-complete-2243-006"]["cell"])

    def test_thanks_gender_collective_body_and_index_dates_are_separate(self):
        self.assertEqual(self.position("2244", "kroonen-core-2244-2")["relation_to_row"],
                         "same_etymon_other_cell")
        self.assertEqual(self.position("2244", "rt-complete-2244-003")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2244", "rt-complete-2244-001")["attribution_status"], "conditional")
        self.assertEqual(self.evidence["fulk-complete-index-thanks-family"]["diplomatic_form"], "þankō")
        self.assertEqual(self.position("2244", "fulk-complete-index-thanks-family")["stage_interpretation"],
                         "unspecified")
        self.assertEqual(self.position("2244", "alignment39-thanks-fulk-body")["stage_interpretation"], "pgmc")
        self.assertEqual(self.position("2244", "alignment39-thanks-fulk-intermediate")["stage_interpretation"],
                         "unspecified")
        self.assertIn("Post-PIE", self.evidence["alignment39-thanks-ringe-base"]["argument"])

    def test_thatch_metalinguistic_gloss_keeps_original_receipt_not_lexical_slots(self):
        f = self.evidence["rt-complete-2245-002"]
        self.assertEqual((f["form_kind"], f["diplomatic_form"], f["comparison_form"]), ("process", "", ""))
        self.assertIn("*“covering’", f["argument"])
        p = self.position("2245", f["evidence_id"])
        self.assertEqual((p["relation_to_row"], p["comparison_unit"], p["analytical_form"]),
                         ("process", "process", ""))
        receipts = survey.read_table(self.directory / "alignment-2238-2245-amendments.tsv")
        for field in ("diplomatic_form", "comparison_form"):
            r = next(r for r in receipts if (r["evidence_id"], r["field"]) == (f["evidence_id"], field))
            self.assertEqual((r["old_value"], r["new_value"]), ("*“covering’", ""))
        burn = self.evidence["alignment39-thatch-kroonen-burn"]
        self.assertEqual(burn["diplomatic_form"], "*th₂'g'-ie-")
        self.assertEqual(self.position("2245", burn["evidence_id"])["relation_to_row"], "comparandum")


class ThirtyEighthAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.members = [p for p in cls.tables["analyses"] if 2230 <= int(p["row_id"]) <= 2237]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_all_inherited_identities_and_independent_bounded_causes(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (124, 116))
        self.assertEqual(sum(not p["evidence_id"].startswith("alignment38-") for p in self.members), 50)
        for row in map(str, range(2230, 2238)):
            case = self.cases["core-" + row]
            members = [p for p in self.members if p["row_id"] == row]
            self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
            self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in members})
            self.assertEqual((case["alignment_status"], case["explanation_status"]),
                             ("bounded_limit", "unestablished"))
            self.assertTrue(case["alignment_limits"])
            self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                and survey.analytical.feature_values(p) for p in members))
        for cid in ("sun-glide-loss-chronology", "swallow-bird-naming",
                    "swell-geminate-origin", "swim-present-pedigree"):
            self.assertEqual((self.cases[cid]["comparability"], self.cases[cid]["explanation_status"]),
                             ("substantive_difference", "unestablished"))
        reasons = [r for r in self.tables["rationales"] if r["rationale_id"].startswith("r38-")]
        self.assertEqual(len(reasons), 35)
        self.assertTrue(all(r["reason_target"] == "position_support" for r in reasons))

    def test_exact_receipts_without_glyph_confidence_or_owner_repairs(self):
        from collections import Counter
        receipts = survey.read_table(self.directory / "alignment-2230-2237-amendments.tsv")
        self.assertEqual(len(receipts), 53)
        self.assertEqual(Counter(r["field"] for r in receipts),
                         dict(cell=49, asserted_stage=3, printed_pages=1))
        self.assertEqual(len({(r["evidence_id"], r["field"]) for r in receipts}), 53)
        for r in receipts:
            self.assertEqual(self.evidence[r["evidence_id"]][r["field"]], r["new_value"])
            self.assertNotEqual(r["old_value"], r["new_value"])
            self.assertTrue(r["printed_pages"] and r["source_basis"])
        self.assertFalse((self.directory / "alignment-2230-2237-owner-amendments.tsv").exists())
        self.assertEqual(sum(r["source_key"] in survey.CORE_SOURCES for r in self.reviews), 812)
        self.assertEqual(sum(f["source_key"] in survey.CORE_SOURCES for f in self.forms), 2516)
        self.assertEqual((len(self.forms), len(self.reviews)), (6620, 1452))
        survey.analytical.require_alignment_complete(self.corpus, self.tables["comparisons"])

    def test_all_native_paragraphs_hashes_and_literal_spans_resolve(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2230-2237-occurrences.tsv")
        self.assertEqual(len(receipts), 39)
        self.assertEqual({r["evidence_id"] for r in receipts}, {
            f["evidence_id"] for f in self.forms
            if f["evidence_id"].startswith("alignment38-") and f["form_kind"] != "process"})
        for r in receipts:
            form = self.evidence[r["evidence_id"]]
            text = (survey.ROOT / form["basis"]).read_text()
            sheet = int(r["holding_sheet"])
            if form["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if form["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(r["paragraph"]) - 1]
            start, end = int(r["start_char"]), int(r["end_char"])
            self.assertEqual(paragraph, r["paragraph_text"])
            self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), r["paragraph_sha256"])
            self.assertEqual(paragraph[start:end], form["diplomatic_form"])
            self.assertIn((start, end), {(m.start(), m.end()) for m in re.finditer(
                rf"(?<![\w*]){re.escape(form['diplomatic_form'])}(?!\w)", paragraph)})
            self.assertEqual((form["verification"], form["printed_pages"]), ("text_checked", r["printed_pages"]))

    def test_summer_syllabicity_gender_and_intervocalic_nasal_domain(self):
        root = self.evidence["alignment38-summer-ringe-root"]
        self.assertEqual(root["diplomatic_form"], "*sm̥ H-")
        self.assertEqual(self.evidence["orel-core-2230-1"]["diplomatic_form"], "*sumeraz")
        gender = survey.analytical.feature_values(self.position("2230", "kroonen-core-2230-1"))["gender"]
        self.assertEqual(gender, "neuter; OE masculine")
        self.assertEqual(self.position("2230", "rt-complete-2230-002")["relation_to_row"], "same_etymon_citation")
        argument = self.evidence["alignment38-summer-rt-lowering"]["argument"]
        self.assertIn("intervocalic nasal", argument)
        self.assertIn("both alternatives", argument)
        self.assertEqual(self.position("2230", "alignment38-summer-kroonen-spring")["relation_to_row"], "comparandum")
        self.assertEqual(self.position("2230", "alignment38-summer-kroonen-ancestor")["stage_interpretation"],
                         "unspecified")

    def test_sun_native_tilde_reported_cells_and_distinct_glide_warrants(self):
        self.assertEqual(self.evidence["alignment38-sun-kroonen-native-nominative"]["diplomatic_form"], "*sõel")
        self.assertEqual(self.evidence["kroonen-core-2231-2"]["diplomatic_form"], "*sōel-")
        self.assertEqual(self.evidence["alignment38-sun-orel-native"]["diplomatic_form"], "*sunnon")
        for n in (2, 3):
            p = self.position("2231", f"orel-core-2231-{n}")
            self.assertEqual((p["relation_to_row"], p["attribution_status"]), ("same_etymon_other_cell", "reported"))
        self.assertEqual(self.position("2231", "kroonen-core-2231-4")["stage_interpretation"], "pgmc")
        self.assertEqual(self.position("2231", "ringe-complete-sun-collective")["stage_interpretation"], "mixed")
        self.assertEqual(self.position("2231", "ringe-complete-sun-explicit")["stage_interpretation"], "pgmc")
        self.assertIn("regular loss of w", self.evidence["alignment38-sun-kroonen-glide"]["argument"])
        self.assertIn("not been lost in PGmc", self.evidence["alignment38-sun-ringe-glide"]["argument"])
        self.assertEqual(self.position("2231", "fulk-complete-sun-heteroclisis")["relation_to_row"], "process")

    def test_sunder_two_weak_formations_and_dictionary_only_negative(self):
        self.assertEqual(self.evidence["alignment38-sunder-orel-selected"]["diplomatic_form"], "sundrian")
        self.assertEqual(self.evidence["alignment38-sunder-orel-j"]["diplomatic_form"], "syndrian")
        self.assertEqual(self.position("2232", "orel-core-2232-2")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2232", "orel-core-2232-3")["relation_to_row"], "same_family")
        self.assertEqual(self.evidence["orel-core-2232-3"]["printed_pages"], "386-387")
        self.assertEqual(next(r for r in self.reviews if (r["row_id"], r["source_key"]) ==
                              ("2232", "Kroonen2013"))["status"], "no_form_found")
        self.assertFalse(any(r["row_id"] == "2232" and r["source_key"] in
                             ("Fulk2018", "Ringe2017", "RingeTaylor2014") for r in self.reviews))

    def test_sup_shared_process_and_conditional_membership_do_not_collapse(self):
        shared = self.evidence["fulk-complete-aorist-presents"]
        self.assertEqual(shared["row_ids"], "1972;2184;2233")
        self.assertEqual(shared["cell"],
                         "aorist-present and long-u explanation; shove infinitives distinct from selected preterite")
        self.assertIn("Selected shove scēaf", shared["argument"])
        receipts = survey.read_table(self.directory / "alignment-2230-2237-amendments.tsv")
        self.assertFalse(any(r["evidence_id"] == shared["evidence_id"] for r in receipts))
        self.assertEqual(self.evidence["rt-complete-2233-001"]["diplomatic_form"], "*stipang")
        self.assertEqual(self.position("2233", "rt-complete-2233-001")["stage_interpretation"], "mixed")
        self.assertEqual(self.evidence["alignment38-sup-fulk-oe"]["form_kind"], "attestation")
        self.assertEqual(next(r for r in self.reviews if (r["row_id"], r["source_key"]) ==
                              ("2233", "Fulk2018"))["status"], "discussion_only")
        self.assertIn("back-formed", self.evidence["alignment38-sup-kroonen-backformation"]["argument"])
        self.assertIn("either", self.evidence["alignment38-sup-ringe-membership"]["argument"])

    def test_swallow_bird_naming_and_actual_mercian_versus_ws(self):
        self.assertEqual(self.evidence["alignment38-swallow-orel-verb-body"]["printed_pages"], "394")
        self.assertEqual(self.evidence["orel-core-2234-2"]["printed_pages"], "390")
        self.assertEqual(self.position("2234", "orel-core-2234-2")["relation_to_row"], "same_family")
        self.assertIn("Mercian", self.evidence["rt-complete-2234-003"]["cell"])
        self.assertEqual(self.evidence["alignment38-swallow-rt-ws"]["diplomatic_form"], "swealwe")
        self.assertEqual(self.evidence["alignment38-swallow-kroonen-gannet"]["diplomatic_form"], "*sülōn-")
        self.assertIn("wedge-shaped tails", self.evidence["alignment38-swallow-kroonen-naming"]["argument"])
        self.assertEqual(self.evidence["alignment38-swallow-orel-native"]["diplomatic_form"], "*swal(3)wōn")

    def test_swan_selected_genitive_and_swell_nasal_cross_reference(self):
        swan = next(r for r in self.corpus if r["row_id"] == "2235")
        self.assertEqual((swan["target"], swan["proto"], swan["protoform"], swan["input_stage"]),
                         ("swanes", "*swánaz", "*swánas", "pgmc"))
        self.assertIn("not an authored genitive", self.evidence["kroonen-core-2235-1"]["cell"])
        self.assertEqual(self.evidence["alignment38-swell-kroonen-nasal"]["printed_pages"], "503")
        self.assertEqual(self.evidence["alignment38-swell-kroonen-nasal"]["diplomatic_form"], "*suel-ne-")
        self.assertIn("Short l", self.evidence["alignment38-swell-kroonen-nasal-origin"]["argument"])
        self.assertEqual(self.position("2236", "ringe-complete-swell")["stage_interpretation"], "pgmc")
        self.assertEqual(self.evidence["ringe-complete-swell"]["confidence"],
                         "text-checked quotation; interpretive qualifiers retained; not an original-glyph certification")
        self.assertEqual(self.position("2236", "orel-core-2236-2")["attribution_status"], "conditional")

    def test_swim_rejected_alternative_native_base_and_past_cells(self):
        self.assertEqual(self.position("2237", "kroonen-core-2237-3")["attribution_status"], "rejected")
        self.assertEqual(self.position("2237", "kroonen-core-2237-2")["attribution_status"], "conditional")
        self.assertEqual(self.evidence["alignment38-swim-orel-native-base"]["diplomatic_form"], "*swimanan")
        self.assertEqual(self.evidence["orel-core-2237-2"]["diplomatic_form"], "*swīmanan")
        self.assertEqual(self.evidence["alignment38-swim-orel-sweep-body"]["printed_pages"], "390")
        self.assertEqual(self.evidence["orel-core-2237-4"]["printed_pages"], "397")
        self.assertEqual(self.position("2237", "orel-core-2237-4")["relation_to_row"], "same_family")
        self.assertEqual(self.evidence["rt-complete-2237-001"]["diplomatic_form"],
                         self.evidence["rt-complete-2237-002"]["diplomatic_form"])
        self.assertEqual(self.position("2237", "rt-complete-2237-001")["stage_interpretation"],
                         "northwest_germanic")
        self.assertEqual(self.position("2237", "rt-complete-2237-002")["stage_interpretation"], "unspecified")
        for n in range(1, 4):
            self.assertEqual(self.position("2237", f"rt-complete-2237-{n:03d}")["relation_to_row"],
                             "same_etymon_other_cell")
        self.assertEqual(self.evidence["alignment38-swim-rt-rounded-past"]["diplomatic_form"], "swom")


class ThirtySeventhAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.members = [p for p in cls.tables["analyses"] if 2222 <= int(p["row_id"]) <= 2229]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_individual_identities_and_reciprocal_bounded_links(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (148, 144))
        self.assertEqual(sum(not p["evidence_id"].startswith("alignment37-") for p in self.members), 82)
        for row in map(str, range(2222, 2230)):
            case = self.cases["core-" + row]
            members = [p for p in self.members if p["row_id"] == row]
            self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
            self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in members})
            self.assertEqual((case["alignment_status"], case["explanation_status"]),
                             ("bounded_limit", "unestablished"))
            self.assertTrue(case["alignment_limits"])
            self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                and survey.analytical.feature_values(p) for p in members))

    def test_exact_receipts_preserve_diplomatic_confidence_and_verification(self):
        from collections import Counter
        receipts = survey.read_table(self.directory / "alignment-2222-2229-amendments.tsv")
        self.assertEqual(len(receipts), 93)
        self.assertEqual(Counter(r["field"] for r in receipts),
                         dict(cell=82, asserted_stage=10, form_kind=1))
        self.assertEqual(len({(r["evidence_id"], r["field"]) for r in receipts}), 93)
        for r in receipts:
            self.assertEqual(self.evidence[r["evidence_id"]][r["field"]], r["new_value"])
            self.assertNotEqual(r["old_value"], r["new_value"])
            self.assertTrue(r["printed_pages"] and r["source_basis"])
        self.assertFalse((self.directory / "alignment-2222-2229-owner-amendments.tsv").exists())
        self.assertEqual(len(self.reviews), 1452)
        self.assertEqual(sum(r["source_key"] in survey.CORE_SOURCES for r in self.reviews), 812)
        self.assertEqual(sum(f["source_key"] in survey.CORE_SOURCES for f in self.forms), 2516)

    def test_all_native_paragraphs_and_whole_token_spans_resolve(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2222-2229-occurrences.tsv")
        self.assertEqual(len(receipts), 36)
        self.assertEqual({r["evidence_id"] for r in receipts}, {
            f["evidence_id"] for f in self.forms
            if f["evidence_id"].startswith("alignment37-") and f["form_kind"] != "process"})
        for r in receipts:
            form = self.evidence[r["evidence_id"]]
            text = (survey.ROOT / form["basis"]).read_text()
            sheet = int(r["holding_sheet"])
            if form["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if form["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(r["paragraph"]) - 1]
            start, end = int(r["start_char"]), int(r["end_char"])
            self.assertEqual(paragraph, r["paragraph_text"])
            self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), r["paragraph_sha256"])
            self.assertEqual(paragraph[start:end], form["diplomatic_form"])
            self.assertIn((start, end), {(m.start(), m.end()) for m in re.finditer(
                rf"(?<![\w*]){re.escape(form['diplomatic_form'])}(?!\w)", paragraph)})
            self.assertEqual(form["verification"], "text_checked")

    def test_stork_strength_and_reported_adjective_are_nonavian(self):
        for n in range(1, 8):
            self.assertEqual(self.position("2222", f"kroonen-core-2222-{n}")["relation_to_row"], "comparandum")
        self.assertEqual(self.position("2222", "kroonen-core-2222-5")["attribution_status"], "rejected")
        for n in (6, 7):
            self.assertEqual(self.position("2222", f"kroonen-core-2222-{n}")["attribution_status"], "reported")
            self.assertIn("not", self.evidence[f"kroonen-core-2222-{n}"]["cell"])
        self.assertIn("unattested original", self.evidence["alignment37-stork-orel-inchoative"]["argument"])
        self.assertEqual(self.position("2222", "orel-core-2222-1")["relation_to_row"], "same_etymon_citation")
        self.assertEqual(next(r for r in self.reviews if (r["row_id"], r["source_key"]) ==
                              ("2222", "Kroonen2013"))["status"], "evidence_found")

    def test_storm_derivatives_and_straw_direction_have_distinct_warrants(self):
        for eid in ("alignment37-storm-orel-factitive", "alignment37-storm-kroonen-base",
                    "alignment37-storm-kroonen-stir", "alignment37-storm-kroonen-factitive"):
            self.assertEqual(self.position("2223", eid)["relation_to_row"], "same_family")
        self.assertIn("possibly", self.evidence["alignment37-storm-kroonen-formation"]["argument"])
        self.assertIn("from straw", self.evidence["alignment37-straw-orel-direction"]["argument"])
        self.assertIn("from strew", self.evidence["alignment37-straw-kroonen-direction"]["argument"])
        self.assertNotIn("storm-origin", self.cases)
        for n in (6, 7, 8, 9, 12, 13):
            self.assertEqual(self.position("2224", f"rt-complete-2224-{n:03d}")["relation_to_row"],
                             "comparandum")
        for n in (10, 11, 14):
            self.assertEqual(self.position("2224", f"rt-complete-2224-{n:03d}")["stage_interpretation"], "oe")

    def test_stream_direct_noun_root_and_incorporated_correction_are_separate(self):
        self.assertEqual(self.position("2225", "kroonen-core-2225-1")["relation_to_row"],
                         "same_etymon_citation")
        self.assertEqual(self.evidence["rt-complete-2225-003"]["form_kind"], "root")
        self.assertEqual(self.position("2225", "rt-complete-2225-004")["relation_to_row"], "comparandum")
        self.assertEqual(self.evidence["rt-complete-2225-005"]["diplomatic_form"], "*sréwmos")
        self.assertEqual(self.evidence["alignment37-stream-ringe-ancestor"]["diplomatic_form"], "*srówmos")
        self.assertIn("already incorporates", self.evidence["alignment37-stream-rt-corrigendum"]["argument"])
        self.assertIn("not a certain witness", self.evidence["alignment37-stream-ringe-excrescence"]["argument"])

    def test_stretch_three_actual_cells_and_qualified_family(self):
        self.assertEqual(self.evidence["rt-complete-2226-001"]["diplomatic_form"], "streccan")
        for suffix, literal in (("past", "streahte"), ("participle", "streaht")):
            eid = "alignment37-stretch-rt-" + suffix
            self.assertEqual(self.evidence[eid]["diplomatic_form"], literal)
            self.assertEqual(self.position("2226", eid)["relation_to_row"], "same_etymon_other_cell")
            self.assertEqual(self.position("2226", eid)["stage_interpretation"], "oe")
        for n in range(1, 6):
            self.assertEqual(self.position("2226", f"kroonen-core-2226-{n}")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2226", "kroonen-core-2226-5")["attribution_status"], "conditional")
        self.assertEqual(self.evidence["rt-complete-2226-002"]["diplomatic_form"], "*strak’k/an")
        self.assertIn("post-PWGmc analogy", self.evidence["alignment37-stretch-rt-past-origin"]["argument"])

    def test_strew_gothic_and_finite_hiatus_do_not_become_infinitive_stages(self):
        gothic = self.position("2227", "rt-complete-2227-002")
        preoe = self.position("2227", "rt-complete-2227-005")
        self.assertEqual(self.evidence[gothic["evidence_id"]]["diplomatic_form"],
                         self.evidence[preoe["evidence_id"]]["diplomatic_form"])
        self.assertEqual((gothic["relation_to_row"], gothic["stage_interpretation"]), ("comparandum", "other"))
        self.assertEqual(self.evidence[gothic["evidence_id"]]["asserted_stage"], "gothic")
        self.assertEqual((preoe["relation_to_row"], preoe["stage_interpretation"]),
                         ("same_etymon_citation", "other"))
        for n in range(8, 18):
            self.assertEqual(self.position("2227", f"rt-complete-2227-{n:03d}")["relation_to_row"],
                             "same_etymon_other_cell" if n == 16 else "comparandum")
        for suffix, literal in (("past-pgmc", "*strawidé"), ("participle-pgmc", "*strawidaz")):
            eid = "alignment37-strew-rt-" + suffix
            self.assertEqual(self.evidence[eid]["diplomatic_form"], literal)
            self.assertEqual(self.position("2227", eid)["stage_interpretation"], "pgmc")
            self.assertEqual(self.position("2227", eid)["relation_to_row"], "same_etymon_other_cell")
        self.assertIn("conditional", self.evidence["alignment37-strew-rt-past-hiatus"]["argument"])
        self.assertIn("scanned as two syllables", self.evidence["alignment37-strew-rt-poetic-participle"]["cell"])
        self.assertEqual(next(r for r in self.reviews if (r["row_id"], r["source_key"]) ==
                              ("2227", "Ringe2017"))["status"], "discussion_only")

    def test_native_glyphs_and_unestablished_causes_preserve_selected_inputs(self):
        for old, new, literal in (
            ("orel-core-2228-1", "alignment37-string-orel-native-noun", "*strangiz"),
            ("orel-core-2229-1", "alignment37-stud-orel-native", "*stōdan"),
        ):
            self.assertEqual(self.evidence[new]["diplomatic_form"], literal)
            self.assertNotEqual(self.evidence[old]["diplomatic_form"], literal)
        self.assertEqual(self.position("2228", "rt-complete-2228-002")["stage_interpretation"], "unspecified")
        self.assertIn("no direct reason", self.evidence["alignment37-stud-kroonen-origin"]["argument"])
        for cid in ("straw-strew-derivational-direction", "strew-glide-history-warrants"):
            case = self.cases[cid]
            self.assertEqual((case["comparability"], case["explanation_status"]),
                             ("substantive_difference", "unestablished"))
            self.assertEqual(len(survey.ids(case["analysis_ids"])), 2)
            self.assertTrue(all(r["reason_target"] == "position_support" for r in self.tables["rationales"]
                                if cid in survey.ids(r["comparison_ids"])))
        self.assertEqual(sum(r["rationale_id"].startswith("r37-") for r in self.tables["rationales"]), 30)
        for row in self.corpus:
            if 2222 <= int(row["row_id"]) <= 2229:
                self.assertEqual(row["proto"], row["protoform"])
                self.assertEqual(row["input_stage"], "pgmc")
        survey.analytical.require_alignment_complete(self.corpus, self.tables["comparisons"])


class ThirtySixthAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.members = [p for p in cls.tables["analyses"] if 2214 <= int(p["row_id"]) <= 2221]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_individual_identities_and_bounded_reciprocal_links(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (105, 99))
        self.assertEqual(sum(not p["evidence_id"].startswith("alignment36-") for p in self.members), 39)
        for row in map(str, range(2214, 2222)):
            case = self.cases["core-" + row]
            members = [p for p in self.members if p["row_id"] == row]
            self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
            self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in members})
            self.assertEqual((case["alignment_status"], case["explanation_status"]),
                             ("bounded_limit", "unestablished"))
            self.assertTrue(case["alignment_limits"])
            self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                and survey.analytical.feature_values(p) for p in members))

    def test_exact_source_and_owner_receipts(self):
        from collections import Counter
        receipts = survey.read_table(self.directory / "alignment-2214-2221-amendments.tsv")
        self.assertEqual(len(receipts), 45)
        self.assertEqual(Counter(r["field"] for r in receipts),
                         dict(cell=39, asserted_stage=3, argument=2, quoted_author=1))
        self.assertEqual(len({(r["evidence_id"], r["field"]) for r in receipts}), 45)
        for r in receipts:
            self.assertEqual(self.evidence[r["evidence_id"]][r["field"]], r["new_value"])
            self.assertNotEqual(r["old_value"], r["new_value"])
            self.assertTrue(r["printed_pages"] and r["source_basis"])
        owners = survey.read_table(self.directory / "alignment-2214-2221-owner-amendments.tsv")
        self.assertEqual(len(owners), 4)
        self.assertEqual(len({(r["owner"], r["identity"], r["field"]) for r in owners}), 4)
        self.assertEqual({r["field"] for r in owners},
                         {"selection_basis", "question", "assessment", "review_evidence_ids"})
        for r in owners:
            records = survey.read_table(survey.ROOT / survey.DIRECTORY / r["owner"])
            record = next(x for x in records if (x["row_id"], x["source_key"]) == ("2216", "RingeTaylor2014"))
            self.assertEqual(record[r["field"]], r["new_value"])
            self.assertNotEqual(r["old_value"], r["new_value"])
        self.assertEqual(sum(r["source_key"] in survey.CORE_SOURCES for r in self.reviews), 812)
        self.assertEqual(sum(f["source_key"] in survey.CORE_SOURCES for f in self.forms), 2516)

    def test_all_native_occurrences_and_combining_quantity_resolve(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2214-2221-occurrences.tsv")
        self.assertEqual(len(receipts), 39)
        self.assertEqual({r["evidence_id"] for r in receipts}, {
            f["evidence_id"] for f in self.forms
            if f["evidence_id"].startswith("alignment36-") and f["form_kind"] != "process"})
        for r in receipts:
            form = self.evidence[r["evidence_id"]]
            text = (survey.ROOT / form["basis"]).read_text()
            sheet = int(r["holding_sheet"])
            if form["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if form["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(r["paragraph"]) - 1]
            start, end = int(r["start_char"]), int(r["end_char"])
            self.assertEqual(paragraph, r["paragraph_text"])
            self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), r["paragraph_sha256"])
            self.assertEqual(paragraph[start:end], form["diplomatic_form"])
            self.assertIn((start, end), {(m.start(), m.end()) for m in re.finditer(
                rf"(?<![\w*]){re.escape(form['diplomatic_form'])}(?!\w)", paragraph)})
            self.assertEqual(form["verification"], "text_checked")
        self.assertEqual(self.evidence["alignment36-steal-ringe-oe-past-pl"]["diplomatic_form"], "stæ\u0304lon")
        self.assertEqual(self.evidence["alignment36-stool-orel-oe-body"]["diplomatic_form"], "stól")
        self.assertEqual(self.evidence["alignment36-stock-orel-stiff-native"]["diplomatic_form"], "*stuzjaz")

    def test_voice_is_not_the_selected_ship_tree_stem(self):
        for eid in ("rt-complete-2216-001", "rt-complete-2216-002", "rt-complete-2216-003",
                    "alignment36-stem-rt-voice-stefn", "alignment36-stem-rt-voice-stemn",
                    "alignment36-stem-orel-voice"):
            self.assertEqual(self.position("2216", eid)["relation_to_row"], "comparandum")
            self.assertIn("voice", self.evidence[eid]["cell"].lower())
        self.assertEqual(self.position("2216", "rt-complete-2216-004")["relation_to_row"], "process")
        self.assertIn("not ship/tree stem", self.evidence["rt-complete-2216-004"]["argument"])
        reviews = {(r["row_id"], r["source_key"]): r for r in self.reviews}
        self.assertEqual(reviews["2216", "RingeTaylor2014"]["status"], "evidence_found")
        self.assertEqual(reviews["2216", "Kroonen2013"]["status"], "no_form_found")
        for eid in ("alignment36-stem-orel-weak-prow", "alignment36-stem-orel-steering"):
            self.assertEqual(self.position("2216", eid)["relation_to_row"], "same_family")
        self.assertEqual(self.position("2216", "orel-core-2216-3")["attribution_status"], "reported")
        row = next(r for r in self.corpus if r["row_id"] == "2216")
        self.assertEqual((row["proto"], row["protoform"], row["input_stage"]),
                         ("*stámnaz", "*stámniz", "pgmc"))

    def test_die_semantics_and_steal_paradigm_are_not_collapsed(self):
        self.assertEqual(self.position("2214", "alignment36-starve-orel-mortality")["relation_to_row"],
                         "same_family")
        self.assertIn("die", self.evidence["alignment36-starve-orel-family"]["argument"])
        for suffix, literal in (("past-sg", "*stal"), ("past-pl", "*stēlun"),
                                ("participle", "*stulanaz")):
            eid = "alignment36-steal-ringe-" + suffix
            self.assertEqual(self.evidence[eid]["diplomatic_form"], literal)
            self.assertEqual(self.position("2215", eid)["relation_to_row"], "same_etymon_other_cell")
            self.assertEqual(self.position("2215", eid)["stage_interpretation"], "pgmc")
        self.assertEqual(self.evidence["alignment36-steal-fulk-participle"]["printed_pages"], "56")
        self.assertEqual(self.position("2215", "alignment36-steal-fulk-theft")["relation_to_row"], "same_family")
        self.assertIn("blockers", self.evidence["alignment36-steal-fulk-lowering"]["argument"])

    def test_still_stilt_and_stock_have_scoped_formation_evidence(self):
        reviews = {(r["row_id"], r["source_key"]): r for r in self.reviews}
        self.assertEqual(reviews["2217", "Kroonen2013"]["status"], "no_form_found")
        self.assertEqual(reviews["2218", "Kroonen2013"]["status"], "no_form_found")
        self.assertEqual(self.position("2217", "alignment36-still-orel-adjective-oe")["relation_to_row"],
                         "same_family")
        self.assertIn("not an independent", self.evidence["alignment36-stilt-orel-alternatives"]["argument"])
        row = next(r for r in self.corpus if r["row_id"] == "2218")
        self.assertEqual(row["runnable"], "0")
        self.assertEqual(self.position("2219", "alignment36-stock-kroonen-precursor")["attribution_status"],
                         "conditional")
        self.assertEqual(self.position("2219", "alignment36-stock-ringe-piece")["stage_interpretation"],
                         "northwest_germanic")
        self.assertIn("PNWGmc", self.evidence["alignment36-stock-ringe-gemination"]["argument"])

    def test_stone_local_dates_dual_label_and_qualified_origin_are_independent(self):
        for eid in ("ringe-complete-stone-derived", "ringe-complete-stone-derived2"):
            self.assertEqual(self.evidence[eid]["asserted_stage"], "pgmc")
            self.assertEqual(self.position("2220", eid)["stage_interpretation"], "pgmc")
            self.assertTrue(self.evidence[eid]["confidence"])
        acc = self.position("2220", "rt-complete-2220-003")
        self.assertEqual((acc["stage_interpretation"], acc["relation_to_row"]),
                         ("mixed", "same_etymon_other_cell"))
        self.assertIn("PNWGmc", self.evidence[acc["evidence_id"]]["asserted_stage"])
        self.assertIn("PGmc", self.evidence[acc["evidence_id"]]["asserted_stage"])
        self.assertIn("doubtful or unknown", self.evidence["ringe-complete-stone-etymology"]["argument"])
        self.assertEqual(self.position("2220", "alignment36-stone-fulk-dative-body")["stage_interpretation"],
                         "unspecified")
        self.assertEqual(self.position("2220", "alignment36-stone-fulk-dative-body")["attribution_status"],
                         "conditional")
        self.assertIn("singular dative", self.evidence["alignment36-stone-fulk-gothic-dative"]["cell"])
        self.assertEqual(self.evidence["alignment36-stone-rt-adjective-endpoint"]["diplomatic_form"], "steéenen")

    def test_direct_stool_and_reported_kerkhof_do_not_certify_causes(self):
        self.assertEqual(self.position("2221", "kroonen-core-2221-1")["relation_to_row"],
                         "same_etymon_citation")
        self.assertEqual(self.position("2221", "kroonen-core-2221-2")["attribution_status"], "reported")
        self.assertIn("Peter Kerkhof", self.evidence["kroonen-core-2221-2"]["quoted_author"])
        self.assertIn("p.c.", self.evidence["kroonen-core-2221-2"]["quoted_author"])
        for cid in ("steal-origin-semantic-warrants", "stock-gemination-warrants", "stool-cognate-admission"):
            case = self.cases[cid]
            self.assertEqual((case["comparability"], case["explanation_status"]),
                             ("substantive_difference", "unestablished"))
            self.assertTrue(case["alignment_limits"])
        reasons = [r for r in self.tables["rationales"] if r["rationale_id"].startswith("r36-")]
        self.assertEqual(len(reasons), 27)
        self.assertTrue(all(r["reason_target"] == "position_support" for r in reasons))


class ThirtyFifthAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.members = [p for p in cls.tables["analyses"] if 2206 <= int(p["row_id"]) <= 2213]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_individual_identities_and_bounded_reciprocal_links(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (90, 90))
        self.assertEqual(sum(not p["evidence_id"].startswith("alignment35-") for p in self.members), 51)
        for row in map(str, range(2206, 2214)):
            case = self.cases["core-" + row]
            members = [p for p in self.members if p["row_id"] == row]
            self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
            self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in members})
            self.assertEqual((case["alignment_status"], case["explanation_status"]),
                             ("bounded_limit", "unestablished"))
            self.assertTrue(case["alignment_limits"])
            self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                and survey.analytical.feature_values(p) for p in members))

    def test_exact_source_and_owner_receipts(self):
        from collections import Counter
        receipts = survey.read_table(self.directory / "alignment-2206-2213-amendments.tsv")
        self.assertEqual(len(receipts), 56)
        self.assertEqual(Counter(r["field"] for r in receipts),
                         dict(cell=51, asserted_stage=3, argument=2))
        self.assertEqual(len({(r["evidence_id"], r["field"]) for r in receipts}), 56)
        for r in receipts:
            self.assertEqual(self.evidence[r["evidence_id"]][r["field"]], r["new_value"])
            self.assertNotEqual(r["old_value"], r["new_value"])
            self.assertTrue(r["printed_pages"] and r["source_basis"])
        owners = survey.read_table(self.directory / "alignment-2206-2213-owner-amendments.tsv")
        self.assertEqual(len(owners), 13)
        successors = survey.read_table(self.directory / "alignment-2254-2261-owner-amendments.tsv")
        for r in owners:
            records = survey.read_table(survey.ROOT / survey.DIRECTORY / r["owner"])
            key = "scope_id" if r["owner"] == "reading_scopes.tsv" else "row_id"
            record = next(x for x in records if x[key] == r["identity"])
            expected = r["new_value"]
            for successor in successors:
                if all(successor[field] == r[field] for field in ("owner", "identity", "field")):
                    self.assertEqual(successor["old_value"], expected)
                    expected = successor["new_value"]
            self.assertEqual(record[r["field"]], expected)
            self.assertNotEqual(r["old_value"], r["new_value"])
        source_dates = {r["evidence_id"] for r in receipts if r["field"] == "asserted_stage"}
        self.assertEqual(source_dates, {"rt-complete-2212-002", "rt-complete-2212-005",
                                      "kroonen-core-2213-3"})
        self.assertTrue(all(self.evidence[eid]["confidence"] for eid in source_dates))

    def test_native_spans_and_adjective_homonym_are_exact(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2206-2213-occurrences.tsv")
        self.assertEqual(len(receipts), 18)
        self.assertEqual({r["evidence_id"] for r in receipts}, {
            f["evidence_id"] for f in self.forms
            if f["evidence_id"].startswith("alignment35-") and f["form_kind"] != "process"})
        for r in receipts:
            form = self.evidence[r["evidence_id"]]
            text = (survey.ROOT / form["basis"]).read_text()
            sheet = int(r["holding_sheet"])
            if form["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if form["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(r["paragraph"]) - 1]
            start, end = int(r["start_char"]), int(r["end_char"])
            self.assertEqual(paragraph, r["paragraph_text"])
            self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), r["paragraph_sha256"])
            self.assertEqual(paragraph[start:end], form["diplomatic_form"])
            self.assertIn((start, end), {(m.start(), m.end()) for m in re.finditer(
                rf"(?<![\w*]){re.escape(form['diplomatic_form'])}(?!\w)", paragraph)})
            self.assertEqual(form["verification"], "text_checked")
            if r["evidence_id"] == "alignment35-start-orel-adjective-body":
                self.assertTrue(paragraph[end:].startswith(" II adj."))

    def test_spear_number_and_spindle_vowel_history_do_not_collapse(self):
        review = next(r for r in self.reviews if (r["row_id"], r["source_key"]) == ("2206", "Fulk2018"))
        self.assertEqual(review["status"], "discussion_only")
        self.assertEqual(self.position("2206", "alignment35-spear-fulk-plural")["relation_to_row"],
                         "same_etymon_other_cell")
        self.assertIn("plural", self.evidence["alignment35-spear-fulk-plural"]["cell"])
        self.assertIn("analogical", self.evidence["alignment35-spear-fulk-analogical-u"]["argument"])
        self.assertIn("masculine heading; neuter", survey.analytical.feature_values(
            self.position("2206", "kroonen-core-2206-1"))["gender"])
        self.assertEqual(self.evidence["spindle-orel-headword"]["diplomatic_form"], "*spennilō(n)")
        self.assertNotEqual(self.evidence["spin-kroonen-stem"]["evidence_id"],
                            self.evidence["kroonen-core-2208-1"]["evidence_id"])
        self.assertEqual(self.position("2208", "kroonen-core-2208-2")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2208", "alignment35-spindle-rt-spinel")["stage_interpretation"], "oe")
        self.assertIn("epenthesis", self.evidence["rt-complete-2208-005"]["argument"])

    def test_missed_consultations_are_real_not_arbitrary_negatives(self):
        review_map = {(r["row_id"], r["source_key"]): r for r in self.reviews}
        self.assertEqual(review_map["2207", "Fulk2018"]["status"], "discussion_only")
        self.assertEqual(review_map["2211", "Ringe2017"]["status"], "evidence_found")
        self.assertEqual(review_map["2209", "Kroonen2013"]["status"], "no_form_found")
        reported = self.position("2207", "alignment35-spin-fulk-reported-gemination")
        self.assertEqual(reported["attribution_status"], "reported")
        self.assertIn("reported by Fulk", self.evidence[reported["evidence_id"]]["quoted_author"])
        for eid in ("alignment35-spur-ringe-pgmc", "alignment35-spur-ringe-pie-weak",
                    "alignment35-spur-ringe-pie-strong"):
            self.assertEqual(self.position("2211", eid)["relation_to_row"], "same_family")
        self.assertIn("cannot be determined", self.evidence["alignment35-spur-ringe-membership"]["argument"])
        targets = survey.read_table(survey.ROOT / survey.DIRECTORY / "review_targets.tsv")
        for pair in (("2207", "Fulk2018"), ("2211", "Ringe2017")):
            self.assertEqual(sum((r["row_id"], r["source_key"]) == pair for r in targets), 1)

    def test_spoon_quantity_and_spread_dental_family_are_preserved(self):
        self.assertEqual(self.evidence["orel-core-2209-1"]["diplomatic_form"], "*spēnuz")
        self.assertEqual(self.evidence["orel-core-2209-2"]["diplomatic_form"], "*spōnuz")
        self.assertEqual(self.evidence["alignment35-spoon-rt-endpoint"]["diplomatic_form"], "spon")
        self.assertIn("parallel", self.evidence["rt-complete-2209-003"]["argument"])
        for eid in ("kroonen-core-2210-1", "kroonen-core-2210-2"):
            self.assertEqual(self.position("2210", eid)["relation_to_row"], "same_etymon_citation")
        self.assertEqual(self.position("2210", "orel-core-2210-2")["relation_to_row"], "same_family")
        self.assertEqual(self.evidence["orel-core-2210-2"]["diplomatic_form"], "*sprīđanan")
        self.assertEqual(self.evidence["orel-core-2210-2"]["printed_pages"], "366")
        self.assertEqual(self.evidence["alignment35-spread-orel-base-body"]["diplomatic_form"], "*sprīdanan")
        self.assertEqual(self.evidence["alignment35-spread-orel-base-body"]["printed_pages"], "367")
        self.assertEqual(self.position("2210", "alignment35-spread-kroonen-iterative")["relation_to_row"],
                         "same_family")

    def test_staff_dates_endings_and_unchanged_science_are_independent(self):
        self.assertEqual(self.evidence["rt-complete-2212-002"]["asserted_stage"], "pwgmc")
        self.assertEqual(self.evidence["rt-complete-2212-005"]["asserted_stage"], "pgmc")
        self.assertEqual(self.position("2212", "rt-complete-2212-007")["stage_interpretation"], "pwgmc")
        self.assertEqual(self.position("2212", "rt-complete-2212-009")["stage_interpretation"], "unspecified")
        self.assertEqual(self.evidence["alignment35-staff-rt-plural"]["diplomatic_form"], "stafas")
        self.assertIn("conditional", self.cases["core-2212"]["alignment_limits"])
        row = next(r for r in self.corpus if r["row_id"] == "2212")
        self.assertEqual((row["proto"], row["protoform"], row["input_stage"]),
                         ("*stábiz", "*stábaz", "pgmc"))

    def test_start_homonym_family_and_borrowing_do_not_certify_cause(self):
        for n in range(1, 5):
            self.assertEqual(self.position("2213", f"kroonen-core-2213-{n}")["relation_to_row"], "same_family")
        self.assertEqual(self.evidence["kroonen-core-2213-3"]["asserted_stage"], "pgmc")
        self.assertEqual(self.position("2213", "kroonen-core-2213-2")["stage_interpretation"], "unspecified")
        self.assertEqual(self.position("2213", "alignment35-start-kroonen-storm")["attribution_status"], "conditional")
        self.assertIn("ME sterten", self.evidence["orel-core-2213-1"]["cell"])
        self.assertIn("optional ga", self.evidence["kroonen-core-2213-4"]["cell"])
        self.assertEqual(self.evidence["orel-core-2213-2"]["printed_pages"], "372")
        self.assertEqual(self.evidence["alignment35-start-orel-adjective-body"]["printed_pages"], "376")
        self.assertEqual(self.cases["core-2213"]["explanation_status"], "unestablished")
        self.assertFalse(any(r["reason_target"] == "divergence_explanation"
                             and "core-2213" in survey.ids(r["comparison_ids"])
                             for r in self.tables["rationales"]))


class ThirtyFourthAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.members = [p for p in cls.tables["analyses"] if 2198 <= int(p["row_id"]) <= 2205]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_individual_identities_and_reciprocal_limits(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (131, 126))
        self.assertEqual(sum(not p["evidence_id"].startswith("alignment34-") for p in self.members), 86)
        for row in map(str, range(2198, 2206)):
            case = self.cases["core-" + row]
            members = [p for p in self.members if p["row_id"] == row]
            self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
            self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in members})
            self.assertEqual((case["alignment_status"], case["explanation_status"]),
                             ("bounded_limit", "unestablished"))
            self.assertTrue(case["alignment_limits"])
            self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                and survey.analytical.feature_values(p) for p in members))

    def test_exact_reversible_source_annotations(self):
        from collections import Counter
        receipts = survey.read_table(self.directory / "alignment-2198-2205-amendments.tsv")
        self.assertEqual(len(receipts), 89)
        self.assertEqual(Counter(r["field"] for r in receipts),
                         dict(cell=82, asserted_stage=6, argument=1))
        self.assertEqual(len({(r["evidence_id"], r["field"]) for r in receipts}), 89)
        for r in receipts:
            self.assertEqual(self.evidence[r["evidence_id"]][r["field"]], r["new_value"])
            self.assertNotEqual(r["old_value"], r["new_value"])
            self.assertTrue(r["source_basis"] and r["printed_pages"])
        self.assertFalse((self.directory / "alignment-2198-2205-owner-amendments.tsv").exists())
        shared = [r for r in receipts if r["evidence_id"] == "kroonen-core-2202-1"]
        self.assertEqual(len(shared), 1)
        self.assertEqual(shared[0]["field"], "cell")
        self.assertEqual(shared[0]["new_value"], "strong span verb, intensive from thematic nasal present")
        self.assertNotIn("fulk-complete-hold-fall-span", {r["evidence_id"] for r in receipts})

    def test_all_native_occurrences_resolve_without_new_certification(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2198-2205-occurrences.tsv")
        self.assertEqual(len(receipts), 18)
        self.assertEqual({r["evidence_id"] for r in receipts}, {
            f["evidence_id"] for f in self.forms
            if f["evidence_id"].startswith("alignment34-") and f["form_kind"] != "process"})
        for r in receipts:
            form = self.evidence[r["evidence_id"]]
            text = (survey.ROOT / form["basis"]).read_text()
            sheet = int(r["holding_sheet"])
            if form["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if form["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(r["paragraph"]) - 1]
            start, end = int(r["start_char"]), int(r["end_char"])
            self.assertEqual(paragraph, r["paragraph_text"])
            self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), r["paragraph_sha256"])
            self.assertEqual(paragraph[start:end], form["diplomatic_form"])
            self.assertIn((start, end), {(m.start(), m.end()) for m in re.finditer(
                rf"(?<![\w*]){re.escape(form['diplomatic_form'])}(?!\w)", paragraph)})
            self.assertEqual(form["verification"], "text_checked")
        self.assertEqual(self.evidence["alignment34-snow-ringe-pie-noun"]["diplomatic_form"], "*snóygwhos")
        self.assertEqual(self.evidence["alignment34-spare-rt-native-imp"]["diplomatic_form"], "sp@r")

    def test_smear_snow_and_sorrow_cells_do_not_collapse(self):
        self.assertEqual(self.position("2198", "smear-kroonen-verb-stem")["relation_to_row"],
                         "same_etymon_citation")
        for eid in ("rt-complete-2198-007", "rt-complete-2198-012", "alignment34-smear-orel-grease"):
            self.assertEqual(self.position("2198", eid)["relation_to_row"], "same_family")
        self.assertEqual(self.position("2198", "rt-complete-2198-007")["stage_interpretation"],
                         "northwest_germanic")
        self.assertEqual(self.evidence["rt-complete-2198-012"]["form_kind"], "word")
        self.assertEqual(self.position("2199", "alignment34-snow-ringe-present")["relation_to_row"],
                         "same_family")
        self.assertEqual(self.position("2199", "alignment34-snow-fulk-body")["stage_interpretation"],
                         "unspecified")
        self.assertEqual(self.evidence["fulk-complete-index-snow"]["diplomatic_form"], "snaiwaz")
        self.assertEqual(self.evidence["ringe-complete-sorrow-verb"]["asserted_stage"], "pgmc")
        self.assertEqual(self.position("2200", "ringe-complete-sorrow-verb")["relation_to_row"], "same_family")
        self.assertIn("following prose calls it a verb", self.evidence["kroonen-core-2200-1"]["cell"])

    def test_soul_origin_cause_and_restored_components_remain_separate(self):
        case = self.cases["soul-origin-warrants"]
        self.assertEqual((case["comparability"], case["explanation_status"], case["alignment_status"]),
                         ("substantive_difference", "unestablished", "bounded_limit"))
        self.assertFalse(any(r["reason_target"] == "divergence_explanation"
                             and case["comparison_id"] in survey.ids(r["comparison_ids"])
                             for r in self.tables["rationales"]))
        self.assertEqual(self.position("2201", "rt-complete-2201-004")["relation_to_row"],
                         "same_etymon_other_cell")
        self.assertEqual(self.evidence["rt-complete-2201-004"]["asserted_stage"], "pgmc")
        self.assertEqual(self.position("2201", "rt-complete-2201-011")["stage_interpretation"], "pwgmc")
        for eid in ("rt-complete-2201-007", "rt-complete-2201-012"):
            self.assertEqual(self.position("2201", eid)["relation_to_row"], "compound_component")
        self.assertEqual(self.evidence["rt-complete-2201-001"]["diplomatic_form"], "*saiwal6")
        self.assertEqual(self.position("2201", "orel-core-2201-2")["attribution_status"], "reported")
        self.assertEqual(self.position("2201", "orel-core-2201-3")["attribution_status"], "reported")

    def test_span_shared_family_and_spar_conditional_cells(self):
        self.assertEqual(self.position("2202", "kroonen-core-2202-1")["relation_to_row"],
                         "same_etymon_citation")
        self.assertEqual(self.position("2203", "kroonen-core-2202-1")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2203", "rt-complete-2203-001")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2202", "rt-complete-2202-001")["stage_interpretation"], "pwgmc")
        self.assertIn("substitute", self.evidence["alignment34-span-fulk-preterite"]["argument"].lower())
        self.assertIn("bonna", self.evidence["alignment34-span-fulk-preterite"]["argument"])
        self.assertEqual(next(r for r in self.reviews if (r["row_id"], r["source_key"]) ==
                              ("2202", "Fulk2018"))["status"], "discussion_only")
        for eid, relation in (("kroonen-core-2204-4", "same_etymon_citation"),
                              ("kroonen-core-2204-5", "same_etymon_other_cell")):
            p = self.position("2204", eid)
            self.assertEqual((p["relation_to_row"], p["attribution_status"]), (relation, "conditional"))
        self.assertEqual(self.evidence["kroonen-core-2204-4"]["diplomatic_form"], "*sparō")
        self.assertEqual(self.evidence["kroonen-core-2204-5"]["diplomatic_form"], "*sparraz")
        self.assertEqual({r["source_key"] for r in self.reviews if r["row_id"] == "2204"},
                         set(survey.CORE_SOURCES))

    def test_spare_ditto_predictions_and_input_are_independent(self):
        receipts = survey.read_table(self.directory / "alignment-2198-2205-amendments.tsv")
        receipt = next(r for r in receipts if r["evidence_id"] == "rt-complete-2205-017"
                       and r["field"] == "argument")
        self.assertIn("ditto", receipt["new_value"].lower())
        self.assertEqual(self.position("2205", receipt["evidence_id"])["attribution_status"], "illustrative")
        for eid in ("rt-complete-2205-003", "rt-complete-2205-008"):
            p = self.position("2205", eid)
            self.assertEqual((p["stage_interpretation"], p["attribution_status"]),
                             ("northwest_germanic", "conditional"))
        for eid in ("rt-complete-2205-014", "rt-complete-2205-015"):
            p = self.position("2205", eid)
            self.assertEqual((p["relation_to_row"], p["stage_interpretation"], p["attribution_status"]),
                             ("same_etymon_other_cell", "unspecified", "conditional"))
        for eid in ("alignment34-spare-rt-native-imp", "alignment34-spare-rt-native-past"):
            self.assertEqual(self.position("2205", eid)["stage_interpretation"], "oe")
        case = self.cases["stem-spare-premised"]
        self.assertEqual(case["comparability"], "premised_equivalence")
        self.assertEqual(case["alignment_status"], "bounded_limit")
        self.assertEqual(len(survey.ids(case["analysis_ids"])), 2)
        row = next(r for r in self.corpus if r["row_id"] == "2205")
        self.assertEqual((row["proto"], row["protoform"], row["input_stage"]),
                         ("*sparēną", "*spárōjaną", "preoe"))


class ThirtyThirdAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.members = [p for p in cls.tables["analyses"] if 2190 <= int(p["row_id"]) <= 2197]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_individual_identities_and_reciprocal_limits(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (194, 189))
        self.assertEqual(sum(not p["evidence_id"].startswith("alignment33-") for p in self.members), 131)
        for row in map(str, range(2190, 2198)):
            case = self.cases["core-" + row]
            members = [p for p in self.members if p["row_id"] == row]
            self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
            self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in members})
            self.assertEqual((case["alignment_status"], case["explanation_status"]),
                             ("bounded_limit", "unestablished"))
            self.assertTrue(case["alignment_limits"])
            self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                and survey.analytical.feature_values(p) for p in members))

    def test_exact_reversible_source_annotations(self):
        from collections import Counter
        receipts = survey.read_table(self.directory / "alignment-2190-2197-amendments.tsv")
        self.assertEqual(len(receipts), 129)
        self.assertEqual(Counter(r["field"] for r in receipts), dict(
            cell=120, argument=3, form_kind=2, diplomatic_form=1,
            comparison_form=1, locator=1, asserted_stage=1))
        self.assertEqual(len({(r["evidence_id"], r["field"]) for r in receipts}), 129)
        for r in receipts:
            self.assertEqual(self.evidence[r["evidence_id"]][r["field"]], r["new_value"])
            self.assertNotEqual(r["old_value"], r["new_value"])
            self.assertTrue(r["source_basis"] and r["printed_pages"])
        corrected = self.evidence["fulk-complete-index-slay-3sg"]
        self.assertEqual(corrected["diplomatic_form"], "slaziþō")
        self.assertEqual(corrected["verification"], "page_image_checked")
        self.assertEqual(self.position("2195", corrected["evidence_id"])["relation_to_row"], "same_family")
        self.assertIn("slaxiþ", next(r["old_value"] for r in receipts
                                   if r["evidence_id"] == corrected["evidence_id"]
                                   and r["field"] == "diplomatic_form"))

    def test_all_native_occurrences_resolve_without_new_certification(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2190-2197-occurrences.tsv")
        self.assertEqual(len(receipts), 25)
        self.assertEqual({r["evidence_id"] for r in receipts}, {
            f["evidence_id"] for f in self.forms
            if f["evidence_id"].startswith("alignment33-") and f["form_kind"] != "process"})
        for r in receipts:
            form = self.evidence[r["evidence_id"]]
            text = (survey.ROOT / form["basis"]).read_text()
            sheet = int(r["holding_sheet"])
            if form["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if form["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(r["paragraph"]) - 1]
            start, end = int(r["start_char"]), int(r["end_char"])
            self.assertEqual(paragraph, r["paragraph_text"])
            self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), r["paragraph_sha256"])
            self.assertEqual(paragraph[start:end], form["diplomatic_form"])
            self.assertIn((start, end), {(m.start(), m.end()) for m in re.finditer(
                rf"(?<![\w*]){re.escape(form['diplomatic_form'])}(?!\w)", paragraph)})
            self.assertEqual(form["verification"], "text_checked")

    def test_metadata_quotes_are_not_lexical_witnesses(self):
        for literal in ("OE?", "*ze"):
            positions = [p for p in self.members if p["row_id"] == "2195"
                         and self.evidence[p["evidence_id"]]["diplomatic_form"] == literal]
            self.assertEqual(len(positions), 1)
            p = positions[0]
            self.assertEqual(p["comparison_unit"], "printed_representation")
            self.assertNotEqual(p["relation_to_row"], "selected_cell")
            if literal == "OE?":
                self.assertEqual((p["relation_to_row"], p["stage_interpretation"]),
                                 ("unresolved", "unspecified"))

    def test_named_premise_cause_is_scoped(self):
        case = self.cases["slay-classvi-verner-warrants"]
        self.assertEqual((case["comparability"], case["explanation_status"]),
                         ("substantive_difference", "source_explicit"))
        reasons = [r for r in self.tables["rationales"]
                   if case["comparison_id"] in survey.ids(r["comparison_ids"])]
        causes = [r for r in reasons if r["reason_target"] == "divergence_explanation"]
        self.assertEqual(len(causes), 1)
        self.assertEqual(causes[0]["support_mode"], "source_explicit")
        self.assertIn("full-grade", causes[0]["statement"])
        self.assertIn("polygenetic", causes[0]["statement"])
        self.assertEqual(self.cases["core-2195"]["explanation_status"], "unestablished")
        self.assertEqual(self.cases["six-initial-ancestry-warrants"]["explanation_status"], "unestablished")

    def test_family_dates_and_actual_consultations(self):
        self.assertEqual(self.position("2190", "orel-core-2190-2")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2196", "ringe-complete-sleep")["stage_interpretation"], "pgmc")
        self.assertEqual(next(r for r in self.reviews if (r["row_id"], r["source_key"]) ==
                              ("2196", "Fulk2018"))["status"], "discussion_only")
        self.assertEqual(next(r for r in self.reviews if (r["row_id"], r["source_key"]) ==
                              ("2191", "Kroonen2013"))["status"], "no_form_found")
        row = next(r for r in self.corpus if r["row_id"] == "2197")
        self.assertNotEqual(row["proto"], row["protoform"])
        self.assertEqual({r["source_key"] for r in self.reviews if r["row_id"] == "2197"},
                         set(survey.CORE_SOURCES))


class ThirtySecondAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.members = [p for p in cls.tables["analyses"] if 2182 <= int(p["row_id"]) <= 2189]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_individual_identities_and_reciprocal_limits(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (101, 95))
        self.assertEqual(sum(not p["evidence_id"].startswith("alignment32-") for p in self.members), 42)
        for row in map(str, range(2182, 2190)):
            case = self.cases["core-" + row]
            members = [p for p in self.members if p["row_id"] == row]
            self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
            self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in members})
            self.assertEqual((case["alignment_status"], case["explanation_status"]),
                             ("bounded_limit", "unestablished"))
            self.assertTrue(case["alignment_limits"])
            self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                and survey.analytical.feature_values(p) for p in members))
        survey.analytical.require_alignment_complete(self.corpus, self.tables["comparisons"])

    def test_exact_reversible_source_annotations(self):
        from collections import Counter
        receipts = survey.read_table(self.directory / "alignment-2182-2189-amendments.tsv")
        self.assertEqual(len(receipts), 48)
        self.assertEqual(Counter(r["field"] for r in receipts),
                         dict(cell=42, asserted_stage=3, printed_pages=2, argument=1))
        self.assertEqual(len({(r["evidence_id"], r["field"]) for r in receipts}), 48)
        for r in receipts:
            self.assertEqual(self.evidence[r["evidence_id"]][r["field"]], r["new_value"])
            self.assertNotEqual(r["old_value"], r["new_value"])
            self.assertTrue(r["source_basis"] and r["printed_pages"])
        self.assertFalse((self.directory / "alignment-2182-2189-owner-amendments.tsv").exists())

    def test_all_native_occurrences_resolve_without_new_certification(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2182-2189-occurrences.tsv")
        self.assertEqual(len(receipts), 30)
        self.assertEqual({r["evidence_id"] for r in receipts},
                         {f["evidence_id"] for f in self.forms
                          if f["evidence_id"].startswith("alignment32-") and f["form_kind"] != "process"})
        for r in receipts:
            form = self.evidence[r["evidence_id"]]
            text = (survey.ROOT / form["basis"]).read_text()
            sheet = int(r["holding_sheet"])
            if form["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if form["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(r["paragraph"]) - 1]
            start, end = int(r["start_char"]), int(r["end_char"])
            self.assertEqual(paragraph, r["paragraph_text"])
            self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), r["paragraph_sha256"])
            self.assertEqual(paragraph[start:end], form["diplomatic_form"])
            self.assertIn((start, end), {(m.start(), m.end()) for m in re.finditer(
                rf"(?<![\w*]){re.escape(form['diplomatic_form'])}(?!\w)", paragraph)})
            self.assertEqual(form["verification"], "text_checked")
        self.assertEqual(self.evidence["alignment32-shower-kroonen-native-genitive"]["diplomatic_form"], "skūnaz")
        self.assertEqual(self.evidence["kroonen-core-2187-3"]["diplomatic_form"], "*skūnaz")
        self.assertEqual(self.evidence["alignment32-shine-kroonen-native-header"]["diplomatic_form"], "*skinan-")
        self.assertEqual(self.evidence["kroonen-core-2182-1"]["diplomatic_form"], "*skīnan-")

    def test_shine_explicit_date_does_not_settle_nasal_genealogy(self):
        p = self.position("2182", "ringe-complete-shine")
        self.assertEqual((p["stage_interpretation"], p["stage_basis"]), ("pgmc", "explicit_statement"))
        self.assertEqual(self.evidence["ringe-complete-shine"]["printed_pages"], "267-268")
        self.assertIn("repeatable", self.evidence["alignment32-shine-ringe-nasal"]["argument"].lower())
        for label in ("past-singular", "past-plural", "participle"):
            self.assertEqual(self.position("2182", "alignment32-shine-ringe-" + label)["stage_interpretation"], "pgmc")
        self.assertEqual(self.position("2182", "rt-complete-2182-002")["relation_to_row"], "comparandum")
        self.assertIn("OS/OHG", self.evidence["rt-complete-2182-002"]["cell"])
        self.assertEqual(self.position("2182", "rt-complete-2182-003")["stage_interpretation"], "oe")
        self.assertEqual(self.evidence["fulk-complete-wring-shine"]["printed_pages"], "246-249")
        self.assertEqual(next(r for r in self.reviews if (r["row_id"], r["source_key"]) ==
                              ("2182", "Fulk2018"))["status"], "discussion_only")

    def test_selected_cells_quantity_and_homonyms_remain_distinct(self):
        self.assertEqual(self.position("2183", "kroonen-core-2183-1")["stage_interpretation"], "wgmc")
        self.assertIn("dative plural", self.cases["core-2183"]["alignment_limits"].replace("dative-plural", "dative plural"))
        self.assertEqual(self.position("2184", "rt-complete-2184-001")["relation_to_row"], "selected_cell")
        self.assertEqual(self.position("2184", "orel-core-2184-3")["relation_to_row"], "same_family")
        self.assertIn("internal label inconsistency", self.evidence["alignment32-shove-kroonen-cognates"]["argument"])
        self.assertIn("Perridon", self.evidence["alignment32-shove-fulk-long-u"]["argument"])
        for eid in ("kroonen-core-2185-1", "orel-core-2185-1"):
            self.assertEqual(survey.analytical.feature_values(self.position("2185", eid))["quantity"], "long ū")
        self.assertEqual(self.position("2186", "orel-core-2186-2")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2186", "orel-core-2186-3")["relation_to_row"], "same_family")
        self.assertIn("lost strong", self.evidence["alignment32-show-kroonen-lost-strong"]["cell"])

    def test_shower_dates_are_separate_from_dative_and_confidence(self):
        for n in (2, 3):
            p = self.position("2187", f"kroonen-core-2187-{n}")
            self.assertEqual((p["stage_interpretation"], p["stage_basis"], p["attribution_status"]),
                             ("pgmc", "explicit_statement", "conditional"))
        p = self.position("2187", "kroonen-core-2187-4")
        self.assertEqual((p["stage_interpretation"], p["stage_basis"]), ("unspecified", "unknown"))
        self.assertIn("not automatically dated", self.evidence["alignment32-shower-kroonen-paradigm"]["argument"])
        self.assertEqual(self.position("2188", "orel-core-2188-2")["relation_to_row"], "same_family")
        self.assertEqual(self.evidence["orel-core-2189-1"]["diplomatic_form"], "*sibaz")
        self.assertEqual(survey.analytical.feature_values(self.position("2189", "orel-core-2189-1"))["gender"], "neuter")
        self.assertEqual(next(r for r in self.reviews if (r["row_id"], r["source_key"]) ==
                              ("2189", "Kroonen2013"))["status"], "no_form_found")
        for row in ("2185", "2186", "2188", "2189"):
            self.assertEqual({r["source_key"] for r in self.reviews if r["row_id"] == row}, set(survey.CORE_SOURCES))

    def test_focused_warrants_do_not_promote_whole_row_causes(self):
        for cid in ("shoulder-derivation-warrants", "shove-slavic-admission", "shower-wind-admission"):
            case = self.cases[cid]
            self.assertEqual((case["comparability"], case["explanation_status"]),
                             ("substantive_difference", "unestablished"))
            reasons = [r for r in self.tables["rationales"] if cid in survey.ids(r["comparison_ids"])]
            self.assertEqual(len(reasons), 2)
            self.assertTrue(all(r["reason_target"] == "position_support" for r in reasons))
        rejected = self.position("2184", "alignment32-shove-kroonen-refused-slavic")
        self.assertEqual((rejected["relation_to_row"], rejected["attribution_status"]), ("comparandum", "rejected"))
        self.assertIn("may connect", self.evidence["alignment32-shower-orel-winds"]["argument"])
        self.assertIn("unrelated", self.evidence["alignment32-shower-kroonen-winds"]["argument"])


class ThirtyFirstAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.members = [p for p in cls.tables["analyses"] if 2174 <= int(p["row_id"]) <= 2181]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_all_individual_identities_and_bounded_reciprocal_cases(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (135, 129))
        self.assertEqual(sum(not p["evidence_id"].startswith("alignment31-")
                             and p["evidence_id"] != "seven-cercignani-citation"
                             for p in self.members), 78)
        for row in map(str, range(2174, 2182)):
            case = self.cases["core-" + row]
            members = [p for p in self.members if p["row_id"] == row]
            self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
            self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in members})
            self.assertEqual((case["alignment_status"], case["explanation_status"]),
                             ("bounded_limit", "unestablished"))
            self.assertTrue(case["alignment_limits"])
            self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                and survey.analytical.feature_values(p) for p in members))
        survey.analytical.require_alignment_complete(self.corpus, self.tables["comparisons"])

    def test_exact_reversible_source_fields(self):
        from collections import Counter
        receipts = survey.read_table(self.directory / "alignment-2174-2181-amendments.tsv")
        self.assertEqual(len(receipts), 84)
        self.assertEqual(Counter(r["field"] for r in receipts),
                         dict(cell=78, asserted_stage=3, argument=1, printed_pages=1, form_kind=1))
        self.assertEqual(len({(r["evidence_id"], r["field"]) for r in receipts}), 84)
        for r in receipts:
            self.assertEqual(self.evidence[r["evidence_id"]][r["field"]], r["new_value"])
            self.assertNotEqual(r["old_value"], r["new_value"])
            self.assertTrue(r["source_basis"])
        self.assertFalse((self.directory / "alignment-2174-2181-owner-amendments.tsv").exists())

    def test_native_spans_preserve_all_occurrences_and_certification(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2174-2181-occurrences.tsv")
        self.assertEqual(len(receipts), 25)
        self.assertEqual({r["evidence_id"] for r in receipts},
                         {f["evidence_id"] for f in self.forms
                          if f["evidence_id"].startswith("alignment31-") and f["form_kind"] != "process"})
        for r in receipts:
            form = self.evidence[r["evidence_id"]]
            text = (survey.ROOT / form["basis"]).read_text()
            sheet = int(r["holding_sheet"])
            if form["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if form["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(r["paragraph"]) - 1]
            start, end = int(r["start_char"]), int(r["end_char"])
            self.assertEqual(paragraph, r["paragraph_text"])
            self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), r["paragraph_sha256"])
            self.assertEqual(paragraph[start:end], form["diplomatic_form"])
            self.assertIn((start, end), {(m.start(), m.end()) for m in re.finditer(
                rf"(?<![\w*]){re.escape(form['diplomatic_form'])}(?!\w)", paragraph)})
            self.assertEqual(form["verification"], "text_checked")
        self.assertEqual(self.evidence["seven-cercignani-citation"]["verification"], "page_image_checked")

    def test_seven_chronology_and_raising_are_separate(self):
        ringe = self.evidence["alignment31-seven-ringe-origin"]["argument"]
        fulk = self.evidence["alignment31-seven-fulk-origin"]["argument"]
        self.assertIn("through Grimm", ringe)
        self.assertIn("before Grimm", fulk)
        self.assertIn("post-PGmc", fulk)
        self.assertEqual(self.evidence["fulk-complete-seven-account"]["printed_pages"], "226-227")
        self.assertEqual(self.position("2174", "fulk-complete-seven-pgmc")["attribution_status"], "conditional")
        self.assertEqual(self.position("2174", "seven-cercignani-citation")["stage_interpretation"], "unspecified")
        self.assertIn("not inherited e-to-i", self.evidence["alignment31-seven-rt-back-mutation"]["argument"])
        self.assertEqual(self.evidence["alignment31-seven-kroonen-ordinal-header"]["diplomatic_form"], "*sebunb/dan-")
        self.assertEqual(self.evidence["alignment31-seven-kroonen-ordinal"]["diplomatic_form"], "*sebunþ/dan-")

    def test_shaft_shame_and_shear_do_not_merge_families_or_dates(self):
        self.assertEqual(self.position("2175", "kroonen-core-2175-2")["relation_to_row"], "comparandum")
        self.assertEqual(self.position("2175", "orel-core-2175-4")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2176", "orel-core-2176-2")["relation_to_row"], "same_family")
        for n in (1, 2, 3):
            p = self.position("2177", f"rt-complete-2177-{n:03}")
            self.assertEqual((p["stage_interpretation"], p["stage_basis"]),
                             ("northwest_germanic", "explicit_statement"))
        fragment = self.evidence["rt-complete-2177-007"]
        self.assertEqual((fragment["diplomatic_form"], fragment["form_kind"]), ("*Ih", "stem"))
        self.assertEqual(self.position("2177", fragment["evidence_id"])["relation_to_row"], "comparandum")
        self.assertIn("feolan", fragment["cell"])
        self.assertEqual(self.evidence["alignment31-shear-ringe-past-plural"]["diplomatic_form"], "*skērun")
        self.assertEqual(self.evidence["alignment31-shear-fulk-body"]["diplomatic_form"], '*skerana"')

    def test_sheath_sheep_shield_shilling_preserve_limits(self):
        self.assertEqual(self.evidence["alignment31-sheath-rt-diphthong"]["diplomatic_form"], "scéap")
        self.assertIn("does not quote a sheath", self.evidence["rt-complete-2178-005"]["argument"])
        self.assertEqual(self.position("2178", "rt-complete-2178-005")["relation_to_row"], "process")
        self.assertEqual(next(r for r in self.reviews if (r["row_id"], r["source_key"]) ==
                              ("2178", "Kroonen2013"))["status"], "no_form_found")
        self.assertIn("not an explicit denial", self.evidence["alignment31-sheep-rt-membership"]["argument"])
        for n in (1, 5):
            self.assertEqual(self.position("2180", f"rt-complete-2180-{n:03}")["stage_interpretation"], "pgmc")
        self.assertEqual(self.position("2181", "alignment31-shilling-kroonen-origin")["attribution_status"],
                         "reported")
        self.assertEqual({r["source_key"] for r in self.reviews if r["row_id"] == "2181"}, set(survey.CORE_SOURCES))
        for cid in ("seven-dental-loss-chronology", "sheep-origin-warrants", "shilling-derivation-warrants"):
            self.assertEqual((self.cases[cid]["comparability"], self.cases[cid]["explanation_status"]),
                             ("substantive_difference", "unestablished"))
            reasons = [r for r in self.tables["rationales"] if cid in survey.ids(r["comparison_ids"])]
            self.assertTrue(reasons)
            self.assertTrue(all(r["reason_target"] == "position_support" for r in reasons))


class ThirtiethAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.rows = set(map(str, range(2166, 2174)))
        cls.members = [p for p in cls.tables["analyses"] if p["row_id"] in cls.rows]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_individual_identities_and_honest_dictionary_only_scope(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (193, 189))
        self.assertEqual(sum(not p["evidence_id"].startswith("alignment30-") for p in self.members), 114)
        for row in self.rows:
            case = self.cases["core-" + row]
            members = [p for p in self.members if p["row_id"] == row]
            self.assertEqual((case["alignment_status"], case["explanation_status"]),
                             ("bounded_limit", "unestablished"))
            self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
            self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in members})
            self.assertTrue(case["alignment_limits"])
            self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                and survey.analytical.feature_values(p) for p in members))
        for row in ("2168", "2170"):
            self.assertEqual({r["source_key"] for r in self.reviews if r["row_id"] == row},
                             set(survey.CORE_SOURCES))

    def test_exact_reversible_annotation_receipts(self):
        from collections import Counter
        receipts = survey.read_table(self.directory / "alignment-2166-2173-amendments.tsv")
        self.assertEqual(len(receipts), 128)
        self.assertEqual(len({(r["evidence_id"], r["field"]) for r in receipts}), 128)
        self.assertEqual(Counter(r["field"] for r in receipts),
                         dict(cell=114, asserted_stage=10, argument=2, printed_pages=2))
        successors = survey.read_table(self.directory / "alignment-2190-2197-amendments.tsv")
        for receipt in receipts:
            with self.subTest(evidence=receipt["evidence_id"], field=receipt["field"]):
                expected = receipt["new_value"]
                for successor in successors:
                    if (successor["evidence_id"], successor["field"]) == (
                            receipt["evidence_id"], receipt["field"]):
                        self.assertEqual(successor["old_value"], expected)
                        expected = successor["new_value"]
                self.assertEqual(self.evidence[receipt["evidence_id"]][receipt["field"]], expected)
                self.assertNotEqual(receipt["old_value"], receipt["new_value"])
                self.assertTrue(receipt["source_basis"])
        self.assertFalse((self.directory / "alignment-2166-2173-owner-amendments.tsv").exists())

    def test_all_native_occurrences_resolve_without_new_image_certification(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2166-2173-occurrences.tsv")
        self.assertEqual(len(receipts), 43)
        self.assertEqual({r["evidence_id"] for r in receipts},
                         {f["evidence_id"] for f in self.forms
                          if f["evidence_id"].startswith("alignment30-") and f["form_kind"] != "process"})
        for receipt in receipts:
            form = self.evidence[receipt["evidence_id"]]
            text = (survey.ROOT / form["basis"]).read_text()
            sheet = int(receipt["holding_sheet"])
            if form["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if form["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(receipt["paragraph"]) - 1]
            start, end = int(receipt["start_char"]), int(receipt["end_char"])
            with self.subTest(evidence=form["evidence_id"]):
                self.assertEqual(paragraph, receipt["paragraph_text"])
                self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), receipt["paragraph_sha256"])
                self.assertEqual(paragraph[start:end], form["diplomatic_form"])
                self.assertIn((start, end), {(m.start(), m.end()) for m in re.finditer(
                    rf"(?<![\w*]){re.escape(form['diplomatic_form'])}(?!\w)", paragraph)})
                self.assertEqual((form["printed_pages"], form["verification"]),
                                 (receipt["printed_pages"], "text_checked"))
        receipt = next(r for r in receipts if r["evidence_id"] == "alignment30-set-orel-sit-body")
        self.assertIn("*setjanan str.vb.", receipt["paragraph_text"])

    def test_salt_direction_and_adjective_date_are_not_exclusive_dispute(self):
        self.assertIn("derived from the strong verb", self.evidence["kroonen-core-2166-1"]["argument"])
        self.assertIn("does not explicitly contradict", self.evidence["alignment30-salt-orel-family"]["argument"])
        self.assertEqual(self.position("2166", "rt-complete-2166-003")["stage_interpretation"],
                         "northwest_germanic")
        self.assertEqual(self.position("2166", "rt-complete-2166-003")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2166", "ringe-complete-salt-family")["stage_interpretation"],
                         "unspecified")
        self.assertEqual(self.evidence["rt-complete-2166-002"]["diplomatic_form"], "*szlt")

    def test_salve_nominal_chain_and_occurrence_specific_quantity(self):
        for n in (1, 2):
            self.assertEqual(self.position("2167", f"rt-complete-2167-{n:03}")["relation_to_row"],
                             "same_etymon_citation")
        for n in range(3, 8):
            self.assertEqual(self.position("2167", f"rt-complete-2167-{n:03}")["relation_to_row"],
                             "same_etymon_other_cell")
        self.assertEqual(self.evidence["alignment30-salve-ringe-nominal-123"]["diplomatic_form"], "*salbō̄")
        self.assertEqual(self.evidence["ringe-complete-salve-base-image"]["diplomatic_form"], "*salbō")
        self.assertNotEqual(self.evidence["ringe-complete-salve-base-image"]["verification"], "text_checked")
        self.assertEqual(self.position("2167", "alignment30-salve-fulk-base")["attribution_status"],
                         "conditional")
        self.assertIn("instrumental", self.evidence["alignment30-salve-fulk-base"]["cell"])
        self.assertEqual(self.position("2167", "alignment30-salve-rt-anoint-184")["relation_to_row"],
                         "same_family")

    def test_sap_cells_and_seam_family_are_not_uncertain_identity(self):
        for n in range(1, 6):
            self.assertEqual(self.position("2168", f"kroonen-core-2168-{n}")["relation_to_row"],
                             "same_etymon_citation")
        self.assertEqual(self.position("2168", "kroonen-core-2168-6")["relation_to_row"],
                         "same_etymon_other_cell")
        self.assertEqual(self.evidence["alignment30-sap-kroonen-gen"]["diplomatic_form"], "*sHp-n-ós")
        self.assertIn("bibliographic report", self.evidence["alignment30-sap-orel-connection"]["argument"])
        self.assertEqual(self.evidence["kroonen-core-2170-1"]["printed_pages"], "427")
        self.assertEqual(self.position("2170", "orel-core-2170-2")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2170", "alignment30-seam-kroonen-ancestry")["stage_interpretation"],
                         "pre_germanic")
        self.assertIn("not Germanic suffix identity", self.evidence["alignment30-seam-kroonen-formation"]["argument"])

    def test_sea_lexical_identity_does_not_choose_hiatus_mechanism(self):
        self.assertEqual(self.position("2169", "rt-complete-2169-009")["relation_to_row"],
                         "same_etymon_other_cell")
        self.assertEqual(self.position("2169", "rt-complete-2169-009")["attribution_status"], "conditional")
        for n in range(10, 19):
            self.assertEqual(self.position("2169", f"rt-complete-2169-{n:03}")["relation_to_row"], "comparandum")
        self.assertIn("apocope or contraction", self.evidence["alignment30-sea-rt-hiatus"]["argument"])
        self.assertEqual(self.evidence["alignment30-sea-kroonen-flow"]["diplomatic_form"], "*soikw-í-")
        for cid in ("sea-etymological-warrants", "seek-causative-warrants"):
            self.assertEqual((self.cases[cid]["comparability"], self.cases[cid]["explanation_status"]),
                             ("substantive_difference", "unestablished"))
            reasons = [r for r in self.tables["rationales"] if cid in survey.ids(r["comparison_ids"])]
            self.assertTrue(reasons)
            self.assertTrue(all(r["reason_target"] == "position_support" for r in reasons))

    def test_seek_actual_cells_and_explicit_dates(self):
        for eid in ("ringe-complete-seek", "ringe-complete-seek-past", "ringe-complete-seek-participle"):
            self.assertEqual(self.position("2171", eid)["stage_interpretation"], "pgmc")
        self.assertIn("present2sg", self.evidence["alignment30-seek-fulk-finite"]["cell"])
        self.assertEqual(self.evidence["alignment30-seek-fulk-infinitive"]["diplomatic_form"], '*sōkijana"')
        self.assertEqual(self.evidence["fulk-complete-index-seek"]["diplomatic_form"], "sōkijanaⁿ")
        self.assertEqual(self.position("2171", "rt-complete-2171-006")["stage_interpretation"], "unspecified")
        self.assertEqual(self.position("2171", "rt-complete-2171-010")["stage_interpretation"], "oe")
        self.assertIn("reported", self.evidence["alignment30-seek-orel-formation"]["argument"])

    def test_send_native_base_and_present_are_not_past(self):
        self.assertEqual(self.evidence["alignment30-send-orel-base-body"]["diplomatic_form"], "*senpanan")
        self.assertEqual(self.evidence["orel-core-2172-2"]["diplomatic_form"], "*senþanan")
        self.assertIn("present indicative", self.evidence["fulk-complete-send-strong-weak"]["argument"])
        self.assertIn("not a quotation of an archaic", self.evidence["fulk-complete-send-strong-weak"]["argument"])
        for suffix, cell in (("second", "2sg"), ("third", "3sg"), ("past", "past")):
            self.assertIn(cell, self.evidence["alignment30-send-fulk-" + suffix]["cell"])
        self.assertEqual(self.position("2172", "ringe-complete-send")["stage_interpretation"], "pgmc")
        self.assertIn("nasal-conditioned", self.evidence["alignment30-send-rt-raising"]["argument"])

    def test_set_underlying_date_repeated_cells_and_inherited_gesatted(self):
        p = self.position("2173", "rt-complete-2173-003")
        self.assertEqual((p["relation_to_row"], p["stage_interpretation"]), ("same_etymon_citation", "pwgmc"))
        self.assertEqual(self.evidence["rt-complete-2173-018"]["diplomatic_form"], "gesatted")
        self.assertEqual(self.evidence["alignment30-set-fulk-sit"]["diplomatic_form"], '*setjana"')
        self.assertEqual(self.evidence["alignment30-set-fulk-expected"]["form_kind"], "word")
        self.assertIn("counterfactual", self.evidence["alignment30-set-fulk-expected"]["cell"])
        for eid in ("rt-complete-2173-009", "rt-complete-2173-012", "rt-complete-2173-020"):
            self.assertEqual(self.evidence[eid]["diplomatic_form"], "seted")
        receipts = survey.read_table(self.directory / "alignment-2166-2173-occurrences.tsv")
        for label, inherited in (("mercian-participle", "rt-complete-2173-016"),
                                 ("mercian-plural", "rt-complete-2173-015")):
            eid = "alignment30-set-rt-" + label
            self.assertEqual(self.evidence[eid]["diplomatic_form"], self.evidence[inherited]["diplomatic_form"])
            receipt = next(r for r in receipts if r["evidence_id"] == eid)
            self.assertIn("Ps(A)", receipt["paragraph_text"])
        self.assertIn("early WS", self.evidence["alignment30-set-rt-ws-participle"]["cell"])


class TwentyNinthAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.rows = set(map(str, range(2158, 2166)))
        cls.members = [p for p in cls.tables["analyses"] if p["row_id"] in cls.rows]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_all_inherited_identities_and_scoped_causes(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (136, 132))
        self.assertEqual(sum(not p["evidence_id"].startswith("alignment29-") for p in self.members), 75)
        for row in self.rows:
            case = self.cases["core-" + row]
            members = [p for p in self.members if p["row_id"] == row]
            self.assertEqual((case["alignment_status"], case["explanation_status"]),
                             ("bounded_limit", "unestablished"))
            self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
            self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])),
                             {p["evidence_id"] for p in members})
            self.assertTrue(case["alignment_limits"])
            self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                and survey.analytical.feature_values(p) for p in members))
        for cid in ("rye-n-stem-gemination-warrants", "sail-etymological-preferences"):
            self.assertEqual((self.cases[cid]["comparability"], self.cases[cid]["explanation_status"]),
                             ("substantive_difference", "unestablished"))
            reasons = [r for r in self.tables["rationales"] if cid in survey.ids(r["comparison_ids"])]
            self.assertTrue(reasons)
            self.assertTrue(all(r["reason_target"] == "position_support" for r in reasons))

    def test_all_literal_receipts_resolve_native_whole_tokens(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2158-2165-occurrences.tsv")
        self.assertEqual(len(receipts), 28)
        self.assertEqual({r["evidence_id"] for r in receipts},
                         {f["evidence_id"] for f in self.forms
                          if f["evidence_id"].startswith("alignment29-") and f["form_kind"] != "process"})
        for receipt in receipts:
            form = self.evidence[receipt["evidence_id"]]
            text = (survey.ROOT / form["basis"]).read_text()
            sheet = int(receipt["holding_sheet"])
            if receipt["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if receipt["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(receipt["paragraph"]) - 1]
            start, end = int(receipt["start_char"]), int(receipt["end_char"])
            with self.subTest(evidence=receipt["evidence_id"]):
                self.assertEqual(paragraph, receipt["paragraph_text"])
                self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), receipt["paragraph_sha256"])
                self.assertEqual(paragraph[start:end], form["diplomatic_form"])
                self.assertIn((start, end), {(m.start(), m.end()) for m in re.finditer(
                    rf"(?<![\w*]){re.escape(form['diplomatic_form'])}(?!\w)", paragraph)})
                self.assertEqual((form["printed_pages"], form["verification"]),
                                 (receipt["printed_pages"], "text_checked"))

    def test_exact_source_and_owner_field_receipts(self):
        receipts = survey.read_table(self.directory / "alignment-2158-2165-amendments.tsv")
        self.assertEqual(len(receipts), 86)
        self.assertEqual(len({(r["evidence_id"], r["field"]) for r in receipts}), 86)
        self.assertEqual({field: sum(r["field"] == field for r in receipts)
                          for field in ("cell", "asserted_stage", "argument", "printed_pages")},
                         dict(cell=75, asserted_stage=7, argument=3, printed_pages=1))
        for receipt in receipts:
            self.assertEqual(self.evidence[receipt["evidence_id"]][receipt["field"]], receipt["new_value"])
            self.assertNotEqual(receipt["old_value"], receipt["new_value"])
            self.assertTrue(receipt["source_basis"])
        owners = survey.read_table(self.directory / "alignment-2158-2165-owner-amendments.tsv")
        successors = survey.read_table(self.directory / "alignment-2246-2253-owner-amendments.tsv")
        self.assertEqual({(r["owner"], r["identity"], r["field"]) for r in owners}, {
            ("reading_scopes.tsv", "rt-oe-phonology", "evidence_ids"),
            ("reading_scopes.tsv", "rt-oe-phonology", "assessment"),
            ("reading_accountability/rt-applicability.tsv", "2160", "disposition"),
            ("reading_accountability/rt-applicability.tsv", "2160", "actual_consulted_pages"),
            ("reading_accountability/rt-applicability.tsv", "2160", "assessment"),
            ("reading_accountability/rt-applicability.tsv", "2160", "review_evidence_ids"),
        })
        self.assertEqual(len(owners), 6)
        for receipt in owners:
            records = survey.read_table(survey.ROOT / survey.DIRECTORY / receipt["owner"])
            key = "scope_id" if receipt["owner"] == "reading_scopes.tsv" else "row_id"
            record = next(r for r in records if r[key] == receipt["identity"])
            expected = receipt["new_value"]
            for successor in successors:
                if all(successor[field] == receipt[field] for field in ("owner", "identity", "field")):
                    self.assertEqual(successor["old_value"], expected)
                    expected = successor["new_value"]
            self.assertEqual(record[receipt["field"]], expected)
            self.assertNotEqual(receipt["old_value"], receipt["new_value"])
            self.assertTrue(receipt["source_basis"])
        target = next(r for r in survey.read_table(survey.ROOT / survey.DIRECTORY / "review_targets.tsv")
                      if (r["row_id"], r["source_key"]) == ("2160", "RingeTaylor2014"))
        self.assertEqual(target["scope_ids"], "rt-oe-phonology")
        self.assertIn("Actual PWGmc oar/rudder", target["selection_basis"])
        review = next(r for r in self.reviews if (r["row_id"], r["source_key"]) == ("2160", "RingeTaylor2014"))
        self.assertEqual(review["status"], "evidence_found")
        self.assertTrue({"alignment29-rudder-rt-cluster", "alignment29-rudder-rt-early",
                         "alignment29-rudder-rt-later", "alignment29-rudder-rt-epenthesis"} <=
                        set(survey.ids(review["evidence_ids"])))

    def test_room_gender_and_rope_derivatives(self):
        room = self.evidence["kroonen-core-2158-1"]
        self.assertIn("OE rúm is explicitly masculine", room["argument"])
        self.assertIn("Dutch ruim neuter", room["argument"])
        self.assertEqual(survey.analytical.feature_values(
            self.position("2158", room["evidence_id"]))["gender"],
            "OE masculine; cross-language nominal genders not collapsed")
        self.assertEqual(self.position("2158", "alignment29-room-kroonen-base")["relation_to_row"],
                         "same_family")
        self.assertIn("bibliographic report", self.evidence["alignment29-room-orel-genealogy"]["argument"])
        self.assertIn("shortened geminate", self.evidence["alignment29-rope-kroonen-geminate"]["argument"])
        self.assertEqual(self.evidence["alignment29-rope-kroonen-ancestry"]["diplomatic_form"], "*Hroip-nó-")
        self.assertEqual(self.position("2159", "alignment29-rope-kroonen-ancestry")["stage_interpretation"],
                         "unspecified")
        self.assertEqual(self.position("2159", "alignment29-rope-orel-fastening")["relation_to_row"],
                         "same_family")
        self.assertIn("hypothetical OE compound", self.evidence["alignment29-rope-rt-translation"]["argument"])
        self.assertIn("pseudo-cognates", self.evidence["alignment29-rope-rt-translation"]["argument"])

    def test_rudder_instrument_tu_and_native_epenthesis_cells(self):
        self.assertEqual(self.position("2160", "ringe-complete-rudder")["stage_interpretation"], "pgmc")
        self.assertIn("not the same noun", self.evidence["alignment29-rudder-kroonen-instrument"]["argument"])
        self.assertEqual(self.position("2160", "alignment29-rudder-kroonen-tu")["relation_to_row"], "same_family")
        self.assertEqual(self.evidence["alignment29-rudder-kroonen-tu"]["diplomatic_form"], "*rōpru-")
        for eid, literal, stage, relation in (
            ("alignment29-rudder-rt-cluster", "*ropr", "pwgmc", "same_etymon_citation"),
            ("alignment29-rudder-rt-early", "r66r", "oe", "same_etymon_other_cell"),
            ("alignment29-rudder-rt-later", "ropor", "oe", "same_etymon_other_cell"),
        ):
            self.assertEqual(self.evidence[eid]["diplomatic_form"], literal)
            self.assertEqual((self.position("2160", eid)["stage_interpretation"],
                              self.position("2160", eid)["relation_to_row"]), (stage, relation))
        self.assertIn("selected masculine ending", self.evidence["alignment29-rudder-orel-instrument"]["argument"])

    def test_run_conditional_finite_cells_and_independent_native_quote(self):
        expected = {"singular-h": "*hзri-néH-ti", "singular-u": "*hзri-néu-ti",
                    "plural-h": "*hзri-nH-énti", "plural-u": "*hзri-nu-énti"}
        for suffix, literal in expected.items():
            eid = "alignment29-run-kroonen-" + suffix
            self.assertEqual(self.evidence[eid]["diplomatic_form"], literal)
            self.assertEqual((self.position("2161", eid)["attribution_status"],
                              self.position("2161", eid)["relation_to_row"]), ("conditional", "same_etymon_other_cell"))
        self.assertEqual(self.evidence["alignment29-run-kroonen-noun"]["diplomatic_form"], "*runi-")
        self.assertEqual(self.position("2161", "alignment29-run-kroonen-noun")["relation_to_row"], "same_family")
        for suffix, literal in (("first-root", "*urnw-"), ("second-root", "*ri-nw-")):
            eid = "alignment29-run-ringe-" + suffix
            self.assertEqual(self.evidence[eid]["diplomatic_form"], literal)
            self.assertEqual(self.position("2161", eid)["attribution_status"], "conditional")
        self.assertEqual((self.position("2161", "ringe-complete-run-underlying")["stage_interpretation"],
                          self.position("2161", "ringe-complete-run-underlying")["attribution_status"]),
                         ("pgmc", "conditional"))
        native = self.evidence["alignment29-run-fulk-native"]
        self.assertEqual((native["diplomatic_form"], native["verification"]), ('*rinwana"', "text_checked"))
        self.assertTrue(any(f["diplomatic_form"] == "*rinwanaⁿ" and f["verification"] != "text_checked"
                            for f in self.forms if "2161" in survey.ids(f["row_ids"])))
        self.assertIn("does not itself quote run", self.evidence["fulk-complete-run-n-infix"]["argument"])
        self.assertEqual(self.evidence["rt-complete-2161-002"]["diplomatic_form"], "*iman")
        self.assertEqual(self.position("2161", "rt-complete-2161-004")["stage_interpretation"], "oe")
        self.assertIn("predates breaking in Anglian", self.evidence["alignment29-run-rt-metathesis"]["argument"])

    def test_rust_family_and_intra_author_suffix_alternatives(self):
        self.assertIn("does not quote rustō", self.evidence["alignment29-rust-kroonen-family"]["argument"])
        self.assertEqual(self.position("2162", "alignment29-rust-ringe-base")["relation_to_row"], "same_family")
        self.assertEqual(self.evidence["alignment29-rust-ringe-base"]["diplomatic_form"], "*reudaną")
        argument = self.evidence["alignment29-rust-ringe-cluster"]["argument"]
        self.assertIn("suffix is usual", argument)
        self.assertIn("dental+t to st", argument)
        self.assertIn("unresolved", argument)

    def test_rye_conditional_paradigm_and_broader_law_rejection(self):
        for suffix, literal in (("nom", "*rugō"), ("gen", "*rukkaz")):
            eid = "alignment29-rye-kroonen-" + suffix
            self.assertEqual(self.evidence[eid]["diplomatic_form"], literal)
            self.assertEqual((self.position("2163", eid)["relation_to_row"],
                              self.position("2163", eid)["attribution_status"]),
                             ("same_etymon_other_cell", "conditional"))
        self.assertEqual(self.evidence["kroonen-core-2163-2"]["printed_pages"], "416")
        self.assertEqual(self.evidence["alignment29-rye-kroonen-body"]["printed_pages"], "417")
        self.assertIn("If weakly reflected", self.evidence["alignment29-rye-kroonen-allomorphy"]["argument"])
        self.assertIn("not a direct rebuttal", self.evidence["alignment29-rye-ringe-rejection"]["argument"])
        self.assertIn("n-stems not obviously predominant", self.evidence["alignment29-rye-ringe-rejection"]["argument"])
        self.assertIn("not a chronology verdict", self.evidence["alignment29-rye-rt-mutation"]["argument"])

    def test_sail_preferences_do_not_invent_epenthesis_or_exclusive_denial(self):
        self.assertEqual((self.position("2164", "alignment29-sail-kroonen-baltic")["relation_to_row"],
                          self.position("2164", "alignment29-sail-kroonen-baltic")["attribution_status"]),
                         ("comparandum", "conditional"))
        self.assertIn("Cut-piece-of-cloth/root-sek account possible",
                      self.evidence["alignment29-sail-kroonen-preference"]["argument"])
        self.assertIn("Germanic borrowing stated", self.evidence["alignment29-sail-orel-preference"]["argument"])
        self.assertEqual(self.evidence["rt-complete-2164-006"]["printed_pages"], "329-330")
        self.assertIn("usually non-epenthesizing", self.evidence["rt-complete-2164-006"]["argument"])
        self.assertIn("segilgaerd", self.evidence["rt-complete-2164-006"]["argument"])
        self.assertIn("does not claim an inserted vowel", self.evidence["rt-complete-2164-006"]["argument"])

    def test_sake_comparanda_native_corruptions_and_repeated_cells(self):
        for n in range(1, 6):
            self.assertEqual(self.position("2165", f"rt-complete-2165-{n:03}")["relation_to_row"], "comparandum")
        self.assertEqual(self.position("2165", "rt-complete-2165-009")["stage_interpretation"], "northwest_germanic")
        self.assertEqual(self.position("2165", "rt-complete-2165-015")["stage_interpretation"], "northwest_germanic")
        originals = {self.evidence[f"rt-complete-2165-{n:03}"]["diplomatic_form"] for n in range(6, 19)}
        self.assertTrue({"*sak6z", "*seeku", "*seek#&", "*szeku"} <= originals)
        for suffix, literal in (("oe", "sacu"), ("oblique-ae", "scece"), ("oblique-a", "sace")):
            eid = "alignment29-sake-rt-" + suffix
            self.assertEqual(self.evidence[eid]["diplomatic_form"], literal)
            self.assertEqual(self.position("2165", eid)["stage_interpretation"], "oe")
        self.assertIn("survive light stressed syllables", self.evidence["alignment29-sake-rt-retention"]["argument"])
        self.assertIn("semantic comparandum", self.evidence["alignment29-sake-rt-semantics"]["argument"])


class TwentyEighthAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.rows = set(map(str, range(2150, 2158)))
        cls.members = [p for p in cls.tables["analyses"] if p["row_id"] in cls.rows]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_inherited_identities_bounded_links_and_unestablished_causes(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (112, 108))
        self.assertEqual(sum(not p["evidence_id"].startswith("alignment28-") for p in self.members), 56)
        for row in self.rows:
            case = self.cases["core-" + row]
            members = [p for p in self.members if p["row_id"] == row]
            self.assertEqual((case["alignment_status"], case["explanation_status"]),
                             ("bounded_limit", "unestablished"))
            self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
            self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])),
                             {p["evidence_id"] for p in members})
            self.assertTrue(case["alignment_limits"])
            self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                for p in members))
        for cid in ("read-innovative-preterite-mechanisms", "reek-smoke-cognate-admission"):
            self.assertEqual((self.cases[cid]["comparability"], self.cases[cid]["explanation_status"]),
                             ("substantive_difference", "unestablished"))
            reasons = [r for r in self.tables["rationales"] if cid in survey.ids(r["comparison_ids"])]
            self.assertTrue(reasons)
            self.assertTrue(all(r["reason_target"] == "position_support" for r in reasons))

    def test_literal_receipts_independently_resolve_native_whole_tokens(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2150-2157-occurrences.tsv")
        self.assertEqual(len(receipts), 26)
        self.assertEqual({r["evidence_id"] for r in receipts},
                         {f["evidence_id"] for f in self.forms
                          if f["evidence_id"].startswith("alignment28-") and f["form_kind"] != "process"})
        for receipt in receipts:
            form = self.evidence[receipt["evidence_id"]]
            text = (survey.ROOT / form["basis"]).read_text()
            sheet = int(receipt["holding_sheet"])
            if receipt["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if receipt["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(receipt["paragraph"]) - 1]
            start, end = int(receipt["start_char"]), int(receipt["end_char"])
            with self.subTest(evidence=receipt["evidence_id"]):
                self.assertEqual(paragraph, receipt["paragraph_text"])
                self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), receipt["paragraph_sha256"])
                self.assertEqual(paragraph[start:end], form["diplomatic_form"])
                self.assertIn((start, end), {(m.start(), m.end()) for m in re.finditer(
                    rf"(?<![\w*]){re.escape(form['diplomatic_form'])}(?!\w)", paragraph)})
                self.assertEqual((form["printed_pages"], form["verification"]),
                                 (receipt["printed_pages"], "text_checked"))

    def test_exact_source_receipts_and_unchanged_consultation_owners(self):
        receipts = survey.read_table(self.directory / "alignment-2150-2157-amendments.tsv")
        self.assertEqual(len(receipts), 61)
        self.assertEqual(len({(r["evidence_id"], r["field"]) for r in receipts}), 61)
        self.assertEqual({field: sum(r["field"] == field for r in receipts)
                          for field in ("cell", "asserted_stage", "argument", "form_kind")},
                         dict(cell=56, asserted_stage=2, argument=2, form_kind=1))
        for receipt in receipts:
            self.assertEqual(self.evidence[receipt["evidence_id"]][receipt["field"]], receipt["new_value"])
            self.assertNotEqual(receipt["old_value"], receipt["new_value"])
            self.assertTrue(receipt["source_basis"])
        for row in ("2154", "2155", "2157"):
            review = next(r for r in self.reviews if (r["row_id"], r["source_key"]) == (row, "Kroonen2013"))
            self.assertEqual(review["status"], "no_form_found")
        self.assertFalse((self.directory / "alignment-2150-2157-owner-amendments.tsv").exists())

    def test_read_let_and_read_nouns_do_not_become_selected_cells(self):
        for n in (4, 6, 8, 10):
            self.assertEqual(self.position("2150", f"rt-complete-2150-{n:03}")["relation_to_row"], "comparandum")
        for n in (2, 3, 4):
            self.assertEqual(self.position("2150", f"orel-core-2150-{n}")["relation_to_row"], "same_family")
        self.assertIn("stative/factitive", self.evidence["rt-complete-2150-013"]["argument"])
        self.assertIn("separate", self.evidence["rt-complete-2150-013"]["argument"])
        expected = {
            "alignment28-read-ringe-full": ("*rerōd", "pgmc"),
            "alignment28-read-ringe-default": ("*rerdun", "pgmc"),
            "alignment28-read-fulk-full": ("*re-rōþ-", "pgmc"),
            "alignment28-read-fulk-default-stem": ("*re-rð-", "pgmc"),
            "alignment28-read-fulk-infix": ("*r-e-æd", "northwest_germanic"),
        }
        for eid, (literal, stage) in expected.items():
            self.assertEqual(self.evidence[eid]["diplomatic_form"], literal)
            self.assertEqual(self.position("2150", eid)["stage_interpretation"], stage)
        self.assertEqual(self.position("2150", "alignment28-read-fulk-let-expected")["relation_to_row"], "comparandum")
        self.assertIn("partly overlapping", self.evidence["alignment28-read-fulk-infixation"]["argument"])

    def test_ride_short_participle_and_qualified_lowering_are_not_infinitives(self):
        self.assertEqual(self.evidence["alignment28-ride-fulk-infinitive"]["printed_pages"], "52")
        self.assertEqual(self.evidence["alignment28-ride-fulk-infinitive"]["diplomatic_form"], '*rīðana"')
        for eid, literal in (("alignment28-ride-fulk-participle", "*riðanaz"),
                             ("alignment28-ride-fulk-lowered", "*reðanaz")):
            self.assertEqual(self.evidence[eid]["diplomatic_form"], literal)
            self.assertEqual(self.evidence[eid]["printed_pages"], "285")
            self.assertEqual((self.position("2153", eid)["relation_to_row"],
                              self.position("2153", eid)["attribution_status"]),
                             ("same_etymon_other_cell", "conditional"))
        self.assertEqual(self.position("2153", "ringe-complete-ride-loan-lead")["stage_interpretation"], "pgmc")
        self.assertIn("might or might not", self.evidence["alignment28-ride-ringe-loan"]["argument"])
        for n in range(1, 6):
            self.assertEqual(self.position("2153", f"rt-complete-2153-{n:03}")["relation_to_row"], "same_family")
        reason = next(r for r in self.tables["rationales"] if r["rationale_id"] == "r28-ride-fulk-lowering")
        self.assertEqual((reason["reason_target"], reason["conditioning_tags"]),
                         ("position_support", "lowering_nonhigh"))
        self.assertIn("slender", reason["statement"])

    def test_roe_phonetics_derivatives_and_research_only_status(self):
        row = next(r for r in self.corpus if r["row_id"] == "2156")
        self.assertEqual((row["runnable"], row["target"]), ("0", "-"))
        self.assertEqual(self.position("2156", "kroonen-core-2156-3")["attribution_status"], "rejected")
        for n, literal in ((1, "*ai"), (2, "*[a1]"), (3, "*{a-1]"), (4, "*[a-*]")):
            p = self.position("2156", f"rt-complete-2156-{n:03}")
            self.assertEqual((p["relation_to_row"], p["comparison_unit"], p["stage_interpretation"]),
                             ("comparandum", "printed_representation", "unspecified"))
            self.assertEqual(self.evidence[p["evidence_id"]]["diplomatic_form"], literal)
        self.assertEqual(self.position("2156", "rt-complete-2156-006")["stage_interpretation"], "northwest_germanic")
        self.assertEqual(self.position("2156", "alignment28-roe-rt-inscription")["attribution_status"], "conditional")
        self.assertIn("unchanged inherited ai", self.evidence["alignment28-roe-rt-runic"]["argument"])
        self.assertEqual(self.evidence["alignment28-roe-rt-hiatus"]["diplomatic_form"], "rda")

    def test_rest_coat_rood_and_rind_family_boundaries(self):
        self.assertEqual(self.position("2152", "alignment28-rest-kroonen-calm")["relation_to_row"], "comparandum")
        self.assertIn("explicitly unrelated", self.evidence["alignment28-rest-kroonen-calm"]["cell"])
        self.assertEqual(self.evidence["alignment28-rest-kroonen-course"]["diplomatic_form"], "*rësō-")
        self.assertEqual(self.evidence["orel-core-2154-1"]["diplomatic_form"], "*renđō(n)")
        self.assertEqual(self.position("2154", "rt-complete-2154-001")["stage_interpretation"], "pwgmc")
        self.assertIn("another etymon", self.evidence["orel-core-2155-1"]["cell"])
        self.assertEqual(self.evidence["orel-core-2157-1"]["diplomatic_form"], "*rōđō(n)")
        self.assertEqual(self.position("2150", "alignment28-read-kroonen-causative")["relation_to_row"], "same_family")
        self.assertIn("not rood", self.evidence["alignment28-read-kroonen-causative"]["cell"])


class TwentySeventhAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.rows = set(map(str, range(2142, 2150)))
        cls.members = [p for p in cls.tables["analyses"] if p["row_id"] in cls.rows]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_inherited_identities_bounded_links_and_unestablished_causes(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (145, 139))
        self.assertEqual(sum(not p["evidence_id"].startswith("alignment27-") for p in self.members), 79)
        for row in self.rows:
            case = self.cases["core-" + row]
            members = [p for p in self.members if p["row_id"] == row]
            self.assertEqual((case["alignment_status"], case["explanation_status"]),
                             ("bounded_limit", "unestablished"))
            self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
            self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])),
                             {p["evidence_id"] for p in members})
            self.assertTrue(case["alignment_limits"])
            self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                for p in members))
        for cid in ("nine-velar-origin-and-trigger", "one-accusative-raising-and-istems"):
            self.assertEqual((self.cases[cid]["comparability"], self.cases[cid]["explanation_status"]),
                             ("substantive_difference", "unestablished"))
            reasons = [r for r in self.tables["rationales"] if cid in survey.ids(r["comparison_ids"])]
            self.assertTrue(reasons)
            self.assertTrue(all(r["reason_target"] == "position_support" for r in reasons))

    def test_literal_receipts_independently_resolve_native_whole_tokens(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2142-2149-occurrences.tsv")
        self.assertEqual(len(receipts), 27)
        self.assertEqual({r["evidence_id"] for r in receipts},
                         {f["evidence_id"] for f in self.forms
                          if f["evidence_id"].startswith("alignment27-") and f["form_kind"] != "process"})
        for receipt in receipts:
            form = self.evidence[receipt["evidence_id"]]
            text = (survey.ROOT / form["basis"]).read_text()
            sheet = int(receipt["holding_sheet"])
            if receipt["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if receipt["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(receipt["paragraph"]) - 1]
            start, end = int(receipt["start_char"]), int(receipt["end_char"])
            with self.subTest(evidence=receipt["evidence_id"]):
                self.assertEqual(paragraph, receipt["paragraph_text"])
                self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), receipt["paragraph_sha256"])
                self.assertEqual(paragraph[start:end], form["diplomatic_form"])
                self.assertIn((start, end), {(m.start(), m.end()) for m in
                    re.finditer(rf"(?<![\w*]){re.escape(form['diplomatic_form'])}(?!\w)", paragraph)})
                self.assertEqual((form["printed_pages"], form["verification"]),
                                 (receipt["printed_pages"], "text_checked"))
        age = next(r for r in receipts if r["evidence_id"] == "alignment27-one-kroonen-age")
        self.assertEqual((age["printed_pages"], age["holding_sheet"]), ("16", "54"))

    def test_exact_annotation_receipts_do_not_change_owners(self):
        receipts = survey.read_table(self.directory / "alignment-2142-2149-amendments.tsv")
        self.assertEqual(len(receipts), 98)
        self.assertEqual(len({(r["evidence_id"], r["field"]) for r in receipts}), 98)
        self.assertEqual({field: sum(r["field"] == field for r in receipts)
                          for field in ("cell", "asserted_stage", "argument", "printed_pages", "quoted_author")},
                         dict(cell=76, asserted_stage=12, argument=2, printed_pages=7, quoted_author=1))
        for receipt in receipts:
            self.assertEqual(self.evidence[receipt["evidence_id"]][receipt["field"]], receipt["new_value"])
            self.assertNotEqual(receipt["old_value"], receipt["new_value"])
            self.assertTrue(receipt["source_basis"])
        for row, source in (("2146", "Fulk2018"), ("2143", "RingeTaylor2014")):
            review = next(r for r in self.reviews if (r["row_id"], r["source_key"]) == (row, source))
            self.assertEqual(review["status"], "discussion_only")
        self.assertFalse((self.directory / "alignment-2142-2149-owner-amendments.tsv").exists())

    def test_nine_ordinals_inflected_triggers_and_later_blocker(self):
        self.assertEqual(self.position("2142", "rt-complete-2142-002")["relation_to_row"], "comparandum")
        self.assertEqual(self.position("2142", "rt-complete-2142-002")["attribution_status"], "conditional")
        self.assertEqual(self.position("2142", "alignment27-nine-rt-tenth")["relation_to_row"], "comparandum")
        self.assertEqual(self.position("2142", "alignment27-nine-rt-north")["stage_interpretation"], "oe")
        trigger = self.position("2142", "alignment27-nine-fulk-i-option")
        self.assertEqual((trigger["relation_to_row"], trigger["attribution_status"]),
                         ("same_etymon_other_cell", "reported"))
        self.assertEqual(self.evidence[trigger["evidence_id"]]["quoted_author"], "Ross & Berns (1992:589)")
        self.assertEqual(self.position("2142", "fulk-complete-nine-euler-reported")["attribution_status"], "rejected")
        self.assertIn("no convincing explanation", self.evidence["alignment27-nine-rt-unexplained"]["argument"])
        self.assertIn("blocking", self.evidence["rt-complete-2142-003"]["cell"])

    def test_nose_local_pgmc_stem_is_not_oe_u_stem_or_nostril(self):
        stem = self.position("2143", "ringe-complete-nose")
        self.assertEqual((stem["stage_interpretation"], stem["stage_basis"]), ("pgmc", "explicit_statement"))
        self.assertEqual(survey.analytical.feature_values(stem)["stem_class"], "consonant stem")
        oe = self.position("2143", "rt-complete-2143-001")
        self.assertEqual(oe["stage_interpretation"], "oe")
        self.assertEqual(survey.analytical.feature_values(oe)["stem_class"], "u-stem")
        self.assertEqual(self.position("2143", "kroonen-core-2143-3")["relation_to_row"], "same_family")
        self.assertIn("calf", self.evidence["rt-complete-2143-002"]["cell"])

    def test_one_two_comparanda_native_accusative_and_attribution(self):
        for n in range(2, 7):
            self.assertEqual(self.position("2144", f"rt-complete-2144-{n:03}")["relation_to_row"], "comparandum")
        reported = self.position("2144", "rt-complete-2144-006")
        self.assertEqual((reported["attribution_status"], reported["stage_interpretation"]), ("reported", "unspecified"))
        self.assertEqual(self.evidence["rt-complete-2144-006"]["quoted_author"], "Cowgill (1985:16-18)")
        self.assertEqual(self.evidence["alignment27-one-rt-pgmc-acc"]["diplomatic_form"], "*ainang")
        self.assertEqual(self.evidence["alignment27-one-rt-intermediate"]["diplomatic_form"], "*anine")
        self.assertEqual(self.position("2144", "alignment27-one-kroonen-age")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2144", "alignment27-one-fulk-i-eleven")["attribution_status"], "conditional")
        reasons = [r for r in self.tables["rationales"] if
                   "alignment27-one-rt-raising" in survey.ids(r["evidence_ids"])]
        self.assertTrue(reasons)
        self.assertTrue(all("sentence_unstressed" not in survey.ids(r["conditioning_tags"]) for r in reasons))

    def test_oven_early_epenthesis_and_qualified_fricative_alternatives(self):
        self.assertEqual(self.position("2145", "ringe-complete-oven-gothic")["relation_to_row"], "same_etymon_other_cell")
        self.assertEqual(self.evidence["alignment27-oven-rt-epenthetic"]["diplomatic_form"], "ofen")
        self.assertEqual(self.position("2145", "alignment27-oven-rt-epenthetic")["stage_interpretation"], "oe")
        self.assertEqual(self.position("2145", "alignment27-oven-kroonen-upmost")["relation_to_row"], "comparandum")
        self.assertIn("Swedish", self.evidence["alignment27-oven-kroonen-fricatives"]["argument"])
        self.assertIn("Mycenaean", self.evidence["alignment27-oven-orel-fricatives"]["argument"])

    def test_ox_repeated_cells_native_endings_and_suffix_grades(self):
        receipts = survey.read_table(self.directory / "alignment-2142-2149-occurrences.tsv")
        duplicate = [r for r in receipts if r["evidence_id"] in
                     ("alignment27-ox-rt-acc-reflex", "alignment27-ox-rt-pl-reflex")]
        self.assertEqual([r["diplomatic_form"] for r in duplicate], ["oxan", "oxan"])
        self.assertEqual(len({(r["holding_sheet"], r["paragraph"], r["start_char"], r["end_char"])
                              for r in duplicate}), 2)
        self.assertNotEqual(self.evidence[duplicate[0]["evidence_id"]]["cell"],
                            self.evidence[duplicate[1]["evidence_id"]]["cell"])
        self.assertEqual(self.evidence["rt-complete-2146-002"]["diplomatic_form"], "*uhsany")
        for eid in ("ringe-complete-ox-oblique-in", "ringe-complete-ox-oblique-n"):
            self.assertEqual(self.position("2146", eid)["stage_interpretation"], "pgmc")
        self.assertEqual(self.position("2146", "alignment27-ox-kroonen-growth")["relation_to_row"], "same_family")

    def test_shared_rainbow_components_and_raven_cells_remain_local(self):
        for eid in ("orel-core-1963-01", "kroonen-core-1963-1", "kroonen-core-2147-1"):
            self.assertEqual(self.position("2148", eid)["relation_to_row"], "compound_component")
        self.assertEqual(self.position("2147", "kroonen-core-2147-1")["relation_to_row"], "same_etymon_citation")
        self.assertEqual(self.position("2148", "ringe-complete-rainbow-ring")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2148", "orel-core-2148-2")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2148", "rt-complete-2148-003")["stage_interpretation"], "oe")
        for eid in ("orel-core-1963-01", "kroonen-core-1963-1"):
            bow = next(p for p in self.tables["analyses"] if (p["row_id"], p["evidence_id"]) == ("1963", eid))
            self.assertNotEqual(bow["relation_to_row"], "compound_component")
        self.assertEqual(self.evidence["kroonen-core-2149-1"]["printed_pages"], "240")
        for n in (3, 4):
            self.assertEqual(self.position("2149", f"kroonen-core-2149-{n}")["relation_to_row"], "same_etymon_other_cell")
        self.assertEqual(self.evidence["alignment27-raven-rt-late"]["diplomatic_form"], "hreefen")
        self.assertEqual(self.evidence["alignment27-raven-rt-mn"]["diplomatic_form"], "hreemn")
        self.assertEqual((len(self.forms), len(self.reviews)), (6620, 1452))


class TwentySixthAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.rows = set(map(str, range(2134, 2142)))
        cls.members = [p for p in cls.tables["analyses"] if p["row_id"] in cls.rows]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_inherited_identities_and_reciprocal_bounded_cases(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (156, 151))
        inherited = [p for p in self.members if not p["evidence_id"].startswith("alignment26-")
                     and p["evidence_id"] != "nest-cercignani-citation"]
        self.assertEqual(len(inherited), 91)
        for row in self.rows:
            case = self.cases["core-" + row]
            members = [p for p in self.members if p["row_id"] == row]
            with self.subTest(row=row):
                self.assertEqual((case["alignment_status"], case["explanation_status"]),
                                 ("bounded_limit", "unestablished"))
                self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
                self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])),
                                 {p["evidence_id"] for p in members})
                self.assertTrue(case["alignment_limits"])
                self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                    for p in members))
        survey.analytical.require_alignment_complete(self.corpus, self.tables["comparisons"])

    def test_literal_receipts_resolve_whole_tokens_independently(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2134-2141-occurrences.tsv")
        self.assertEqual(len(receipts), 28)
        self.assertEqual({r["evidence_id"] for r in receipts},
                         {f["evidence_id"] for f in self.forms
                          if f["evidence_id"].startswith("alignment26-") and f["form_kind"] != "process"})
        for receipt in receipts:
            form = self.evidence[receipt["evidence_id"]]
            text = (survey.ROOT / form["basis"]).read_text()
            sheet = int(receipt["holding_sheet"])
            if receipt["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if receipt["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(receipt["paragraph"]) - 1]
            start, end = int(receipt["start_char"]), int(receipt["end_char"])
            with self.subTest(evidence=receipt["evidence_id"]):
                self.assertEqual(paragraph, receipt["paragraph_text"])
                self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), receipt["paragraph_sha256"])
                self.assertEqual(paragraph[start:end], form["diplomatic_form"])
                self.assertIn((start, end), {(m.start(), m.end()) for m in
                    re.finditer(rf"(?<![\w*]){re.escape(form['diplomatic_form'])}(?!\w)", paragraph)})
                self.assertEqual((form["printed_pages"], form["verification"]),
                                 (receipt["printed_pages"], "text_checked"))

    def test_exact_annotation_receipts_and_single_actual_owner_change(self):
        receipts = survey.read_table(self.directory / "alignment-2134-2141-amendments.tsv")
        self.assertEqual(len(receipts), 120)
        self.assertEqual(len({(r["evidence_id"], r["field"]) for r in receipts}), 120)
        self.assertEqual({field: sum(r["field"] == field for r in receipts)
                          for field in ("cell", "asserted_stage", "argument", "printed_pages")},
                         dict(cell=91, asserted_stage=12, argument=7, printed_pages=10))
        for receipt in receipts:
            self.assertEqual(self.evidence[receipt["evidence_id"]][receipt["field"]], receipt["new_value"])
            self.assertNotEqual(receipt["old_value"], receipt["new_value"])
            self.assertTrue(receipt["source_basis"])
        owners = survey.read_table(self.directory / "alignment-2134-2141-owner-amendments.tsv")
        self.assertEqual(len(owners), 1)
        self.assertEqual((owners[0]["owner"], owners[0]["identity"], owners[0]["field"],
                          owners[0]["old_value"], owners[0]["new_value"], owners[0]["printed_pages"]),
                         ("coverage.tsv", "RingeTaylor2014:2139", "status",
                          "discussion_only", "evidence_found", "270"))
        review = next(r for r in self.reviews if (r["row_id"], r["source_key"]) == ("2139", "RingeTaylor2014"))
        self.assertEqual(review["status"], "evidence_found")
        self.assertIn("alignment26-nettle-rt-pwgmc", survey.ids(review["evidence_ids"]))

    def test_need_desire_chain_is_not_selected_au_etymon(self):
        for n in range(1, 4):
            self.assertEqual(self.position("2135", f"rt-complete-2135-{n:03}")["relation_to_row"], "comparandum")
        for eid in ("ringe-complete-need-th", "ringe-complete-need-d",
                    "alignment26-need-rt-th", "alignment26-need-rt-d"):
            self.assertEqual(self.position("2135", eid)["stage_interpretation"], "pgmc")
        self.assertEqual(self.evidence["alignment26-need-rt-th"]["diplomatic_form"], "*naubiz")
        self.assertEqual(self.evidence["alignment26-need-rt-th"]["printed_pages"], "246")
        self.assertEqual(self.position("2135", "alignment26-need-kroonen-corpse")["relation_to_row"], "same_family")

    def test_certified_cross_references_keep_pages_beside_actual_headwords(self):
        for old, new, pages in (
            ("orel-core-2136-2", "alignment26-needle-orel-sew-entry", ("287", "286")),
            ("orel-core-2138-2", "alignment26-net-orel-dragnet-entry", ("282", "289")),
            ("orel-core-2139-2", "alignment26-nettle-orel-base-entry", ("281", "282")),
        ):
            with self.subTest(evidence=old):
                self.assertEqual((self.evidence[old]["printed_pages"], self.evidence[new]["printed_pages"]), pages)
                self.assertEqual(self.evidence[old]["verification"], "page_image_checked")
                self.assertEqual(self.evidence[new]["verification"], "text_checked")

    def test_nest_certified_slashes_conditional_stage_and_comparative_process(self):
        p = self.position("2137", "nest-cercignani-citation")
        self.assertEqual((self.evidence[p["evidence_id"]]["diplomatic_form"], p["analytical_form"]),
                         ("*/nistaz/", "*nistaz"))
        self.assertEqual(self.evidence[p["evidence_id"]]["verification"], "page_image_checked")
        self.assertEqual((p["stage_interpretation"], p["stage_basis"]), ("pgmc", "explicit_statement"))
        alternative = self.position("2137", "rt-complete-2137-003")
        self.assertEqual((alternative["relation_to_row"], alternative["attribution_status"],
                          alternative["stage_interpretation"]),
                         ("same_etymon_citation", "conditional", "pgmc"))
        self.assertEqual(self.position("2137", "rt-complete-2137-001")["relation_to_row"], "same_family")
        self.assertIn("no nest example", self.evidence["rt-complete-2137-005"]["cell"])

    def test_nettle_attestations_and_needle_alternatives_keep_units(self):
        for n in (1, 2):
            self.assertEqual(self.position("2139", f"rt-complete-2139-{n:03}")["stage_interpretation"], "oe")
        self.assertEqual(self.position("2139", "alignment26-nettle-rt-pwgmc")["stage_interpretation"], "pwgmc")
        self.assertEqual(self.evidence["alignment26-nettle-rt-pwgmc"]["diplomatic_form"], "*natila")
        for eid in ("ringe-complete-needle-th", "ringe-complete-needle-d"):
            self.assertEqual(self.position("2136", eid)["attribution_status"], "conditional")
        self.assertEqual(self.position("2136", "alignment26-needle-kroonen-spindle")["relation_to_row"], "same_family")

    def test_night_mixed_labels_comparanda_repeated_cells_and_native_marks(self):
        for n in (10, 11):
            p = self.position("2140", f"rt-complete-2140-{n:03}")
            self.assertEqual((p["stage_interpretation"], p["stage_basis"]), ("mixed", "explicit_statement"))
            self.assertEqual(self.evidence[p["evidence_id"]]["asserted_stage"], "PWGmc, PGmc")
        for n in (12, 13):
            self.assertEqual(self.position("2140", f"rt-complete-2140-{n:03}")["relation_to_row"], "comparandum")
        for n in (1, 2, 3):
            self.assertEqual(self.position("2140", f"rt-complete-2140-{n:03}")["stage_interpretation"], "pgmc")
        gen = self.evidence["alignment26-night-ringe-gen"]
        plural = self.evidence["alignment26-night-ringe-nompl"]
        self.assertEqual(gen["diplomatic_form"], plural["diplomatic_form"])
        self.assertNotEqual(gen["cell"], plural["cell"])
        self.assertEqual(self.evidence["alignment26-night-ringe-genpl"]["diplomatic_form"], "nahtǭ ̄")
        self.assertEqual(self.evidence["alignment26-night-ringe-datpl"]["diplomatic_form"], "nahtumaz?")
        self.assertEqual(self.evidence["alignment26-night-ringe-instpl"]["diplomatic_form"], "nahtumiz?")
        for eid in ("ringe-system-night-acc", "ringe-complete-night-acc"):
            self.assertEqual(self.position("2140", eid)["relation_to_row"], "same_etymon_other_cell")
            self.assertNotIn("selected nominative", self.evidence[eid]["argument"])

    def test_neck_nightmare_and_focused_support_do_not_establish_causes(self):
        self.assertEqual(self.position("2134", "ringe-complete-neck-image")["stage_interpretation"],
                         "northwest_germanic")
        for n in (4, 5):
            self.assertEqual(self.position("2141", f"rt-complete-2141-{n:03}")["stage_interpretation"], "unspecified")
        negative = next(r for r in self.reviews if (r["row_id"], r["source_key"]) == ("2141", "Kroonen2013"))
        self.assertEqual(negative["status"], "no_form_found")
        for cid in ("neck-gemination-and-paradigm-warrants", "nest-lowering-occurrence-and-date"):
            self.assertEqual((self.cases[cid]["comparability"], self.cases[cid]["explanation_status"]),
                             ("substantive_difference", "unestablished"))
            reasons = [r for r in self.tables["rationales"] if cid in survey.ids(r["comparison_ids"])]
            self.assertTrue(reasons)
            self.assertTrue(all(r["reason_target"] == "position_support" for r in reasons))
        self.assertEqual((len(self.forms), len(self.reviews)), (6620, 1452))
        self.assertEqual(sum(f["source_key"] in survey.CORE_SOURCES for f in self.forms), 2516)


class TwentyFifthAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.rows = set(map(str, range(2126, 2134)))
        cls.members = [p for p in cls.tables["analyses"] if p["row_id"] in cls.rows]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_all_inherited_identities_reused_cells_and_reciprocal_core_cases(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (159, 154))
        reused = {"milk-cercignani-citation", "milk-cercignani-genitive-earlier",
                  "milk-cercignani-genitive-later"}
        inherited = [p for p in self.members if not p["evidence_id"].startswith("alignment25-")
                     and p["evidence_id"] not in reused]
        self.assertEqual(len(inherited), 105)
        for row in self.rows:
            case = self.cases["core-" + row]
            members = [p for p in self.members if p["row_id"] == row]
            with self.subTest(row=row):
                self.assertEqual((case["alignment_status"], case["explanation_status"]),
                                 ("bounded_limit", "unestablished"))
                self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
                self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])),
                                 {p["evidence_id"] for p in members})
                self.assertTrue(case["alignment_limits"])
                self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                    for p in members))
        survey.analytical.require_alignment_complete(self.corpus, self.tables["comparisons"])

    def test_new_literal_receipts_independently_resolve_native_whole_tokens(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2126-2133-occurrences.tsv")
        self.assertEqual(len(receipts), 22)
        self.assertEqual({r["evidence_id"] for r in receipts},
                         {f["evidence_id"] for f in self.forms
                          if f["evidence_id"].startswith("alignment25-") and f["form_kind"] != "process"})
        for receipt in receipts:
            form = self.evidence[receipt["evidence_id"]]
            text = (survey.ROOT / form["basis"]).read_text()
            sheet = int(receipt["holding_sheet"])
            if receipt["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if receipt["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(receipt["paragraph"]) - 1]
            start, end = int(receipt["start_char"]), int(receipt["end_char"])
            with self.subTest(evidence=receipt["evidence_id"]):
                self.assertEqual(paragraph, receipt["paragraph_text"])
                self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), receipt["paragraph_sha256"])
                self.assertEqual(paragraph[start:end], form["diplomatic_form"])
                self.assertIn((start, end), {(m.start(), m.end()) for m in
                    re.finditer(rf"(?<![\w*]){re.escape(form['diplomatic_form'])}(?!\w)", paragraph)})
                self.assertEqual((form["printed_pages"], form["verification"]),
                                 (receipt["printed_pages"], "text_checked"))

    def test_exact_source_receipts_and_single_original_image_correction(self):
        receipts = survey.read_table(self.directory / "alignment-2126-2133-amendments.tsv")
        self.assertEqual(len(receipts), 119)
        self.assertEqual(len({(r["evidence_id"], r["field"]) for r in receipts}), 119)
        self.assertEqual({field: sum(r["field"] == field for r in receipts) for field in
                          ("cell", "argument", "asserted_stage", "printed_pages",
                           "diplomatic_form", "comparison_form")},
                         dict(cell=105, argument=4, asserted_stage=6, printed_pages=2,
                              diplomatic_form=1, comparison_form=1))
        for receipt in receipts:
            self.assertEqual(self.evidence[receipt["evidence_id"]][receipt["field"]], receipt["new_value"])
            self.assertNotEqual(receipt["old_value"], receipt["new_value"])
            self.assertTrue(receipt["source_basis"])
        original = [r for r in receipts if r["field"] in ("diplomatic_form", "comparison_form")]
        self.assertEqual({r["evidence_id"] for r in original}, {"fulk-complete-index-month"})
        self.assertTrue(all((r["old_value"], r["new_value"]) == ("mēnōþ", "mēnōþi") for r in original))
        self.assertEqual(self.evidence["kroonen-core-2127-1"]["printed_pages"], "365")
        self.assertEqual(self.evidence["fulk-complete-r-stem-mother"]["printed_pages"], "173-176")

    def test_milk_certified_genitives_reuse_review_without_new_dates(self):
        for eid in ("milk-cercignani-genitive-earlier", "milk-cercignani-genitive-later"):
            p = self.position("2126", eid)
            self.assertEqual((p["relation_to_row"], p["attribution_status"], p["stage_interpretation"]),
                             ("same_etymon_other_cell", "conditional", "unspecified"))
            self.assertEqual(self.evidence[eid]["verification"], "page_image_checked")
        self.assertEqual(self.position("2126", "kroonen-core-2126-1")["attribution_status"], "reported")
        self.assertEqual(self.position("2126", "kroonen-core-2126-4")["attribution_status"], "reported")
        self.assertEqual(self.evidence["kroonen-core-2126-1"]["diplomatic_form"],
                         self.evidence["kroonen-core-2126-4"]["diplomatic_form"])
        self.assertEqual(self.position("2126", "ringe-complete-milk")["stage_interpretation"], "pgmc")
        self.assertIn("two conditional", self.evidence["rt-complete-2126-008"]["argument"])
        self.assertIn("or *-i?", self.evidence["alignment25-milk-fulk-dative"]["cell"])
        self.assertEqual(self.cases["milk-u-and-inflected-triggers"]["comparability"], "different_units")

    def test_month_moon_dative_and_counterfactual_do_not_collapse(self):
        for eid in ("orel-core-2127-2", "rt-complete-2127-001", "rt-complete-2127-008"):
            self.assertEqual(self.position("2127", eid)["relation_to_row"], "same_family")
        month = self.evidence["fulk-complete-index-month"]
        self.assertEqual(month["diplomatic_form"], "mēnōþi")
        self.assertEqual(self.position("2127", month["evidence_id"])["analytical_form"], "mēnōþi")
        self.assertEqual(self.position("2127", month["evidence_id"])["relation_to_row"], "same_etymon_other_cell")
        self.assertEqual(self.evidence["alignment25-month-fulk-dative"]["diplomatic_form"], "*mēnōpi")
        counterfactual = self.evidence["alignment25-month-fulk-counterfactual"]
        self.assertEqual((counterfactual["diplomatic_form"], counterfactual["form_kind"]),
                         ("†mēn(e)þ", "word"))
        self.assertEqual(self.position("2127", counterfactual["evidence_id"])["relation_to_row"], "comparandum")

    def test_mood_gender_mother_accent_and_shared_suffix_stage_are_independent(self):
        self.assertIn("neuter OE", survey.analytical.feature_values(self.position(
            "2128", "orel-core-2128-1"))["gender"])
        self.assertEqual(self.position("2128", "ringe-complete-mood-derived")["relation_to_row"], "same_family")
        self.assertEqual(self.evidence["ringe-complete-mood-derived"]["asserted_stage"], "pgmc")
        self.assertIn("almost certainly analogical", self.evidence["kroonen-core-2129-1"]["argument"])
        self.assertEqual(self.position("2129", "kroonen-core-2129-2")["attribution_status"], "illustrative")
        for eid in ("rt-complete-2129-001", "rt-complete-2129-002"):
            self.assertEqual(self.position("2129", eid)["stage_interpretation"], "pwgmc")
            self.assertEqual(self.position("2129", eid)["relation_to_row"], "same_etymon_other_cell")
        self.assertEqual(self.evidence["alignment25-mother-ringe-pie"]["diplomatic_form"], "*mah2tē ́r")
        self.assertEqual(self.position("2129", "alignment25-mother-womb")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2129", "alignment25-mother-rt-dative")["relation_to_row"],
                         "same_etymon_other_cell")

    def test_name_plural_uncertainty_original_quantity_and_moon_comparanda(self):
        for eid, literal in (("alignment25-name-plural-dat", "namnamaz?"),
                             ("alignment25-name-plural-inst", "namnamiz?")):
            self.assertEqual(self.evidence[eid]["diplomatic_form"], literal)
            self.assertEqual(self.position("2131", eid)["attribution_status"], "conditional")
        self.assertEqual(self.evidence["ringe-complete-name-nom-image"]["diplomatic_form"],
                         self.evidence["ringe-complete-name-acc-image"]["diplomatic_form"])
        self.assertEqual(self.evidence["ringe-complete-name-nom-image"]["verification"], "page_image_checked")
        self.assertNotEqual(self.evidence["ringe-complete-name-nom-image"]["diplomatic_form"],
                            self.evidence["alignment25-name-plural-acc"]["diplomatic_form"])
        for n in (14, 16, 18):
            self.assertEqual(self.position("2131", f"rt-complete-2131-{n:03}")["relation_to_row"], "comparandum")
        self.assertEqual(self.cases["name-root-and-collective-history"]["comparability"], "substantive_difference")
        self.assertIn("none convincingly", self.evidence["alignment25-name-rt-ending"]["argument"])

    def test_nail_and_navel_dates_do_not_follow_input_or_native_spelling(self):
        self.assertEqual(self.position("2130", "rt-complete-2130-005")["stage_interpretation"], "unspecified")
        self.assertEqual(self.evidence["alignment25-nail-root"]["diplomatic_form"], "*h3nogh(w)-")
        for n in (1, 3):
            self.assertEqual(self.evidence[f"rt-complete-2133-{n:03}"]["asserted_stage"], "northwest_germanic")
        self.assertEqual(self.position("2133", "rt-complete-2133-004")["stage_interpretation"], "pwgmc")
        self.assertEqual(next(r["input_stage"] for r in self.corpus if r["row_id"] == "2133"), "pwgmc")
        self.assertIn("light syllable", self.evidence["alignment25-navel-rt-high-vowel"]["argument"])
        self.assertEqual(self.position("2132", "alignment25-nave-possible-nom")["attribution_status"], "conditional")
        self.assertEqual(self.position("2132", "orel-core-2132-2")["relation_to_row"], "same_etymon_other_cell")

    def test_actual_reviews_and_unestablished_causes_are_not_new_votes(self):
        self.assertEqual(len(self.reviews), 1452)
        self.assertEqual(sum(r["source_key"] in survey.CORE_SOURCES for r in self.reviews), 812)
        self.assertEqual(sum(f["source_key"] in survey.CORE_SOURCES for f in self.forms), 2516)
        for cid in ("milk-u-and-inflected-triggers", "name-root-and-collective-history"):
            case = self.cases[cid]
            self.assertEqual(case["explanation_status"], "unestablished")
            reasons = [r for r in self.tables["rationales"] if cid in survey.ids(r["comparison_ids"])]
            self.assertTrue(reasons)
            self.assertTrue(all(r["reason_target"] == "position_support" for r in reasons))


class TwentyFourthAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.rows = set(map(str, range(2118, 2126)))
        cls.members = [p for p in cls.tables["analyses"] if p["row_id"] in cls.rows]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_all_97_inherited_identities_and_eight_bounded_core_cases(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (167, 162))
        self.assertEqual(sum(not p["evidence_id"].startswith("alignment24-") for p in self.members), 97)
        for row in self.rows:
            members = [p for p in self.members if p["row_id"] == row]
            case = self.cases["core-" + row]
            with self.subTest(row=row):
                self.assertEqual((case["alignment_status"], case["explanation_status"]),
                                 ("bounded_limit", "unestablished"))
                self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
                self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])),
                                 {p["evidence_id"] for p in members})
                self.assertTrue(case["alignment_limits"])
                self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                    for p in members))
        survey.analytical.require_alignment_complete(self.corpus, self.tables["comparisons"])

    def test_literal_receipts_resolve_whole_tokens_not_substrings(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2118-2125-occurrences.tsv")
        self.assertEqual(len(receipts), 37)
        for receipt in receipts:
            form = self.evidence[receipt["evidence_id"]]
            text = (survey.ROOT / form["basis"]).read_text()
            sheet = int(receipt["holding_sheet"])
            if receipt["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if receipt["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(receipt["paragraph"]) - 1]
            start, end = int(receipt["start_char"]), int(receipt["end_char"])
            with self.subTest(evidence=receipt["evidence_id"]):
                self.assertEqual(paragraph, receipt["paragraph_text"])
                self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), receipt["paragraph_sha256"])
                self.assertEqual(paragraph[start:end], form["diplomatic_form"])
                self.assertIn((start, end), {(m.start(), m.end()) for m in
                    re.finditer(rf"(?<![\w*]){re.escape(form['diplomatic_form'])}(?!\w)", paragraph)})
                self.assertEqual((form["printed_pages"], form["verification"]),
                                 (receipt["printed_pages"], "text_checked"))

    def test_exact_source_and_owner_receipts_preserve_history(self):
        amendments = survey.read_table(self.directory / "alignment-2118-2125-amendments.tsv")
        self.assertEqual(len(amendments), 109)
        self.assertEqual({field: sum(r["field"] == field for r in amendments)
                          for field in ("cell", "argument", "asserted_stage", "printed_pages")},
                         {"cell": 97, "argument": 4, "asserted_stage": 3, "printed_pages": 5})
        self.assertEqual(len({(r["evidence_id"], r["field"]) for r in amendments}), 109)
        for receipt in amendments:
            self.assertEqual(self.evidence[receipt["evidence_id"]][receipt["field"]], receipt["new_value"])
            self.assertNotEqual(receipt["old_value"], receipt["new_value"])
            self.assertTrue(receipt["source_basis"])
        owners = survey.read_table(self.directory / "alignment-2118-2125-owner-amendments.tsv")
        successors = survey.read_table(self.directory / "alignment-2158-2165-owner-amendments.tsv")
        successors += survey.read_table(self.directory / "alignment-2246-2253-owner-amendments.tsv")
        self.assertEqual(len(owners), 6)
        self.assertEqual(len({(r["owner"], r["identity"], r["field"]) for r in owners}), 6)
        for receipt in owners:
            records = survey.read_table(survey.ROOT / survey.DIRECTORY / receipt["owner"])
            key = "scope_id" if receipt["owner"] == "reading_scopes.tsv" else "row_id"
            record = next(r for r in records if r[key] == receipt["identity"])
            expected = receipt["new_value"]
            for successor in successors:
                if all(successor[field] == receipt[field] for field in ("owner", "identity", "field")):
                    self.assertEqual(successor["old_value"], expected)
                    expected = successor["new_value"]
            self.assertEqual(record[receipt["field"]], expected)
            self.assertTrue(receipt["source_basis"])
        disposition = next(r for r in owners if r["field"] == "disposition")
        self.assertEqual((disposition["old_value"], disposition["new_value"]),
                         ("screened_no_specific_commitment", "consulted_applicable"))

    def test_man_counterfactual_quasi_pie_and_exact_genitive_are_independent(self):
        rejected = self.position("2119", "kroonen-core-2119-1")
        self.assertEqual((rejected["relation_to_row"], rejected["attribution_status"]),
                         ("comparandum", "rejected"))
        for eid in ("kroonen-core-2119-3", "kroonen-core-2119-4"):
            p = self.position("2119", eid)
            self.assertEqual((p["attribution_status"], p["stage_interpretation"]),
                             ("conditional", "unspecified"))
            self.assertIn("quasi-PIE", survey.analytical.feature_values(p)["cell"])
        self.assertEqual(self.evidence["alignment24-man-ringe-u"]["diplomatic_form"], "*mánu-s")
        self.assertEqual(self.evidence["alignment24-man-kroonen-rejected-u"]["diplomatic_form"], "*men-u-")
        self.assertEqual(self.position("2119", "fulk-complete-man-selected-genitive")["relation_to_row"],
                         "selected_cell")
        self.assertEqual(self.evidence["fulk-complete-man-selected-genitive"]["diplomatic_form"], "mannes")
        self.assertEqual(self.position("2119", "fulk-complete-man-reported-genitive")["attribution_status"],
                         "reported")
        self.assertEqual(self.position("2119", "fulk-complete-index-man-hypothesis")["stage_basis"], "unknown")
        self.assertIn("not asserted thematic nominative",
                      survey.analytical.feature_values(self.position(
                          "2119", "fulk-complete-index-man-hypothesis"))["cell"])
        self.assertEqual(self.cases["man-ancestry-gemination"]["explanation_status"], "unestablished")

    def test_man_apocope_is_not_syncope_or_the_selected_genitive(self):
        argument = self.evidence["rt-complete-2119-014"]["argument"]
        self.assertIn("apocope", argument)
        self.assertIn("follows general syncope", self.evidence["alignment24-man-rt-plural-history"]["argument"])
        self.assertEqual(self.evidence["alignment24-man-rt-rounded"]["diplomatic_form"], "monn")
        for eid in ("alignment24-man-rt-plural-mutation", "alignment24-man-rt-plural-apocope"):
            self.assertEqual(self.evidence[eid]["diplomatic_form"], "menn")
            self.assertEqual(self.position("2119", eid)["relation_to_row"], "same_etymon_other_cell")
        self.assertNotEqual(self.evidence["alignment24-man-rt-plural-mutation"]["printed_pages"],
                            self.evidence["alignment24-man-rt-plural-apocope"]["printed_pages"])
        self.assertEqual(self.position("2119", "rt-complete-2119-005")["stage_interpretation"], "unspecified")
        self.assertEqual(self.position("2119", "rt-complete-2119-008")["stage_interpretation"], "pwgmc")

    def test_boundary_components_do_not_inherit_beard_or_plant_histories(self):
        for eid in ("rt-complete-2120-013", "rt-complete-2120-014", "alignment24-march-interval"):
            self.assertEqual(self.position("2120", eid)["relation_to_row"], "compound_component")
        self.assertEqual(self.position("2120", "rt-complete-2120-015")["relation_to_row"], "same_family")
        self.assertIn("Beard", self.evidence["rt-complete-2120-016"]["argument"])
        self.assertIn("rj", self.evidence["alignment24-march-rt-dialect"]["argument"])
        self.assertIn("not the selected boundary", self.evidence["alignment24-march-orel-formations"]["argument"])

    def test_mast_homonyms_and_unattested_club_keep_separate_warrants(self):
        self.assertEqual(self.evidence["kroonen-core-2121-1"]["diplomatic_form"],
                         self.evidence["kroonen-core-2121-2"]["diplomatic_form"])
        self.assertEqual(self.position("2121", "kroonen-core-2121-2")["relation_to_row"], "comparandum")
        self.assertIn("does not independently disambiguate", self.cases["core-2121"]["alignment_limits"])
        club = self.evidence["alignment24-mast-club-unattested"]
        self.assertEqual((club["diplomatic_form"], club["form_kind"]), ("matán", "word"))
        self.assertEqual(self.position("2121", club["evidence_id"])["attribution_status"], "rejected")
        self.assertEqual(self.position("2121", "alignment24-mast-latin-dialect")["attribution_status"], "reported")
        self.assertEqual(self.evidence["alignment24-mast-fruit-counterfactual"]["diplomatic_form"], "*massa-")
        self.assertEqual(self.cases["mast-sail-cognate-admission"]["explanation_status"], "analyst_inference")
        self.assertEqual(self.cases["core-2121"]["explanation_status"], "unestablished")

    def test_meal_and_mean_dates_qualifications_and_optional_j_survive(self):
        for eid in ("rt-complete-2122-002", "rt-complete-2122-005"):
            self.assertEqual(self.position("2122", eid)["stage_interpretation"], "northwest_germanic")
        self.assertEqual(self.evidence["rt-complete-2122-002"]["asserted_stage"], "northwest_germanic")
        self.assertIn("masculine?", survey.analytical.feature_values(
            self.position("2122", "orel-core-2122-1"))["gender"])
        self.assertEqual(self.position("2122", "fulk-complete-meal-pie-root")["relation_to_row"], "same_family")
        self.assertIn("Germanic-Baltic", self.evidence["alignment24-mean-kroonen-causative"]["argument"])
        self.assertEqual(self.evidence["alignment24-mean-opinion"]["diplomatic_form"], "*main(j)ō-")
        p = self.position("2123", "orel-core-2123-2")
        self.assertEqual((p["attribution_status"], p["stage_interpretation"]), ("reported", "wgmc"))

    def test_meed_correction_does_not_manufacture_independent_votes_or_dative(self):
        for n in range(1, 5):
            self.assertEqual(self.evidence[f"kroonen-core-2124-{n}"]["printed_pages"], "370")
        self.assertEqual(self.position("2124", "kroonen-core-2124-2")["stage_interpretation"], "pgmc")
        self.assertEqual(self.evidence["orel-core-2124-2"]["asserted_stage"], "wgmc")
        correction = self.evidence["alignment24-meed-ringe-correction"]["argument"]
        self.assertIn("post-PWGmc", correction)
        self.assertIn("High German consonant shift", correction)
        self.assertIn("Stiles", correction)
        self.assertFalse(any(p["row_id"] == "2124" and p["relation_to_row"] == "selected_cell"
                             for p in self.members))
        self.assertEqual(self.evidence["kroonen-core-2124-4"]["diplomatic_form"], "*mē²dō-")
        self.assertEqual(self.evidence["orel-core-2124-2"]["diplomatic_form"], "*mē₂đō")

    def test_might_actual_consultation_and_masculine_tu_are_not_feminine_ti(self):
        p = self.position("2125", "kroonen-core-2125-2")
        self.assertEqual(survey.analytical.feature_values(p)["gender"], "masculine")
        self.assertEqual(p["relation_to_row"], "same_etymon_other_cell")
        self.assertEqual(self.evidence["orel-core-2125-3"]["printed_pages"], "252-253")
        self.assertEqual(self.evidence["orel-core-2125-3"]["diplomatic_form"], "*maʒa")
        self.assertEqual(self.position("2125", "alignment24-might-rt-final")["relation_to_row"], "selected_cell")
        review = next(r for r in self.reviews if (r["row_id"], r["source_key"]) == ("2125", "RingeTaylor2014"))
        self.assertEqual(review["status"], "evidence_found")
        targets = survey.read_table(survey.ROOT / survey.DIRECTORY / "review_targets.tsv")
        self.assertEqual(sum((r["row_id"], r["source_key"]) == ("2125", "RingeTaylor2014") for r in targets), 1)
        self.assertIn("conditional", self.evidence["alignment24-might-rt-endpoint"]["argument"])
        self.assertEqual(len(self.reviews), 1452)
        self.assertEqual(sum(r["source_key"] in survey.CORE_SOURCES for r in self.reviews), 812)
        self.assertEqual(sum(f["source_key"] in survey.CORE_SOURCES for f in self.forms), 2516)
        for row in ("2118", "2121", "2123"):
            self.assertFalse(any(r["row_id"] == row and r["source_key"] in
                                 ("Ringe2017", "Fulk2018", "RingeTaylor2014") for r in self.reviews))


class TwentyThirdAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.rows = set(map(str, range(2110, 2118)))
        cls.members = [p for p in cls.tables["analyses"] if p["row_id"] in cls.rows]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_all_identities_reciprocal_members_and_independent_limits(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (103, 98))
        self.assertEqual(sum(not p["evidence_id"].startswith("alignment-") for p in self.members), 47)
        for row in self.rows:
            case = self.cases["core-" + row]
            members = [p for p in self.members if p["row_id"] == row]
            with self.subTest(row=row):
                self.assertEqual((case["alignment_status"], case["explanation_status"]),
                                 ("bounded_limit", "unestablished"))
                self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
                self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])),
                                 {p["evidence_id"] for p in members})
                self.assertTrue(case["alignment_limits"])
                self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                    for p in members))
        survey.analytical.require_alignment_complete(self.corpus, self.tables["comparisons"])

    def test_all_literal_receipts_resolve_native_whole_token_occurrences(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2110-2117-occurrences.tsv")
        self.assertEqual(len(receipts), 28)
        for receipt in receipts:
            form = self.evidence[receipt["evidence_id"]]
            text = (survey.ROOT / form["basis"]).read_text()
            sheet = int(receipt["holding_sheet"])
            if receipt["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if receipt["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(receipt["paragraph"]) - 1]
            start, end = int(receipt["start_char"]), int(receipt["end_char"])
            with self.subTest(evidence=receipt["evidence_id"]):
                self.assertEqual(paragraph, receipt["paragraph_text"])
                self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), receipt["paragraph_sha256"])
                self.assertEqual(paragraph[start:end], form["diplomatic_form"])
                self.assertIn((start, end), {(m.start(), m.end()) for m in
                    re.finditer(rf"(?<![\w*]){re.escape(form['diplomatic_form'])}(?!\w)", paragraph)})
                self.assertEqual((form["printed_pages"], form["verification"]),
                                 (receipt["printed_pages"], "text_checked"))

    def test_exact_source_and_owner_amendments_have_no_diplomatic_overwrites(self):
        amendments = survey.read_table(self.directory / "alignment-2110-2117-amendments.tsv")
        self.assertEqual(len(amendments), 28)
        self.assertEqual({field: sum(r["field"] == field for r in amendments)
                          for field in ("cell", "argument", "asserted_stage", "printed_pages")},
                         {"cell": 16, "argument": 8, "asserted_stage": 2, "printed_pages": 2})
        for amendment in amendments:
            self.assertEqual(self.evidence[amendment["evidence_id"]][amendment["field"]],
                             amendment["new_value"])
            self.assertNotEqual(amendment["old_value"], amendment["new_value"])
            self.assertTrue(amendment["source_basis"])
        owners = survey.read_table(self.directory / "alignment-2110-2117-owner-amendments.tsv")
        corrections = survey.read_table(self.directory / "alignment-2110-2117-owner-corrections.tsv")
        self.assertEqual(len(corrections), 1)
        self.assertEqual((corrections[0]["owner"], corrections[0]["identity"], corrections[0]["field"],
                          corrections[0]["old_value"], corrections[0]["new_value"]),
                         ("reading_accountability/rt-applicability.tsv", "2111", "disposition",
                          "screened_actual_consultation", "consulted_applicable"))
        self.assertEqual(len(owners), 13)
        self.assertTrue(all(r["old_value"] != r["new_value"] and r["source_basis"] for r in owners))
        self.assertEqual(len({(r["owner"], r["identity"], r["field"]) for r in owners}), 13)
        for receipt in owners:
            records = survey.read_table(survey.ROOT / survey.DIRECTORY / receipt["owner"])
            key = "scope_id" if receipt["owner"] == "reading_scopes.tsv" else "row_id"
            owner = next(r for r in records if r[key] == receipt["identity"])
            expected = receipt["new_value"]
            for correction in corrections:
                if all(correction[field] == receipt[field] for field in ("owner", "identity", "field")):
                    self.assertEqual(correction["old_value"], expected)
                    expected = correction["new_value"]
            self.assertEqual(owner[receipt["field"]], expected)
        self.assertEqual(self.evidence["orel-core-2115-5"]["printed_pages"], "249")
        self.assertEqual(self.evidence["orel-core-2115-7"]["printed_pages"], "241")
        self.assertEqual(self.evidence["ringe-complete-lust"]["asserted_stage"], "pgmc")

    def test_real_close_consultations_do_not_manufacture_a_mechanical_noun(self):
        reviews = {(r["row_id"], r["source_key"]): r for r in self.reviews}
        self.assertEqual(reviews["2111", "Fulk2018"]["status"], "discussion_only")
        self.assertEqual(reviews["2111", "RingeTaylor2014"]["status"], "evidence_found")
        targets = survey.read_table(survey.ROOT / survey.DIRECTORY / "review_targets.tsv")
        for source in ("Fulk2018", "RingeTaylor2014"):
            self.assertEqual(sum((r["row_id"], r["source_key"]) == ("2111", source)
                                 for r in targets), 1)
        self.assertEqual(self.position("2111", "orel-core-2111-2")["relation_to_row"], "same_family")
        self.assertEqual(self.evidence["alignment-lock-fulk-oe-close"]["diplomatic_form"], "lūcan")
        self.assertEqual(self.position("2111", "alignment-lock-fulk-oe-close")["attribution_status"],
                         "illustrative")
        self.assertEqual(len(self.reviews), 1452)
        self.assertEqual(sum(r["source_key"] in survey.CORE_SOURCES for r in self.reviews), 812)
        self.assertEqual(sum(f["source_key"] in survey.CORE_SOURCES for f in self.forms), 2516)

    def test_conditional_lust_stage_and_following_u_are_independent(self):
        p = self.position("2115", "orel-core-2115-4")
        self.assertEqual((p["relation_to_row"], p["attribution_status"], p["stage_interpretation"]),
                         ("same_family", "conditional", "unspecified"))
        self.assertEqual(self.position("2115", "ringe-complete-lust")["stage_interpretation"], "pgmc")
        self.assertEqual(self.position("2115", "rt-complete-2115-001")["relation_to_row"],
                         "same_etymon_citation")
        self.assertEqual(self.position("2115", "rt-complete-2115-004")["attribution_status"], "conditional")
        self.assertEqual(self.position("2115", "rt-complete-2115-002")["relation_to_row"], "same_family")

    def test_make_root_date_confidence_and_default_versus_plural(self):
        root = self.position("2117", "alignment-make-uncertain-root")
        self.assertEqual((root["stage_interpretation"], root["attribution_status"]), ("pie", "conditional"))
        self.assertEqual(self.evidence[root["evidence_id"]]["confidence"], "medium")
        self.assertEqual(self.evidence["alignment-make-default-infinitive"]["diplomatic_form"], "maci(g)an")
        self.assertEqual(self.evidence["alignment-make-present-plural"]["diplomatic_form"], "maci(g)ap")
        self.assertEqual(self.position("2117", "alignment-make-default-infinitive")["relation_to_row"],
                         "same_etymon_citation")
        self.assertEqual(self.position("2117", "alignment-make-present-plural")["relation_to_row"],
                         "same_etymon_other_cell")
        self.assertEqual(self.position("2117", "rt-complete-2117-008")["stage_interpretation"], "unspecified")
        self.assertEqual(self.cases["make-origin-and-direction"]["explanation_status"], "analyst_inference")
        self.assertEqual(self.cases["core-2117"]["explanation_status"], "unestablished")

    def test_dictionary_only_limits_do_not_create_grammar_silence(self):
        for row in ("2113", "2116"):
            self.assertFalse(any(r["row_id"] == row and r["source_key"] in
                                 ("Ringe2017", "Fulk2018", "RingeTaylor2014") for r in self.reviews))
        self.assertEqual(self.cases["hairlock-direct-flexible"]["explanation_status"], "unestablished")
        self.assertEqual(next(r for r in self.reviews if (r["row_id"], r["source_key"]) ==
                              ("2110", "Kroonen2013"))["status"], "no_form_found")
        lung = next(r for r in self.corpus if r["row_id"] == "2114")
        self.assertEqual((lung["proto"], lung["protoform"], lung["input_stage"]),
                         ("*lungō", "*lúnganjō", "pgmc"))

    def test_lock_cognate_allocations_and_hairlock_warrants_are_source_specific(self):
        orel = self.evidence["alignment-lock-noun-and-homonyms"]["argument"]
        kroonen = self.evidence["alignment-lock-merged-etyma"]["argument"]
        self.assertIn("close is linked with Greek withy/Lithuanian flexible", orel)
        self.assertIn("pull with Sanskrit/Armenian/Lithuanian break", orel)
        self.assertIn("Pull is connected with Greek withy/Lithuanian flexible", kroonen)
        self.assertIn("close with Sanskrit/Lithuanian break", kroonen)
        self.assertIn("naming Pokorny",
                      self.evidence["alignment-hairlock-direct-flexible-rejection"]["argument"])
        self.assertIn("Greek g rather than gh",
                      self.evidence["alignment-hairlock-conditional-law-evidence"]["argument"])
        self.assertEqual(self.evidence["alignment-hairlock-ringe-entice"]["diplomatic_form"], "*lokkōną")
        for eid in ("alignment-hairlock-iterative-sg", "alignment-hairlock-iterative-pl"):
            self.assertEqual(self.position("2112", eid)["relation_to_row"], "comparandum")
        for eid, token in (("alignment-lock-fulk-past-sg", "-láuk"),
                           ("alignment-lock-fulk-past-pl", "-lukun"),
                           ("alignment-lock-fulk-participle", "-lukans")):
            self.assertEqual(self.evidence[eid]["diplomatic_form"], token)
            self.assertEqual(self.position("2111", eid)["attribution_status"], "illustrative")
        self.assertIn("not all such roster parts",
                      self.evidence["alignment-lock-aorist-and-parts"]["argument"])

    def test_lung_gender_derivative_and_louse_lye_limits_are_not_normalized_away(self):
        lung = self.evidence["alignment-lung-header-and-derivative"]["argument"]
        self.assertIn("Header labels lung n-stem feminine but prose calls it neuter", lung)
        self.assertIn("separately quoted feminine lungunjō", lung)
        self.assertEqual(self.evidence["alignment-lung-pie-ro"]["diplomatic_form"], "*h₁lngwh-ro-")
        self.assertEqual(self.position("2114", "alignment-lung-pie-ro")["stage_interpretation"], "pie")
        self.assertEqual(self.evidence["alignment-lung-light-to"]["diplomatic_form"], "*linhta-")
        self.assertIn("optional j and source u",
                      self.evidence["alignment-lung-three-formations"]["argument"])
        self.assertIn("continental i-stems and Celtic plural comparison",
                      self.evidence["alignment-louse-root-and-plural"]["argument"])
        self.assertIn("not an explicit PIE date",
                      self.evidence["alignment-lye-wash-not-meadow"]["argument"])

    def test_make_opposite_directions_and_physical_suffix_history_survive(self):
        kroonen = self.evidence["alignment-make-fit-and-match"]["argument"]
        orel = self.evidence["alignment-make-smear-and-direction"]["argument"]
        self.assertIn("Fit adjective is base of make verb", kroonen)
        self.assertIn("match/mate noun is derived from verb", kroonen)
        self.assertIn("adjective derives from verb", orel)
        self.assertIn("mate noun from adjective", orel)
        self.assertIn("not proof against older inheritance",
                      self.evidence["alignment-make-membership-restraint"]["argument"])
        self.assertIn("following vowels, not grammar",
                      self.evidence["alignment-make-physical-retraction"]["argument"])
        self.assertIn("before a following heavy syllable",
                      self.evidence["alignment-make-suffix-and-cells"]["argument"])
        self.assertEqual(self.evidence["alignment-make-match-noun"]["diplomatic_form"], "*makan-")


class FortyNinthAlignmentTests(unittest.TestCase):
    rows = {"2318", "2322", "2326", "2327", "2328", "2329", "2330", "2332"}

    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.sources, cls.forms, cls.reviews = survey.load()
        cls.tables = survey.load_analysis(survey.ROOT, cls.corpus, cls.forms)
        cls.members = [p for p in cls.tables["analyses"] if p["row_id"] in cls.rows]
        cls.evidence = {f["evidence_id"]: f for f in cls.forms}
        cls.cases = {c["comparison_id"]: c for c in cls.tables["comparisons"]}
        cls.directory = survey.ROOT / survey.DIRECTORY / "reading_accountability"

    def position(self, row, eid):
        return next(p for p in self.members if (p["row_id"], p["evidence_id"]) == (row, eid))

    def test_exact_noncontiguous_population_and_individual_positions(self):
        self.assertEqual((len(self.members), len({p["evidence_id"] for p in self.members})), (182, 179))
        self.assertEqual(sum(not p["evidence_id"].startswith("alignment49-") for p in self.members), 133)
        self.assertEqual((len(self.forms), len(self.reviews)), (6620, 1452))
        self.assertEqual(tuple(len(self.tables[n]) for n in survey.analytical.TABLES), (6948, 506, 1278))
        for row in self.rows:
            members = [p for p in self.members if p["row_id"] == row]
            case = self.cases["core-" + row]
            self.assertEqual(set(survey.ids(case["analysis_ids"])), {p["analysis_id"] for p in members})
            self.assertEqual(set(survey.ids(case["alignment_evidence_ids"])), {p["evidence_id"] for p in members})
            self.assertEqual((case["alignment_status"], case["explanation_status"]), ("bounded_limit", "unestablished"))
            self.assertTrue(case["alignment_limits"])
            self.assertTrue(all(p["status"] == "reviewed" and p["attribution_status"] != "unclear"
                                and survey.analytical.feature_values(p) for p in members))
        self.assertEqual(sum(f["source_key"] in survey.CORE_SOURCES for f in self.forms), 2516)
        self.assertEqual(sum(r["source_key"] in survey.CORE_SOURCES for r in self.reviews), 812)

    def test_reversible_local_receipts_and_actual_consultation_upgrade(self):
        from collections import Counter
        receipts = survey.read_table(self.directory / "alignment-2318-2332-amendments.tsv")
        self.assertEqual((len(receipts), len({(r["evidence_id"], r["field"]) for r in receipts})), (127, 127))
        self.assertEqual(Counter(r["field"] for r in receipts), dict(cell=118, asserted_stage=9))
        for r in receipts:
            f = self.evidence[r["evidence_id"]]
            self.assertEqual(f[r["field"]], r["new_value"])
            self.assertNotEqual(r["old_value"], r["new_value"])
            self.assertTrue(set(survey.ids(f["row_ids"])) <= self.rows)
            self.assertTrue(r["printed_pages"] and r["source_basis"])
        owners = survey.read_table(self.directory / "alignment-2318-2332-owners.tsv")
        self.assertEqual(len(owners), 1)
        self.assertEqual((owners[0]["owner"], owners[0]["owner_id"], owners[0]["field"],
                          owners[0]["old_value"], owners[0]["new_value"]),
                         ("coverage", "2330/Fulk2018", "status", "discussion_only", "evidence_found"))
        self.assertEqual(next(r for r in self.reviews if (r["row_id"], r["source_key"]) ==
                              ("2330", "Fulk2018"))["status"], "evidence_found")
        for row in ("2328", "2332"):
            self.assertEqual(next(r for r in self.reviews if (r["row_id"], r["source_key"]) ==
                                  (row, "Fulk2018"))["status"], "discussion_only")

    def test_native_occurrences_are_whole_tokens_not_new_image_certification(self):
        import hashlib
        receipts = survey.read_table(self.directory / "alignment-2318-2332-occurrences.tsv")
        self.assertEqual(len(receipts), 13)
        self.assertEqual({r["evidence_id"] for r in receipts}, {
            f["evidence_id"] for f in self.forms
            if f["evidence_id"].startswith("alignment49-") and f["form_kind"] != "process"})
        coordinates = set()
        for r in receipts:
            f = self.evidence[r["evidence_id"]]
            text = (survey.ROOT / f["basis"]).read_text()
            sheet = int(r["holding_sheet"])
            if f["source_key"] == "Ringe2017":
                block = text.split("\f")[sheet - 1]
            else:
                marker = (rf"### PAGE {sheet}\s*\n" if f["source_key"] == "RingeTaylor2014"
                          else rf"=== page {sheet:03d} ===\s*\n")
                block = re.split(marker, text, maxsplit=1)[1]
                block = re.split(r"### PAGE \d+|=== page \d+ ===", block, maxsplit=1)[0]
            paragraph = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()][int(r["paragraph"]) - 1]
            start, end = int(r["start_char"]), int(r["end_char"])
            self.assertEqual(paragraph, r["paragraph_text"])
            self.assertEqual(hashlib.sha256(paragraph.encode()).hexdigest(), r["paragraph_sha256"])
            self.assertEqual(paragraph[start:end], f["diplomatic_form"])
            self.assertIn((start, end), {(m.start(), m.end()) for m in re.finditer(
                rf"(?<![\w*]){re.escape(f['diplomatic_form'])}(?!\w)", paragraph)})
            coordinate = f["source_key"], sheet, r["paragraph"], start, end
            self.assertNotIn(coordinate, coordinates)
            coordinates.add(coordinate)
            self.assertEqual(f["verification"], "text_checked")

    def test_finite_thought_has_body_backed_pgmc_date_not_participle_or_noun(self):
        p = self.position("2330", "ringe-complete-thought-finite")
        self.assertEqual((p["relation_to_row"], p["stage_interpretation"], p["stage_basis"]),
                         ("selected_cell", "pgmc", "explicit_statement"))
        self.assertEqual(self.evidence[p["evidence_id"]]["asserted_stage"], "pgmc")
        for eid in ("ringe-complete-think", "ringe-complete-thought-participle"):
            self.assertEqual(self.position("2330", eid)["relation_to_row"], "same_etymon_other_cell")
        for n in range(1, 7):
            eid = f"rt-complete-2330-{n:03d}"
            self.assertEqual(self.evidence[eid]["asserted_stage"], "pgmc")
            self.assertEqual(self.position("2330", eid)["stage_interpretation"], "pgmc")
        for n in (2, 3, 4):
            self.assertEqual(self.position("2330", f"rt-complete-2330-{n:03d}")["relation_to_row"], "comparandum")
        for n in (5, 8, 10):
            self.assertEqual(self.position("2330", f"rt-complete-2330-{n:03d}")["relation_to_row"], "selected_cell")
        self.assertEqual(self.evidence["rt-complete-2330-009"]["diplomatic_form"], "*[0é")
        self.assertEqual(self.evidence["alignment49-thought-buy-counterfactual"]["diplomatic_form"], "*bu3-dē")
        self.assertEqual(self.position("2330", "alignment49-thought-buy-counterfactual")["attribution_status"], "rejected")
        self.assertIn("exactly five PGmc", self.evidence["alignment49-thought-ringe-explicit-date"]["argument"])

    def test_you_oblique_not_nominative_dual_or_suffix_word(self):
        for eid in ("kroonen-core-2326-1", "kroonen-core-2326-2", "orel-core-2326-1",
                    "orel-core-2326-2", "orel-core-2326-3", "ringe-complete-you-nom", "alignment49-you-dual"):
            self.assertEqual(self.position("2326", eid)["relation_to_row"], "same_etymon_other_cell")
        self.assertEqual(self.position("2326", "rt-complete-2326-010")["relation_to_row"], "selected_cell")
        for n in (6, 7, 8):
            self.assertEqual(self.position("2326", f"rt-complete-2326-{n:03d}")["relation_to_row"], "comparandum")
        self.assertEqual(self.position("2326", "alignment49-you-reduplication")["attribution_status"], "reported")
        self.assertEqual(self.position("2326", "kroonen-core-2326-4")["stage_interpretation"], "unspecified")
        case = self.cases["you-oblique-origin"]
        self.assertEqual((case["comparability"], case["explanation_status"]), ("substantive_difference", "unestablished"))
        self.assertEqual(len(survey.ids(case["analysis_ids"])), 3)
        reasons = [r for r in self.tables["rationales"] if r["rationale_id"].startswith("r49-")]
        self.assertEqual((len(reasons), {r["reason_target"] for r in reasons}), (36, {"position_support"}))
        context = next(c for c in self.corpus if c["row_id"] == "2326")
        self.assertEqual((context["protoform"], context["input_stage"]), ("*ízwiz", "pgmc"))
        self.assertIn("unstressed phonological finality", self.evidence["alignment49-you-rt-context"]["argument"])

    def test_wound_present_quantity_is_not_a_quoted_finite_past(self):
        self.assertEqual(self.evidence["ringe-complete-wound-inf-image"]["diplomatic_form"], "*wundō̄ną")
        self.assertEqual(self.evidence["ringe-complete-wound-base-noun-image"]["diplomatic_form"], "*wundō")
        self.assertEqual(self.position("2327", "ringe-complete-wound-inf-image")["relation_to_row"],
                         "same_etymon_other_cell")
        for eid in ("ringe-complete-wound-base-noun-image", "ringe-complete-wound-base-adjective-image"):
            self.assertEqual(self.position("2327", eid)["attribution_status"], "conditional")
        self.assertEqual(self.position("2327", "ringe-complete-head-wounded-gothic")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2327", "orel-core-2327-5")["attribution_status"], "conditional")
        self.assertFalse(any(r["row_id"] == "2327" and r["source_key"] in ("Fulk2018", "RingeTaylor2014")
                             for r in self.reviews))

    def test_show_shared_source_stays_other_cell_and_dictionary_only(self):
        self.assertEqual(self.position("2318", "kroonen-core-2186-1")["relation_to_row"], "same_etymon_other_cell")
        self.assertEqual(set(survey.ids(self.evidence["kroonen-core-2186-1"]["row_ids"])), {"2186", "2317", "2318"})
        for eid in ("orel-core-2186-2", "orel-core-2186-3", "alignment49-show-mirror"):
            self.assertEqual(self.position("2318", eid)["relation_to_row"], "same_family")
        self.assertEqual({r["source_key"] for r in self.reviews if r["row_id"] == "2318"},
                         {"Orel2003", "Kroonen2013"})
        self.assertFalse(any(p["row_id"] == "2318" and p["relation_to_row"] == "selected_cell"
                             for p in self.members))

    def test_sow_native_past_is_not_selected_infinitive_or_silent_repair(self):
        self.assertEqual(self.evidence["alignment49-sow-native-past"]["diplomatic_form"], "*se-sõe")
        self.assertEqual(self.evidence["kroonen-core-2328-4"]["diplomatic_form"], "*se-sōe")
        for eid in ("kroonen-core-2328-1", "kroonen-core-2328-2", "kroonen-core-2328-4",
                    "kroonen-core-2328-5", "ringe-complete-sow-past", "alignment49-sow-ringe-plural"):
            self.assertEqual(self.position("2328", eid)["relation_to_row"], "same_etymon_other_cell")
        self.assertEqual(self.position("2328", "kroonen-core-2328-1")["stage_interpretation"], "pie")
        self.assertEqual(self.position("2328", "ringe-complete-sow")["relation_to_row"], "selected_cell")
        self.assertIn("Earlier fronting then retraction remains possible",
                      self.evidence["alignment49-sow-rt-fronting"]["argument"])

    def test_betray_has_explicit_anglian_date_and_separate_nominal_base(self):
        self.assertEqual(self.evidence["rt-complete-2329-004"]["asserted_stage"], "oe")
        self.assertEqual(self.position("2329", "rt-complete-2329-004")["stage_basis"], "explicit_statement")
        self.assertEqual(self.position("2329", "orel-core-2329-2")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2329", "rt-complete-2329-005")["relation_to_row"], "same_etymon_other_cell")
        self.assertIn("high-front vocalic contrasts with sow", self.evidence["alignment49-betray-rt-trigger"]["argument"])
        self.assertEqual(self.evidence["rt-complete-2329-001"]["diplomatic_form"], "*léwijang")

    def test_hue_native_and_certified_quantities_remain_independent(self):
        self.assertEqual(self.evidence["alignment49-hue-native-nordic"]["diplomatic_form"], "*hiwa-")
        self.assertEqual(self.evidence["kroonen-core-2332-1"]["diplomatic_form"], "*hīwa-")
        self.assertEqual(self.position("2332", "alignment49-hue-bluish")["relation_to_row"], "same_family")
        self.assertEqual(self.position("2332", "rt-complete-2332-005")["attribution_status"], "conditional")
        self.assertEqual(self.evidence["rt-complete-2332-005"]["diplomatic_form"], "*hiow/-")
        self.assertEqual(self.position("2332", "rt-complete-2332-007")["stage_basis"], "unknown")
        hue = next(c for c in self.corpus if c["row_id"] == "2332")
        self.assertEqual((hue["proto"], hue["protoform"]), ("*xíwją", "*xíwjas"))
        for rid in ("r-2332-pie", "r-2332-dating"):
            self.assertEqual(next(r for r in self.tables["rationales"] if r["rationale_id"] == rid)["reason_target"],
                             "position_support")

    def test_final_alignment_passes_but_conventions_and_omitted_rows_do_not(self):
        survey.analytical.require_alignment_complete(self.corpus, self.tables["comparisons"])
        self.assertEqual(sum(c["scope"] == "core_triage" and c["alignment_status"] == "bounded_limit"
                             for c in self.tables["comparisons"]), 406)
        prior = [dict(c, alignment_status="unreviewed") if c["comparison_id"] in
                 {"core-" + row for row in self.rows} else dict(c) for c in self.tables["comparisons"]]
        with self.assertRaisesRegex(survey.analytical.AnalysisError, "8"):
            survey.analytical.require_alignment_complete(self.corpus, prior)
        targets = survey.read_table(survey.ROOT / survey.DIRECTORY / "review_targets.tsv", survey.TARGET_COLUMNS)
        scopes = survey.load_scopes(survey.ROOT, self.corpus, self.sources, self.forms, targets)
        with self.assertRaisesRegex(survey.SurveyError, "RingeTaylor2014.*conventions"):
            survey.require_reading_complete(self.corpus, self.sources, scopes, self.forms, targets, self.reviews)
        changed = copy.deepcopy(self.forms)
        for f in changed:
            if f["evidence_id"] == "ringe-complete-thought-finite":
                f["confidence"] = "low"
        survey.analytical.validate(self.corpus, changed, **self.tables)
        self.assertEqual(self.position("2330", "ringe-complete-thought-finite")["stage_interpretation"], "pgmc")


if __name__ == "__main__":
    unittest.main()
