"""Reader-facing material must work without Git, the private brief or local data."""

import base64
from pathlib import Path
import re
from urllib.parse import unquote

from playwright.sync_api import sync_playwright
import pytest

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
PRIVATE = {"NEXT.md", "STATUS.md", "OPTILEARN.md"}


def test_local_document_links():
    # The release uses inline Markdown links and simple, unique heading anchors.
    for page in [ROOT / "README.md", *DOCS.glob("*.md"), *DOCS.glob("evidence/*.md")]:
        if page.name in PRIVATE:
            continue
        for url in re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf-8")):
            if url.startswith(("https://", "http://")):
                continue
            path, _, anchor = unquote(url).partition("#")
            dest = (page.parent / path).resolve() if path else page
            assert dest.is_relative_to(ROOT) and dest.exists(), (page, url)
            assert dest.name not in PRIVATE, (page, url)
            if anchor and dest.suffix == ".md":
                headings = re.findall(r"^#+ (.+)$", dest.read_text(encoding="utf-8"), re.M)
                slugs = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
                assert anchor in slugs, (page, url)


@pytest.mark.browser
def test_screenshots_decode_in_chromium():
    # Decode directly from the package, without serving lecturer files via the app.
    images = sorted((DOCS / "evidence").glob("*.png"))
    assert images
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page()
        for image in images:
            data = base64.b64encode(image.read_bytes()).decode("ascii")
            size = page.evaluate("""async data => {
                const img = new Image();
                img.src = 'data:image/png;base64,' + data;
                await img.decode();
                return [img.naturalWidth, img.naturalHeight];
            }""", data)
            assert min(size) > 0, image
            if image.name == "p51-prediction-1440.png":
                assert size[0] == 1440
        browser.close()
