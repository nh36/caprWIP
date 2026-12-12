#!/usr/bin/env python3
from __future__ import annotations

import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[2]
sys.path.insert(0, str(REPO_ROOT / "Germanic" / "tools"))
from index_verborum_emission import build_emission_table, load_model_entry_headings, load_print_main
from executable_facts import define_facts
from generate_registry_views import printed_foma_definitions
from sc047_comparison import B2_TRACE_NOTE, active_rows, load_capture, panel_rows, paradigm_pairs, scores
INTRO_PATH = SCRIPT_DIR / "capr_book_intro_alpha_01.md"
CHRONOLOGY_PATH = REPO_ROOT / "Germanic/docs/sound_changes/reader_facing/reader_facing_local_section_20.md"
LEXICAL_PATH = SCRIPT_DIR / "lexical_volume_alpha_01.md"
MODEL_APPENDIX_PATH = SCRIPT_DIR / "sc047_preview" / "appendix.md"
PRINT_MAIN_PATH = REPO_ROOT / "Germanic/docs/book/index_verborum_print_main.tsv"
LANGUAGE_REGISTRY_PATH = REPO_ROOT / "Germanic/docs/book/index_verborum_languages.tsv"
MANIFEST_PATH = SCRIPT_DIR / "manifest_all_by_class.tsv"
OUTPUT_PATH = SCRIPT_DIR / "capr_book_draft_alpha_01.md"
NESTED_RECON_IV_RE = re.compile(r"\[\[(?P<form>[^\]]+)\]\{\.recon\}(?P<tail>.*?)\]\{(?P<attrs>[^}]*)\}")
EXPLICIT_TAG_RE = re.compile(r"\[(?P<content>[^\]]+)\]\{(?P<attrs>[^}]*)\}")


def has_tag_class(raw_attrs: str, cls: str) -> bool:
    return re.search(rf"(^|\s)\.{re.escape(cls)}(?=\s|$)", raw_attrs) is not None


def load_language_order() -> list[str]:
    with LANGUAGE_REGISTRY_PATH.open(encoding="utf-8") as handle:
        return [row["code"] for row in csv.DictReader(handle, delimiter="\t") if (row.get("active") or "").strip() == "1"]


LANGUAGE_ORDER = load_language_order()

def oe_target_display(counterpart: str, derivation_class: str) -> str:
    return f"*{counterpart}" if derivation_class == "reconstructed_oe" else counterpart


def heading_ref(lexical_item: str, counterpart: str, derivation_class: str = "") -> str:
    return f"{lexical_item} — OE {oe_target_display(counterpart, derivation_class)}"


def load_production_rows() -> tuple[dict[str, list[str]], dict[str, dict[int, list[str]]], list[str]]:
    commands_by_heading_ref: dict[str, list[str]] = defaultdict(list)
    commands_by_line_ref: dict[str, dict[int, list[str]]] = defaultdict(lambda: defaultdict(list))
    main_rows = load_print_main()
    target_headings = load_model_entry_headings()
    printed_headings = {
        target: (REPO_ROOT / source).read_text(encoding="utf-8").splitlines()[0].removeprefix("# ")
        for source, target in target_headings.items()
    }
    emission_rows = build_emission_table(main_rows, target_headings)
    seen_emission_ids: set[str] = set()
    for row in emission_rows:
        if row.get("in_book") != "1":
            continue
        emission_id = row.get("emission_id", "")
        if emission_id in seen_emission_ids:
            continue
        seen_emission_ids.add(emission_id)
        path = row.get("emission_path", "")
        if path == "explicit_tag":
            continue
        cmd = row.get("index_command", "")
        site = row.get("site", "")
        if path == "heading_injection":
            heading = printed_headings.get(site, site)
            if cmd not in commands_by_heading_ref[heading]:
                commands_by_heading_ref[heading].append(cmd)
        elif path == "line_injection":
            if ".md:" not in site:
                continue
            path_part, line_part = site.rsplit(":", 1)
            if not line_part.isdigit():
                continue
            line_no = int(line_part)
            if cmd not in commands_by_line_ref[path_part][line_no]:
                commands_by_line_ref[path_part][line_no].append(cmd)
    return commands_by_heading_ref, commands_by_line_ref, []


def annotate_explicit_tags_in_line(line: str, rel_path: str, line_no: int) -> str:
    source_ref = f'{rel_path}:{line_no}'
    span_counter = [0]  # mutable for closure; counts ALL .iv/.pred spans on this line

    def _make_attrs_with_provenance(existing_attrs: str) -> str | None:
        """Return augmented attrs string or None if span already has source_ref."""
        if re.search(r'(^|\s)source_ref=', existing_attrs):
            return None  # already annotated by upstream (model-entry builder)
        span_counter[0] += 1
        occ_id = f'{source_ref}:{span_counter[0]}'
        body = existing_attrs.strip()
        new_attrs = f'source_ref="{source_ref}" occ_id="{occ_id}"'
        return f'{body} {new_attrs}' if body else new_attrs

    def repl_nested(match: re.Match[str]) -> str:
        attrs = match.group("attrs")
        if not (has_tag_class(attrs, "iv") or has_tag_class(attrs, "pred")):
            return match.group(0)
        new_attrs = _make_attrs_with_provenance(attrs)
        if new_attrs is None:
            return match.group(0)
        return f"[[{match.group('form')}]{{.recon}}{match.group('tail')}]{{{new_attrs}}}"

    def repl(match: re.Match[str]) -> str:
        attrs = match.group("attrs")
        if not (has_tag_class(attrs, "iv") or has_tag_class(attrs, "pred")):
            return match.group(0)
        new_attrs = _make_attrs_with_provenance(attrs)
        if new_attrs is None:
            return match.group(0)
        return f"[{match.group('content')}]{{{new_attrs}}}"

    line = NESTED_RECON_IV_RE.sub(repl_nested, line)
    return EXPLICIT_TAG_RE.sub(repl, line)


def annotate_explicit_tags_with_source_ref(path: Path, text: str) -> str:
    rel = path.relative_to(REPO_ROOT).as_posix()
    return "\n".join(
        annotate_explicit_tags_in_line(line, rel, line_no)
        for line_no, line in enumerate(text.splitlines(), start=1)
    )


def inject_line_commands(path: Path, line_commands: dict[str, dict[int, list[str]]]) -> str:
    rel = path.relative_to(REPO_ROOT).as_posix()
    commands = line_commands.get(rel, {})
    lines = path.read_text(encoding="utf-8").splitlines()
    out: list[str] = []
    for idx, line in enumerate(lines, start=1):
        out.append(annotate_explicit_tags_in_line(line, rel, idx))
        if idx in commands:
            out.extend(commands[idx])
    return "\n".join(out).rstrip()


def strip_title_block(text: str) -> str:
    lines = text.rstrip().splitlines()
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
        while lines and not lines[0].strip():
            lines = lines[1:]
    return "\n".join(lines).rstrip()


def strip_references(text: str) -> str:
    marker = "\n# References\n"
    return text.split(marker, 1)[0].rstrip() if marker in text else text.rstrip()


def strip_lexical_terminal_references(text: str) -> str:
    """Remove trailing \clearpage + ## References that terminates the standalone lexical volume."""
    text = re.sub(r'\s*\\clearpage\s*\n\s*## References.*$', '', text, flags=re.DOTALL)
    return text


_HIST_CHAPTER_RE = re.compile(r"^# Chapter \d+\. (.+)$")


def transform_chronology(text: str) -> str:
    """Emit the reader-facing chronology at correct heading levels for the book.

    The preamble before the first historical chapter (Scope and orientation,
    Numbering note) becomes an unnumbered chapter so it consumes no chapter
    number.  Its sections become unnumbered sections.

    Each ``# Chapter N. TITLE`` heading in the source becomes a real numbered
    book chapter at ``#`` level (``# TITLE``, dropping the ``Chapter N.`` prefix).

    The reader builder already nests entry titles at ``##`` and their rule
    subsections at ``###``. Preserve that hierarchy, including chapter-intro
    sections, rather than interpreting source-file boundaries a second time.
    """
    out: list[str] = []
    preamble: list[str] = []
    seen_chapter = False

    for line in strip_title_block(strip_references(text)).splitlines():
        m = _HIST_CHAPTER_RE.match(line)
        if m:
            # Historical chapter heading
            if not seen_chapter and preamble:
                # Emit accumulated preamble as an unnumbered chapter so it
                # sits visibly between the \part heading and the first historical chapter
                # without consuming a chapter counter number.
                out.append("# Sound-change overview {.unnumbered}")
                for p in preamble:
                    if p.startswith("## ") and not p.rstrip().endswith("{.unnumbered}"):
                        out.append(p.rstrip() + " {.unnumbered}")
                    else:
                        out.append(p)
                preamble = []
                out.append("")
            seen_chapter = True
            out.append("# " + m.group(1))
        elif not seen_chapter:
            # Still accumulating preamble
            preamble.append(line)
        else:
            out.append(line)

    return "\n".join(out).rstrip()


_PART_HEADING_RE = re.compile(r"^## Part [IVX]+\.\s+(.+)$")


def model_traces_by_heading(capture) -> dict[str, list[str]]:
    rows = {model: {row["row_id"]: row for row in values}
            for model, values in active_rows(capture).items()}
    headings = {}
    with MANIFEST_PATH.open(encoding="utf-8") as stream:
        for entry in csv.DictReader(stream, delimiter="\t"):
            source = entry["model_entry_path"]
            ref = ((REPO_ROOT / source).read_text(encoding="utf-8").splitlines()[0].removeprefix("# ")
                   if source else heading_ref(entry["lexical_item"], entry["counterpart"],
                                              entry["derivation_class"]))
            row_id = entry["row_id"]
            a, b2 = rows["A"][row_id], rows["B2"][row_id]
            changes = [a["proto_norm"]]
            for _, outputs in a["trace"]:
                form = " / ".join(output.replace("*", "") for output in outputs) or "∅"
                if form != changes[-1]:
                    changes.append(form)
            lines = ["Model A: " + " → ".join(f"`{form}`" for form in changes), ""]
            if a["trace"] != b2["trace"]:
                lines.extend(("For the alternative derivation, see [Model B2](#sc047-b2-selected).", ""))
            if ref in headings:
                raise ValueError(f"Ambiguous model trace heading: {ref}")
            headings[ref] = lines
    return headings


def transform_lexical(text: str, commands_by_ref: dict[str, list[str]],
                      model_traces: dict[str, list[str]]) -> str:
    """Emit lexical material at correct heading levels for the book.

    Front matter (Introduction, Data and sources, Transducer and derivation
    method, Derivation classes) becomes an unnumbered ``# Word-by-word
    derivations {.unnumbered}`` chapter so it consumes no chapter number,
    analogous to the Part I Sound-change overview.

    Each ``## Part N. TITLE`` heading becomes a real book chapter (``# TITLE``).
    Lexical entries (``### word — OE form``) become sections (``## word — OE form``).
    Entry subsections (``#### Derivation trace`` etc.) become subsections (``###``).
    """
    out: list[str] = []
    preamble: list[str] = []
    seen_part = False
    ref = ""
    skip_source_trace = False

    lines = strip_title_block(text).splitlines()
    if lines and lines[0].startswith("_Alpha 01"):
        lines = lines[1:]
        while lines and not lines[0].strip():
            lines = lines[1:]

    for line in lines:
        if line == B2_TRACE_NOTE:
            continue
        if skip_source_trace:
            if not line.startswith(("#### ", "### ", "## ")):
                continue
            skip_source_trace = False
        m_part = _PART_HEADING_RE.match(line)
        if m_part:
            if not seen_part and preamble:
                # Emit front matter as unnumbered chapter with unnumbered sections
                out.append("# Word-by-word derivations {.unnumbered}")
                for p in preamble:
                    if p.startswith("Four objects must be distinguished in every derivation:"):
                        p = ("The citation reconstruction, selected input, predicted outcome and Old English "
                             "target can differ. Model A supplies the ordinary derivations; entries with "
                             "a different path in B2 point to the appendix. The catalogue retains the "
                             "shared editorial arrangement, not separate model scores.")
                    if p.startswith("## ") and not p.rstrip().endswith("{.unnumbered}"):
                        out.append(p.rstrip() + " {.unnumbered}")
                    else:
                        out.append(p)
                preamble = []
                out.append("")
            seen_part = True
            out.append("# " + m_part.group(1))
        elif not seen_part:
            preamble.append(line)
        elif line.startswith("### "):
            # Lexical entry heading: demote to ## (section within derivation-class chapter)
            entry_text = line[3:]  # keep the leading space from "### "
            out.append("##" + entry_text)
            # Inject index commands after each entry heading
            ref = line[4:].strip()
            if " — OE _" in ref and ref.endswith("_"):
                lexical_item, target = ref.split(" — OE ", 1)
                cleaned_target = target[1:-1].replace('\\*', '*')
                ref = f"{lexical_item} — OE {cleaned_target}"
            commands = commands_by_ref.get(ref, [])
            if commands:
                out.append("")
                out.extend(commands)
        elif line == "#### Derivation trace":
            if ref not in model_traces:
                raise ValueError(f"No active model trace for {ref}")
            out.extend(("### Derivation trace", "", *model_traces[ref]))
            skip_source_trace = True
        elif line.startswith("#### "):
            # Entry subsection (Derivation trace, Reconstruction...) → ###
            out.append("###" + line[4:])
        elif line.startswith("##### "):
            out.append("####" + line[5:])
        else:
            out.append(line)

    return "\n".join(out).rstrip()


def b2_selected_derivations(capture) -> str:
    rows = active_rows(capture)
    lines = []
    for a, b2 in zip(rows["A"], rows["B2"], strict=True):
        if a["trace"] == b2["trace"]:
            continue
        lines.extend((f"### {b2['concept'].capitalize()}", "",
                      f"Selected input: `{b2['proto_norm']}`. "
                      f"A predicts `{' / '.join(a['outputs'])}`; "
                      f"B2 predicts `{' / '.join(b2['outputs'])}`.", "",
                      " → ".join(f"`{' / '.join(out)}` ({stage})" for stage, out in b2["trace"]),
                      ""))
    return "\n".join(lines)


def current_order_diagnostics(capture) -> str:
    rows = active_rows(capture)
    lines = ["| Executable stage | A selected firings | B2 selected firings |", "|---|---:|---:|"]
    stage_counts = {model: Counter(stage for row in values for stage, _ in row["trace"])
                    for model, values in rows.items()}
    for stage in ("PWGmcJGemination", "OEHeavySyllableNasalApocope", "FNG"):
        lines.append(f"| `{stage}` | {stage_counts['A'][stage]} | {stage_counts['B2'][stage]} |")
    lines.extend(("", "| Unscored comparison | Cell | Common input | A | B2 |",
                  "|---|---|---|---|---|"))
    for lexeme, cell, role, form, _, a, b, _, _ in panel_rows(paradigm_pairs(capture)):
        if role == "discriminator":
            lines.append(f"| {lexeme} | {cell} | `{form}` | `{a}` | `{b}` |")
    return "\n".join(lines)


def build_book_markdown() -> str:
    capture = load_capture()
    totals = scores(capture)
    summary = ", ".join(f"{label} {matched}/{total}"
                        for label, (matched, total) in totals.items())
    commands_by_ref, line_commands, nonempty_languages = load_production_rows()
    intro = inject_line_commands(INTRO_PATH, line_commands)
    chronology = transform_chronology(inject_line_commands(CHRONOLOGY_PATH, line_commands))
    lexical_text = annotate_explicit_tags_with_source_ref(LEXICAL_PATH, LEXICAL_PATH.read_text(encoding="utf-8"))
    lexical = transform_lexical(
        strip_lexical_terminal_references(lexical_text),
        commands_by_ref,
        model_traces_by_heading(capture),
    )
    index_parts = [r"\printindex[iv]"]
    parts = [
        r"\mainmatter",
        intro,
        r"\part{Sound changes, formalization, and relative chronology}",
        chronology,
        r"\part{Lexical derivations}",
        lexical,
        MODEL_APPENDIX_PATH.read_text(encoding="utf-8").strip().replace(
            "<!-- active-model-totals -->", f"Current selected matches: {summary}.").replace(
            "<!-- b2-selected-derivations -->", b2_selected_derivations(capture)).replace(
            "<!-- current-order-diagnostics -->", current_order_diagnostics(capture)),
        r"\backmatter",
        "# References",
        "",
        "::: {#refs}",
        ":::",
        "",
        r"\part*{Index verborum}",
        r"\addcontentsline{toc}{part}{Index verborum}",
        *index_parts,
    ]
    manuscript = "\n\n".join(parts) + "\n"
    printed_foma_definitions(manuscript, define_facts())
    return manuscript


def main() -> None:
    OUTPUT_PATH.write_text(build_book_markdown(), encoding="utf-8")
    print(f"Generated {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
