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
                    assert page.evaluate("Array.from(document.images).every(i => i.complete && i.naturalWidth > 0)"), path
                page.goto(base + "/", wait_until="load")
                page.locator('a[href="#work"]').first.click()
                assert page.evaluate("location.hash") == "#work"
                page.locator('a[href="cv.html"]').first.click()
                assert page.url.endswith("/cv.html")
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
