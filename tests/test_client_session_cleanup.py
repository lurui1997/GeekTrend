from unittest.mock import Mock

import pytest
import requests

from geektrend import client


@pytest.mark.parametrize("failure", [None, requests.Timeout("late"), RuntimeError("unexpected")])
@pytest.mark.parametrize("injected", [False, True])
def test_closes_only_owned_sessions(monkeypatch, failure, injected):
    session = Mock()
    if failure is None:
        session.get.return_value = Mock(text="trending")
    else:
        session.get.side_effect = failure
    monkeypatch.setattr(client.requests, "Session", Mock(return_value=session))

    args = (session,) if injected else ()
    if failure is None:
        assert client.fetch_trending(*args) == "trending"
    elif isinstance(failure, requests.RequestException):
        with pytest.raises(client.FetchError):
            client.fetch_trending(*args)
    else:
        with pytest.raises(RuntimeError, match="unexpected"):
            client.fetch_trending(*args)

    if injected:
        session.close.assert_not_called()
    else:
        session.close.assert_called_once_with()
