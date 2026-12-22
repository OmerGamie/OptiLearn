"""Synthetic protocol through real loopback HTTP and Chromium."""

import os
from uuid import uuid4

from playwright.sync_api import expect
import pytest

from optilearn import local_tutor, train_tutor, tutor
from optilearn.assessment import ITEMS
from optilearn.web import app, SIMULATION
from test_mission import ROOT, browser, check_width, origin, page

pytestmark = pytest.mark.browser


def walk(page, width, height, *, keyboard=False, capture=False, inspect=None):
    page.set_viewport_size(dict(width=width, height=height))
    loc = page.locator
    press = page.keyboard.press
    seen = []
    prompts = []

    def shot(label):
        check_width(page)
        if capture:
            page.mouse.move(0, 0)
            page.screenshot(path=ROOT / f"docs/evidence/p42-{label}-{width}.png", full_page=True)

    def hit(selector, *, navigate=False, radio=False):
        target = loc(selector)
        expect(target).to_be_visible()
        if keyboard:
            for _ in range(42):
                if target.evaluate("el => document.activeElement === el"):
                    break
                press("Tab")
            expect(target).to_be_focused()

        def activate():
            if keyboard:
                press("Space" if radio else "Enter")
            else:
                target.click()

        if navigate:
            with page.expect_navigation(wait_until="load"):
                activate()
        else:
            activate()

    def write(selector, value):
        if keyboard:
            press("Tab")
            expect(loc(selector)).to_be_focused()
            page.keyboard.insert_text(value)
        else:
            loc(selector).fill(value)

    def assess(phase):
        for index in (1, 2):
            expect(loc("main")).to_have_attribute("data-phase", phase)
            expect(loc(".sim-heading")).to_contain_text(f"Task {index} of 2")
            text = loc("main").inner_text()
            item, = [i for i in ITEMS.values() if i.title in text and i.storage in text]
            seen.append(item.id)
            assert loc(".item pre").text_content() == item.listing
            assert all(q.text not in text for q in tutor.BANK.values())
            for secret in ("#engine", "#benchmark", "#tutor-prompt", ".trace", "#guide-open", ".history"):
                expect(loc(secret)).to_have_count(0)
            check_width(page)
            if inspect and index == 1:
                inspect(phase)
            if index == 1 and (phase, width) in (("baseline", 1440), ("delayed", 390)):
                shot(phase)
            hit("[name=decision][value=Safe]", radio=True)
            write("#explanation", "A store can affect the later read." if index == 1 else "x" * 500)
            hit("#assessment button", navigate=True)

    page.goto("/simulation")
    expect(loc("#start")).to_be_visible()
    if inspect:
        inspect("welcome")
    hit("[name=review]", radio=True)
    hit("#start button", navigate=True)
    assess("baseline")
    for letter in ("a", "b"):
        expect(loc("main")).to_have_attribute("data-mission", f"sensor-{letter}-v1")
        expect(loc(".sim-banner")).to_contain_text("Synthetic")
        if width == 1440 and letter == "a":
            shot("prediction")
        hit("[name=prediction][value=Safe]", radio=True)
        hit("[name=speed][value=Faster]", radio=True)
        hit("[name=confidence][value='1']", radio=True)
        write("#reason", "The pointer stays the same.")
        hit("[value=predict]")
        expect(loc("#tutor-prompt")).to_be_visible()
        prompts.append(loc("#tutor-prompt").inner_text())
        expect(loc("#tutor-prompt")).to_have_count(1)
        expect(loc("[value=reset]")).to_have_count(0)
        if letter == "b":
            hit("#edit")
            if keyboard:
                press("ArrowRight")
                press("Tab")
                press("Tab")
            else:
                loc("[name=prediction][value=Unsafe]").check()
            write("#reason", "The first write can change a later read.")
            hit("[value=revise]")
            expect(loc("#trace-heading")).to_be_focused()
            expect(loc("#engine")).to_contain_text("Timing blocked for B")
            if keyboard:
                press("Tab")
                press("Tab")
                press("ArrowRight")
            else:
                page.get_by_label("Index 1", exact=True).check()
            expect(loc(".iteration:visible")).to_contain_text("First difference")
            if width == 1440:
                shot("divergence")
        else:
            hit("[value=keep]")
        hit("[value=finish]")
        if letter == "a":
            hit("[value=next]")
    expect(loc("#rule")).to_be_visible()
    if width == 1024:
        shot("results")
    if keyboard:
        press("Tab")
        press("Tab")
    write("#rule", "Check writes before caching.")
    hit("[value=reflect]")
    hit("[data-control=immediate]", navigate=True)
    assess("immediate")
    hit("[data-control=day20]", navigate=True)
    expect(loc("h1")).to_have_text("Day 20 of 21")
    expect(loc("[data-control=follow]")).to_have_count(0)
    if inspect:
        inspect("clock")
    if width == 1024:
        shot("clock")
    page.reload()
    hit("[data-control=day21]", navigate=True)
    hit("[data-control=follow]", navigate=True)
    assess("delayed")
    assess("retention")
    expect(loc("h1")).to_have_text("Dry run complete")
    assert set(seen) == set(ITEMS) and len(seen) == 8
    return seen, prompts


@pytest.mark.parametrize("width,height", [(1440, 900), (1024, 768), (390, 844), (720, 450)])
def test_walk(page, width, height, monkeypatch):
    model = local_tutor.decode(train_tutor.train(train_tutor.split()[0]))
    monkeypatch.setattr(app.state.study, "model", model)
    seen, prompts = walk(page, width, height, keyboard=width == 720,
                         capture=os.getenv("OPTILEARN_CAPTURE") == "p42")
    token = next(c["value"] for c in page.context.cookies() if c["name"] == SIMULATION)
    run = app.state.study.get(token)
    assert run.phase == "complete" and tuple(seen) == run.allocation.tasks
    expected = "pointer" if run.allocation.condition == "targeted" else "general"
    assert prompts == [tutor.BANK[expected].text] * 2
    assert len(page.context.cookies()) == 1
    assert page.evaluate("localStorage.length + sessionStorage.length") == 0


def test_server_isolation(page, monkeypatch):
    page.goto("/")
    free = page.locator(".lab").get_attribute("data-attempt")
    response = page.goto("/simulation")
    assert response.headers["cache-control"] == "no-store"
    cookies = page.context.cookies()
    assert {c["name"] for c in cookies} == {"optilearn_practice", "optilearn_synthetic"}
    assert len({c["value"] for c in cookies}) == 2
    assert all(c["httpOnly"] and c["sameSite"] == "Strict" for c in cookies)
    for path in ("/data/practice.sqlite3", "/data/synthetic-study.sqlite3",
                 "/build/reviewer-one.json", "/build/marks-two.json", "/build/tutor-v1.json"):
        assert page.request.get(path).status == 404
    post = page.request.post
    start = dict(confirm="synthetic-only", review=False)
    assert post("/simulation/start", data=start | {"condition": "targeted"}).status == 422
    assert post("/simulation/start", data=start).status == 204
    page.reload()
    step = page.locator("#sim-controls").get_attribute("data-step")
    assert post("/simulation/start", data=start | {"review": True}).status == 204
    assert page.request.get("/").url.endswith("/simulation")
    assert page.request.get("/simulation?phase=delayed").status == 409
    assert page.request.get("/simulation/review").status == 404

    def forbidden(*args, **kwargs):
        pytest.fail("Unaided task reached practice")

    monkeypatch.setattr(tutor, "select", forbidden)
    monkeypatch.setattr(tutor, "resume", forbidden)
    monkeypatch.setattr("optilearn.web.check", forbidden)
    fields = dict(action="predict", attempt=step, submission=str(uuid4()), reason="private-input-marker",
                  answer=dict(prediction="Safe", speed="Faster", confidence=1))
    for url, body in [("/simulation/practice", fields), ("/practice", fields | {"attempt": free}),
                      ("/practice/export", dict(attempt=free, format="json"))]:
        response = post(url, data=body)
        assert response.status == 409 and "private-input-marker" not in response.text()
    for action in ("day21", "follow", "immediate", "miss"):
        assert post("/simulation/control", data=dict(step=step, action=action)).status == 409
    answer = dict(step=step, decision="Unsure", reason="private-input-marker")
    for field in ("question", "prompt", "feedback", "item", "mode", "score", "review"):
        assert post("/simulation/answer", data=answer | {field: True}).status == 422
    assert post("/simulation/answer", data=answer).status == 204
    assert post("/simulation/answer", data=answer).status == 409
    page.reload()
    assert "private-input-marker" not in page.content()
    assert b"private-input-marker" not in app.state.study.path.read_bytes()
    assert page.locator("#sim-controls").get_attribute("data-step") != step
    page.locator("#sim-controls summary").click()
    page.once("dialog", lambda dialog: dialog.accept())
    page.locator("[data-control=withdraw]").click()
    expect(page.locator("#start")).to_be_visible()
    page.goto("/")
    expect(page.locator(".lab")).to_have_attribute("data-attempt", free)
