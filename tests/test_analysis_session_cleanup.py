from unittest.mock import Mock

import pytest

from geektrend import analysis
from geektrend.model import Contributor, Repository


def repo():
    return Repository(
        repository_name="owner/repo",
        url="https://github.com/owner/repo",
        contributors=(Contributor(username="alice", url="https://github.com/alice"),),
        description=None,
        primary_language=None,
    )


@pytest.mark.parametrize("fail", [False, True])
def test_closes_default_session(monkeypatch, fail):
    session = Mock()
    response = Mock()
    response.json.return_value = {"location": "Beijing"}
    session.get.return_value = response
    if fail:
        session.get.side_effect = RuntimeError("unexpected failure")
    monkeypatch.setattr(analysis.requests, "Session", lambda: session)
    if fail:
        with pytest.raises(RuntimeError, match="unexpected failure"):
            analysis.analyze_repositories([repo()])
    else:
        result = analysis.analyze_repositories([repo()])
        assert result[0].origin_country == "China"
    session.close.assert_called_once_with()


def test_leaves_injected_client_open():
    session = Mock()
    analysis.analyze_repositories([], client=analysis.GitHubProfileClient(session=session))
    session.close.assert_not_called()
