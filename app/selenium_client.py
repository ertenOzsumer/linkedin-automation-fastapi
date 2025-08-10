import time, random
from urllib.parse import urlparse
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

LI_BASE = "https://www.linkedin.com/"

def _human_sleep(a: float = 2.4, b: float = 5.8):
    """Sleep a small random amount to simulate human pacing."""
    time.sleep(random.uniform(a, b))

def _opts(ua: str) -> Options:
    """Build headless Chrome options with a custom User-Agent."""
    o = Options()
    o.add_argument("--headless=new")
    o.add_argument("--no-sandbox")
    o.add_argument("--disable-dev-shm-usage")
    o.add_argument("--disable-blink-features=AutomationControlled")
    if ua:
        o.add_argument(f"--user-agent={ua}")
    return o

class SeleniumClient:
    @staticmethod
    def _driver(ua: str):
        """Create a Chrome WebDriver instance."""
        return webdriver.Chrome(options=_opts(ua))

    @staticmethod
    def _set_cookies(drv, cookies):
        """Navigate to LinkedIn and set cookies before interacting."""
        drv.get(LI_BASE)
        _human_sleep()
        # Only set essential fields; domain/path defaults target LinkedIn.
        for c in cookies:
            try:
                drv.add_cookie({
                    "name": c.get("name"),
                    "value": c.get("value"),
                    "domain": c.get("domain", ".linkedin.com"),
                    "path": c.get("path", "/"),
                    "secure": c.get("secure", True),
                    "httpOnly": c.get("httpOnly", True),
                })
            except Exception:
                # Some cookies may be host-only or not settable; ignore silently.
                pass
        drv.get(LI_BASE)
        _human_sleep()

    @staticmethod
    def validate_session(sid: str, store) -> bool:
        """Check if cookies + UA represent a logged-in LinkedIn session."""
        data = store.get(sid)
        if not data:
            return False
        d = SeleniumClient._driver(data["ua"])
        try:
            SeleniumClient._set_cookies(d, data["cookies"])
            d.get(LI_BASE)
            _human_sleep()
            # Heuristic: If the feed loads or we see 'feed' in URL, assume logged-in.
            return "feed" in d.current_url.lower()
        finally:
            d.quit()

    @staticmethod
    def connect(sid: str, store, profile_url: str):
        """Open profile and send a connection request (no note).
        Returns evidence: current URL and timestamp.

        """
        data = store.get(sid)
        if not data:
            return {"ok": False, "error": {"code": "INVALID_SESSION"}}

        d = SeleniumClient._driver(data["ua"])
        try:
            SeleniumClient._set_cookies(d, data["cookies"])
            d.get(profile_url)
            _human_sleep()

            # Try a few robust locators for the Connect button.
            locators = [
                (By.XPATH, "//button[contains(., 'Connect')]"),
                (By.CSS_SELECTOR, "button[aria-label*='Connect']"),
            ]
            connect_btn = None
            for by, sel in locators:
                try:
                    connect_btn = d.find_element(by, sel)
                    break
                except Exception:
                    continue

            if not connect_btn:
                return {"ok": False, "error": {"code": "PROFILE_NOT_FOUND"}}

            connect_btn.click()
            _human_sleep()

            # Confirm "Send" in the modal (UI may vary).
            try:
                d.find_element(By.XPATH, "//button[contains(., 'Send')]").click()
            except Exception:
                # Some flows auto-send or require different wording.
                pass

            return {"ok": True, "url": d.current_url, "ts": int(time.time())}
        finally:
            d.quit()

    @staticmethod
    def message(sid: str, store, profile_url: str, message: str):
        """Open profile, open message composer, paste text, and send.
        If not connected, return NOT_CONNECTED.

        """
        data = store.get(sid)
        if not data:
            return {"ok": False, "error": {"code": "INVALID_SESSION"}}

        d = SeleniumClient._driver(data["ua"])
        try:
            SeleniumClient._set_cookies(d, data["cookies"])
            d.get(profile_url)
            _human_sleep()

            # If the Message button is not present, assume not connected.
            try:
                d.find_element(By.XPATH, "//button[contains(., 'Message')]").click()
            except Exception:
                return {"ok": False, "error": {"code": "NOT_CONNECTED"}}

            _human_sleep()

            # Find the message textbox (role=textbox is commonly used).
            box = d.find_element(By.CSS_SELECTOR, "div[role='textbox']")
            box.send_keys(message)
            _human_sleep()

            # Click "Send".
            d.find_element(By.XPATH, "//button[contains(., 'Send')]").click()

            return {"ok": True, "url": d.current_url, "ts": int(time.time())}
        finally:
            d.quit()
