from __future__ import annotations

import json
from pathlib import Path

from scripts.build_pages_data import build_summary


def test_summary_ignores_negative_counts_invalid_confidence_and_non_object_contributors(tmp_path: Path) -> None:
    snapshot = tmp_path / "snap.json"
    snapshot.write_text(
        json.dumps(
            {
                "fetched_at": "2026-12-31T00:00:00+08:00",
                "repository_count": -3,
                "ai_agent_project_count": -1,
                "repositories": [
                    {
                        "repository_name": "a/b",
                        "contributors": ["bad", {"username": "claude"}, 4],
                        "origin_country": "China",
                        "origin_confidence": "certain",
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    summary = build_summary(tmp_path)
    assert summary["latest"]["repository_count"] is None
    assert summary["latest"]["ai_agent_project_count"] is None
    repo = summary["latest_repositories"][0]
    assert repo["contributor_count"] == 1
    assert repo["origin_confidence"] == "unknown"


def test_summary_keeps_valid_counts_and_confidence(tmp_path: Path) -> None:
    snapshot = tmp_path / "snap.json"
    snapshot.write_text(
        json.dumps(
            {
                "fetched_at": "2026-12-31T00:00:00+08:00",
                "repository_count": 1,
                "ai_agent_project_count": 0,
                "repositories": [
                    {
                        "repository_name": "a/b",
                        "contributors": [{"username": "claude"}],
                        "origin_confidence": "high",
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    summary = build_summary(tmp_path)
    assert summary["latest"]["repository_count"] == 1
    assert summary["latest"]["ai_agent_project_count"] == 0
    assert summary["latest_repositories"][0]["origin_confidence"] == "high"
