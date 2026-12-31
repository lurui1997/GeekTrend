import pytest

from scripts import build_pages_data


def test_pages_cli_reports_output_filesystem_error(tmp_path, monkeypatch, capsys):
    data = tmp_path / "data"
    data.mkdir()
    blocked = tmp_path / "blocked"
    blocked.write_text("not a directory", encoding="utf-8")
    monkeypatch.setattr(
        "sys.argv",
        ["build_pages_data", "--data-root", str(data), "--output", str(blocked / "summary.json")],
    )
    with pytest.raises(SystemExit) as caught:
        build_pages_data.main()
    assert caught.value.code == 1
    assert capsys.readouterr().err.startswith("error: ")
    assert blocked.read_text(encoding="utf-8") == "not a directory"


def test_pages_cli_reports_input_filesystem_error(tmp_path, monkeypatch, capsys):
    def fail(_root):
        raise PermissionError("cannot read snapshot")

    output = tmp_path / "summary.json"
    monkeypatch.setattr(build_pages_data, "build_summary", fail)
    monkeypatch.setattr("sys.argv", ["build_pages_data", "--output", str(output)])
    with pytest.raises(SystemExit) as caught:
        build_pages_data.main()
    assert caught.value.code == 1
    assert "cannot read snapshot" in capsys.readouterr().err
    assert not output.exists()
