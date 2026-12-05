from pathlib import Path
import runpy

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
