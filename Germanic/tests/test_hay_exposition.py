from pathlib import Path
import runpy
import subprocess

import pytest


ARTICLE = Path(__file__).resolve().parents[1] / "articles" / "hay"
VALIDATOR = runpy.run_path(str(ARTICLE / "validate_exposition.py"))
PUBLIC = "| Change and environment | Early apocope | Late apocope |"
LEGACY = "| Change and environment | Early apocope (A) | Late apocope (B2) |"


def test_historical_header_migration_preserves_frozen_derivation():
    source = (ARTICLE / "DRAFT.md").read_text()
    paragraphs = VALIDATOR["load"]()[3]
    VALIDATOR["check_article"](
        source, paragraphs, source.replace(PUBLIC, LEGACY), ["P-trace-diverge"]
    )


@pytest.mark.parametrize(
    ("before", "after"),
    [
        (
            r"| Inherited direct singular | \emph{*hawją}",
            r"| Inherited direct singular | \emph{*haują}",
        ),
        (PUBLIC, PUBLIC.replace("Early apocope", "Another chronology")),
    ],
)
def test_header_migration_does_not_allow_scientific_or_other_header_changes(
    before, after
):
    source = (ARTICLE / "DRAFT.md").read_text()
    assert before in source
    paragraphs = VALIDATOR["load"]()[3]
    with pytest.raises(ValueError, match="frozen derivation table changed"):
        VALIDATOR["check_article"](
            source.replace(before, after, 1),
            paragraphs,
            source.replace(PUBLIC, LEGACY),
            ["P-trace-diverge"],
        )


def test_manuscript_spelling_stays_boxed_across_hyphens_and_emphasis():
    result = subprocess.run(
        [
            "pandoc", "--from=markdown+raw_tex", "--to=latex", "--wrap=none",
            "--lua-filter", str(ARTICLE / "manuscript_angle_filter.lua"),
        ],
        input="Before ⟨hei-⟩ and ⟨*hóeg*⟩, then ⟨a&b⟩.",
        text=True, capture_output=True, check=True,
    )
    assert result.stdout.strip() == (
        r"Before \mbox{\ensuremath{\langle}hei-\ensuremath{\rangle}} "
        r"and \mbox{\ensuremath{\langle}\emph{hóeg}\ensuremath{\rangle}}, "
        r"then \mbox{\ensuremath{\langle}a\&b\ensuremath{\rangle}}."
    )
