from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

from scripts.build_pages_data import build_summary, write_summary


def _write_snapshot(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")


def test_build_summary_returns_empty_shape_without_snapshots(tmp_path: Path) -> None:
    summary = build_summary(tmp_path / "data")

    assert summary["snapshot_count"] == 0
    assert summary["latest"] is None
    assert summary["history"] == []
    assert summary["agent_leaderboard"] == []
    assert summary["country_distribution"] == []
    assert summary["latest_repositories"] == []


def test_build_summary_handles_old_and_analyzed_snapshots(tmp_path: Path) -> None:
    data_root = tmp_path / "data"
    _write_snapshot(
        data_root / "2026/07/13/old.json",
        {
            "fetched_at": "2026-07-13T13:14:01Z",
            "repository_count": 1,
            "repositories": [
                {
                    "repository_name": "old/project",
                    "url": "https://github.com/old/project",
                    "contributors": [],
                    "description": "before analysis",
                    "primary_language": "Python",
                }
            ],
        },
    )
    _write_snapshot(
        data_root / "2026/07/14/new.json",
        {
            "fetched_at": "2026-07-14T09:11:23+08:00",
            "repository_count": 2,
            "ai_agent_project_count": 1,
            "ai_agent_project_ratio": 0.5,
            "repositories": [
                {
                    "repository_name": "agent/project",
                    "url": "https://github.com/agent/project",
                    "contributors": [{"username": "claude", "url": "https://github.com/claude"}],
                    "description": "uses agent",
                    "primary_language": "TypeScript",
                    "ai_agent_contributors": ["claude"],
                    "uses_ai_agent": True,
                    "origin_country": "United States",
                    "origin_confidence": "high",
                    "origin_evidence": ["owner: location=San Francisco"],
                },
                {
                    "repository_name": "human/project",
                    "url": "https://github.com/human/project",
                    "contributors": [{"username": "human", "url": "https://github.com/human"}],
                    "description": "no agent",
                    "primary_language": "Go",
                    "ai_agent_contributors": [],
                    "uses_ai_agent": False,
                    "origin_country": "China",
                    "origin_confidence": "medium",
                    "origin_evidence": ["contributors: location=Shanghai"],
                },
            ],
        },
    )

    summary = build_summary(data_root)

    assert summary["snapshot_count"] == 2
    assert summary["latest_snapshot_path"] == "data/2026/07/14/new.json"
    assert summary["latest"]["ai_agent_project_ratio"] == 0.5
    assert summary["history"][0]["ai_agent_project_count"] is None
    assert summary["agent_leaderboard"] == [{"agent": "claude", "project_count": 1}]
    assert summary["country_distribution"] == [
        {"country": "United States", "project_count": 1},
        {"country": "China", "project_count": 1},
    ]
    assert summary["latest_repositories"][0]["contributor_count"] == 1


def test_write_summary_creates_parent_directory(tmp_path: Path) -> None:
    output = tmp_path / "site/data/summary.json"

    write_summary({"snapshot_count": 0}, output)

    assert json.loads(output.read_text(encoding="utf-8")) == {"snapshot_count": 0}


def test_load_snapshots_names_the_file_when_json_is_invalid(tmp_path: Path) -> None:
    from scripts.build_pages_data import load_snapshots

    broken = tmp_path / "2026" / "07" / "13" / "broken.json"
    broken.parent.mkdir(parents=True)
    broken.write_text("{bad", encoding="utf-8")

    with pytest.raises(ValueError, match=r"broken\.json is not valid JSON"):
        load_snapshots(tmp_path)


def test_main_reports_invalid_snapshot_without_traceback(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    import scripts.build_pages_data as pages

    broken = tmp_path / "broken.json"
    broken.write_text("{bad", encoding="utf-8")
    output = tmp_path / "out" / "summary.json"
    argv = sys.argv
    sys.argv = ["build_pages_data.py", "--data-root", str(tmp_path), "--output", str(output)]
    try:
        with pytest.raises(SystemExit) as exit_info:
            pages.main()
    finally:
        sys.argv = argv

    assert exit_info.value.code == 1
    assert "broken.json is not valid JSON" in capsys.readouterr().err
    assert not output.exists()


def test_build_summary_skips_repository_entries_that_are_not_objects(tmp_path: Path) -> None:
    snapshot = tmp_path / "snap.json"
    snapshot.write_text(
        json.dumps(
            {
                "fetched_at": "2026-12-28T00:00:00+08:00",
                "repository_count": 1,
                "repositories": [
                    "bad",
                    {
                        "repository_name": "a/b",
                        "origin_country": "China",
                        "ai_agent_contributors": ["codex"],
                    },
                ],
            }
        ),
        encoding="utf-8",
    )
    summary = build_summary(tmp_path)
    assert [item["repository_name"] for item in summary["latest_repositories"]] == ["a/b"]
