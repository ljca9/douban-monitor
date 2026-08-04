from pathlib import Path
from playwright.sync_api import sync_playwright

import sys
sys.stdout.reconfigure(encoding="utf-8")

COOKIE_FILE = Path("cookies/douban.json")


class DoubanParser:

    def __init__(self):
        self.playwright = None
        self.browser = None
        self.context = None

    def start(self):
        self.playwright = sync_playwright().start()

        self.browser = self.playwright.chromium.launch(
            headless=True
        )

        self.context = self.browser.new_context(
            storage_state=str(COOKIE_FILE)
        )

    def close(self):
        if self.browser:
            self.browser.close()

        if self.playwright:
            self.playwright.stop()

    def fetch_latest(self, url):

        page = self.context.new_page()

        page.goto(
            url,
            wait_until="networkidle"
        )



        page.wait_for_selector(
            "div.new-status.status-wrapper"
        )

        card = page.locator(
            "div.new-status.status-wrapper"
        ).first

        sid = card.get_attribute("data-sid")

        page.close()

        return sid

if __name__ == "__main__":

    parser = DoubanParser()

    parser.start()

    latest = parser.fetch_latest(
        "https://www.douban.com/people/121778568/statuses"
    )

    parser.close()

    print("=" * 60)

    print(latest)