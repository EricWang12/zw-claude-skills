# /// script
# dependencies = ["playwright>=1.49"]
# ///
"""Look at a page before it is published: one screenshot per <section>, at 1920, 1360, 720 and 400 px, light and dark.

uv run shots.py PAGE_FOLDER OUT_FOLDER          (PAGE_FOLDER holds index.html, or give another .html file)

Prints, per width and theme: how tall the sections are, sideways scroll (must be 0), and every script or load error (must
be none). Then open every picture: what overlaps, is cut off or cannot be read shows only there.
Browser: CHROME, or a headless Chromium that Playwright has already installed (playwright install chromium-headless-shell).
"""
import os
import re
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

VIEWS = [(1920, 1080, "light"), (1360, 800, "light"), (1360, 800, "dark"), (720, 900, "light"), (400, 860, "light"), (400, 860, "dark")]
AT_ONCE = 2  # browsers side by side; more of them time out on a busy machine
PATIENCE = 90_000  # ms for one page load or screenshot


class Files(SimpleHTTPRequestHandler):
    """Static files with byte ranges: a video cannot be shown at a chosen time without them."""

    def log_message(self, *args):
        pass

    def do_GET(self):
        path, wanted = Path(self.translate_path(self.path)), re.match(r"bytes=(\d+)-(\d*)$", self.headers.get("Range", ""))
        if not wanted or not path.is_file():
            return super().do_GET()
        data = path.read_bytes()
        first, last = int(wanted[1]), min(int(wanted[2] or len(data) - 1), len(data) - 1)
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(str(path)))
        self.send_header("Content-Range", f"bytes {first}-{last}/{len(data)}")
        self.send_header("Content-Length", str(last - first + 1))
        self.end_headers()
        self.wfile.write(data[first:last + 1])


class Server(ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, *args):
        pass  # the browser hangs up on videos it no longer needs


def browser():
    if os.environ.get("CHROME"):
        return os.environ["CHROME"]
    homes = [os.environ.get("PLAYWRIGHT_BROWSERS_PATH"), Path.home() / ".cache/ms-playwright", Path.home() / "Library/Caches/ms-playwright"]
    found = [p for home in homes if home for p in Path(home).glob("chromium_headless_shell-*/*/*headless*shell") if p.is_file()]
    return str(max(found)) if found else None  # None: the one that belongs to this Playwright


def look(url, out, view):
    width, height, theme = view
    wrong = []
    with sync_playwright() as p:
        chrome = p.chromium.launch(executable_path=browser(), args=["--no-sandbox", "--autoplay-policy=no-user-gesture-required"])
        page = chrome.new_page(viewport={"width": width, "height": height}, color_scheme=theme)
        page.set_default_timeout(PATIENCE)
        page.on("pageerror", lambda e: wrong.append(str(e)[:200]))
        page.on("console", lambda m: m.type == "error" and wrong.append(m.text[:200]))
        page.on("response", lambda r: r.status >= 400 and wrong.append(f"{r.status} {r.url[-80:]}"))
        page.goto(url, wait_until="load")
        page.wait_for_timeout(1500)
        page.add_style_tag(content="html{scroll-behavior:auto!important}")
        sections = page.locator("section")
        for i in range(sections.count()):
            sections.nth(i).evaluate("s => s.scrollIntoView()")
            page.wait_for_timeout(1100)
            page.screenshot(path=out / f"{width}_{theme}_{i + 1}.png")
        tall = page.evaluate("[...document.querySelectorAll('section')].map(s => s.offsetHeight)")
        aside = page.evaluate("document.documentElement.scrollWidth - innerWidth")
        chrome.close()
    return f"{width} {theme}: screen {height}, sections {tall}, sideways {aside}, errors {wrong or 'none'}"


def main():
    page, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    folder, name = (page, "index.html") if page.is_dir() else (page.parent, page.name)
    out.mkdir(parents=True, exist_ok=True)
    server = Server(("127.0.0.1", 0), partial(Files, directory=str(folder)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}/{name}"
    with ThreadPoolExecutor(AT_ONCE) as pool:
        for line in pool.map(lambda view: look(url, out, view), VIEWS):
            print(line)
    print("pictures:", out)


if __name__ == "__main__":
    main()
