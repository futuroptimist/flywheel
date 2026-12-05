"""Protect Flywheel's main-only draft generation contract."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def _load(path: str) -> dict:
    # BaseLoader preserves the GitHub Actions "on" key as a string.
    source = (ROOT / path).read_text(encoding="utf-8")
    return yaml.load(source, Loader=yaml.BaseLoader)


def test_release_drafter_can_only_draft_on_main_push():
    workflow = _load(".github/workflows/release.yml")
    assert workflow["on"] == {"push": {"branches": ["main"]}}
    draft = workflow["jobs"]["draft-release"]
    assert draft["if"] == (
        "github.event_name == 'push' && github.ref == 'refs/heads/main'"
    )
    assert draft["permissions"] == {
        "contents": "write",
        "pull-requests": "read",
    }
    drafter = next(
        step
        for step in draft["steps"]
        if step["uses"].startswith("release-drafter/release-drafter@")
    )
    assert drafter["with"] == {
        "config-name": "release-drafter.yml",
        "publish": "false",
    }


def test_release_drafter_config_renders_changes_with_a_versioned_draft_tag():
    config = _load(".github/release-drafter.yml")
    assert config["template"].strip() == "$CHANGES"
    expected = "v$RESOLVED_VERSION"
    assert config["name-template"] == config["tag-template"] == expected
    assert config["no-changes-template"] == "No changes"
