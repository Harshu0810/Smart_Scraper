import time
from playwright.sync_api import Page
import streamlit as st
from .utils import logger

class CaptchaHandler:
    def __init__(self, page: Page):
        self.page = page

    def detect_captcha(self) -> bool:
        """Check if current page contains a VISIBLE CAPTCHA challenge actually blocking the user."""
        # 1. Check if the page title itself signals a challenge/block page
        title_indicators = [
            'verify you are human',
            'just a moment',          # Cloudflare challenge page title
            'attention required',     # Cloudflare
            'access denied',
            'robot check',            # Amazon CAPTCHA
            'are you a robot',
        ]
        title = self.page.title().lower()
        for ind in title_indicators:
            if ind in title:
                return True

        # 2. Check for visible CAPTCHA challenge iframes (reCAPTCHA/hCaptcha popups)
        try:
            visible_captcha = self.page.locator(
                'iframe[src*="recaptcha/api"], iframe[src*="hcaptcha"], '
                '#captchacharacters, #auth-captcha-image, '
                'div.g-recaptcha:visible, div.h-captcha:visible'
            ).first
            if visible_captcha.is_visible(timeout=1000):
                return True
        except Exception:
            pass

        # 3. Check for Cloudflare challenge page (has specific markers)
        try:
            cf_challenge = self.page.locator('#challenge-running, #challenge-form, .cf-browser-verification').first
            if cf_challenge.is_visible(timeout=1000):
                return True
        except Exception:
            pass

        return False

    def handle_captcha(self, url: str) -> bool:
        """
        Pause scraping, show page to user, wait for manual solving.
        Returns True if solved successfully.
        """
        st.warning(f"CAPTCHA detected at {url}. If your browser is visible, please solve it now.")
        st.info("Waiting up to 60 seconds for manual CAPTCHA solving...")
        
        try:
            screenshot = self.page.screenshot()
            st.image(screenshot, caption="CAPTCHA page preview")
        except Exception as e:
            logger.warning(f"Could not take CAPTCHA screenshot: {e}")

        # Wait loop for user to solve
        for i in range(12): # 12 * 5 seconds = 60 seconds
            time.sleep(5)
            # Check if captcha is gone
            if not self.detect_captcha():
                st.success("CAPTCHA appears to be solved!")
                return True
            
        st.error("CAPTCHA solving timed out after 60 seconds. Aborting.")
        return False