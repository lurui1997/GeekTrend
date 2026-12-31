from dataclasses import replace
from datetime import datetime

from geektrend.collector import collect
from geektrend.model import CHINA_TIME, Contributor, Repository


def test_failed_analysis_keeps_locally_detected_agents(tmp_path):
    base = Repository(
        repository_name="octo/demo",
        url="https://github.com/octo/demo",
        contributors=tuple(
            Contributor(username=name, url=f"https://github.com/{name}")
            for name in ("Claude", "octocat", "claude", "codex")
        ),
        description=None,
        primary_language=None,
    )
    other = replace(base, repository_name="octo/other", url="https://github.com/octo/other", contributors=())
    saved = []

    def fail(repositories):
        raise RuntimeError("analysis unavailable")

    def writer(snapshot, root):
        saved.append(snapshot)
        return root / "snapshot.json"

    collect(tmp_path, lambda: "", lambda html: (base, other), writer,
            lambda: datetime(2026, 12, 31, tzinfo=CHINA_TIME), fail)

    first, second = saved[0].repositories
    assert first.ai_agent_contributors == ("Claude", "codex")
    assert first.uses_ai_agent is True
    assert first.origin_country == "unknown"
    assert first.origin_evidence == ("Contributor analysis failed",)
    assert second.ai_agent_contributors == ()
    assert second.uses_ai_agent is False
