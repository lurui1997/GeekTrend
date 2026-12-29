import pytest

from geektrend.analysis import Profile, infer_origin


@pytest.mark.parametrize(
    "location, expected",
    [
        ("comparison of open source tools", "unknown"),
        ("Kyiv, Ukraine", "unknown"),
        ("UK", "United Kingdom"),
        ("Paris,France", "France"),
        ("NYC / remote", "United States"),
        ("New York City, NY", "United States"),
        ("来自 Beijing", "China"),
    ],
)
def test_location_signals_require_word_boundaries(location: str, expected: str) -> None:
    country, _, _ = infer_origin(
        "org/demo",
        ["alice"],
        lambda username: Profile(username, location, None, None),
    )
    assert country == expected
