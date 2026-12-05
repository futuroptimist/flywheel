from argparse import Namespace
from pathlib import Path

import pytest
import requests
import yaml
from test_repocrawler_extra import DummyResp

from flywheel import __main__ as cli
from flywheel.repocrawler import RepoCrawler

WORKFLOW = ".github/workflows/security.yml"
CODEQL = """
jobs:
  checks:
    steps:
      - uses: github/codeql-action/init@v3
      - uses: github/codeql-action/analyze@v3
"""


class SecuritySession:
    def __init__(self, files, *, truncated=False, inspectable=True):
        self.files = files
        self.truncated = truncated
        self.inspectable = inspectable
        self.headers = {}
        self.urls = []

    def get(self, url, **_kwargs):
        self.urls.append(url)
        if "/git/trees/review?" in url:
            tree = [{"type": "blob", "path": p} for p in self.files]
            return DummyResp(
                200,
                json_data={
                    "truncated": self.truncated,
                    "tree": tree,
                },
            )
        if "/commits?per_page=1&sha=review" in url:
            commit = {"author": {"date": "2026-01-01"}}
            return DummyResp(
                200,
                json_data=[{"sha": "a" * 40, "commit": commit}],
            )
        if url.endswith("/repos/demo/repo"):
            rules = {"secret_scanning": {"status": "enabled"}}
            data = {"security_and_analysis": rules} if self.inspectable else {}
            return DummyResp(200, json_data=data)
        if "/demo/repo/review/" in url:
            path = url.split("/demo/repo/review/")[1]
            if path in self.files:
                value = self.files[path]
                if value is None:
                    raise requests.ConnectionError("raw read unavailable")
                return DummyResp(200, text=value)
        if f"/demo/repo/main/{WORKFLOW}" in url:
            return DummyResp(200, text=CODEQL)
        return DummyResp(404)


def test_canonical_crawl_rewrites_security_section_without_losing_it(
    tmp_path, monkeypatch
):
    session = SecuritySession(
        {
            ".github/dependabot.yaml": "version: 2",
            "README.md": ('![Snyk](https://snyk.io/badge.svg "Snyk")'),
            WORKFLOW: CODEQL,
        }
    )

    def crawler(repos, token):
        return RepoCrawler(repos, session=session, token=token)

    monkeypatch.setattr(cli, "RepoCrawler", crawler)
    repo_list = tmp_path / "repos.txt"
    repo_list.write_text("demo/repo@review\n")
    report = tmp_path / "summary.md"
    args = Namespace(repos=[], repos_file=repo_list, output=report, token=None)

    cli.crawl(args)
    first = report.read_text()
    cli.crawl(args)
    assert report.read_text() == first

    # Reproduce the stale parent version handed to the generator after a reset
    # during the push retry. The full regenerate must restore its own section.
    report.write_text("# Concurrent report with old schema\n")
    cli.crawl(args)
    assert report.read_text() == first
    assert first.count("## Security & Dependency Health") == 1
    row = "| **[demo/repo](https://github.com/demo/repo)** | ✅ | ✅ | ✅ | ✅ |"
    assert row in first
    for section in ("Basics", "Coverage & Installer", "Policies & Automation"):
        assert f"## {section}" in first


@pytest.mark.parametrize(
    ("files", "truncated", "expected"),
    [
        (
            {"README.md": "Snyk and CodeQL mentioned as prose"},
            False,
            (False, False, False),
        ),
        (
            {"README.md": "No badge", WORKFLOW: None},
            False,
            (False, None, False),
        ),
        ({WORKFLOW: CODEQL}, True, (None, None, None)),
        ({WORKFLOW: "jobs: [not a valid"}, False, (False, None, False)),
        ({WORKFLOW: "name: Missing jobs"}, False, (False, None, False)),
        ({WORKFLOW: "jobs: {lint: {steps: 1}}"}, False, (False, None, False)),
        (
            {WORKFLOW: "jobs: {lint: {steps: [broken]}}"},
            False,
            (False, None, False),
        ),
        (
            {WORKFLOW: "jobs: {lint: {steps: [{run: echo CodeQL}]}}"},
            False,
            (False, False, False),
        ),
    ],
)
def test_security_unknown_is_distinct_from_absence(files, truncated, expected):
    session = SecuritySession(files, truncated=truncated, inspectable=False)
    info = RepoCrawler(["demo/repo@review"], session=session).crawl()[0]
    assert (info.dependabot, info.codeql_workflow, info.snyk_badge) == expected
    assert info.secret_scanning is None
    if WORKFLOW in files and files[WORKFLOW] is None:
        fallback = f"/main/{WORKFLOW}"
        assert not any(url.endswith(fallback) for url in session.urls)


def test_initial_and_retry_use_same_crawler_without_second_writer():
    workflows = Path(".github/workflows")
    path = workflows / "04-update-summary.yml"
    workflow = yaml.safe_load(path.read_text())
    crawl_steps = workflow["jobs"]["crawl"]["steps"]
    steps = {step.get("name"): step for step in crawl_steps}
    generate = steps["Generate summary"]["run"].strip()
    commit = steps["Commit summary"]["run"]
    retry = commit.split("git reset --hard origin/main", 1)[1]
    assert generate == retry.strip().splitlines()[0].strip()
    assert not (workflows / "security-scan.yml").exists()


def test_non_array_tree_cannot_establish_file_absence():
    session = SecuritySession({})
    original_get = session.get

    def get(url, **kwargs):
        if "/git/trees/review?" in url:
            return DummyResp(200, json_data={"tree": {}, "truncated": False})
        return original_get(url, **kwargs)

    session.get = get
    info = RepoCrawler(["demo/repo@review"], session=session).crawl()[0]
    observed = (info.dependabot, info.codeql_workflow, info.snyk_badge)
    assert observed == (None,) * 3
    assert info.secret_scanning is True


def test_yml_and_titleless_badge_remain_supported():
    session = SecuritySession(
        {
            ".github/dependabot.yml": "version: 2",
            "README.md": "![Snyk](https://snyk.io/badge.svg)",
        }
    )
    info = RepoCrawler(["demo/repo@review"], session=session).crawl()[0]
    assert info.dependabot is True
    assert info.snyk_badge is True
