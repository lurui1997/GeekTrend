from datetime import datetime

import pytest

from geektrend.model import CHINA_TIME, SOURCE_URL, Repository, Snapshot, ValidationError
from geektrend.parser import ParseError, parse_trending


def repo(name: str) -> Repository:
    return Repository(name, f"https://github.com/{name}", (), None, None)


def test_snapshot_rejects_case_insensitive_duplicate_repositories() -> None:
    first, second = repo("Octo/Demo"), repo("octo/demo")
    with pytest.raises(ValidationError, match="unique"):
        Snapshot(datetime(2026, 12, 29, tzinfo=CHINA_TIME), SOURCE_URL, (first, second))
    saved = Snapshot(datetime(2026, 12, 29, tzinfo=CHINA_TIME), SOURCE_URL, (first,))
    assert saved.repositories[0].repository_name == "Octo/Demo"


def test_parser_rejects_case_insensitive_duplicate_cards() -> None:
    def card(name: str) -> str:
        return f'<article class="Box-row"><h2><a href="/{name}">{name}</a></h2></article>'

    with pytest.raises(ParseError, match="duplicate repository"):
        parse_trending(card("Octo/Demo") + card("octo/demo"))
    parsed = parse_trending(card("Octo/Demo") + card("Octo/other"))
    assert [item.repository_name for item in parsed] == ["Octo/Demo", "Octo/other"]
