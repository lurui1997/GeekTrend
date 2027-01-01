import pytest

from geektrend.model import Contributor, Repository, ValidationError


@pytest.mark.parametrize("name", ["octo/.", "octo/..", "./demo", "../demo"])
def test_repository_rejects_dot_path_segments(name):
    with pytest.raises(ValidationError, match="repository_name"):
        Repository(
            repository_name=name,
            url=f"https://github.com/{name}",
            contributors=(),
            description=None,
            primary_language=None,
        )


@pytest.mark.parametrize("name", [".", ".."])
def test_contributor_rejects_dot_path_segments(name):
    with pytest.raises(ValidationError, match="username"):
        Contributor(username=name, url=f"https://github.com/{name}")


def test_preserves_repository_names_containing_dots():
    name = "octo/.github"
    repository = Repository(
        repository_name=name,
        url=f"https://github.com/{name}",
        contributors=(),
        description=None,
        primary_language=None,
    )
    assert repository.repository_name == name
