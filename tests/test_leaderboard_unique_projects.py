from scripts.build_pages_data import _agent_leaderboard


def test_leaderboard_counts_distinct_projects_per_agent() -> None:
    repositories = [
        {"ai_agent_contributors": ["Claude", "claude", "Claude", "codex"]},
        {"ai_agent_contributors": ["CLAUDE"]},
        {"ai_agent_contributors": []},
    ]
    assert _agent_leaderboard(repositories) == [
        {"agent": "Claude", "project_count": 2},
        {"agent": "codex", "project_count": 1},
    ]
