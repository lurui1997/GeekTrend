import pytest

from geektrend.model import Repository, ValidationError


def make_repository(**overrides):
    values = dict(
        repository_name="octo/demo",
        url="https://github.com/octo/demo",
        contributors=(),
        description=None,
        primary_language=None,
    )
    values.update(overrides)
    return Repository(**values)


@pytest.mark.parametrize("field", ["ai_agent_contributors", "origin_evidence"])
@pytest.mark.parametrize("invalid", ["codex", b"", {"codex": True}])
def test_rejects_scalar_text_and_mappings_for_collection_fields(field, invalid):
    extra = {"uses_ai_agent": True} if field == "ai_agent_contributors" else {}
    with pytest.raises(ValidationError, match=field):
        make_repository(**{field: invalid}, **extra)


def test_accepts_lists_and_converts_them_to_immutable_tuples():
    record = make_repository(
        ai_agent_contributors=["codex", "claude"],
        uses_ai_agent=True,
        origin_evidence=["location=London"],
    )
    assert record.ai_agent_contributors == ("codex", "claude")
    assert record.origin_evidence == ("location=London",)
