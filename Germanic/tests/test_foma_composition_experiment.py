import gzip

import pytest

from foma_composition_experiment import compare_exports, expected_exports


NETWORK = b"""##foma-net 1.0##
##props##
1 1 2 3 1 1 1 1 1 1 1 1 example
##sigma##
3 a
##states##
0 3 1 0
1 -1 -1 1
-1 -1 -1 -1 -1
##end##
"""
INVENTORY = expected_exports("marker")


def write_exports(root, text):
    root.mkdir(exist_ok=True)
    (root / "marker.bin").write_bytes(gzip.compress(text))
    return root


def test_comparison_requires_the_declared_inventory(tmp_path):
    before = write_exports(tmp_path / "before", NETWORK)
    after = write_exports(tmp_path / "after", NETWORK)
    assert compare_exports(before, after, INVENTORY)["marker.bin"]["proof"] == "serialized"
    with pytest.raises(ValueError, match="independent files"):
        compare_exports(before, before, INVENTORY)
    for root in (before, after):
        (root / "stale.bin").touch()
    with pytest.raises(ValueError, match="unexpected"):
        compare_exports(before, after, INVENTORY)
    for root in (before, after):
        (root / "marker.bin").unlink()
    with pytest.raises(ValueError, match="missing"):
        compare_exports(before, after, INVENTORY)


@pytest.mark.parametrize("text", [
    NETWORK.replace(b" 1.0##", b" 2.0##"),
    NETWORK.replace(b"0 3 1 0", b"0 3 9 0"),
    NETWORK.replace(b"0 3 1 0", b"0 7 1 0"),
    NETWORK.replace(b"##states##", b"4 a\n##states##"),
    NETWORK.replace(b"1 -1 -1 1", b"3 1\n1 -1 -1 1").replace(b"1 1 2", b"1 2 2", 1),
    NETWORK.removesuffix(b"##end##\n"),
    NETWORK + NETWORK,
])
def test_identical_malformed_or_unsupported_exports_are_refused(tmp_path, text):
    before = write_exports(tmp_path / "before", text)
    after = write_exports(tmp_path / "after", text)
    with pytest.raises(ValueError):
        compare_exports(before, after, INVENTORY)


def test_paired_graph_comparison_preserves_sigma_meaning(tmp_path):
    before = write_exports(tmp_path / "before", NETWORK)
    after = write_exports(tmp_path / "after", NETWORK.replace(b"3 a", b"7 a").replace(
        b"0 3 1 0\n1 -1 -1 1", b"1 -1 -1 1\n0 7 1 0"))
    assert compare_exports(before, after, INVENTORY)["marker.bin"]["proof"] == "paired-graph"
    write_exports(after, NETWORK.replace(b"3 a", b"3 b"))
    assert compare_exports(before, after, INVENTORY)["marker.bin"]["proof"] == "different"
