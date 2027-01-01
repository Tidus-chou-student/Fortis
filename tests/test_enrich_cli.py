import json
from pathlib import Path

from enhancements.threat_intel.enrich_cli import load_text


def test_load_text_from_reply_json(tmp_path: Path):
    p = tmp_path / "before.json"
    p.write_text(json.dumps({"reply": "Contact 203.0.113.45"}), encoding="utf-8")
    assert "203.0.113.45" in load_text(p)