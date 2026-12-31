import json

import pytest

from scripts.build_pages_data import build_summary


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (None, []),
        ("location=China", []),
        ({"location": "China"}, []),
        (42, []),
        (["alice: location=Shanghai", None, 3, " ", {}], ["alice: location=Shanghai"]),
    ],
)
def test_pages_origin_evidence_contains_only_text(tmp_path, value, expected):
    (tmp_path / "snapshot.json").write_text(
        json.dumps({"repositories": [{"origin_evidence": value}]}), encoding="utf-8"
    )
    summary = build_summary(tmp_path)
    assert summary["latest_repositories"][0]["origin_evidence"] == expected
