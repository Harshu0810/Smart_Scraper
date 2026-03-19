import asyncio
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
import requests
from bs4 import BeautifulSoup
from .utils import logger, retry, is_allowed_by_robots, rate_limit

class Scraper:
    def __init__(self, use_playwright=False, headless=True):
        self.use_playwright = use_playwright
        self.headless = headless
        self.playwright = None
        self.browser = None
        self.page = None
        if use_playwright:
            self._start_playwright()

    def _start_playwright(self):
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=self.headless)
        self.page = self.browser.new_page()

    def close(self):
        if self.page:
            self.page.close()
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()

    @retry(max_attempts=3)
    @rate_limit(min_interval=1.0)
    def fetch(self, url: str, wait_for_selector: str = None, screenshot_on_error=False):
        """Fetch page content. Returns HTML string or raises exception."""
        if not is_allowed_by_robots(url):
            raise PermissionError(f"robots.txt disallows scraping {url}")

        if self.use_playwright:
            return self._fetch_playwright(url, wait_for_selector, screenshot_on_error)
        else:
            return self._fetch_requests(url)

    def _fetch_playwright(self, url, wait_for_selector, screenshot_on_error):
        try:
            self.page.goto(url, timeout=45000)
            if wait_for_selector:
                self.page.wait_for_selector(wait_for_selector, timeout=10000)
            # Wait for any dynamic content to settle
            self.page.wait_for_timeout(3000)
            html = self.page.content()
            return html
        except PlaywrightTimeout as e:
            if screenshot_on_error and self.page:
                self.page.screenshot(path="logs/error_screenshot.png")
            logger.error(f"Playwright timeout for {url}: {e}")
            raise

    def _fetch_requests(self, url):
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36 AIWebDataMiner/1.0',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8'
        }
        resp = requests.get(url, headers=headers, timeout=15)
        resp.raise_for_status()
        return resp.text

    def get_soup(self, url: str, **kwargs):
        html = self.fetch(url, **kwargs)
        return BeautifulSoup(html, 'html.parser')