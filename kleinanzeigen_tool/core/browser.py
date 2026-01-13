"""Browser management with Playwright."""

import json
from pathlib import Path
from typing import Optional
from playwright.sync_api import sync_playwright, Browser, BrowserContext, Page

from ..utils.logger import logger
from ..utils.helpers import get_random_user_agent, random_delay


class BrowserManager:
    """Manages Playwright browser instance and sessions."""

    def __init__(self, headless: bool = True, session_dir: str = ".sessions"):
        """Initialize browser manager.

        Args:
            headless: Run browser in headless mode
            session_dir: Directory to store session data
        """
        self.headless = headless
        self.session_dir = Path(session_dir)
        self.session_dir.mkdir(exist_ok=True)

        self.playwright = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None

    def start(self) -> Page:
        """Start browser and return page.

        Returns:
            Playwright Page object
        """
        logger.info(f"Starting browser (headless={self.headless})...")

        self.playwright = sync_playwright().start()

        # Launch browser with anti-detection settings
        self.browser = self.playwright.chromium.launch(
            headless=self.headless,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-sandbox',
            ]
        )

        # Create context with session storage
        context_options = {
            'viewport': {'width': 1920, 'height': 1080},
            'user_agent': get_random_user_agent(),
            'locale': 'de-DE',
            'timezone_id': 'Europe/Berlin',
        }

        # Load saved session if exists
        session_file = self.session_dir / "session.json"
        if session_file.exists():
            try:
                with open(session_file, 'r') as f:
                    storage_state = json.load(f)
                context_options['storage_state'] = storage_state
                logger.info("Loaded saved session")
            except Exception as e:
                logger.warning(f"Failed to load session: {e}")

        self.context = self.browser.new_context(**context_options)

        # Add extra headers to look more like a real browser
        self.context.set_extra_http_headers({
            'Accept-Language': 'de-DE,de;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })

        # Create page
        self.page = self.context.new_page()

        # Inject anti-detection scripts
        self.page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });

            window.navigator.chrome = {
                runtime: {},
            };

            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3, 4, 5],
            });

            Object.defineProperty(navigator, 'languages', {
                get: () => ['de-DE', 'de', 'en-US', 'en'],
            });
        """)

        logger.info("Browser started successfully")
        return self.page

    def save_session(self):
        """Save current session state."""
        if not self.context:
            logger.warning("No context to save")
            return

        try:
            session_file = self.session_dir / "session.json"
            storage_state = self.context.storage_state()

            with open(session_file, 'w') as f:
                json.dump(storage_state, f, indent=2)

            logger.info("Session saved successfully")
        except Exception as e:
            logger.error(f"Failed to save session: {e}")

    def clear_session(self):
        """Clear saved session."""
        session_file = self.session_dir / "session.json"
        if session_file.exists():
            session_file.unlink()
            logger.info("Session cleared")

    def navigate(self, url: str, wait_for_load: bool = True):
        """Navigate to URL.

        Args:
            url: URL to navigate to
            wait_for_load: Wait for page load
        """
        if not self.page:
            raise RuntimeError("Browser not started")

        logger.info(f"Navigating to: {url}")
        self.page.goto(url, wait_until='domcontentloaded' if wait_for_load else 'commit')

        # Random delay to simulate human behavior
        random_delay(1.0, 2.0)

    def click(self, selector: str, timeout: int = 5000):
        """Click element with human-like behavior.

        Args:
            selector: Element selector
            timeout: Timeout in milliseconds
        """
        if not self.page:
            raise RuntimeError("Browser not started")

        try:
            # Wait for element
            self.page.wait_for_selector(selector, timeout=timeout)

            # Scroll element into view
            self.page.evaluate(f"""
                document.querySelector('{selector}').scrollIntoView({{
                    behavior: 'smooth',
                    block: 'center'
                }});
            """)

            # Small delay before clicking
            random_delay(0.3, 0.7)

            # Click
            self.page.click(selector)
            logger.debug(f"Clicked: {selector}")

            # Delay after click
            random_delay(0.5, 1.0)

        except Exception as e:
            logger.error(f"Failed to click {selector}: {e}")
            raise

    def fill(self, selector: str, text: str, timeout: int = 5000):
        """Fill input field with human-like typing.

        Args:
            selector: Input selector
            text: Text to fill
            timeout: Timeout in milliseconds
        """
        if not self.page:
            raise RuntimeError("Browser not started")

        try:
            # Wait for element
            self.page.wait_for_selector(selector, timeout=timeout)

            # Clear field
            self.page.fill(selector, '')

            # Type with delay
            self.page.type(selector, text, delay=random.randint(50, 150))
            logger.debug(f"Filled {selector} with text")

            # Small delay after typing
            random_delay(0.3, 0.6)

        except Exception as e:
            logger.error(f"Failed to fill {selector}: {e}")
            raise

    def screenshot(self, path: str):
        """Take screenshot.

        Args:
            path: Screenshot file path
        """
        if not self.page:
            raise RuntimeError("Browser not started")

        self.page.screenshot(path=path)
        logger.info(f"Screenshot saved: {path}")

    def stop(self):
        """Stop browser and cleanup."""
        logger.info("Stopping browser...")

        if self.page:
            self.page.close()
            self.page = None

        if self.context:
            self.context.close()
            self.context = None

        if self.browser:
            self.browser.close()
            self.browser = None

        if self.playwright:
            self.playwright.stop()
            self.playwright = None

        logger.info("Browser stopped")

    def __enter__(self):
        """Context manager entry."""
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.stop()
