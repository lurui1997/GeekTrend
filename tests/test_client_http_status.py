from unittest.mock import Mock

import pytest
import requests

from geektrend.client import FetchError, fetch_trending


@pytest.mark.parametrize("status", [403, 404, 429, 500, 503])
def test_http_error_includes_response_status(status):
    response = requests.Response()
    response.status_code = status
    error = requests.HTTPError("request failed", response=response)
    session = Mock()
    session.get.side_effect = error

    with pytest.raises(FetchError) as caught:
        fetch_trending(session)

    assert str(caught.value) == f"fetch failed with HTTP status {status}"
    assert caught.value.__cause__ is error


def test_http_error_without_response_keeps_generic_message():
    error = requests.HTTPError("unknown")
    session = Mock()
    session.get.side_effect = error

    with pytest.raises(FetchError, match="^fetch failed with HTTP status$"):
        fetch_trending(session)
