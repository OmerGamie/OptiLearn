"""Compare the real synthetic download with the semantic report tables."""

import json

from playwright.sync_api import expect
import pytest

from optilearn.analysis import encode, replay
from optilearn.report_examples import REPORT_EXAMPLES
from test_mission import browser, check_width, origin, page

pytestmark = pytest.mark.browser


def cells(table):
    return [row.locator("td").all_inner_texts() for row in table.locator("tbody tr").all()]


@pytest.mark.parametrize("name", REPORT_EXAMPLES)
def test_visible_numbers_reproduce_from_download(page, name):
    response = page.goto(f"/report?example={name}")
    assert response.status == 200 and response.headers["cache-control"] == "no-store"
    assert "Synthetic" in page.title()
    assert page.locator("[aria-current]").inner_text() == name.capitalize()
    with page.expect_download() as result:
        page.get_by_role("link", name="Download synthetic JSON").click()
    assert result.value.suggested_filename == f"optilearn-synthetic-{name}.json"
    raw = result.value.path().read_text()
    assert encode(replay(raw)) == raw
    data = json.loads(raw)
    assert data["example"] == name and data["mode"] == "synthetic"
    for private in ('"explanation"', '"participant"', '"session"', '"prediction"', '"decision"', '"key"'):
        assert private not in raw
    s = data["summary"]
    for toggle in page.locator("summary").all():
        toggle.click()
    assert f'{s["assigned"]} assigned' in page.locator(".intro").text_content()
    for i, arm in enumerate(("targeted", "general")):
        group = s["arms"][arm]
        d = group["stages"]["delayed"]
        assert cells(page.locator("#means"))[i] == [
            f'{d["complete"]} / {d["assigned"]}', str(d["excluded"]),
            "—" if d["mean"] is None else f'{d["mean"]:.2f}']
        assert [row[i] for row in cells(page.locator("#exclusions"))] == [
            str(d["exclusions"][k]) for k in ("missed", "outstanding", "partial", "missing_decision", "missing_reason",
                                             "unavailable", "pending", "disputed")]
        assert cells(page.locator(".decisions").nth(i)) == [
            [f'{stage["correct"]} / {stage["decisions"]}', str(stage["missing"])]
            for stage in (group["stages"][k] for k in ("baseline", "immediate", "delayed", "retention"))]
        p = group["practice"]
        assert [row[i] for row in cells(page.locator("#practice"))] == [
            str(p["expected"]), f'{p["first_correct"]} / {p["first"]}', f'{p["final_correct"]} / {p["final"]}',
            str(p["kept"]), str(p["revised"]), str(p["changed"]), str(p["pending"]),
            *["—" if p[k] is None else f"{p[k]:.2f}" for k in ("first_confidence", "final_confidence")]]
    for i, a in enumerate(s["agreement"].values()):
        assert cells(page.locator("#agreement"))[i] == [
            f'{a["agreed"]} / {a["paired"]}', "—" if not a["paired"] else f'{a["proportion"]:.0%}',
            "—" if a["kappa"] is None else f'{a["kappa"]:.3f}']
    if s["difference"] is None:
        expect(page.locator(".difference")).to_have_count(0)
    else:
        expect(page.locator(".difference")).to_contain_text(f'{s["difference"]:+.2f} points')


@pytest.mark.parametrize("width,height", [(1440, 900), (1024, 768), (390, 844), (320, 640)])
def test_keyboard_and_table_reflow(page, width, height):
    page.set_viewport_size(dict(width=width, height=height))
    page.goto("/")
    page.get_by_role("link", name="Synthetic lecturer report").click()
    # Navigation can commit before report.css is applied at narrow widths.
    page.wait_for_url("**/report", wait_until="load")
    check_width(page)
    for element in page.locator("a, summary").all():
        page.keyboard.press("Tab")
        expect(element).to_be_focused()
        assert element.evaluate("e => getComputedStyle(e).outlineStyle !== 'none'")
        if element.evaluate("e => e.tagName === 'SUMMARY'"):
            page.keyboard.press("Enter")
    assert page.locator("details[open]").count() == 2
    check_width(page)
    for table in page.locator("table").all():
        assert table.locator("caption").count() == 1
        assert table.locator("th:not([scope])").count() == 0
        assert table.evaluate("t => t.getBoundingClientRect().right <= t.closest('section').getBoundingClientRect().right")
    page.keyboard.press("Space")
    assert page.locator("details[open]").count() == 1


def test_no_live_source_or_active_assessment_access(page):
    assert page.request.get("/report?example=study").status == 422
    assert page.request.get("/report/example.json?study=1").status == 422
    before = page.request.get("/report/example.json").body()
    page.goto("/simulation")
    assert page.request.post("/simulation/start", data={"confirm": "synthetic-only", "review": True}).status == 204
    for path in ("/report", "/report/example.json?example=complete"):
        denied = page.request.get(path)
        assert denied.status == 403 and "attachment" not in denied.headers
        assert b"marks" not in denied.body()
    page.context.clear_cookies()
    assert page.request.get("/report/example.json").body() == before
