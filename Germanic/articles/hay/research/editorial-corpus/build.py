#!/usr/bin/env python3
"""Compile source-free editorial representations from local text witnesses."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import statistics
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
ANNOTATIONS = ("pilot", "philology", "comparison", "phonology", "hay", "hay-r3")
SLUG = re.compile(r"[a-z][a-z0-9-]*\Z")
PRINTED_PAGE = re.compile(r"^\s*===\s*(?:printed\s+)?page\s+(\d+)\b", re.I)
NOISE = re.compile(
    r"^\s*(?:Downloaded from |Download Date\s*\||"
    r"All use subject to JSTOR|via University of Gothenburg\s*$|"
    r"https://www\.cambridge\.org/core/terms\b)"
)
DISPLAY = re.compile(r"^\s*(?:\|\s*|(?:Table|Figure|Fig\.)\s+\d+\b.*(?:[:.]|$)|"
                     r"\(\d+[a-z]?\)\s+(?:\*|/|\[)|[-•−]\s+)", re.I)
MD_HEADING = re.compile(r"^#{1,6} ")
NOTE = re.compile(r"^\[\^[^\]]+\]:")
VALID_KINDS = {"claim", "evidence", "objection", "limit"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def input_text(record):
    if record.get("commit"):
        return subprocess.check_output(
            ["git", "show", f"{record['commit']}:{record['witness']}"], cwd=ROOT
        )
    path = (ROOT / record["witness"]).resolve()
    require(path.is_relative_to(ROOT / "docs/references"), f"outside library: {path}")
    return path.read_bytes()


def median(values):
    return statistics.median(values) if values else None


def token_count(text):
    return len(re.findall(r"\S+", text))


def clean(text, markdown):
    if not markdown:
        return text
    text = re.sub(r"\[[^\]\n]*?@[A-Za-z][^\]\n]*\]", "", text)
    text = re.sub(r"\[\^[^\]]+\]", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return re.sub(r"\\(?:emph|textit|textbf)\{([^{}]+)\}", r"\1", text)


def interpret(record, raw):
    key = record["id"]
    require(bool(SLUG.fullmatch(key)), f"bad ID: {key}")
    markdown = record["witness"].endswith(".md")
    lines = raw.decode("utf-8-sig").replace("\r\n", "\n").split("\n")
    first, last = record["body"]
    require(1 <= first <= last <= len(lines), f"{key}: invalid main range")
    sections = []
    paratext = []
    section_ids = set()
    active_ids = set()
    previous_start = 0
    for slug, parent, start, label, function in record["sections"]:
        require(bool(SLUG.fullmatch(slug)) and slug not in section_ids
                and (parent is None or parent in section_ids)
                and previous_start < start <= len(lines),
                f"{key}: invalid section {slug} at {start}")
        previous_start = start
        section_ids.add(slug)
        if not first <= start <= last:
            paratext.append(dict(id=slug, start=start, label=label, function=function))
            continue
        if parent not in active_ids:
            parent = None
        sections.append(dict(id=slug, parent=parent, start=start, label=label,
                             function=function, body_tokens=0, blocks=0,
                             heading_type=("inline" if "[inline]" in label else
                                           "analytical" if "[unheaded]" in label else "heading")))
        active_ids.add(slug)
    require(bool(sections) and sections[0]["start"] == first, f"{key}: unassigned opening")
    excluded = set()
    for a, b, reason in record.get("exclusions", []):
        require(1 <= a <= b <= len(lines) and reason, f"{key}: invalid exclusion {a}:{b}")
        excluded.update(range(a, b + 1))
    page = None
    pages = {}
    page_starts = record.get("page_starts", [])
    overrides = dict(page_starts)
    require(len(overrides) == len(page_starts)
            and all(1 <= n <= len(lines) and p > 0 for n, p in page_starts),
            f"{key}: invalid folio overrides")
    for i, line in enumerate(lines, 1):
        match = PRINTED_PAGE.match(line)
        if match:
            page = int(match[1])
        elif re.fullmatch(r"\f\d{1,4}\s*", line):
            page = int(line[1:])
        page = overrides.get(i, page)
        if page is not None:
            pages[i] = page

    def locator(a, b):
        require(1 <= a <= b <= len(lines), f"{key}: invalid locator {a}:{b}")
        result = {"lines": [a, b]}
        if a in pages and b in pages:
            result["printed_pages"] = [pages[a], pages[b]]
        return result

    readings = []
    for a, b, tag, note in record["readings"]:
        qualifier = re.sub(r"[^a-z0-9]+", "-", tag.lower()).strip("-")
        readings.append(dict(id=f"r{a:04d}-{b:04d}-{qualifier}", locator=locator(a, b),
                             tag=tag, judgment=note))
    require(len({r["id"] for r in readings}) == len(readings), f"{key}: duplicate reading ID")
    args = []
    for slug, a, b, kind, note, prerequisites in record["arguments"]:
        require(bool(SLUG.fullmatch(slug)) and kind in VALID_KINDS,
                f"{key}: invalid argument {slug}")
        args.append(dict(id=slug, locator=locator(a, b), kind=kind, interpretation=note,
                         prerequisites=prerequisites))
    by_id = {node["id"]: node for node in args}
    require(len(args) == len(by_id), f"{key}: duplicate argument ID")

    def visit(slug, trail):
        require(slug in by_id and slug not in trail, f"{key}: invalid dependency {slug}")
        for prerequisite in by_id[slug]["prerequisites"]:
            visit(prerequisite, trail | {slug})

    for slug in by_id:
        visit(slug, set())

    starts = {section["start"]: section for section in sections}
    splits = set(record.get("paragraph_starts", []))
    joins = set(record.get("paragraph_joins", []))
    require(not splits & joins and all(first <= n <= last for n in splits | joins),
            f"{key}: invalid paragraph overrides")
    blocks = []
    current = []
    section = sections[0]
    owner = None
    ignored = Counter()

    def finish():
        if not current:
            return
        a, b = current[0][0], current[-1][0]
        text = "\n".join(line for _, line in current)
        kind = ("note" if markdown and NOTE.match(text) else
                "display" if DISPLAY.match(text) or text.lstrip().startswith(": ") else
                "prose")
        linked = [r for r in readings if r["locator"]["lines"][0] <= b
                  and r["locator"]["lines"][1] >= a]
        block = dict(id=f"p{a:04d}", locator=locator(a, b), section=section["id"],
                     kind=kind, words_proxy=token_count(clean(text, markdown)),
                     boundary=("manual start" if a in splits else
                               "Markdown block" if markdown else "layout candidate"),
                     preceding=blocks[-1]["id"] if blocks else None,
                     following=None,
                     reading_ids=[r["id"] for r in linked],
                     close_reading_tags=sorted({r["tag"] for r in linked}),
                     section_function=section["function"])
        if owner:
            block["ledger_unit"] = owner
        if blocks:
            blocks[-1]["following"] = block["id"]
        blocks.append(block)
        if kind != "note":
            section["body_tokens"] += block["words_proxy"]
            section["blocks"] += 1
        current.clear()

    gap = False
    for n in range(first, last + 1):
        line = lines[n - 1].replace("\f", "")
        if n in starts:
            finish()
            section = starts[n]
            owner = None
            gap = False
            if section["heading_type"] == "heading":
                ignored["heading"] += 1
                continue
        if n in excluded or PRINTED_PAGE.match(line) or NOISE.match(line) or (
            not markdown and re.fullmatch(r"\s*\d{1,4}\s*", line)
        ):
            ignored["layout_or_manual_exclusion"] += bool(line.strip())
            continue
        anchor = re.fullmatch(r"<!-- (P-[a-z0-9-]+) -->", line)
        if markdown and (anchor or MD_HEADING.match(line)):
            finish()
            owner = anchor[1] if anchor else None
            continue
        if not line.strip():
            gap = True
            continue
        if current:
            prior = current[-1][1]
            indent = len(line) - len(line.lstrip())
            prior_indent = len(prior) - len(prior.lstrip())
            # A first-line indent after a sentence is useful on some layout
            # witnesses, but is not a reliable substitute for page collation.
            indented_start = (not markdown and 2 <= indent - prior_indent <= 7
                              and bool(re.search(r'[.!?][”’")\]]?\s*$', prior))
                              and bool(re.match(r"\s*[A-ZÀ-Þ]", line)))
            if n in splits or (n not in joins and (gap or indented_start)):
                finish()
        current.append((n, line))
        gap = False
    finish()

    for i, section in enumerate(sections):
        section["end"] = sections[i+1]["start"] - 1 if i + 1 < len(sections) else last
        section["own_range"] = locator(section["start"], section["end"])
    section_by_id = {s["id"]: s for s in sections}
    for s in reversed(sections):
        s.setdefault("subtree_tokens", s["body_tokens"])
        s.setdefault("subtree_end", s["end"])
        if s["parent"]:
            parent = section_by_id[s["parent"]]
            parent["subtree_tokens"] = parent.get("subtree_tokens", parent["body_tokens"]) + s["subtree_tokens"]
            parent["subtree_end"] = max(parent.get("subtree_end", parent["end"]), s["subtree_end"])
    for s in sections:
        s["subtree_range"] = locator(s["start"], s["subtree_end"])
        s["empty_parent_proxy"] = (s["body_tokens"] == 0 and s["subtree_end"] != s["end"])
    for slug, pdf_page in record.get("pdf_heading_pages", {}).items():
        require(slug in section_by_id and pdf_page > 0, f"{key}: invalid PDF heading page")
        section_by_id[slug]["pdf_heading_page"] = pdf_page
    by_start = {b["locator"]["lines"][0]: b for b in blocks}
    for start, function, relations in record.get("block_annotations", []):
        require(start in by_start and function and "interpretation" not in by_start[start],
                f"{key}: invalid annotated block {start}")
        require(all(target in by_start and target != start and relation
                    for target, relation in relations), f"{key}: invalid block relation")
        by_start[start]["interpretation"] = {
            "function": function,
            "relations": [{"target": by_start[target]["id"], "type": relation}
                          for target, relation in relations],
        }
    words = sum(s["body_tokens"] for s in sections)
    prose = [p for p in blocks if p["kind"] == "prose"]
    return {
        "schema_version": 1,
        **{k: record[k] for k in ("id", "authors", "year", "title", "publication", "url",
                                 "genre", "audience", "access")},
        "source": {"witness": record["witness"],
                   "sha256": hashlib.sha256(raw).hexdigest(),
                   "commit": record.get("commit"),
                   "main_range": locator(first, last), "line_count": len(lines)},
        "sections": sections,
        "paratext": [{**p, "locator": locator(p["start"], p["start"])} for p in paratext],
        "blocks": blocks,
        "readings": readings,
        "arguments": args,
        "measurement": {
            "body_words_proxy": words, "prose_blocks": len(prose),
            "median_prose_words_proxy": median([p["words_proxy"] for p in prose]),
            "display_blocks_proxy": sum(p["kind"] == "display" for p in blocks),
            "markdown_note_blocks": sum(p["kind"] == "note" for p in blocks) if markdown else None,
            "excluded_nonblank_lines": dict(ignored),
            "visible_divisions": sum(s["heading_type"] != "analytical" for s in sections),
            "empty_parent_proxies": sum(s["empty_parent_proxy"] for s in sections),
        },
        "exclusions": record.get("exclusions", []),
        "paragraph_overrides": {"starts": sorted(splits), "joins": sorted(joins)},
        "folio_overrides": page_starts,
    }


def loc(value):
    a, b = value["lines"]
    out = f"L{a}" if a == b else f"L{a}–{b}"
    if "printed_pages" in value:
        p, q = value["printed_pages"]
        out += f" (p. {p})" if p == q else f" (pp. {p}–{q})"
    return out


def markdown_profile(r):
    lines = [
        f"# {r['title']}", "",
        f"**ID:** `{r['id']}` · **Authors:** {', '.join(r['authors']) or 'Not listed in witness'}", "",
        r["publication"] + (f" · [Access record]({r['url']})" if r["url"] else ""), "",
        f"**Genre:** {r['genre']}. **Audience (inferred):** {r['audience']}", "",
        f"**Witness:** `{r['source']['witness']}`; {loc(r['source']['main_range'])}.",
        r["access"], "",
        "## Architecture and measured allocation", "",
        "Counts are extraction proxies, not a collation of the printed paragraphs. A section's",
        "share refers only to its own text, not its children's text.", "",
        "| ID | Parent | Own range | Own tokens | Own share | Including children | Function (interpreted) |",
        "|---|---|---|---:|---:|---:|---|",
    ]
    total = r["measurement"]["body_words_proxy"]
    for s in r["sections"]:
        where = loc(s["own_range"])
        if "pdf_heading_page" in s:
            where += f" (heading: PDF p. {s['pdf_heading_page']})"
        lines.append(f"| `{s['id']}` | {s['parent'] or '—'} | {where} | "
                     f"{s['body_tokens']} | {s['body_tokens']/max(total, 1):.1%} | {s['subtree_tokens']} | "
                     f"**{s['label']}**: {s['function']} |")
    lines += ["", "## Close reading in presentation order", ""]
    if r["paratext"]:
        lines += ["**Other parts outside the measured body:** " +
                  "; ".join(f"{p['label']} ({loc(p['locator'])})" for p in r["paratext"]) +
                  ".", ""]
    for note in sorted(r["readings"], key=lambda n: n["locator"]["lines"]):
        lines.append(f"- `{note['id']}` · **{note['tag']}**, {loc(note['locator'])}: "
                     f"{note['judgment']}")
    lines += ["", "## Logical structure (interpretation, not presentation order)", "",
              "Prerequisites are inputs to the inference or assessment, including objections",
              "and limits it depends on addressing. They are not all positive evidence.", ""]
    for a in r["arguments"]:
        dependencies = ", ".join(f"`{n}`" for n in a["prerequisites"]) or "—"
        lines.append(f"- `{a['id']}` ({a['kind']}, {loc(a['locator'])}): "
                     f"{a['interpretation']} **Prerequisites:** {dependencies}.")
    lines += ["", "## Sequential block index", "",
              "`pNNNN` is a source-line identity within this witness, not a printed paragraph number.",
              "Blank reading IDs mean the block only inherits its section-function context.", "",
              "| ID | Range | Kind | Words proxy | Section | Linked close readings |",
              "|---|---|---|---:|---|---|"]
    for b in r["blocks"]:
        lines.append(f"| `{b['id']}` | {loc(b['locator'])} | {b['kind']} | "
                     f"{b['words_proxy']} | {b['section']} | {', '.join(b['reading_ids']) or '—'} |")
    annotated = [b for b in r["blocks"] if "interpretation" in b]
    if annotated:
        lines += ["", "## Curated paragraph relations", ""]
        for b in annotated:
            detail = b["interpretation"]
            links = "; ".join(f"{e['type']} → `{e['target']}`" for e in detail["relations"])
            lines.append(f"- `{b['id']}`: {detail['function']} {links}")
    return "\n".join(lines) + "\n"


def emit(path, text, check):
    if check:
        require(path.is_file() and path.read_text() == text, f"stale or missing {path}")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="rebuild from witnesses and compare")
    mode.add_argument("--check-export", action="store_true",
                      help="check annotation/export consistency without local witnesses")
    args = parser.parse_args()
    try:
        records = []
        for name in ANNOTATIONS:
            records.extend(json.loads((HERE / f"{name}.json").read_text()))
        require(len({r["id"] for r in records}) == len(records), "duplicate article ID")
        require(all(r.get("commit") for r in records if r["witness"].endswith(".md")),
                "markdown targets must be commit-pinned")
        require(sum(r["id"] == "hay" for r in records) == 1, "need exactly one hay baseline")
        profiles = []
        if args.check_export:
            profiles = json.loads((HERE / "corpus.json").read_text())
            require([p["id"] for p in profiles] == sorted(r["id"] for r in records),
                    "export membership/order differs from annotations")
        annotation_hashes = {
            r["id"]: hashlib.sha256(json.dumps(r, sort_keys=True).encode("utf-8")).hexdigest()
            for r in records
        }
        for record in [] if args.check_export else sorted(records, key=lambda r: r["id"]):
            profile = interpret(record, input_text(record))
            profile["annotation_sha256"] = annotation_hashes[record["id"]]
            profiles.append(profile)
        for profile in profiles:
            key = profile["id"]
            require(profile["annotation_sha256"] == annotation_hashes[key],
                    f"{key}: export does not match annotations")
            emit(HERE / "profiles" / f"{key}.md",
                 markdown_profile(profile), args.check or args.check_export)
        expected = {f"{key}.md" for key in annotation_hashes}
        require({p.name for p in (HERE / "profiles").glob("*.md")} == expected,
                "profile directory has missing or obsolete records")
        emit(HERE / "corpus.json", json.dumps(profiles, ensure_ascii=False, indent=2) + "\n",
             args.check or args.check_export)
        print(f"{len(profiles)} profiles; {sum(len(r['blocks']) for r in profiles)} located blocks.")
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        print(f"Editorial corpus: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
