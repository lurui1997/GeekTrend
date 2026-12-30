import json

from scripts.build_pages_data import build_summary


def test_country_names_ignore_surrounding_whitespace(tmp_path):
    data = tmp_path / "data"
    data.mkdir()
    (data / "snapshot.json").write_text(
        json.dumps({"repositories": [
            {"repository_name": "one/project", "origin_country": " China "},
            {"repository_name": "two/project", "origin_country": "China"},
        ]}),
        encoding="utf-8",
    )

    summary = build_summary(data)

    assert [r["origin_country"] for r in summary["latest_repositories"]] == ["China", "China"]
    assert summary["country_distribution"] == [{"country": "China", "project_count": 2}]
