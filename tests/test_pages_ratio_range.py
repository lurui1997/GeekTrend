import json

import pytest

from scripts.build_pages_data import build_summary


@pytest.mark.parametrize(
    ("value", "expected"),
    [(-0.1, None), (1.01, None), (100, None), (10 ** 400, None),
     (0, 0), (0.5, 0.5), (1, 1)],
)
def test_summary_ratio_must_be_a_proportion(tmp_path, value, expected):
    (tmp_path / "snapshot.json").write_text(
        json.dumps({"repositories": [], "ai_agent_project_ratio": value}),
        encoding="utf-8",
    )
    assert build_summary(tmp_path)["latest"]["ai_agent_project_ratio"] == expected
