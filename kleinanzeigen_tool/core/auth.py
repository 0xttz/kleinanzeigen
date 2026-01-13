"""Authentication and session management."""

from typing import Optional
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeout

from ..utils.logger import logger
from ..utils.helpers import random_delay


class AuthManager:
    """Manages authentication and login."""

    BASE_URL = "https://www.kleinanzeigen.de"
    LOGIN_URL = f"{BASE_URL}/m-einloggen.html"

    def __init__(self, page: Page):
        """Initialize auth manager.

        Args:
            page: Playwright page object
        """
        self.page = page

    def is_logged_in(self) -> bool:
        """Check if user is currently logged in.

        Returns:
            True if logged in
        """
        try:
            # Check for user menu or logout link
            self.page.goto(self.BASE_URL, wait_until='domcontentloaded', timeout=10000)

            # Look for indicators of logged-in state
            # These selectors might need adjustment based on actual site structure
            selectors = [
                '[data-testid="user-menu"]',
                'a[href*="meins"]',
                '[aria-label*="Mein Konto"]',
                '.usermenu',
            ]

            for selector in selectors:
                try:
                    if self.page.query_selector(selector):
                        logger.info("User is logged in")
                        return True
                except:
                    continue

            logger.info("User is not logged in")
            return False

        except Exception as e:
            logger.error(f"Error checking login status: {e}")
            return False

    def login(self, email: str, password: str) -> bool:
        """Login to Kleinanzeigen.

        Args:
            email: User email
            password: User password

        Returns:
            True if login successful
        """
        if not email or not password:
            logger.error("Email and password are required")
            return False

        try:
            logger.info("Starting login process...")

            # Navigate to login page
            self.page.goto(self.LOGIN_URL, wait_until='domcontentloaded')
            random_delay(1, 2)

            # Wait for login form
            try:
                self.page.wait_for_selector('#login-email', timeout=10000)
            except PlaywrightTimeout:
                logger.error("Login form not found")
                return False

            # Fill email
            logger.info("Entering email...")
            self.page.fill('#login-email', email)
            random_delay(0.5, 1.0)

            # Fill password
            logger.info("Entering password...")
            self.page.fill('#login-password', password)
            random_delay(0.5, 1.0)

            # Submit form
            logger.info("Submitting login form...")
            self.page.click('#login-submit')

            # Wait for navigation or error
            try:
                self.page.wait_for_load_state('networkidle', timeout=15000)
            except PlaywrightTimeout:
                logger.warning("Timeout waiting for page load")

            random_delay(2, 3)

            # Check if login was successful
            if self.is_logged_in():
                logger.info("Login successful!")
                return True
            else:
                # Check for error messages
                error_selectors = [
                    '.messagebox--error',
                    '.error-message',
                    '[class*="error"]',
                ]

                for selector in error_selectors:
                    try:
                        error_element = self.page.query_selector(selector)
                        if error_element:
                            error_text = error_element.inner_text()
                            logger.error(f"Login error: {error_text}")
                            break
                    except:
                        continue

                logger.error("Login failed")
                return False

        except Exception as e:
            logger.error(f"Login error: {e}")
            return False

    def logout(self) -> bool:
        """Logout from Kleinanzeigen.

        Returns:
            True if logout successful
        """
        try:
            logger.info("Logging out...")

            # Look for logout link
            logout_selectors = [
                'a[href*="ausloggen"]',
                'a[href*="logout"]',
                '[data-testid="logout"]',
            ]

            for selector in logout_selectors:
                try:
                    if self.page.query_selector(selector):
                        self.page.click(selector)
                        random_delay(1, 2)
                        logger.info("Logout successful")
                        return True
                except:
                    continue

            logger.warning("Logout link not found")
            return False

        except Exception as e:
            logger.error(f"Logout error: {e}")
            return False

    def ensure_logged_in(self, email: Optional[str] = None,
                        password: Optional[str] = None) -> bool:
        """Ensure user is logged in, login if necessary.

        Args:
            email: User email (required if not logged in)
            password: User password (required if not logged in)

        Returns:
            True if logged in
        """
        if self.is_logged_in():
            return True

        if not email or not password:
            logger.error("Not logged in and no credentials provided")
            return False

        return self.login(email, password)
