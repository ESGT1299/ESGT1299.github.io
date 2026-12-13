"""Browser smoke checks for the static portfolio; no external network required."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}"
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            for width, height in [(375, 812), (768, 1024), (1440, 900)]:
                page = browser.new_page(viewport={"width": width, "height": height})
                page.route("**/*", lambda route: route.continue_() if route.request.url.startswith(base + "/") else route.abort())
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                for path in ("/", "/cv.html"):
                    response = page.goto(base + path, wait_until="load")
                    assert response and response.ok, path
                    page.locator("h1").first.wait_for(state="visible")
                    page.evaluate("Promise.all(Array.from(document.images, i => { i.loading = 'eager'; return i.decode(); }))")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), (width, path, "horizontal overflow")
                    page.keyboard.press("Tab")
                    assert page.evaluate("document.activeElement.matches('.skip')"), (width, path, "keyboard skip link")
                    page.keyboard.press("Enter")
                    assert page.evaluate("document.activeElement.id === 'main'"), (width, path, "skip link focus")
                    assert page.evaluate("Array.from(document.images).every(i => i.complete && i.naturalWidth > 0)"), path
                page.goto(base + "/", wait_until="load")
                page.get_by_role("link", name="See selected work").click()
                assert page.evaluate("location.hash") == "#work"
                first_summary = page.locator(".project summary").first
                first_summary.click()
                assert first_summary.locator("..").get_attribute("open") is not None
                page.get_by_role("link", name="Read the risk case study").click()
                assert page.evaluate("location.hash") == "#case-study"
                assert page.get_by_role("link", name="Review the tested risk methodology").is_visible()
                assert page.get_by_text("Historical Tableau demo.", exact=True).is_visible()
                page.locator('a[href="cv.html"]').first.click()
                assert page.url.endswith("/cv.html")
                page.evaluate("window.print = () => { window.cvPrintRequested = true; }")
                page.get_by_role("button", name="Print / Save as PDF").click()
                assert page.evaluate("window.cvPrintRequested === true")
                with page.expect_download() as download:
                    page.get_by_role("link", name="Download HTML").click()
                assert download.value.suggested_filename.endswith(".html")
                assert not errors, errors
                print(f"PASS: {width}x{height}, home and CV, images, navigation and overflow")
                page.close()
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join()

if __name__ == "__main__":
    main()
