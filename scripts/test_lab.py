"""Optional browser regression tests for the Lab and language/theme controls."""
import math
import threading
from http.server import ThreadingHTTPServer

from playwright.sync_api import expect, sync_playwright
from preview import PREFIX, PreviewHandler


class QuietPreview(PreviewHandler):
    def log_message(self, *args):
        pass


def check_demos(page, it):
    def number(x):
        return str(x).replace(".", ",") if it else str(x)

    sales = page.locator("#sales")
    store = sales.locator('input[name="store"]')
    expect(store).to_have_value("40")
    expect(sales.locator("[data-delta]")).to_have_text("+4%")
    sales.locator("[data-target]").click()
    expect(store).to_have_value("50")
    expect(sales.locator("[data-total]")).to_have_text("€166.000" if it else "€166,000")
    expect(sales.locator("[data-delta]")).to_have_text("+" + number(10.7) + "%")
    store.press("Home")
    expect(sales.locator("[data-delta]")).to_have_text("-" + number(9.3) + "%")
    store.press("End")
    expect(sales.locator("[data-delta]")).to_have_text("+24%")
    sales.locator("[type=reset]").click()
    expect(store).to_have_value("40")
    expect(sales.locator("[data-delta]")).to_have_text("+4%")

    schema = page.locator("#schema")
    expect(schema.locator("tbody tr")).to_have_count(8)
    expect(schema.locator("td.null-value")).to_have_count(2)
    schema.locator('[name="filterBy"]').select_option("B")
    expect(schema.locator("tbody tr")).to_have_count(3)
    expect(schema.locator("[data-insight]")).to_contain_text(
        "Valori distinti 1 · Mancanti 1" if it else "Distinct values 1 · Missing 1"
    )
    schema.locator('[name="column"]').select_option("1")
    expect(schema.locator("[data-insight]")).to_contain_text(
        "Valori distinti 2 · Mancanti 0" if it else "Distinct values 2 · Missing 0"
    )
    schema.locator("[type=reset]").click()
    expect(schema.locator("tbody tr")).to_have_count(8)

    risk = page.locator("#risk")
    sigma = risk.locator("[data-total]")
    expect(sigma).to_have_text(number(round(math.hypot(5, 10), 2)) + "%")
    risk.locator("[name=correlation]").press("Home")
    expect(sigma).to_have_text("5%")
    risk.locator("[name=correlation]").press("End")
    expect(sigma).to_have_text("15%")
    risk.locator("[name=weight]").press("Home")
    expect(sigma).to_have_text("20%")
    risk.locator("[name=weight]").press("End")
    expect(sigma).to_have_text("10%")
    risk.locator("[type=reset]").click()
    expect(sigma).to_have_text(number(11.18) + "%")

    series = page.locator("#series")
    terms = series.locator("[name=terms]")
    terms.press("Home")
    expect(series.locator("[data-total]")).to_have_text("1")
    terms.press("End")
    total = sum(1 / k**2 for k in range(1, 101))
    expect(series.locator("[data-total]")).to_have_text(number(round(total, 6)))
    expect(series.locator("[data-insight]")).to_contain_text(number(round(math.pi**2 / 6 - total, 6)))
    series.locator("[type=reset]").click()
    expect(terms).to_have_value("10")
    for path in page.locator("[data-path]").all():
        data = path.get_attribute("d")
        assert data.startswith("M") and "NaN" not in data and "Infinity" not in data


def run(base):
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        errors = []
        for width, height in ((1280, 800), (390, 844), (320, 640)):
            page = browser.new_page(viewport={"width": width, "height": height},
                                    color_scheme="light", reduced_motion="reduce")
            page.set_default_timeout(5000)
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.on("request", lambda r: None if r.url.startswith(base) else errors.append(r.url))
            page.goto(base + "lab.html")
            root = page.locator("html")
            theme = page.locator(".theme-switch")
            expect(root).to_have_attribute("data-theme", "light")
            page.emulate_media(color_scheme="dark")
            expect(root).to_have_attribute("data-theme", "dark")
            theme.click()
            expect(root).to_have_attribute("data-theme", "light")
            page.reload()
            expect(theme).to_have_attribute("aria-pressed", "false")
            check_demos(page, False)
            page.locator('.lab-jump a[href="#risk"]').click()
            page.locator(".language-switch").click()
            expect(page).to_have_url(base + "it-lab.html#risk")
            expect(root).to_have_attribute("lang", "it")
            expect(root).to_have_attribute("data-theme", "light")
            theme.click()
            expect(theme).to_have_attribute("aria-pressed", "true")
            check_demos(page, True)
            page.locator('#risk .experiment-copy a').click()
            expect(page).to_have_url(base + "it-project-portfolio-optimizer.html")
            expect(root).to_have_attribute("data-theme", "dark")
            expect(page.locator("form[data-demo=risk]")).to_be_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            page.close()
        page = browser.new_page(java_script_enabled=False)
        for prefix in ("", "it-"):
            page.goto(base + prefix + "lab.html")
            expect(page.locator(".demo-fallback:visible")).to_have_count(4)
            expect(page.locator(".demo:visible")).to_have_count(0)
            expect(page.locator(".language-switch")).to_be_visible()
        browser.close()
        assert not errors, errors
    print("Lab calculations, keyboard, reset, language, theme and static alternatives passed.")


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 0), QuietPreview) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            run(f"http://127.0.0.1:{server.server_port}{PREFIX}")
        finally:
            server.shutdown()
            thread.join()
