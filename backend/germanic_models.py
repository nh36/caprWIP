"""Select the published Old English networks without changing other doculects."""
from pathlib import Path
import hashlib
import json
import sys

from foma import FST
from oe_input_context import (
    CITATION_CONTEXT, ContextualLexicalFST, lexical_apply_down, lexical_apply_up, lexical_fst,
)

ROOT = Path(__file__).resolve().parent
MODEL_DIR = ROOT / "germanic-model-bins"
MODELS = ("A", "B2")
DEFAULT_MODEL = "A"


class UnknownModel(ValueError):
    pass


class ModelUnavailable(RuntimeError):
    pass


class PublishedGermanicFST:
    def __init__(self, network):
        self.network = network

    def apply_down(self, form, context=CITATION_CONTEXT):
        return lexical_apply_down(self.network, form, context)


def tool_path():
    tools = str(ROOT / "tools")
    if tools not in sys.path:
        sys.path.insert(0, tools)


def selected_inputs(rows):
    tool_path()
    from oe_pipeline import normalize_proto

    return {row["ID"]: normalize_proto(row.get("PROTOFORM", "")) for row in rows}


def board_apply_up(fst, ipa, context, selected=(None, None)):
    if isinstance(fst, PublishedGermanicFST):
        target, proto = selected
        # An unrestricted inverse can enumerate hundreds of thousands of forms per row.
        return (proto,) if target and proto and target in set(fst.apply_down(proto, context)) else ()
    return lexical_apply_up(fst, ipa, context)


def board_apply_down(fst, proto, context):
    if isinstance(fst, PublishedGermanicFST):
        return fst.apply_down(proto, context)
    return lexical_apply_down(fst, proto, context)


def model_name(value):
    if value is None:
        return DEFAULT_MODEL
    if value not in MODELS:
        raise UnknownModel("Germanic model must be A or B2")
    return value


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def model_bin_path(model, *, nonfinal=False):
    model = model_name(model)
    stem = "old_english_nonfinal" if nonfinal else "old_english"
    path = MODEL_DIR / f"{stem}_{model}.bin"
    try:
        receipt = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
        if not isinstance(receipt, dict):
            raise ValueError("Invalid binary receipt")
        if nonfinal:
            tool_path()
            from oe_nonfinal_application import recipe_digest, standalone_program
            current = receipt["recipe_sha256"] == recipe_digest(
                standalone_program(model, path.name))
        else:
            current = (receipt["fst_sha256"] == digest(ROOT / "fsts/germanic.txt")
                       and receipt["runner_sha256"] == digest(ROOT / "tools/sc047_models.py"))
        if not current or receipt["bin_sha256"] != digest(path):
            raise ValueError("Stale binary")
    except (OSError, ValueError, KeyError) as exc:
        raise ModelUnavailable(
            f"Model {model}{' nonfinal' if nonfinal else ''} binaries are missing or stale; run "
            "docker compose exec -T backend python3 tools/build_germanic_models.py"
            + (" --nonfinal" if nonfinal else "")
        ) from exc
    return path


class DispatchedContextFST(ContextualLexicalFST):
    def __init__(self, citation, load_nonfinal):
        super().__init__(citation)
        self.load_nonfinal = load_nonfinal
        self.nonfinal = None

    def network(self, context):
        if context.phonological_finality != "nonfinal":
            return super().network(context)
        if self.nonfinal is None:
            self.nonfinal = ContextualLexicalFST(self.load_nonfinal())
        return self.nonfinal.network(context)


def load_editor_fst(path, doculect):
    fst = FST.load(str(path))
    nonfinal = Path(path).with_name("old_english_nonfinal.bin")
    if doculect == "Old_English" and nonfinal.is_file():
        # The temporary editor directory is gone by the time lookup starts.
        extra = FST.load(str(nonfinal))
        return DispatchedContextFST(fst, lambda: extra)
    return lexical_fst(fst, doculect)


def model_bins(model, doculects):
    model = model_name(model)
    names = {"Old_English": "old_english", "English": "english",
             "German": "german", "Dutch": "dutch"}
    results = {}
    for doculect in doculects:
        if doculect not in names:
            continue
        path = MODEL_DIR / (names[doculect] + ".bin")
        if doculect == "Old_English":
            path = model_bin_path(model)
        if path.is_file():
            fst = FST.load(str(path))
            if doculect == "Old_English":
                fst = DispatchedContextFST(
                    fst, lambda: FST.load(str(model_bin_path(model, nonfinal=True))))
            results[doculect] = PublishedGermanicFST(fst)
    return results
