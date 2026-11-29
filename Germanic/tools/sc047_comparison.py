"""Read-only comparison of the active West Saxon model capture."""

import csv
import gzip
import io
import json

from oe_pipeline import parse_stages
from sc047_models import CURRENT_CAPTURE, DOCS, MODELS, verify_capture_inputs

MODEL_DIR = CURRENT_CAPTURE.parents[1]
ARMS = ("compatibility", *MODELS)
GATES = {"EnglishProtoInput", "SC047ProtoInput"}

# Executable aliases are for alignment only; outputs preserve both names.
ALIGN = {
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
    "FON": ("chronology consequence", "Earlier glide vocalization after oral loss; reuses FNU, not the nasal boundary."),
    "OEHeavySyllableNasalApocope": ("competing historical chronology", "A puts nasal loss before j-gemination, B2 after; compatibility places it later."),
    "FNG": ("chronology consequence", "Both active alternatives vocalize a stranded glide after nasal loss, including after singleton Vw, but retain j after ww; A applies this step before gemination, B2 after."),
    "PWGmcJGemination": ("competing historical chronology", "Same law; the nasal-loss and vocalization block crosses it."),
    "PWGmcEndinglessAw": ("chronology consequence", "FW also converts endingless aw exposed by early oral loss."),
    "PWGmcSyllabicJ": ("technical overlap", "Retained shared component; not evidence for a second historical vocalization."),
    "OEAwLongDiphthong": ("duplicate definition", "Separate live stage label; same relation as SC047NarrowAw after the SC034 restriction, still a bounded proxy."),
    "SC047FinalIi": ("shared historical treatment", "A/B2 fuse the specifically marked final stressed i.i sequence after w-loss; not general front-hiatus contraction."),
}
READER = DOCS / "sound_changes/registry/reader_manifest.tsv"
REGISTRY = DOCS / "sound_changes/registry/sc_registry.tsv"
PANEL = MODEL_DIR / "diagnostic-panel.tsv"


def load_capture():
    with gzip.open(CURRENT_CAPTURE, "rt", encoding="utf-8") as stream:
        capture = json.load(stream)
    verify_capture_inputs(capture)
    return capture


def active_rows(capture):
    rows = {
        "compatibility": capture["compatibility_active_corpus"],
        **{arm: capture["models"][arm]["active_corpus"] for arm in MODELS},
    }
    def key(row):
        return row["row_id"], row["concept"], row["fst_input"], row["counterpart"]

    expected = [key(row) for row in rows["compatibility"]]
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
    orders = {"compatibility": [s.foma_identifier for s in canonical],
              **{arm: capture["models"][arm]["order"] for arm in MODELS}}
    common = [[name for name in order if ALIGN.get(name, name) not in DIFFERENCES]
              for order in orders.values()]
    if any(order != common[0] for order in common[1:]):
        raise ValueError("Unclassified change in the relative order of shared stages")
    positions = {}
    for arm, stages in orders.items():
        for index, name in enumerate(stages, 1):
            per_arm = positions.setdefault(ALIGN.get(name, name), {})
            if arm in per_arm:
                raise ValueError(f"Repeated aligned stage in {arm}: {name}")
            per_arm[arm] = (index, name)
    registry = {}
    for row in read_tsv(REGISTRY):
        if row["lifecycle_status"] == "active":
            registry.setdefault(row["fst_identifier"], []).append(row)
    chapters = {row["fst_identifier"]: row["reader_file"] for row in read_tsv(READER)}
    for name, per_arm in positions.items():
        kind, reason = DIFFERENCES.get(name, ("shared sequence", ""))
        if kind == "shared sequence" and (
            set(per_arm) != set(ARMS) or any(actual != name for _, actual in per_arm.values())
        ):
            raise ValueError(f"Unclassified stage difference: {name}")
        entries = registry.get(name, [])
        yield (name, ";".join(row["sc_id"] for row in entries),
               ";".join(dict.fromkeys(row["canonical_change_id"] for row in entries)),
               chapters.get(name, ""),
               *(value for arm in ARMS for value in per_arm.get(arm, ("", ""))),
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
        MODEL_DIR / "current-stage-crosswalk.tsv": tsv(
            ("aligned_stage", "sc_ids", "canonical_change_ids", "reader_file",
             *(field for arm in ARMS for field in (f"{arm}_index", f"{arm}_stage")),
             "interpretation", "reason", "alternative_treatment"), stage_rows(capture)),
        MODEL_DIR / "current-selected-comparison.tsv": tsv(
            ("row_id", "concept", "fst_input", "counterpart", "three_arm_comparison", "A_B2_comparison",
             *(field for arm in ARMS for field in (f"{arm}_outputs", f"{arm}_trace"))),
            ((c["row_id"], c["concept"], c["fst_input"], c["counterpart"],
              path_class((c, a, b)), path_class((a, b)),
              *(dump(row[field]) for row in (c, a, b) for field in ("outputs", "trace")))
             for c, a, b in zip(*(rows[arm] for arm in ARMS), strict=True))),
        MODEL_DIR / "current-paradigm-comparison.tsv": tsv(
            ("lexeme", "cell", "input", "target", "evidence", "A_B2_comparison",
             "A_outputs", "A_trace", "B2_outputs", "B2_trace"),
            ((a["lexeme"], a["cell"], a["input"], a["target"], a["evidence"], path_class((a, b)),
              dump(a["outputs"]), dump(a["trace"]), dump(b["outputs"]), dump(b["trace"]))
             for a, b in paradigms)),
        MODEL_DIR / "current-diagnostic-panel.tsv": tsv(
            ("lexeme", "cell", "role", "input", "target", "A_outputs", "B2_outputs",
             "comparison", "interpretation"), panel_rows(paradigms)),
        MODEL_DIR / "current-vs-experimental-cells.tsv": tsv(
            ("model", "row_id", "concept", "experiment_cell", "experiment_input",
             "experiment_target", "experiment_outputs", "active_input", "active_target",
             "active_outputs"),
            experimental_cells(capture, rows)),
    }
