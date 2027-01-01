import json
import shutil
import subprocess
from pathlib import Path

import pytest


HARNESS = r"""
const fs = require('fs');
const vm = require('vm');
class Element {
  constructor() { this.children = []; this.style = { setProperty() {} }; }
  set textContent(value) { this.text = String(value); this.children = []; }
  get textContent() { return this.text || ''; }
  set innerHTML(value) { this.children = []; }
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
const summary = {latest_repositories: JSON.parse(process.argv[2]).map(url => ({url}))};
vm.runInNewContext(fs.readFileSync(process.argv[1], 'utf8'), {
  document, URL, fetch: async () => ({ok: true, json: async () => summary})
});
setImmediate(() => console.log(JSON.stringify({
  links: document.querySelector('#repo-table').children.map(row => row.children[0].children[0].href),
  errors: document.body.children.map(child => child.textContent)
})));
"""


def test_site_renders_only_github_https_repository_links():
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is required to execute the site script")
    valid = ["https://github.com/octo/demo", "https://github.com/octo/.github"]
    invalid = [
        None, "", 42, "/relative", "ftp://github.com/octo/demo",
        "http://github.com/octo/demo", "https://example.com/octo/demo",
        "https://github.com.example.com/octo/demo",
        "https://user@github.com/octo/demo", "https://github.com:444/octo/demo",
    ]
    script = Path(__file__).resolve().parents[1] / "site" / "app.js"
    result = subprocess.run(
        [node, "-e", HARNESS, str(script), json.dumps(valid + invalid)],
        check=True, capture_output=True, text=True,
    )
    rendered = json.loads(result.stdout)
    assert rendered["errors"] == []
    assert rendered["links"] == valid + ["#"] * len(invalid)
