import json

from scripts.build_pages_data import build_summary


def _summary(tmp_path, repositories):
    data = tmp_path / "data"
    data.mkdir()
    (data / "snapshot.json").write_text(json.dumps({"repositories": repositories}), encoding="utf-8")
    return build_summary(data)


def test_non_boolean_ai_agent_flags_are_not_counted_as_ai_projects(tmp_path):
    summary = _summary(tmp_path, [
        {"repository_name": "one/project", "uses_ai_agent": "false"},
        {"repository_name": "two/project", "uses_ai_agent": 1},
        {"repository_name": "three/project", "uses_ai_agent": True},
    ])
    assert [r["uses_ai_agent"] for r in summary["latest_repositories"]] == [False, False, True]


def test_blank_ai_agent_names_are_dropped_from_summaries(tmp_path):
    summary = _summary(tmp_path, [
        {"repository_name": "one/project", "ai_agent_contributors": ["Bot", "", "   ", 3]},
    ])
    assert summary["latest_repositories"][0]["ai_agent_contributors"] == ["Bot"]
    assert summary["agent_leaderboard"] == [{"agent": "Bot", "project_count": 1}]
