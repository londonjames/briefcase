"""A page that lists nobody must stop the pipeline, not become an empty dossier.

It used to carry on: the analysis was paid for with nothing to analyse, and a
"Team (0)" page was published at a public address (e.g. clickup.com/about).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
os.environ.setdefault("ANTHROPIC_API_KEY", "test")

import pytest

import scraper


def _stub_page(monkeypatch, groups):
    monkeypatch.setattr(scraper, "fetch_page", lambda url: "<html></html>")
    monkeypatch.setattr(
        scraper, "extract_team_structure", lambda html, url: {"company": "Acme", "groups": groups}
    )
    monkeypatch.setattr(scraper, "fetch_profile", lambda member: member)


@pytest.mark.parametrize("groups", [[], [{"name": "Leadership", "members": []}]])
def test_page_with_nobody_on_it_stops_the_run(monkeypatch, groups):
    _stub_page(monkeypatch, groups)
    with pytest.raises(scraper.NoTeamFoundError, match="No people found"):
        scraper.scrape_team("https://acme.test/about")


def test_page_with_people_still_builds_a_team(monkeypatch):
    _stub_page(monkeypatch, [{"name": "Leadership", "members": [{"name": "Ada L"}, {"name": "Bo M"}]}])
    team = scraper.scrape_team("https://acme.test/team")
    assert team["team_count"] == 2
    assert [m["name"] for m in team["groups"][0]["members"]] == ["Ada L", "Bo M"]
