import json
import stat

import pytest

from scripts import build_pages_data


def test_writes_summary_and_preserves_existing_permissions(tmp_path):
    output = tmp_path / "site" / "summary.json"
    build_pages_data.write_summary({"name": "你好"}, output)
    assert json.loads(output.read_text(encoding="utf-8")) == {"name": "你好"}
    output.chmod(0o640)

    build_pages_data.write_summary({"name": "updated"}, output)

    assert json.loads(output.read_text(encoding="utf-8")) == {"name": "updated"}
    assert stat.S_IMODE(output.stat().st_mode) == 0o640
    assert list(output.parent.iterdir()) == [output]


def test_failed_replacement_preserves_previous_summary(tmp_path, monkeypatch):
    output = tmp_path / "summary.json"
    output.write_text("previous", encoding="utf-8")

    def fail_replace(source, destination):
        raise OSError("replacement failed")

    monkeypatch.setattr(build_pages_data.os, "replace", fail_replace)
    with pytest.raises(OSError, match="replacement failed"):
        build_pages_data.write_summary({"snapshot_count": 1}, output)

    assert output.read_text(encoding="utf-8") == "previous"
    assert list(tmp_path.iterdir()) == [output]
