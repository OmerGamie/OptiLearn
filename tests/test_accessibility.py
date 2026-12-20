"""Whole-journey accessibility checks on a disposable server with external traffic blocked."""

import json
import os
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect
import pytest

from optilearn import native
from test_mission import ROOT, browser, check_width, fill_prediction, origin, page
from test_simulation import walk

pytestmark = pytest.mark.browser


@pytest.mark.parametrize("width,height", [(1440, 900), (1024, 768), (390, 844)])
def test_local_journey(page, origin, width, height):
    external = []
    failures = []
    axe = os.getenv("OPTILEARN_AXE")
    capture = os.getenv("OPTILEARN_CAPTURE") == "p51"
    page.set_viewport_size(dict(width=width, height=height))

    def loopback(route):
        if route.request.url.startswith(origin + "/"):
            route.continue_()
        else:
            external.append(urlsplit(route.request.url).netloc)
            route.abort()

    page.context.route("**/*", loopback)
    if axe:
        page.context.add_init_script(path=Path(axe))
    loc = page.locator

    def inspect(name):
        check_width(page)
        if name in ("baseline", "immediate", "delayed", "retention"):
            assert loc(".item pre").evaluate("e => e.scrollWidth <= e.clientWidth")
        if capture:
            page.mouse.move(0, 0)
            page.screenshot(path=ROOT / f"build/p51-after/{name}-{width}.png", full_page=name != "privacy")
        if axe:
            findings = page.evaluate("""async () => {
                const {violations} = await axe.run(document, {
                    runOnly: {type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']}
                });
                return violations.map(v => [v.id, v.nodes.map(n=>n.target.join(' ')).slice(0,4)]);
            }""")
            if findings:
                failures.append((name, findings))

    page.goto("/")
    expect(loc("#choice")).to_be_visible()
    inspect("prediction")
    loc("#guide-open").click()
    inspect("guide")
    page.keyboard.press("Escape")
    loc("#data-open").click()
    inspect("privacy")
    page.keyboard.press("Escape")
    for mission in ("A", "B"):
        fill_prediction(page, "A store might change the value.", "Safe")
        loc("[value=predict]").click()
        expect(loc("#question")).to_be_focused()
        if mission == "A":
            inspect("reflection")
            loc("[value=keep]").click()
        else:
            loc("#edit").click()
            loc("[value=Unsafe]").check()
            loc("#reason").fill("The first write can change a later read.")
            inspect("revision")
            loc("[value=revise]").click()
        expect(loc("#trace-heading")).to_be_focused()
        page.get_by_label("Index 1", exact=True).check()
        inspect("trace" if mission == "A" else "divergence")
        loc("[value=finish]").click()
        if mission == "A":
            expect(loc("[value=next]")).to_be_visible()
            if loc("#benchmark").count():
                loc("#benchmark summary").click()
            inspect("debrief")
            loc("[value=next]").click()
    expect(loc("#rule")).to_be_visible()
    inspect("results")
    loc("#rule").fill("Check which writes can change a later read.")
    loc("[value=reflect]").click()
    expect(loc("#own-rule")).to_be_visible()
    loc("[value=reset]").click()
    expect(loc("#choice")).to_be_visible()

    page.goto("/report")
    for toggle in loc("summary").all():
        toggle.click()
    inspect("report")
    page.get_by_role("link", name="Empty").click()
    inspect("empty")
    walk(page, width, height, inspect=inspect)
    inspect("completed")
    assert not external
    assert not failures, failures


def test_practice_accessibility_tree_and_keyboard_recovery(page):
    page.goto("/")
    loc = page.locator
    assert page.evaluate("matchMedia('(prefers-reduced-motion: reduce)').matches")
    assert "Your prediction" in page.title()
    expect(loc("#question")).to_have_accessible_description("Step 1 of 4")
    tree = loc("main").aria_snapshot()
    for name in ('region "Original C code, changed lines 3"', 'group "Confidence in your decision"',
                 'radio "1 Not confident"', 'radio "5 Very confident"', 'textbox "Your reason'):
        assert name in tree
    page.keyboard.press("Tab")
    page.keyboard.press("Enter")
    expect(loc("#prediction")).to_be_focused()
    page.keyboard.press("Tab")
    expect(loc("[value=Safe]")).to_be_focused()
    loc("#data-open").click()
    page.route("**/practice/privacy", lambda route: route.abort(), times=1)
    loc("#permission").click()
    expect(loc("#data-reload")).to_be_focused()
    expect(loc("#data-status")).to_contain_text("Reload")
    page.keyboard.press("Enter")
    expect(loc("#choice")).to_be_visible()
    fill_prediction(page, "x" * 500)
    pending = []
    page.route("**/practice", pending.append, times=1)
    loc("[value=predict]").click()
    expect(loc("#status")).to_be_focused()
    expect(loc("#status")).to_be_in_viewport()
    expect(loc("#status")).to_have_text("Saving your step…")
    pending[0].continue_()
    expect(loc("#question")).to_be_focused()
    expect(loc("#question")).to_have_accessible_description("Step 2 of 4 " + loc("#tutor-prompt").inner_text())
    assert loc(".reason").evaluate("e => e.scrollHeight <= e.clientHeight")
    loc("[value=keep]").click()
    expect(loc("#trace-heading")).to_be_focused()
    expect(loc("#trace-heading")).to_have_accessible_description(loc("#engine").inner_text())
    page.get_by_label("Index 1", exact=True).check()
    live = loc("#trace-update")
    expect(live).to_have_attribute("aria-atomic", "true")
    expect(live).to_contain_text("Index 1")
    assert "Before" not in live.inner_text()


def test_simulation_script_and_lost_response(page):
    page.route("**/simulation.js", lambda route: route.abort(), times=1)
    page.goto("/simulation")
    loc = page.locator
    expect(loc("#start")).to_be_hidden()
    loc("#sim-loading a").click()
    expect(loc("#start")).to_be_visible()
    loc("#start button").click()
    expect(loc("#assessment")).to_be_visible()
    assert "Task 1 of 2" in page.title()
    expect(loc("#assessment")).to_have_accessible_description(loc("#task-question").inner_text())
    loc("[value=Unsure]").check()
    loc("#explanation").fill("z" * 500)
    pending = []
    page.route("**/simulation/answer", pending.append, times=1)
    loc("#assessment button").click()
    expect(loc("#sim-status")).to_be_focused()
    expect(loc("#sim-status")).to_be_in_viewport()
    expect(loc("#sim-status")).to_contain_text("Saving")
    assert pending[0].fetch().status == 204
    pending[0].abort()
    expect(loc(".sim-error a")).to_be_focused()
    assert "z" * 10 not in loc(".sim-error").inner_text()
    page.keyboard.press("Enter")
    expect(loc(".sim-heading")).to_contain_text("Task 2 of 2")
    expect(loc("#explanation")).to_have_value("")
    assert "Task 2 of 2" in page.title()


def test_timing_chart_and_equivalent_table(page):
    page.goto("/")
    fill_prediction(page)
    for action in ("predict", "keep", "finish"):
        page.locator(f"[value={action}]").click()
    expect(page.locator("[value=next]")).to_be_visible()
    if not native._RUNNER.exists():
        expect(page.locator("#prediction")).to_contain_text("Timing unavailable")
        expect(page.locator(".timings")).to_have_count(0)
        return
    data = json.loads((ROOT / "docs/evidence/p22-captured-a.json").read_text())["summary"]
    expect(page.locator("#benchmark")).to_contain_text("Ratio of medians (original ÷ proposed) 0.98118")
    chart = page.locator(".timings")
    assert chart.locator(".scale span").all_inner_texts() == ["3.4", "3.65", "3.9"]
    table = page.locator("#benchmark table").aria_snapshot()
    for i, key in enumerate(("original_ns", "candidate_ns")):
        row = chart.locator(".interval").nth(i)
        for line, coord, metric in ((".spread", "x1", "q1"), (".median", "x1", "median"), (".spread", "x2", "q3")):
            value = data[key][metric] / 1e6
            assert f"{value:.4f}" in table
            position = float(row.locator(line).get_attribute(coord).removesuffix("%"))
            assert position == pytest.approx(100 * (value - 3.4) / 0.5, abs=.001)


def test_forced_colours_and_report_keyboard(page):
    page.emulate_media(forced_colors="active")
    page.goto("/")
    page.locator("[value=Safe]").check()
    assert page.locator("[value=Safe]").evaluate("e => getComputedStyle(e.parentNode).borderStyle") == "double"
    page.goto("/report")
    page.keyboard.press("Tab")
    page.keyboard.press("Enter")
    expect(page.locator("#primary")).to_be_focused()
    page.keyboard.press("Tab")
    expect(page.locator("#primary summary")).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.locator("#exclusions")).to_be_visible()
    assert 'table "First applicable reason per learner"' in page.locator("#primary").aria_snapshot()
