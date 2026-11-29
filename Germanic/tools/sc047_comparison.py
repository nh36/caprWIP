"""Read-only comparison of the active West Saxon model capture."""

import csv
import gzip
import io
import json
from collections import Counter

from oe_pipeline import parse_stages
from sc047_models import CURRENT_CAPTURE, DOCS, MODELS, model_orders, verify_capture_inputs

MODEL_DIR = CURRENT_CAPTURE.parents[1]
GATES = {"SC047ProtoInput"}
B2_TRACE_NOTE = ("Model B2 takes a different path for this input. "
                 "See the alternative derivation in the combined book's Model B2 appendix.")

# Historical identities in the registry predate the active executable labels.
REGISTRY_IDENT = {
    "SC047ProtoInput": "EnglishProtoInput",
    "SC047NarrowAw": "OEAwLongDiphthong",
    "FW": "PWGmcEndinglessAw",
}
DIFFERENCES = {
    "EnglishProtoInput": ("technical", "Alternate models additionally admit otherwise rejected final ōi/ōmiz cells."),
    "SC047FinalOi": ("shared historical treatment", "A/B2 contract final ōi before the general final-vowel sequence; the input gate itself does not contract it."),
    "PNWGmcULowering": ("chronology consequence", "Moved forward to retain full conditioning vowels when the two losses advance."),
    "PNWGmcMonosyllabicFinalRLengthening": ("chronology consequence", "Moved with the early sequence to retain the there/where contrast with door."),
    "PNWGmcFinalLongORaising": ("chronology consequence", "In the early sequence, restored before final z-loss; not a new raising law."),
    "EAFFinalZDeletion": ("chronology consequence", "Moved with the early sequence; retains the same definition."),
    "PWGmcFinalBareALoss": ("shared historical chronology", "A/B2 put oral short-a loss before j-gemination."),
    "FON": ("shared chronology consequence", "Glide vocalization after oral loss, using the relation formerly called FNU."),
    "OEHeavySyllableNasalApocope": ("competing historical chronology", "A puts nasal loss before j-gemination, B2 after."),
    "FNG": ("chronology consequence", "Both active alternatives vocalize a stranded glide after nasal loss, including after singleton Vw, but retain j after ww; A applies this step before gemination, B2 after."),
    "PWGmcJGemination": ("competing historical chronology", "Same law; the nasal-loss and vocalization block crosses it."),
    "PWGmcEndinglessAw": ("chronology consequence", "FW also converts endingless aw exposed by early oral loss."),
    "PWGmcSyllabicJ": ("technical overlap", "Retained shared component; not evidence for a second historical vocalization."),
    "OEAwLongDiphthong": ("shared proxy", "SC047NarrowAw retains its trace label but aliases OEAwLongDiphthong, the bounded SC034 proxy."),
    "SC047FinalIi": ("shared historical treatment", "A/B2 fuse the specifically marked final stressed i.i sequence after w-loss; not general front-hiatus contraction."),
}
READER = DOCS / "sound_changes/registry/reader_manifest.tsv"
REGISTRY = DOCS / "sound_changes/registry/sc_registry.tsv"
PANEL = MODEL_DIR / "diagnostic-panel.tsv"
OUTPUTS = tuple(MODEL_DIR / name for name in (
    "current-stage-crosswalk.tsv", "current-selected-comparison.tsv",
    "current-paradigm-comparison.tsv", "current-diagnostic-panel.tsv",
    "current-vs-experimental-cells.tsv",
))


def load_capture():
    with gzip.open(CURRENT_CAPTURE, "rt", encoding="utf-8") as stream:
        capture = json.load(stream)
    verify_capture_inputs(capture)
    return capture


def active_rows(capture):
    rows = {arm: capture["models"][arm]["active_corpus"] for arm in MODELS}
    def key(row):
        return row["row_id"], row["concept"], row["fst_input"], row["counterpart"]

    expected = [key(row) for row in rows["A"]]
    if len({row[0] for row in expected}) != len(expected) or any(
        [key(row) for row in rows[arm]] != expected for arm in MODELS
    ):
        raise ValueError("Current arms do not compare the same selected cells")
    return rows


def scores(capture):
    return {arm: (sum(row["counterpart"] in row["outputs"] for row in rows), len(rows))
            for arm, rows in active_rows(capture).items()}


def path_class(rows):
    if any(row["outputs"] != rows[0]["outputs"] for row in rows[1:]):
        return "different outputs"
    paths = [[step for step in row["trace"] if step[0] not in GATES] for row in rows]
    if any(path != paths[0] for path in paths[1:]):
        return "same outputs, different changed-stage traces"
    return "same outputs and changed-stage traces"


def tsv(header, rows):
    out = io.StringIO(newline="")
    writer = csv.writer(out, delimiter="\t", lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return out.getvalue()


def read_tsv(path):
    return csv.DictReader((line for line in path.read_text(encoding="utf-8").splitlines()
                           if line and not line.startswith("#")), delimiter="\t")


def stage_rows(capture):
    canonical = parse_stages()
    if any(stage.kind != "named" for stage in canonical):
        raise ValueError("The model crosswalk must account for inline executable stages")
    orders = model_orders([s.foma_identifier for s in canonical])
    if any(capture["models"][arm]["order"] != order for arm, order in orders.items()):
        raise ValueError("Captured model order differs from shared composition")
    firings = {arm: Counter(stage for row in rows for stage, _ in row["trace"])
               for arm, rows in active_rows(capture).items()}
    positions = {}
    for arm, stages in orders.items():
        for index, name in enumerate(stages, 1):
            per_arm = positions.setdefault(name, {})
            if arm in per_arm:
                raise ValueError(f"Repeated aligned stage in {arm}: {name}")
            per_arm[arm] = (index, name)
    registry = {}
    for row in read_tsv(REGISTRY):
        if row["lifecycle_status"] == "active":
            registry.setdefault(row["fst_identifier"], []).append(row)
    chapters = {row["fst_identifier"]: row["reader_file"] for row in read_tsv(READER)}
    for name, per_arm in positions.items():
        historical_name = REGISTRY_IDENT.get(name, name)
        kind, reason = DIFFERENCES.get(historical_name, ("shared sequence", ""))
        entries = registry.get(name, registry.get(historical_name, []))
        yield (name, ";".join(row["sc_id"] for row in entries),
               ";".join(dict.fromkeys(row["canonical_change_id"] for row in entries)),
               chapters.get(name, chapters.get(historical_name, "")),
               *(value for arm in MODELS for value in per_arm[arm]),
               *(firings[arm][name] for arm in MODELS),
               kind, reason,
               "../../assembly/sc047_preview/appendix.md#active-model-outputs" if reason else "")


def paradigm_pairs(capture):
    a, b = (capture["models"][arm]["paradigms"] for arm in MODELS)
    for left, right in zip(a, b, strict=True):
        if any(left[key] != right[key] for key in ("lexeme", "cell", "input", "target", "evidence")):
            raise ValueError("Models compare different paradigm cells")
        yield left, right


def dump(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def panel_rows(paradigms):
    probes = {(a["lexeme"], a["cell"]): (a, b) for a, b in paradigms}
    for row in read_tsv(PANEL):
        a, b = probes.pop((row["lexeme"], row["cell"]))
        comparison = path_class((a, b))
        if row["role"] == "discriminator" and comparison != "different outputs":
            raise ValueError(f"Panel discriminator no longer separates the models: {row}")
        yield (row["lexeme"], row["cell"], row["role"], a["input"], a["target"],
               dump(a["outputs"]), dump(b["outputs"]), comparison, row["interpretation"])


def experimental_cells(capture, rows):
    for arm in MODELS:
        by_id = {row["row_id"]: row for row in rows[arm]}
        for row in capture["models"][arm]["corpus"]:
            if not row["selected_cell"]:
                continue
            current = by_id[row["row_id"]]
            yield (arm, row["row_id"], row["concept"], row["selected_cell"],
                   row["selected_input"], row["selected_target"], dump(row["selected_outputs"]),
                   current["fst_input"], current["counterpart"], dump(current["outputs"]))


def render():
    capture = load_capture()
    rows = active_rows(capture)
    paradigms = list(paradigm_pairs(capture))
    return {
        OUTPUTS[0]: tsv(
            ("aligned_stage", "sc_ids", "canonical_change_ids", "reader_file",
             *(field for arm in MODELS for field in (f"{arm}_index", f"{arm}_stage")),
             *(f"{arm}_selected_firings" for arm in MODELS),
             "interpretation", "reason", "alternative_treatment"), stage_rows(capture)),
        OUTPUTS[1]: tsv(
            ("row_id", "concept", "fst_input", "counterpart", "A_B2_comparison",
             *(field for arm in MODELS for field in (f"{arm}_outputs", f"{arm}_trace"))),
            ((a["row_id"], a["concept"], a["fst_input"], a["counterpart"], path_class((a, b)),
              *(dump(row[field]) for row in (a, b) for field in ("outputs", "trace")))
             for a, b in zip(*(rows[arm] for arm in MODELS), strict=True))),
        OUTPUTS[2]: tsv(
            ("lexeme", "cell", "input", "target", "evidence", "A_B2_comparison",
             "A_outputs", "A_trace", "B2_outputs", "B2_trace"),
            ((a["lexeme"], a["cell"], a["input"], a["target"], a["evidence"], path_class((a, b)),
              dump(a["outputs"]), dump(a["trace"]), dump(b["outputs"]), dump(b["trace"]))
             for a, b in paradigms)),
        OUTPUTS[3]: tsv(
            ("lexeme", "cell", "role", "input", "target", "A_outputs", "B2_outputs",
             "comparison", "interpretation"), panel_rows(paradigms)),
        OUTPUTS[4]: tsv(
            ("model", "row_id", "concept", "experiment_cell", "experiment_input",
             "experiment_target", "experiment_outputs", "active_input", "active_target",
             "active_outputs"),
            experimental_cells(capture, rows)),
    }
