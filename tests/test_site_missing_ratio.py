import json
import shutil
import subprocess
from pathlib import Path

import pytest


HARNESS = r"""
const fs = require('fs');
const vm = require('vm');
const summary = JSON.parse(process.argv[2]);
class Element {
  constructor() {
    this.children = [];
    this.style = { setProperty() {} };
    this.text = '';
    this._html = '';
  }
  set textContent(value) { this.text = String(value); this.children = []; }
  get textContent() { return this.text + this.children.map(c => c.textContent).join(' '); }
  set innerHTML(value) { this._html = value; this.children = []; }
  get innerHTML() { return this._html; }
  appendChild(child) { this.children.push(child); return child; }
  append(...children) { this.children.push(...children); }
  prepend(...children) { this.children.unshift(...children); }
}
const elements = new Map();
const document = {
  body: new Element(),
  createElement() { return new Element(); },
  querySelector(key) {
    if (!elements.has(key)) elements.set(key, new Element());
    return elements.get(key);
  }
};
vm.runInNewContext(fs.readFileSync(process.argv[1], 'utf8'), {
  document,
  fetch: async () => ({ ok: true, json: async () => summary })
});
setImmediate(() => console.log(JSON.stringify({
  ratio: document.querySelector('#agent-ratio').textContent,
  history: document.querySelector('#history-chart').textContent,
  errors: document.body.textContent
})));
"""


@pytest.mark.parametrize(
    ("value", "expected"),
    [(None, "n/a"), (0, "0%"), (0.25, "25%"), (1, "100%")],
)
def test_site_distinguishes_missing_ratio_from_zero(value, expected):
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is required to execute the site script")
    script = Path(__file__).resolve().parents[1] / "site" / "app.js"
    summary = {
        "latest": {"ai_agent_project_ratio": value},
        "history": [{"fetched_at": "2026-12-31T00:00:00+08:00", "ai_agent_project_ratio": value}],
    }
    result = subprocess.run(
        [node, "-e", HARNESS, str(script), json.dumps(summary)],
        check=True, capture_output=True, text=True,
    )
    rendered = json.loads(result.stdout)
    assert rendered["errors"] == ""
    assert rendered["ratio"] == expected
    assert rendered["history"].endswith(expected)
