#!/usr/bin/env python3
"""Optional end-to-end SC098 check, run inside the backend after provisioning both models."""

import argparse
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from capr_runtime import layout

sys.path.insert(0, str(layout().bin_dir))
import germanic_models as models
from compare_fst import read_transducer
from foma_semantic_observations import look
from oe_input_context import CITATION_CONTEXT, InputContext
from server import app


def check(editor=False):
    client = app.test_client()
    weak_final = InputContext("unstressed", "final")
    nonfinal = InputContext("unstressed", "nonfinal")
    export = "save stack old_english_nonfinal.bin"
    for model in models.MODELS:
        def source(**extra):
            response = client.post("/get-transducers", json={
                "name": "germanic.txt", "model": model, **extra,
            })
            assert response.status_code == 200, response.data
            assert response.json["model"] == model
            return response.json["transducer"]

        assert export not in source()
        assert export not in source(nonfinal="true")
        edited = source(nonfinal=True)
        assert export in edited
        assert ("regex OldEnglish;" if model == "A" else "regex CAPRB2;") in edited
        fst = models.model_bins(model, ["Old_English"])["Old_English"]
        for context, expected in ((CITATION_CONTEXT, "īe"), (weak_final, "ēow"), (nonfinal, "īei")):
            assert set(fst.apply_down("ízwiz", context)) == {expected}
            assert models.board_apply_up(fst, expected, context, (expected, "ízwiz")) == ("ízwiz",)
        assert set(fst.apply_down("nátją")) == ({"nete"} if model == "A" else {"nett"})
        invalid = ("ízwiz", "ᵘízwiz", "ᶜᶜízwiz", "ᶜᵘízwiz", "ᶜᶠízwiz", "ízwizᶜ")
        assert not any(look(models.model_bin_path(model, nonfinal=True), invalid).values())
        projected = set(fst.network.apply_up("īei", nonfinal))
        assert "ízwiz" in projected and "ᶜízwiz" not in projected
        assert "ízwiz" not in set(fst.network.apply_up("ēow", nonfinal))

    board = client.post("/new-board", json={
        "dataPath": "germanic-aligned-final.tsv", "transducer": "internal",
    })
    assert board.status_code == 200, board.data
    board = board.json
    word, syllable = "word-2326", "word-2326-0"
    column_id, = [k for k, v in board["columns"].items() if syllable in v["syllableIds"]]
    column = board["columns"][column_id]
    scope = {
        "boards": {"board-1": {"columnIds": [column_id]}}, "columns": {column_id: column},
        "syllables": {s: board["syllables"][s] for s in column["syllableIds"]},
        "words": {s.rpartition("-")[0]: board["words"][s.rpartition("-")[0]]
                  for s in column["syllableIds"]},
        "dataProfile": "germanic",
    }
    metadata = {"checkpoint": "SC098", "wordStress": "unstressed", "phonologicalFinality": "nonfinal"}
    scope["words"][word].update(inputContext=metadata, fstForm="īei")
    scope["syllables"][syllable].update(inputContext=metadata, fstForm="īei")
    languages = ["English", "Old_English"]
    payload = {"board": scope, "langsUnderStudy": languages,
               "oldTransducer": "internal", "newTransducer": "internal"}
    comparison = client.post("/compare-fst", json=payload)
    assert comparison.status_code == 200, comparison.data
    assert any("ízwiz" in candidates
               for chapter in comparison.json["chapters"].values() for part in chapter
               for row in part["rows"] for candidates in row["new_reconstructions"])
    refish = client.post("/refish-board", json={
        **scope, "fstDoculects": languages, "transducer": "internal",
    })
    assert refish.status_code == 200, refish.data
    assert refish.json["columns"][column_id]["syllableIds"] == column["syllableIds"]

    installed = models.MODEL_DIR
    with TemporaryDirectory() as directory, patch.object(models, "MODEL_DIR", Path(directory)):
        for filename in ("old_english_A.bin", "old_english_A.json", "english.bin"):
            (models.MODEL_DIR / filename).symlink_to(installed / filename)
        for bad in (None, "recipe_sha256", "bin_sha256"):
            if bad:
                name = "old_english_nonfinal_A"
                binary = models.MODEL_DIR / f"{name}.bin"
                if not binary.exists():
                    binary.symlink_to(installed / binary.name)
                receipt = installed / f"{name}.json"
                data = json.loads(receipt.read_text())
                data[bad] = "stale"
                (models.MODEL_DIR / receipt.name).write_text(json.dumps(data))
            assert set(models.model_bins("A", ["Old_English"])["Old_English"].apply_down(
                "ízwiz", weak_final)) == {"ēow"}
            response = client.post("/compare-fst", json=payload)
            assert response.status_code == 503 and "nonfinal" in response.json["message"], response.data

    if editor:
        errors = []
        networks = read_transducer({"newTransducer": edited}, "new", errors)
        assert not errors, errors
        fst = networks["Old_English"]
        assert set(fst.apply_down("ízwiz", nonfinal)) == {"īei"}
        assert "ízwiz" in fst.apply_up("īei", nonfinal)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--editor", action="store_true", help="also compile the opted-in B2 editor text once")
    check(parser.parse_args().editor)
    print("SC098 application controls passed")
