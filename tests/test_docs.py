"""The chapters must not lie: every link leads somewhere, and every listing is the real code."""
import pathlib
import re

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PAGES = sorted([*ROOT.glob("*.md"), *ROOT.glob("docs/*.md")])
LINK = re.compile(r"\]\((?!https?://|mailto:)([^)\s]+)\)")
LISTING = re.compile(r"<!-- from: (\S+) -->\n```\w*\n(.*?)\n```", re.S)


def heading_ids(text):
    heads = re.findall(r"^#+ (.+)$", re.sub(r"^```.*?^```", "", text, flags=re.M | re.S), flags=re.M)
    return {re.sub(r"[^\w\- ]", "", h.lower()).strip().replace(" ", "-") for h in heads}


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.name)
def test_every_link_leads_somewhere(page):
    text = page.read_text(encoding="utf-8")
    for target in LINK.findall(text):
        file, _, anchor = target.partition("#")
        goal = (page.parent / file).resolve() if file else page
        assert goal.exists(), f"{page.name} links to {target}"
        if anchor and goal.suffix == ".md":
            assert anchor in heading_ids(goal.read_text(encoding="utf-8")), f"{page.name} links to {target}"


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.name)
def test_every_listing_is_the_real_code(page):
    for file, listing in LISTING.findall(page.read_text(encoding="utf-8")):
        source = (ROOT / file).read_text(encoding="utf-8").splitlines()
        for line in listing.splitlines():
            if line.strip() and "# shown in part" not in line:
                assert line in source, f"{page.name}: this line is not in {file}: {line}"


def test_every_drawing_is_used():
    text = "".join(p.read_text(encoding="utf-8") for p in PAGES)
    for image in (ROOT / "docs" / "images").iterdir():
        assert f"images/{image.name}" in text, f"nobody shows {image.name}"
