import pytest

from geektrend.analysis import Profile, _country_from_profile


@pytest.mark.parametrize(
    "location,country",
    [
        ("New  York", "United States"),
        ("Hong\nKong", "Hong Kong"),
        ("San\tDiego, California", "United States"),
        ("Beijing", "China"),
    ],
)
def test_location_matching_normalizes_whitespace(location: str, country: str) -> None:
    profile = Profile(username="alice", location=location, company=None, bio=None)
    assert _country_from_profile(profile) == (country, f"location={location}")
