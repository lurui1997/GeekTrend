import json

import pytest

from scripts.build_pages_data import build_summary


@pytest.mark.parametrize("invalid", [["China"], {"name": "China"}, 42, True, None, "", "  "])
def test_invalid_country_values_are_reported_as_unknown(tmp_path, invalid):
    data = tmp_path / "data"
    data.mkdir()
    (data / "snapshot.json").write_text(
        json.dumps({"repositories": [
            {"repository_name": "one/project", "origin_country": invalid},
            {"repository_name": "two/project", "origin_country": "China"},
        ]}),
        encoding="utf-8",
    )

    summary = build_summary(data)

    assert [r["origin_country"] for r in summary["latest_repositories"]] == ["unknown", "China"]
    assert summary["country_distribution"] == [
        {"country": "unknown", "project_count": 1},
        {"country": "China", "project_count": 1},
    ]
