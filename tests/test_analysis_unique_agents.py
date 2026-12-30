from geektrend.analysis import GitHubProfileClient, Profile, analyze_repositories
from geektrend.model import Contributor, Repository


class EmptyClient(GitHubProfileClient):
    def __init__(self):
        pass

    def profile(self, username: str) -> Profile | None:
        return None


def test_analyzed_agents_are_unique_and_preserve_first_occurrence():
    contributors = tuple(
        Contributor(name, f"https://github.com/{name}")
        for name in ("Claude", "codex", "claude", "codex", "alice")
    )
    repository = Repository(
        repository_name="owner/demo",
        url="https://github.com/owner/demo",
        contributors=contributors,
        description=None,
        primary_language=None,
    )

    result = analyze_repositories((repository,), client=EmptyClient())[0]

    assert result.ai_agent_contributors == ("Claude", "codex")
    assert result.uses_ai_agent is True
    assert result.contributors == contributors
