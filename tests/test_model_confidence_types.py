import pytest

from geektrend.model import Repository, ValidationError


@pytest.mark.parametrize("confidence", [[], {}, ["high"], None, 1, "invalid"])
def test_rejects_invalid_origin_confidence(confidence):
    with pytest.raises(ValidationError, match="origin_confidence"):
        Repository(
            repository_name="owner/repo",
            url="https://github.com/owner/repo",
            contributors=(),
            description=None,
            primary_language=None,
            origin_confidence=confidence,
        )


@pytest.mark.parametrize("confidence", ["high", "medium", "low", "unknown"])
def test_accepts_supported_origin_confidence(confidence):
    repository = Repository(
        repository_name="owner/repo",
        url="https://github.com/owner/repo",
        contributors=(),
        description=None,
        primary_language=None,
        origin_confidence=confidence,
    )
    assert repository.origin_confidence == confidence
