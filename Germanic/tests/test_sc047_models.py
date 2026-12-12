import csv
import gzip
import hashlib
import json
from pathlib import Path
import runpy
import shlex
import subprocess

import pytest

from adjudicate import check_a_adoption
import sc047_comparison as comparison
import sc047_models as models
from oe_pipeline import stages

ARCHIVED_ACTIVE = models.CELLS.parent / "captures" / "sc047-active-v2.json.gz"
ACCEPTED_BEFORE_CALL = "89034dad5620a6b6d05188ec2647dfeb3f06ee4a"
ACCEPTED_AFTER_CALL = "50aa5b1a61419e7438227e1d8b7ed34112e05cd9"


def before_call(path):
    root = models.ROOT.parent
    return subprocess.check_output(
        ["git", "show", f"{ACCEPTED_BEFORE_CALL}:{path.relative_to(root)}"], cwd=root)


def capture_before_call():
    raw = before_call(models.CURRENT_CAPTURE)
    assert hashlib.sha256(raw).hexdigest() == "d2c4c788f69a6cb63fac1c23bb19a789822a7da306b5b2902d5d8a7cd0e34bd1"
    return json.loads(gzip.decompress(raw))


def capture_after_call():
    root = models.ROOT.parent
    raw = subprocess.check_output(
        ["git", "show", f"{ACCEPTED_AFTER_CALL}:{models.CURRENT_CAPTURE.relative_to(root)}"],
        cwd=root)
    assert hashlib.sha256(raw).hexdigest() == "f2cdd49909b4c40bf286f645e2ba7e1e77150b65c7ae96d4500637d5aa14c0fc"
    return json.loads(gzip.decompress(raw))


def test_compatibility_retirement_preserves_both_active_models():
    archived = models.CURRENT_CAPTURE.with_name("sc047-pre-retirement.json.gz")
    assert models.sha(archived) == "d2d940c32a3486c1b7b53d00505e025831b2d4cd6cffd902fcec1ca3cc148381"
    with gzip.open(archived, "rt", encoding="utf-8") as stream:
        before = json.load(stream)
    current = capture_before_call()
    assert comparison.scores(current) == {"A": (389, 399), "B2": (390, 399)}
    for model in models.MODELS:
        for field in ("order", "active_corpus", "paradigms", "queries"):
            assert current["models"][model][field] == before["models"][model][field]
        assert current["models"][model]["corpus"] == [
            {key: value for key, value in row.items()
             if key not in {"canonical_outputs", "canonical_trace"}}
            for row in before["models"][model]["corpus"]
        ]
    path = models.DOCS / "sound_changes/cascade_baseline/cascade_baseline_outputs.tsv"
    migration_reference = {r["row_id"]: (r["fst_input"], r["counterpart"], r["outputs"])
                           for r in csv.DictReader(before_call(path).decode().splitlines(),
                                                   delimiter="\t")}
    assert migration_reference == {
        r["row_id"]: (r["fst_input"], r["counterpart"], "|".join(r["outputs"]))
        for r in current["models"]["B2"]["active_corpus"]
    }


def test_model_a_migration_guard_uses_only_declared_cells():
    previous = [{"row_id": "1", "outputs": ["hei"]}, {"row_id": "2", "outputs": ["nett"]}]
    adopted = {"1": ["hīeġ"], "2": ["nett"]}
    check_a_adoption(previous, adopted, {"changes": [{"row_id": "1"}]})
    for approval in ({"changes": [{"row_id": "2"}]}, {"input_changes": [{"row_id": "1"}]}):
        with pytest.raises(ValueError, match="unapproved Model A"):
            check_a_adoption(previous, adopted, approval)


def test_active_comparison_keeps_selected_and_diagnostic_evidence_separate():
    capture = comparison.load_capture()
    rows = comparison.active_rows(capture)
    comparisons = [(a["concept"], comparison.path_class((a, b)))
                   for a, b in zip(rows["A"], rows["B2"], strict=True)]
    assert [concept for concept, kind in comparisons if kind == "different outputs"] == ["hay"]
    assert ("laugh", "same outputs, different changed-stage traces") in comparisons

    published_panel = list(comparison.panel_rows(comparison.paradigm_pairs(capture)))
    assert published_panel == list(
        comparison.panel_rows(comparison.paradigm_pairs(capture_before_call())))
    panel = {(row[0], row[1]): row[2:8] for row in published_panel}
    assert panel["net", "acc.sg"] == (
        "discriminator", "nátją", "nett", '["nete"]', '["nett"]', "different outputs")
    assert panel["net", "dat.sg"][:5] == ("coherence", "nátjai", "nette", '["nette"]', '["nette"]')


def test_active_models_share_one_inventory_and_differ_only_in_nasal_loss_order():
    orders = models.model_orders([stage.foma_identifier for stage in stages()])
    assert set(orders) == {"A", "B2"}
    for order in orders.values():
        shared = ["PNWGmcULowering", "PNWGmcMonosyllabicFinalRLengthening",
                  "PNWGmcFinalLongORaising", "EAFFinalZDeletion", "PWGmcFinalBareALoss", models.GEM]
        assert [order.index(stage) for stage in shared] == sorted(order.index(stage) for stage in shared)
    assert orders["A"].index(models.NASAL) < orders["A"].index(models.GEM)
    assert orders["B2"].index(models.NASAL) > orders["B2"].index(models.GEM)
    assert [stage for stage in orders["A"] if stage not in (models.NASAL, "FNG")] == [
        stage for stage in orders["B2"] if stage not in (models.NASAL, "FNG")]


def test_only_attested_cells_overlay_the_same_394_diagnostic_rows():
    with gzip.open(models.FROZEN, "rt", encoding="utf-8") as stream:
        rows = json.load(stream)["corpus"]
    cells = models.read_cells()
    a = {key: value for key, value in models.selections(rows, cells, "A").items() if value}
    b2 = {key: value for key, value in models.selections(rows, cells, "B2").items() if value}
    assert set(a) == {"2069", "2138", "2152", "2332"}
    assert set(b2) == {*a, "2061"}
    assert a["2138"]["selected_cell"] == "dat.sg" and a["2138"]["selected_target"] == "nette"
    assert a["2332"]["selected_cell"] == "gen.sg" and a["2332"]["selected_target"] == "hīewes"
    assert b2["2138"]["selected_cell"] == "acc.sg" and b2["2138"]["selected_target"] == "nett"
    assert b2["2332"]["selected_target"] == "hīew"
    assert all(a[row_id] == b2[row_id] for row_id in ("2069", "2152"))
    with pytest.raises(ValueError, match="duplicate"):
        models.selections(rows, cells + [next(cell for cell in cells if cell["selected_in"] == "A")], "A")


def test_recorded_active_build_preserves_controls_and_separates_inherited_and_selected_cells():
    with gzip.open(ARCHIVED_ACTIVE, "rt", encoding="utf-8") as stream:
        observations = json.load(stream)
    assert observations["runner_sha256"] == (
        "09a23d65b4c3f87e86c8dc67d1384b6e21a9523fda572e9768fa2f1457a7a201")
    assert observations["cells_sha256"] == (
        "e4c7b2f61c990ffaa9372e9fb1520b5d6edf884bb007fdfacb34b6f64755a201")
    assert set(observations["models"]) == {"A", "B2"}
    inherited_mismatches = {"1973", "2013", "2030", "2162", "2224", "2240", "2298", "2300"}
    expected_diagnostics = {
        "A": {"2061": ["hei"], "2069": ["heġe"], "2138": ["nete"], "2332": ["hī"]},
        "B2": {"2069": ["heġe"]},
    }
    for model, result in observations["models"].items():
        rows = {row["row_id"]: row for row in result["corpus"]}
        assert len(rows) == len(result["corpus"]) == 394
        assert {key: row["diagnostic_outputs"] for key, row in rows.items()
                if row["diagnostic_outputs"] != row["canonical_outputs"]} == expected_diagnostics[model]
        assert {key for key, row in rows.items() if row["selected_target"] not in
                row["selected_outputs"]} == inherited_mismatches | ({"2061"} if model == "A" else set())
        assert rows["2138"]["selected_outputs"] == (["nette"] if model == "A" else ["nett"])
        assert rows["2332"]["selected_outputs"] == (["hīewes"] if model == "A" else ["hīew"])

        def firing_set(trace):
            return {key for key, row in rows.items() if "PNWGmcULowering" in dict(row[trace])}

        assert len(firing_set("canonical_trace")) == 40
        assert firing_set("diagnostic_trace") == firing_set("canonical_trace")
        lengthening = "PNWGmcMonosyllabicFinalRLengthening"
        before_lengthening = set(result["order"][:result["order"].index(lengthening)])
        door = [outputs for stage, outputs in rows["1992"]["diagnostic_trace"]
                if stage in before_lengthening]
        assert door[-1] == ["*d*ó*r*ą"]
        for key, outputs in {"1992": ["dor"], "2333": ["þǣr"], "2334": ["hwǣr"]}.items():
            assert rows[key]["diagnostic_outputs"] == outputs
            assert (lengthening in dict(rows[key]["diagnostic_trace"])) == (key != "1992")

        probes = {(cell["lexeme"], cell["cell"]): cell for cell in result["paradigms"]}
        for lexeme, expected in {"rest": ("ræste", "rasta"), "gift": ("ġiefe", "ġiefa"),
                                 "wool": ("wolle", "wolla"), "love": ("lofe", "lofa")}.items():
            gen = probes[lexeme, "gen.sg.bimoric"]
            dat = probes[lexeme, "dat.sg"]
            assert gen["outputs"] == dat["outputs"] == [expected[0]]
            assert "PNWGmcFinalLongORaising" not in dict(gen["trace"])
            assert "SC047FinalOi" in dict(dat["trace"])
            assert probes[lexeme, "gen.sg.trimoric"]["outputs"] == [expected[1]]
            assert probes[lexeme, "inst.pl"]["outputs"]
        assert ["SC047FinalOi" in dict(probe["trace"]) for probe in result["queries"]] == [True, False]


def test_light_neuter_paradigms_distinguish_loss_gemination_and_simplification():
    with gzip.open(ARCHIVED_ACTIVE, "rt", encoding="utf-8") as stream:
        results = json.load(stream)["models"]

    for model, result in results.items():
        probes = {(cell["lexeme"], cell["cell"]): cell for cell in result["paradigms"]}
        for lexeme, stem, consonant, a, b2, dat, gen in (
            ("net", "*n*á*t", "t", "nete", "nett", "nette", "nettes"),
            ("bed", "*b*á*d", "d", "bede", "bedd", "bedde", "beddes"),
            ("pledge", "*w*á*d", "d", "wede", "wedd", "wedde", "weddes"),
            ("kin", "*k*ú*n", "n", "cyne", "cyn", "cynne", "cynnes"),
        ):
            doubled = f"{stem}*{consonant}*j"
            for label in ("nom.sg", "acc.sg"):
                probe = probes[lexeme, label]
                trace = probe["trace"]
                assert probe["outputs"] == [a if model == "A" else b2]
                if model == "A":
                    assert trace[1:3] == [[models.NASAL, [f"{stem}*j"]],
                                          ["FNG", [f"{stem}*i"]]]
                    assert models.GEM not in dict(trace)
                else:
                    assert trace[1:3] == [[models.GEM, [f"{doubled}*ą"]],
                                          [models.NASAL, [doubled]]]
            for label, output, ending in (("dat.sg", dat, "*ē"), ("gen.sg", gen, "*a*s")):
                probe = probes[lexeme, label]
                assert probe["outputs"] == [output]
                assert dict(probe["trace"])[models.GEM] == [doubled + ending]

        kin = dict(probes["kin", "nom.sg"]["trace"])
        if model == "B2":
            assert kin["OEHighVowelApocope"] == ["*k*y*n*n"]
            assert kin["OEFinalGeminateSimplification"] == ["*k*y*n"]
        else:
            assert "OEFinalGeminateSimplification" not in kin

        for lexeme, output in (("retainer", "seġe"), ("end", "ende")):
            probe = probes[lexeme, "nom.sg"]
            trace = dict(probe["trace"])
            assert probe["outputs"] == [output]
            assert "PWGmcFinalBareALoss" in trace and models.GEM not in trace
        assert dict(probes["retainer", "gen.sg"]["trace"])[models.GEM] == ["*s*á*g*g*j*a*s"]
        assert probes["searu", "direct"]["outputs"] == ["saru"]
        assert probes["searu", "gen.sg"]["outputs"] == ["searwes"]


def test_supplemental_capture_preserves_the_benchmark_and_records_new_probes():
    captures = models.CELLS.parent / "captures"
    with gzip.open(ARCHIVED_ACTIVE, "rt", encoding="utf-8") as stream:
        baseline = json.load(stream)
    with gzip.open(captures / "sc047-lexical-expansion-v1.json.gz", "rt", encoding="utf-8") as stream:
        expanded = json.load(stream)
    assert {k: v for k, v in expanded.items() if k != "models"} == {
        k: v for k, v in baseline.items() if k != "models"}
    assert expanded["models"].keys() == baseline["models"].keys()
    for model, result in expanded["models"].items():
        previous = baseline["models"][model]
        for key in ("order", "corpus", "paradigms"):
            assert result[key] == previous[key]
        assert result["queries"][:2] == previous["queries"]
        probes = {probe["input"]: probe for probe in result["queries"][2:]}
        assert probes["bádjamiz"]["outputs"] == ["beddum"]
        assert probes["bázjas"]["outputs"] == ["berġes"]
        assert models.GEM not in dict(probes["bázjas"]["trace"])
        assert probes["fánją"]["outputs"] == (["fene"] if model == "A" else ["fen"])
        assert probes["fánjai"]["outputs"] == ["fenne"]
        direct = probes["wígją"]
        trace = dict(direct["trace"])
        if model == "A":
            assert direct["outputs"] == ["wiġe"]
            assert models.GEM not in trace
            assert trace["OEVelarPalatalization"] == ["*w*í*ʝ*i"]
        else:
            assert direct["outputs"] == ["wiġġ"]
            assert trace[models.GEM] == ["*w*í*g*g*j*ą"]
            assert trace["OEVelarPalatalization"] == ["*w*í*ʤ*ʤ*i"]
        protected = dict(probes["wígjai"]["trace"])
        assert protected[models.GEM] == ["*w*í*g*g*j*ē"]
        assert protected["OEVelarPalatalization"] == ["*w*í*ʤ*ʤ*j*ē"]
        assert probes["wígjô"]["outputs"] == ["wiġġa"]


def test_publisher_keeps_expansion_proposals_outside_scored_catalogues(tmp_path):
    source = models.CELLS.parent
    with gzip.open(ARCHIVED_ACTIVE, "rt", encoding="utf-8") as stream:
        result = json.load(stream)
    runpy.run_path(str(source / "publish.py"))["publish"](result, tmp_path)
    for model, expected in {
        "A": [("sc047-bed", "dat.sg", "bedde"), ("sc047-kin", "gen.sg", "cynnes")],
        "B2": [("sc047-bed", "acc.sg", "bedd"), ("sc047-kin", "nom.sg", "cyn")],
    }.items():
        with (tmp_path / f"{model}-expansions.tsv").open(encoding="utf-8") as stream:
            assert [(r["id"], r["cell"], r["target"])
                    for r in csv.DictReader(stream, delimiter="\t")] == expected
    summary = json.loads((tmp_path / "summary.json").read_text(encoding="utf-8"))
    assert [(summary[m]["matches"], summary[m]["selected_slots"]) for m in ("A", "B2")] == [
        (385, 393), (386, 394)]


def test_active_corpus_uses_source_supported_common_cells():
    from oe_pipeline import load_rows

    rows = load_rows(models.ROOT / "data/germanic-aligned-final.tsv")
    by_id = {row["row_id"]: row for row in rows}
    assert len(rows) == len(by_id) == 404
    assert {row_id: (by_id[row_id]["fst_input"], by_id[row_id]["counterpart"])
            for row_id in ("1988", "2061", "2069", "2138", "2152", "2332", "2340", "2341",
                           "2343", "2344", "2345", "2346", "2347", "2348", "2349", "2350")} == {
        "1988": ("déuzô", "dēora"), "2061": ("xáwją", "hīeġ"),
        "2069": ("xágjō", "heġġ"), "2138": ("nátjai", "nette"),
        "2152": ("rástǭ", "ræste"), "2332": ("xíwjas", "hīewes"),
        "2340": ("bádjai", "bedde"), "2341": ("kúnjas", "cynnes"),
        "2343": ("séxwaną", "sēon"),
        "2344": ("sḯx", "sēoh"),
        "2345": ("gárwidē", "ġierede"),
        "2346": ("nákwudaz", "nacod"),
        "2347": ("bándī", "bend"),
        "2348": ("tréwō", "trēo"),
        "2349": ("θéwaz", "þēo"),
        "2350": ("θríjō", "þrēo"),
    }
    assert {"pledge", "fen", "wicg"}.isdisjoint(row["concept"] for row in rows)
    assert "2342" not in by_id


def test_adoption_capture_is_bound_to_active_source_and_preserves_historical_controls():
    from oe_pipeline import load_rows

    active_source = models.ROOT / "data/germanic-aligned-final.tsv"
    capture_dir = models.CELLS.parent / "captures"
    with gzip.open(models.CURRENT_CAPTURE, "rt", encoding="utf-8") as stream:
        result = json.load(stream)
    with gzip.open(capture_dir / "sc047-production-v1.json.gz", "rt", encoding="utf-8") as stream:
        original = json.load(stream)
    with gzip.open(capture_dir / "sc047-lexical-expansion-v1.json.gz", "rt", encoding="utf-8") as stream:
        reference = json.load(stream)
    before_medial = json.loads(gzip.decompress(subprocess.check_output(
        ["git", "show", "20a6bbbb3d8fb173ec6bbb930198e6c29da2661c:"
         "Germanic/docs/models/sc047/captures/sc047-current.json.gz"],
        cwd=models.ROOT.parent)))
    before_ws = json.loads(gzip.decompress(subprocess.check_output(
        ["git", "show", "575ed741c456ae6076ba3cfa4fac34bb283fdfc6:"
         "Germanic/docs/models/sc047/captures/sc047-current.json.gz"],
        cwd=models.ROOT.parent)))
    before_geminate = json.loads(gzip.decompress(subprocess.check_output(
        ["git", "show", "9ac2b54f5367e34db05d765fa51abd45508f64ca:"
         "Germanic/docs/models/sc047/captures/sc047-current.json.gz"],
        cwd=models.ROOT.parent)))
    models.verify_capture_inputs(result)
    with pytest.raises(ValueError, match="entry_context_metadata.tsv"):
        models.verify_capture_inputs({**result, "context_metadata_sha256": "stale"})
    source = {row["row_id"]: row for row in load_rows(active_source)}
    shared = {"2069", "2138", "2152", "2332", "2340", "2341"}
    common_mismatches = {
        "1973", "2013", "2030", "2162", "2224", "2240", "2298", "2300",
    }
    for model, value in result["models"].items():
        historical = reference["models"][model]
        for key in ("order", "paradigms", "queries"):
            assert original["models"][model][key] == historical[key]
        assert {row["row_id"]: row for row in original["models"][model]["corpus"]} == {
            row["row_id"]: row for row in historical["corpus"]}
        active = {row["row_id"]: row for row in value["active_corpus"]}
        assert len(value["active_corpus"]) == len(active) == len(source)
        assert active.keys() == source.keys()
        assert {key for key, row in active.items() if row["counterpart"] not in row["outputs"]} == (
            common_mismatches | ({"2061"} if model == "A" else set()))
        for key, row in source.items():
            assert all(active[key][field] == expected for field, expected in row.items())
        assert all(active[key]["outputs"] == [active[key]["counterpart"]] for key in shared)
        hay = active["2061"]
        assert (hay["proto_norm"], hay["counterpart"]) == ("xáwją", "hīeġ")
        intermediate = dict(hay["trace"])
        if model == "A":
            assert intermediate["OEWLossBeforeI"] == ["*ç*e*i"]
            assert "SC047FinalIi" not in intermediate
        else:
            assert intermediate["OEIUmlaut"] == ["*ç*īe*j"]

    stage = "OEUnstressedEIContraction"
    certified_models = capture_before_call()["models"]
    retired_models = capture_after_call()["models"]
    firing_ids = {"1956", "2055", "2095", "2099", "2117", "2186", "2205", "2232"}
    def corpus(capture, arm):
        return (capture["compatibility_active_corpus"] if arm == "compatibility"
                else capture["models"][arm]["active_corpus"])

    before_u = json.loads(gzip.decompress(subprocess.check_output(
        ["git", "show", "842b65c729547a9b93cc37a3c4f4616f59a3473e:"
         "Germanic/docs/models/sc047/captures/sc047-current.json.gz"],
        cwd=models.ROOT.parent)))
    pre_shortening = json.loads(gzip.decompress(subprocess.check_output(
        ["git", "show", "b97407eb13abee1ff02a6912e52486428e4393df:"
         "Germanic/docs/models/sc047/captures/sc047-current.json.gz"],
        cwd=models.ROOT.parent)))
    post_shortening = json.loads(gzip.decompress(subprocess.check_output(
        ["git", "show", "3b7aee11c8d571264564fc161f137e2f86971064:"
         "Germanic/docs/models/sc047/captures/sc047-current.json.gz"],
        cwd=models.ROOT.parent)))
    post_apocope = json.loads(gzip.decompress(subprocess.check_output(
        ["git", "show", "2d573d81a0275c82c137654357b9ebe4c3d6ea2e:"
         "Germanic/docs/models/sc047/captures/sc047-current.json.gz"],
        cwd=models.ROOT.parent)))
    pre_labial = json.loads(gzip.decompress(subprocess.check_output(
        ["git", "show", "bc1f81b83513805dc021af43e988f44048488f58:"
         "Germanic/docs/models/sc047/captures/sc047-current.json.gz"],
        cwd=models.ROOT.parent)))
    pre_show = json.loads(gzip.decompress(subprocess.check_output(
        ["git", "show", "0aac4f1fb00d1057170c93f0425e6e0b41e53587:"
         "Germanic/docs/models/sc047/captures/sc047-current.json.gz"],
        cwd=models.ROOT.parent)))
    pre_nuclei = json.loads(gzip.decompress(subprocess.check_output(
        ["git", "show", "c6575fdfa281030a5631e4d7f4be6dd2553e36e0:"
         "Germanic/docs/models/sc047/captures/sc047-current.json.gz"],
        cwd=models.ROOT.parent)))
    for arm in ("A", "B2"):
        assert before_u["models"][arm] == before_geminate["models"][arm]
        previous_rows = {row["row_id"]: row for row in corpus(before_u, arm)}
        shortened_rows = {row["row_id"]: row for row in corpus(post_shortening, arm)}
        live_rows = {row["row_id"]: row for row in corpus(result, arm)}
        assert {key: row for key, row in shortened_rows.items() if key != "2347"} == {
            row["row_id"]: row for row in corpus(pre_shortening, arm)
        }
        assert {key: row for key, row in shortened_rows.items()
                if key not in {"2346", "2347"}} == previous_rows
        accepted_rows = {row["row_id"]: row for row in corpus(pre_labial, arm)}
        assert {key: row for key, row in accepted_rows.items() if key != "2183"} == {
            key: row for key, row in shortened_rows.items() if key != "2183"
        }
        labial_rows = {row["row_id"]: row for row in corpus(pre_show, arm)}
        assert labial_rows.keys() - accepted_rows.keys() == {"2348", "2349"}
        assert {key: labial_rows[key] for key in accepted_rows} == accepted_rows
        show_rows = {row["row_id"]: row for row in corpus(pre_nuclei, arm)}
        assert show_rows.keys() == labial_rows.keys()
        changed = {"2186", "2224", "2317", "2318"}
        assert {key for key, row in labial_rows.items() if show_rows[key] != row} == changed
        for key in changed:
            assert show_rows[key]["outputs"] == labial_rows[key]["outputs"]
        assert live_rows.keys() - show_rows.keys() == {"2350"}
        assert {key for key, row in show_rows.items() if live_rows[key] != row} == {"2033", "2326"}
        assert all(live_rows[key]["outputs"] == row["outputs"] for key, row in show_rows.items())
        neuter = live_rows["2350"]
        trace = dict(neuter["trace"])
        assert neuter["outputs"] == ["þrēo"]
        assert trace["PNWGmcFinalLongORaising"] == ["*θ*r*í*j*u"]
        assert trace["FinalIju"] == ["*θ*r*í*u"]
        assert trace["LabJoin"] == ["*θ*r*íu"]
        assert trace["OEDiphthongLeveling"] == ["*θ*r*īo"]
        assert trace["OEWsIoMerger"] == ["*θ*r*ēo"]
        straw_trace = dict(live_rows["2224"]["trace"])
        assert straw_trace["FW"] == ["*s*t*r*á*u"]
        assert straw_trace["LabJoin"] == ["*s*t*r*áu"]
        historical_shoulder = next(row for row in corpus(post_apocope, arm) if row["row_id"] == "2183")
        assert historical_shoulder["counterpart"] == shortened_rows["2183"]["counterpart"] == "sċuldrum"
        assert historical_shoulder["fst_input"] == shortened_rows["2183"]["fst_input"] == "skúldramiz"
        assert historical_shoulder["outputs"] == ["sċyldreme"]
        trace = dict(historical_shoulder["trace"])
        assert "PWGmcEarlyIApocope" not in trace
        assert trace["OEIUmlaut"] == ["*ʃ*y*l*d*r*y*m*i"]
        raising = "PNWGmcAToUBeforeM"
        assert [row["row_id"] for row in live_rows.values() if raising in dict(row["trace"])] == ["2183"]
        shoulder = live_rows["2183"]
        assert (shoulder["fst_input"], shoulder["outputs"]) == ("skúldramaz", ["sċuldrum"])
        assert dict(shoulder["trace"])[raising] == ["*s*k*ú*l*d*r*u*m*a*z"]
        cells = {(p["lexeme"], p["cell"]): p for p in result["models"][arm]["paradigms"]}
        assert cells["shoulder", "inst.pl"]["trace"] == historical_shoulder["trace"]
        for lexeme, dative, instrumental in (("net", "nettum", "netteme"),
                                             ("bed", "beddum", "beddeme")):
            assert cells[lexeme, "dat.pl"]["outputs"] == [dative]
            assert cells[lexeme, "inst.pl"]["outputs"] == [instrumental]
            assert "PWGmcEarlyIApocope" not in dict(cells[lexeme, "inst.pl"]["trace"])
        assert cells["day", "dat.pl"]["outputs"] == ["dagum"]
        fetter = live_rows["2347"]
        assert fetter["outputs"] == ["bend"]
        assert dict(fetter["trace"])["PNWGmcFinalHighShort"] == ["*b*á*n*d*i"]
        naked = live_rows["2346"]
        assert naked["outputs"] == ["nacod"]
        trace = dict(naked["trace"])
        assert trace["PWGmcFinalBareALoss"] == ["*n*á*k*w*u*d"]
        assert trace["EarlyDorsalWLossU"] == ["*n*á*k*u*d"]
        keys = {"FW", "LabOpenLoss", "LabJoin"}
        witnesses = {
            "2348": ("trēo", "LabOpenLoss", "*t*r*é*u", "*t*r*éu"),
            "2349": ("þēo", "FW", "*θ*é*u", "*θ*éu"),
        }
        for row_id, (target, creation, split, nucleus) in witnesses.items():
            occurrence = live_rows[row_id]
            assert occurrence["outputs"] == [target]
            assert [(name, values) for name, values in occurrence["trace"] if name in keys] == [
                (creation, [split]), ("LabJoin", [nucleus]),
            ]
            trace = dict(occurrence["trace"])
            assert trace["OEDiphthongLeveling"] == [nucleus.removesuffix("éu") + "ēo"]
        assert dict(live_rows["2348"]["trace"])["PNWGmcFinalLongORaising"] == ["*t*r*é*w*u"]
        for lexeme, cell in (("few", "closed.sensitivity"), ("tree", "dat.pl"),
                             ("knee", "dat.sg"), ("claw", "nom.sg.long")):
            assert not keys & dict(cells[lexeme, cell]["trace"]).keys()
        probes = result["models"][arm]["queries"]
        shortened_probes = post_shortening["models"][arm]["queries"]
        assert shortened_probes[:-1] == before_u["models"][arm]["queries"]
        assert {new["input"]: (old["outputs"], new["outputs"])
                for old, new in zip(shortened_probes, probes, strict=True) if old != new} == {
            "bádjamiz": (["beddum"], ["beddeme"]),
            "gakáwiθi": (["ġeceiþ"], ["ġeceiþe"]),
        }
        assert {new["input"]: (old["outputs"], new["outputs"])
                for old, new in zip(post_shortening["models"][arm]["paradigms"],
                                    post_apocope["models"][arm]["paradigms"], strict=True)
                if old != new} == {"nátjamiz": (["nettum"], ["netteme"])}
        retention = probes[-1]
        assert retention["input"] == "nákwadaz"
        assert retention["outputs"] == ["næcwed"]
        assert "EarlyDorsalWLossU" not in dict(retention["trace"])
        rows = corpus(before_geminate, arm)
        certified = certified_models[arm]
        previous = {row["row_id"]: row for row in corpus(before_medial, arm)}
        assert len(previous) == 396
        accepted = {row["row_id"]: row for row in corpus(before_ws, arm)}
        historical = {row["row_id"]: row for row in certified["active_corpus"]}
        assert {key: accepted[key] for key in previous} == previous
        assert historical.keys() == accepted.keys()
        assert {key for key, row in historical.items() if row != accepted[key]} == {
            "2342", "2343", "2344",
        }
        assert {key for key, row in historical.items() if row["trace"] != accepted[key]["trace"]} == {
            "2343", "2344",
        }
        assert historical["2342"]["outputs"] == ["ġeceiþ"]
        retired = {row["row_id"]: row for row in retired_models[arm]["active_corpus"]}
        assert retired == {key: row for key, row in historical.items() if key != "2342"}
        live = {row["row_id"]: row for row in rows}
        assert {key: row for key, row in live.items() if key != "2345"} == retired
        prepare = live["2345"]
        assert prepare["outputs"] == ["ġierede"]
        prepare_trace = dict(prepare["trace"])
        assert prepare_trace["OEIUmlaut"] == ["*ʝ*ie*r*w*i*d*ē"]
        assert prepare_trace["OEWLossBeforeI"] == ["*ʝ*ie*r*i*d*ē"]
        assert prepare_trace["OEUnstressedLongVowelShortening"] == ["*ʝ*ie*r*i*d*e"]
        assert not any("Syncope" in rule for rule in prepare_trace)
        assert all(len(row["outputs"]) == 1 for row in live.values())
        for field in ("order", "corpus", "paradigms", "queries"):
            assert retired_models[arm][field] == certified[field]
        for field in ("order", "corpus", "paradigms"):
            assert before_geminate["models"][arm][field] == retired_models[arm][field]
        queries = before_geminate["models"][arm]["queries"]
        assert queries[:-2] == retired_models[arm]["queries"]
        assert [probe["input"] for probe in queries[-2:]] == ["θínxaną", "lḯxwaną"]
        for probe, root, surface in zip(queries[-2:], ("θ", "l"), ("þēon", "lēon")):
            assert probe["outputs"] == [surface]
            changes = dict(probe["trace"])
            assert changes["OEHLoss"] == [f"*{root}*īo*a*n"]
            assert changes["OEContraction"] == [f"*{root}*īo*n"]
            assert changes["OEWsIoMerger"] == [f"*{root}*ēo*n"]
        assert live["2343"]["outputs"] == ["sēon"]
        assert live["2344"]["outputs"] == ["sēoh"]
        by_id = {row["row_id"]: dict(row["trace"]) for row in rows}
        assert set(by_id) == set(source) - {"2346", "2347", "2348", "2349", "2350"}
        assert {key for key, trace in by_id.items() if stage in trace} == firing_ids
        assert {row["concept"] for row in rows if "OEContraction" in by_id[row["row_id"]]} == {
            "flee", "slay", "ten", "three", "toe", "see",
        }
        assert by_id["2099"][stage] == ["*l*í*k*k*i*a*n"]
        see = by_id["2343"]
        assert see["OEPostVelarWLoss"] == ["*s*éo*x*ą*n"]
        assert see["OEHLoss"] == ["*s*éo*a*n"]
        assert see["OEContraction"] == ["*s*ḗo*n"]
        filter_trace = by_id["2344"]
        assert filter_trace["OEBreaking"] == ["*s*īo*x"]
        assert filter_trace["OEWsIoMerger"] == ["*s*ēo*x"]
        assert {"OEPostVelarWLoss", "OEHLoss", "OEContraction"}.isdisjoint(filter_trace)
        assert {key for key, trace in by_id.items() if "OEPostVelarWLoss" in trace} == {
            "2190", "2343",
        }
    for value in result["models"].values():
        queries = {probe["input"]: probe for probe in value["queries"]}
        order = value["order"]
        earlier = set(order[:order.index(stage)])
        for form, suffix in (("gakáwiθi", "θ*e"), ("gakáwid", "d")):
            trace = queries[form]["trace"]
            assert next(outputs for name, outputs in reversed(trace) if name in earlier) == [
                f"*ᶠ*ʝ*e*k*e*i*{suffix}"]
            assert {stage, "SC047NarrowAw"}.isdisjoint(dict(trace))


@pytest.mark.runtime
def test_application_flask_selects_provisioned_historical_models():
    from capr_runtime import run_in_runner

    script = """
from pathlib import Path
from tempfile import TemporaryDirectory

import germanic_models
from germanic_models import board_apply_up, model_bins, model_bin_path
from foma import FST
from oe_input_context import board_context, lexical_fst
from server import app

client = app.test_client()
for requested, model, expected in (
    ({}, "A", ["nete", "bede", "cyne", "hei", "hī"]),
    ({"model": "B2"}, "B2", ["nett", "bedd", "cyn", "hīeġ", "hīew"]),
):
    response = client.post("/get-transducers", json={"name": "germanic.txt", **requested})
    assert response.status_code == 200, response.data
    assert response.json["model"] == model
    assert f"regex CAPR{model};" in response.json["transducer"]
    fst = model_bins(model, ["Old_English"])["Old_English"]
    for form, output in zip(("nátją", "bádją", "kúnją", "xáwją", "xíwją"), expected):
        assert set(fst.apply_down(form)) == {output}, (model, form, output)
    for form, output in (("nátjai", "nette"), ("xíwjas", "hīewes"), ("bádjai", "bedde"),
                         ("kúnjas", "cynnes"), ("xágjō", "heġġ"), ("rástǭ", "ræste"),
                         ("gakáwiθi", "ġeceiþe"), ("gakáwid", "ġeceid"),
                         ("séxwaną", "sēon"), ("sḯx", "sēoh")):
        assert set(fst.apply_down(form)) == {output}, (model, form, output)
    weak = board_context({"checkpoint": "SC098", "wordStress": "unstressed",
                          "phonologicalFinality": "final"})
    nonfinal = board_context({"checkpoint": "SC098", "wordStress": "unstressed",
                              "phonologicalFinality": "nonfinal"})
    assert set(fst.apply_down("ízwiz")) == {"īe"}
    assert set(fst.apply_down("ízwiz", weak)) == {"ēow"}
    expected_nonfinal = {"ízwiz": "īei", "umbi": "ymbe", "fūri": "fȳre",
                         "gástiz": "ġieste", "ríki": "riċe",
                         "galáubijaną": "ġelīefan", "régna-bùgô": "reġnboga",
                         "wír-àldiz": "weorold", "furi": "fyre"}
    for form, output in expected_nonfinal.items():
        assert set(fst.apply_down(form, nonfinal)) == {output}, (model, form, output)
    for invalid in ("ᵘízwiz", "ᶜumbi", "umbiᶜ", "umbiᶠ", "nonsense"):
        assert not list(fst.apply_down(invalid, nonfinal)), (model, invalid)
    assert board_apply_up(fst, "īei", nonfinal, ("īei", "ízwiz")) == ("ízwiz",)
    assert not board_apply_up(fst, "īei", weak, ("īei", "ízwiz"))
    native = lexical_fst(FST.load(str(model_bin_path(model))), "Old_English")
    assert "ízwiz" in native.apply_up("īei", nonfinal)
    assert "ízwiz" not in native.apply_up("īei", weak)
    board = client.post("/new-board", json={"dataPath": "germanic-aligned-final.tsv",
                                         "transducer": "internal", **requested})
    assert board.status_code == 200, board.data
    assert board.json["germanicModel"] == model
    assert board.json["dataProfile"] == "germanic"
    data = board.json
    column_id, = [key for key, column in data["columns"].items()
                  if "word-2061-0" in column["syllableIds"]]
    column = data["columns"][column_id]
    scope = {"boards": {"board-1": {"columnIds": [column_id]}}, "columns": {column_id: column},
             "syllables": {key: data["syllables"][key] for key in column["syllableIds"]},
             "words": {key.rpartition("-")[0]: data["words"][key.rpartition("-")[0]]
                       for key in column["syllableIds"]},
             "dataProfile": "germanic"}
    assert scope["words"]["word-2061"]["fstForm"] == "hīeġ"
    refish = client.post("/refish-board", json={**scope, "fstDoculects": ["English", "Old_English"],
                                              "transducer": "internal", **requested})
    assert refish.status_code == 200, refish.data
    assert refish.json["columns"][column_id]["syllableIds"] == column["syllableIds"]
compare = client.post("/compare-fst", json={"board": scope, "langsUnderStudy": ["English", "Old_English"],
                                           "oldTransducer": "internal", "newTransducer": "internal",
                                           "oldModel": "A", "newModel": "B2"})
assert compare.status_code == 200 and compare.json["missing_transducers"] == [], compare.data
rows = [row for sections in compare.json["chapters"].values()
        for section in sections for row in section["rows"] if row["gloss"] == "hay"]
assert rows and any("xáwją" in row["new_reconstructions"][-1]
                    and "xáwją" not in row["old_reconstructions"][-1] for row in rows), rows
response = client.post("/get-transducers", json={"name": "germanic.txt", "model": "B"})
assert response.status_code == 400, response.data
response = client.post("/get-transducers", json={"name": "germanic.txt", "model": "compatibility"})
assert response.status_code == 400, response.data
with TemporaryDirectory() as directory:
    fallback = germanic_models.MODEL_DIR / "old_english_A.bin"
    b2 = germanic_models.MODEL_DIR / "old_english_B2.bin"
    germanic_models.MODEL_DIR = Path(directory)
    (germanic_models.MODEL_DIR / "old_english.bin").symlink_to(fallback)
    response = client.post("/new-board", json={"dataPath": "germanic-aligned-final.tsv",
                                              "transducer": "internal", "model": "B2"})
    assert response.status_code == 503 and "Model B2" in response.json["message"], response.data
    (germanic_models.MODEL_DIR / b2.name).symlink_to(b2)
    (germanic_models.MODEL_DIR / "old_english_B2.json").write_text(
        '{"fst_sha256":"stale","runner_sha256":"stale","bin_sha256":"stale"}')
    response = client.post("/new-board", json={"dataPath": "germanic-aligned-final.tsv",
                                              "transducer": "internal", "model": "B2"})
    assert response.status_code == 503 and "Model B2" in response.json["message"], response.data
"""
    result = run_in_runner(f"python3 -c {shlex.quote(script)}",
                           text=True, capture_output=True, timeout=180)
    assert result.returncode == 0, result.stdout + result.stderr


def test_shared_book_indexes_admitted_entries_and_comparative_evidence():
    docs = models.ROOT / "docs"
    with (docs / "assembly/manifest_all_by_class.tsv").open(encoding="utf-8") as stream:
        manifest = list(csv.DictReader(stream, delimiter="\t"))
    book = (docs / "assembly/capr_book_draft_alpha_01.md").read_text(encoding="utf-8")
    assert not any(entry["row_id"] == "2342" for entry in manifest)
    assert "\n## call — OE " not in book
    assert "finite comparison for West Saxon" in book
    for key, headword, target in (("2340", "bedd", "bedde"), ("2341", "cynn", "cynnes")):
        row, = [entry for entry in manifest if entry["row_id"] == key]
        assert row["counterpart"] == target
        dossier = models.ROOT.parent / row["model_entry_path"]
        assert dossier.with_name(dossier.name.replace(".model.md", ".source_ledger.md")).is_file()
        label = f"{row['lexical_item']} — OE"
        chapter, = [section for section in book.split("\n## ") if section.startswith(label)]
        assert headword in chapter.splitlines()[0]
        assert f"@\\iventry{{{target}}}" in chapter
        assert "Model " in chapter and f"`{target}`" in chapter
    hay, = [section for section in book.split("\n## ") if section.startswith("hay — OE ")]
    trace = hay.split("### Derivation trace", 1)[1].split("\n### ", 1)[0]
    assert any(line.startswith("Model A:") and line.endswith("`hei`") for line in trace.splitlines())
    assert "see [Model B2](#sc047-b2-selected)" in trace
    alternatives = book.split("{#sc047-b2-selected}", 1)[1]
    assert "A predicts `hei`; B2 predicts `hīeġ`." in alternatives
    with (docs / "book/index_verborum_print_main.tsv").open(encoding="utf-8") as stream:
        entries = {(row["language"], row["form"], row["form_role"])
                   for row in csv.DictReader(stream, delimiter="\t")}
    assert {("oe", "bedde", "target_form"), ("oe", "cynnes", "target_form"),
            ("oe", "nette", "target_form"), ("oe", "hīewes", "target_form"),
            ("oe", "hīeġ", "target_form"), ("oe", "heġġ", "target_form"),
            ("oe", "ræste", "target_form"), ("oe", "hiewes", "comparison_form"),
            ("oe", "hege", "comparison_form"), ("pwgmc", "rástē", "comparison_form"),
            ("pgmc", "rástōz", "comparison_form"),
            ("oe", "bedd", "comparison_form"), ("oe", "cyn", "comparison_form"),
            ("ohg", "peti", "comparison_form"), ("os", "feni", "comparison_form"),
            ("ofris", "fennem", "comparison_form"),
            ("oe", "wicg", "comparison_form")} <= entries
