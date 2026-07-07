# the environment: one browser session — shared by naive.py and baby_harness.py
from playwright.sync_api import sync_playwright


class Session:
    def open(self):
        self._pw = sync_playwright().start()
        self.page = self._pw.chromium.launch(headless=False).new_page()

    def close(self):
        self._pw.stop()

    def navigate(self, url):
        self.page.goto(url, timeout=15000)
        return f"at {self.page.url}"

    def get_text(self):
        return self.page.inner_text("body")[:3000]

    def fill(self, selector, value):
        self.page.fill(selector, value, timeout=5000)
        return f"filled {selector}"

    def click(self, selector):
        self.page.click(selector, timeout=5000)
        return f"clicked {selector} - now at {self.page.url}"

    def query(self, selector):
        loc = self.page.locator(selector).first
        return loc.inner_text(timeout=3000) if loc.count() else "(no match)"
