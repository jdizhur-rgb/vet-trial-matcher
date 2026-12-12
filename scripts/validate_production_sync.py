#!/usr/bin/env python3
"""Fail the build if catalog IDs, counters, or public matcher routes drift."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from seo.catalog_selection import current_access, current_public, current_treatments  # noqa: E402


SITE = ROOT / "seo" / "site"
MATCHER = SITE / "matcher"


def read(path: Path) -> str:
    assert path.exists(), f"Missing production file: {path.relative_to(ROOT)}"
    return path.read_text(encoding="utf-8")


def first_stat(page: str) -> int:
    match = re.search(r'class="(?:home-stat|registry-stat)"><strong>(\d+)</strong>', page)
    assert match, "Could not find the primary catalog counter"
    return int(match.group(1))


def validate_internal_links() -> int:
    missing: set[tuple[str, str]] = set()
    checked = 0
    for page in SITE.rglob("*.html"):
        for target in re.findall(r'(?:href|src)="([^"]+)"', read(page)):
            parsed = urlparse(target)
            if parsed.scheme in {"mailto", "tel", "javascript", "data"}:
                continue
            if parsed.netloc and parsed.netloc != "vettrialfinder.com":
                continue
            path = parsed.path
            if not path:
                continue
            if path == "/":
                candidate = SITE / "index.html"
            elif path.startswith("/") and path.endswith("/"):
                candidate = SITE / path.lstrip("/") / "index.html"
            elif path.startswith("/"):
                candidate = SITE / path.lstrip("/")
            else:
                candidate = (page.parent / path).resolve()
                if path.endswith("/"):
                    candidate /= "index.html"
            checked += 1
            if not candidate.exists():
                missing.add((str(page.relative_to(SITE)), path))
    assert not missing, "Broken internal links: " + json.dumps(sorted(missing), ensure_ascii=False)
    return checked


def main() -> None:
    for page in SITE.rglob("*.html"):
        html = read(page)
        assert not re.search(r"Pet Cancer Trail|PetCancerTrail|Vet Trial Finder|VetTrialFinder", html), f"Retired brand on {page}"
        if '<header class="site-header">' in html:
            assert 'aria-label="Vet Cancer Care Finder"' in html, f"Brand missing from header: {page}"
            assert '<meta property="og:site_name" content="Vet Cancer Care Finder">' in html, f"Social site name drift: {page}"
        title = re.search(r"<title>(.*?)</title>", html, re.S)
        if page == SITE / "index.html":
            assert title and title[1] == "Vet Cancer Care Finder | Find cancer care for dogs and cats", "Homepage brand/search title drift"
        elif title:
            assert title[1].endswith(" | Vet Cancer Care Finder"), f"Missing page search-title brand: {page}"
            assert title[1].count("Vet Cancer Care Finder") == 1, f"Duplicate page search-title brand: {page}"

    public = current_public()
    treatments = current_treatments()
    access = current_access()
    expected_ids = {row["id"] for row in public}
    assert len(expected_ids) == len(public), "Duplicate IDs in current public catalog"

    matcher_rows = json.loads(read(MATCHER / "trials.json"))
    catalog_version = hashlib.sha256((MATCHER / "trials.json").read_bytes()).hexdigest()[:16]
    assert f"window.MATCHER_DATA_URL='./trials.json?v={catalog_version}';" in read(MATCHER / "index.html"), "Matcher catalog cache version does not match deployed data"
    matcher_ids = {row["id"] for row in matcher_rows}
    assert len(matcher_ids) == len(matcher_rows), "Duplicate IDs in matcher catalog"
    assert matcher_ids == expected_ids, {
        "missing_from_matcher": sorted(expected_ids - matcher_ids),
        "extra_in_matcher": sorted(matcher_ids - expected_ids),
    }

    mapping = json.loads(read(SITE / "mapping-audit.json"))
    assert mapping["effective_treatment_records"] == len(treatments)
    home = read(SITE / "index.html")
    assert first_stat(home) == len(treatments)
    registry = read(SITE / "veterinary-cancer-clinical-trials" / "index.html")
    assert 'How Vet Cancer Care Finder selects and counts trials' in registry
    assert '<div class="registry-stats">' not in registry
    diagnosis_links = re.findall(r'<a class="registry-diagnosis" href="([^"]+)"', registry)
    assert diagnosis_links, "Trial registry has no diagnosis links"
    for link in diagnosis_links:
        parsed = urlparse(link)
        assert parsed.netloc == "vettrialfinder.com" and parsed.path.startswith("/north-america/"), link
        assert not parsed.query and not parsed.fragment, f"Diagnosis link must use a permanent page: {link}"
        destination = read(SITE / parsed.path.strip("/") / "index.html")
        assert f'<link rel="canonical" href="{link}">' in destination, link
        assert 'content="noindex' not in destination, f"Registry links to an inactive diagnosis: {link}"
    assert '<div class="nav-shell">' in home
    assert '<button class="nav-toggle"' in home
    assert '<details class="nav-shell">' not in home

    matcher_routes = ("", "centers", "advanced", "genomic-tests")
    for route in matcher_routes:
        page = MATCHER / route / "index.html" if route else MATCHER / "index.html"
        html = read(page)
        assert "matcher-preview" not in html, f"Preview URL leaked into {page}"
        assert not re.search(r'<meta name="robots" content="noindex', html, re.I), f"Production matcher is noindex: {page}"
        assert '<div class="nav-shell">' in html, f"Shared navigation missing from {page}"
        assert '<button class="nav-toggle"' in html, f"Mobile menu missing from {page}"

    old_ect = read(MATCHER / "ect" / "index.html")
    assert '<meta name="robots" content="noindex' in old_ect
    assert 'url=https://vettrialfinder.com/matcher/centers/?service=electrochemotherapy' in old_ect

    assert "background:#315f7d" in registry, "Primary button color regressed"

    news_index = read(SITE / "news" / "index.html")
    cornell_news = read(SITE / "news" / "cornell-smart-start-b-cell-lymphoma" / "index.html")
    nc_state_news = read(SITE / "news" / "nc-state-il12-bladder-cancer-deadline" / "index.html")
    wisconsin_news = read(SITE / "news" / "wisconsin-ptcl-radiopharmaceutical-trial" / "index.html")
    taiwan_il15_news = read(SITE / "news" / "taiwan-inhaled-il15-lung-metastases" / "index.html")
    assert "Cornell opens Smart-Start trial" in news_index
    assert "closes enrollment September 30" in news_index
    assert "peripheral T-cell lymphoma" in news_index
    assert "There is no placebo." in cornell_news
    assert "There is no placebo group." in nc_state_news
    assert "Enrollment deadline · September 30, 2026" in nc_state_news
    assert "initial screening visit and initial laboratory work are owner-paid" in wisconsin_news
    assert "90Y-NM600" in wisconsin_news
    assert "objective response rate was 11%" in taiwan_il15_news
    assert "phase, enrollment target and interim results have not been published" in taiwan_il15_news
    assert "https://www.vet.cornell.edu/hospitals/clinical-trials/smart-start-therapy-canine-b-cell-lymphoma" in cornell_news
    assert '<a href="https://vettrialfinder.com/news/">News</a>' in cornell_news

    generated_html = "\n".join(read(path) for path in SITE.rglob("*.html"))
    assert "c-trials.streamlit.app" not in generated_html
    assert "vet-cancer-trial-finder.streamlit.app" not in generated_html
    for forbidden in (
        "cloud.umami.is", "window.umami", "data-website-id=",
        "verified trials", "matcher-preview",
    ):
        assert forbidden.lower() not in generated_html.lower(), f"Retired content returned: {forbidden}"
    # The retired navigation label can still occur in the middle of guide copy.
    retired_label = r'(?:>\s*Find an oncologist\s*<|(?:aria-label|title)=["\']Find an oncologist["\'])'
    assert not re.search(retired_label, generated_html, re.I), "Retired oncology label returned"

    centers = read(MATCHER / "centers" / "index.html")
    required_directory_notice = (
        "Service information is compiled from clinic websites and professional public directories. "
        "Vet Cancer Care Finder does not independently verify clinicians, licenses, credentials or quality of care, "
        "and a listing is not a recommendation. Confirm the clinician, service, cost and current availability "
        "directly with the clinic before making plans."
    )
    assert required_directory_notice in centers
    assert '<figure' not in centers.lower(), "Oncology directory must remain text-only"
    directory_images = re.findall(r'<img[^>]+src="(https?://[^"]+)', centers, re.I)
    assert directory_images == ["https://vettrialfinder.com/assets/vet-trial-finder-logo.png"], directory_images
    for page in (SITE / "centers").glob("*/index.html"):
        center_html = read(page)
        external_images = re.findall(r'<img[^>]+src="(https?://[^"]+)', center_html, re.I)
        assert set(external_images) <= {"https://vettrialfinder.com/assets/vet-trial-finder-logo.png"}, (page.relative_to(ROOT), external_images)

    advanced = read(MATCHER / "advanced" / "index.html")
    genomic_tests = read(MATCHER / "genomic-tests" / "index.html")
    assert "Inclusion is not an endorsement or a recommendation." in advanced
    assert "Testing does not treat cancer" in genomic_tests
    assert "Vidium SearchLight DNA" not in advanced
    assert genomic_tests.count("<h2>Vidium SearchLight DNA</h2>") == 1
    assert advanced.count('<article class="p-card"') == 9
    assert genomic_tests.count('<article class="p-card"') == 7

    # Every ordinary generated page owns one production canonical. Redirects
    # may canonically point at their destination, but no canonical may escape
    # the production domain or refer to a retired preview route.
    for page in SITE.rglob("index.html"):
        page_html = read(page)
        canonicals = re.findall(r'<link rel="canonical" href="([^"]+)">', page_html, re.I)
        assert len(canonicals) == 1, (page.relative_to(ROOT), canonicals)
        assert canonicals[0].startswith("https://vettrialfinder.com/")
        assert "matcher-preview" not in canonicals[0]
        assert "#" not in canonicals[0], f"Fragment in canonical: {page}"
        for raw in re.findall(r'<script[^>]+type="application/ld\+json"[^>]*>(.*?)</script>', page_html, re.S):
            document = json.loads(raw)
            def check_breadcrumbs(node):
                if isinstance(node, list):
                    for child in node:
                        check_breadcrumbs(child)
                elif isinstance(node, dict):
                    if node.get("@type") == "BreadcrumbList":
                        for item in node.get("itemListElement", []):
                            target = item.get("item", "")
                            if isinstance(target, dict):
                                target = target.get("@id", "")
                            parsed = urlparse(target)
                            if parsed.netloc == "vettrialfinder.com":
                                destination = SITE / parsed.path.strip("/") / "index.html"
                                assert destination.exists(), f"Broken breadcrumb in {page}: {target}"
                    for child in node.values():
                        if isinstance(child, (dict, list)):
                            check_breadcrumbs(child)
            check_breadcrumbs(document)

    directory = read(SITE / "centers" / "index.html")
    oregon_card = re.search(r'<a class="center-directory-card" href="https://vettrialfinder.com/centers/veterinary-referral-center-of-central-oregon/"(.*?)</a>', directory, re.S)
    assert oregon_card and 'Bend, OR 97701' in oregon_card.group(1), "Center location must not come from another trial site"
    assert 'href="https://vettrialfinder.com/centers/care-center-cincinnati/"' in directory
    assert 'Ethos network hospital · research coordinated by Ethos Discovery' in directory
    for slug in ("clinical-trials-for-pets-with-cancer", "pet-lump-diagnosis-before-surgery"):
        article = read(SITE / "articles" / slug / "index.html")
        assert re.search(r'"@type"\s*:\s*"Article"', article), f"Missing Article schema: {slug}"

    sitemap = read(SITE / "sitemap.xml")
    robots = read(SITE / "robots.txt")
    assert "Sitemap: https://vettrialfinder.com/sitemap.xml" in robots
    assert "matcher-preview" not in sitemap
    assert not (SITE / "matcher-preview").exists()
    for route in matcher_routes:
        url = "https://vettrialfinder.com/matcher/" + (f"{route}/" if route else "")
        assert url in sitemap, f"Matcher route missing from sitemap: {url}"
    for url in (
        "https://vettrialfinder.com/news/",
        "https://vettrialfinder.com/news/cornell-smart-start-b-cell-lymphoma/",
        "https://vettrialfinder.com/news/nc-state-il12-bladder-cancer-deadline/",
        "https://vettrialfinder.com/news/wisconsin-ptcl-radiopharmaceutical-trial/",
        "https://vettrialfinder.com/news/taiwan-inhaled-il15-lung-metastases/",
    ):
        assert url in sitemap, f"News route missing from sitemap: {url}"

    germany_path = "veterinary-oncology/germany/"
    germany_routes = {"en": germany_path, "de": germany_path + "de/"}
    germany_urls = {language: f"https://vettrialfinder.com/{route}"
                    for language, route in germany_routes.items()}
    for language, route in germany_routes.items():
        guide = read(SITE / route / "index.html")
        url = germany_urls[language]
        assert f'<html lang="{language}">' in guide and f'<link rel="canonical" href="{url}">' in guide
        assert f"<loc>{url}</loc>" in sitemap
        alternates = dict(re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)">', guide))
        assert alternates == germany_urls, f"Missing or incorrect language links for {url}"

    checked_links = validate_internal_links()
    print(
        "PRODUCTION_SYNC_OK",
        f"total={len(public)}",
        f"treatment={len(treatments)}",
        f"access={len(access)}",
        f"matcher_ids={len(matcher_ids)}",
        f"internal_links={checked_links}",
    )


if __name__ == "__main__":
    main()
