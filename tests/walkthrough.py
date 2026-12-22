"""Paced, synthetic demo rehearsal against the local preview. Run separately from pytest."""

import sys
from time import monotonic, sleep

from playwright.sync_api import expect, sync_playwright


def rehearse(page, port):
    start = monotonic()

    def pause(seconds, step):
        print(f"{monotonic() - start:.1f}s  {step}", flush=True)
        sleep(seconds)

    def choose(decision, reason):
        for value in (decision, "Uncertain", "4"):
            page.locator(f'[value="{value}"]').check()
        page.locator("#reason").press_sequentially(reason, delay=130)
        page.locator("[value=predict]").click()
        expect(page.locator("#review")).to_be_visible()
        pause(7, "Reflect")
        page.locator("[value=keep]").click()
        expect(page.locator(".trace")).to_be_visible()

    assert page.goto(f"http://127.0.0.1:{port}/").ok
    expect(page.locator("#choice")).to_be_visible()
    first_attempt = page.locator(".lab").get_attribute("data-attempt")
    listing = page.locator(".listing > pre").all_text_contents()
    assert len(listing) == 2
    pause(20, "Inspect A")
    page.locator("#guide-open").click()
    pause(10, "Read pointer guide")
    page.keyboard.press("Escape")
    choose("Safe", "Only the array changes.")
    pause(7, "Compare the first writes")
    for index in (1, 2):
        page.get_by_label(f"Index {index}", exact=True).check()
        pause(4, f"Inspect index {index}")
    expect(page.locator(".outputs:visible")).to_contain_text("Both finish at [4, 5, 6]")
    native = "Native C matched" in page.locator("#engine").inner_text()
    page.locator("[value=finish]").click()
    expect(page.locator("[value=next]")).to_be_visible()
    if native:
        expect(page.locator("#benchmark")).to_contain_text("0.98118")
        page.locator("#benchmark summary").click()
        expect(page.locator("#benchmark pre").first).to_be_visible()
        pause(15, "Read A debrief and captured compiler evidence")
    else:
        expect(page.locator("#benchmark")).to_have_count(0)
        expect(page.locator("#prediction")).to_contain_text("Timing unavailable")
        pause(15, "Read A debrief without timing")
    page.locator("[value=next]").click()
    expect(page.locator("main")).to_have_attribute("data-mission", "sensor-b-v1")
    assert page.locator(".listing > pre").all_text_contents() == listing
    pause(14, "Inspect B")
    choose("Unsafe", "The first write changes the next load.")
    page.get_by_label("One reading", exact=True).check()
    expect(page.locator(".outputs:visible")).to_contain_text("Both finish at [4]")
    expect(page.locator("#engine")).to_contain_text("Timing blocked for B")
    pause(10, "Explain the accidental match")
    page.get_by_label("Three readings", exact=True).check()
    pause(7, "Follow the shared write")
    page.get_by_label("Index 1", exact=True).check()
    expect(page.locator(".iteration:visible")).to_contain_text("First difference")
    expect(page.locator(".outputs:visible")).to_contain_text("[4, 7, 8] Proposed [4, 5, 6]")
    pause(12, "Explain the first difference")
    page.locator("[value=finish]").click()
    expect(page.locator("#rule")).to_be_visible()
    expect(page.locator("#benchmark")).to_have_count(0)
    page.locator(".review summary").last.click()
    pause(21, "Review decisions and form a rule")
    page.locator("#rule").press_sequentially("Check whether a write can change a later read.", delay=130)
    page.locator("[value=reflect]").click()
    expect(page.locator("#own-rule")).to_contain_text("Check whether")
    pause(6, "Review the rule")
    page.locator("[value=reset]").click()
    expect(page.locator("#choice")).to_be_visible()
    expect(page.locator("main")).to_have_attribute("data-mission", "sensor-a-v1")
    expect(page.locator("input:checked")).to_have_count(0)
    assert page.locator(".lab").get_attribute("data-attempt") != first_attempt
    pause(0, "Fresh A")


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        print(f"Chromium {browser.version}")
        rehearse(browser.new_page(viewport={"width": 1440, "height": 900}),
                 int(sys.argv[1]) if len(sys.argv) > 1 else 8003)
        browser.close()
