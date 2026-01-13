"""Message sender with rate limiting."""

from typing import Optional
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeout

from ..utils.logger import logger
from ..utils.helpers import random_delay, format_message_template
from .database import DatabaseManager
from .ai_generator import AIMessageGenerator


class MessageSender:
    """Handles sending messages to sellers."""

    def __init__(
        self,
        page: Page,
        db: DatabaseManager,
        max_per_hour: int = 5,
        ai_generator: Optional[AIMessageGenerator] = None
    ):
        """Initialize message sender.

        Args:
            page: Playwright page object
            db: Database manager
            max_per_hour: Maximum messages per hour
            ai_generator: Optional AI message generator
        """
        self.page = page
        self.db = db
        self.max_per_hour = max_per_hour
        self.ai_generator = ai_generator

    def can_send_message(self) -> bool:
        """Check if rate limit allows sending message.

        Returns:
            True if can send message
        """
        messages_sent = self.db.get_messages_sent_last_hour()

        if messages_sent >= self.max_per_hour:
            logger.warning(
                f"Rate limit reached: {messages_sent}/{self.max_per_hour} "
                "messages sent in last hour"
            )
            return False

        return True

    def send_message(
        self,
        listing_url: str,
        message: str,
        listing_id: Optional[str] = None,
        dry_run: bool = False
    ) -> bool:
        """Send message to listing seller.

        Args:
            listing_url: Listing URL
            message: Message to send
            listing_id: Listing ID (for tracking)
            dry_run: If True, only simulate sending

        Returns:
            True if message sent successfully
        """
        if not listing_id:
            from ..utils.helpers import extract_listing_id_from_url
            listing_id = extract_listing_id_from_url(listing_url)

        # Check if already contacted
        if self.db.was_message_sent(listing_id):
            logger.info(f"Already sent message to listing {listing_id}")
            return False

        # Check rate limit
        if not self.can_send_message():
            logger.warning("Rate limit reached, cannot send message")
            self.db.log_message(
                listing_id, message, False,
                "Rate limit reached"
            )
            return False

        if dry_run:
            logger.info(f"[DRY RUN] Would send message to {listing_url}")
            logger.info(f"[DRY RUN] Message: {message}")
            return True

        try:
            logger.info(f"Sending message to listing {listing_id}...")

            # Navigate to listing
            self.page.goto(listing_url, wait_until='domcontentloaded')
            random_delay(2, 3)

            # Look for message button/link
            message_selectors = [
                'a#viewad-contact-link',
                'button[data-event="email"]',
                'a[href*="nachricht"]',
                '.viewad-contact',
            ]

            message_button = None
            for selector in message_selectors:
                try:
                    message_button = self.page.query_selector(selector)
                    if message_button:
                        logger.debug(f"Found message button: {selector}")
                        break
                except:
                    continue

            if not message_button:
                logger.error("Message button not found")
                self.db.log_message(
                    listing_id, message, False,
                    "Message button not found"
                )
                return False

            # Click message button
            message_button.click()
            random_delay(1, 2)

            # Wait for message form
            try:
                self.page.wait_for_selector(
                    'textarea[name="message"], #message-text',
                    timeout=10000
                )
            except PlaywrightTimeout:
                logger.error("Message form not found")
                self.db.log_message(
                    listing_id, message, False,
                    "Message form not found"
                )
                return False

            # Find message textarea
            textarea_selectors = [
                'textarea[name="message"]',
                '#message-text',
                'textarea.message-input',
            ]

            textarea = None
            for selector in textarea_selectors:
                try:
                    textarea = self.page.query_selector(selector)
                    if textarea:
                        break
                except:
                    continue

            if not textarea:
                logger.error("Message textarea not found")
                self.db.log_message(
                    listing_id, message, False,
                    "Message textarea not found"
                )
                return False

            # Type message
            logger.info("Typing message...")
            self.page.fill(textarea_selectors[0], message)
            random_delay(1, 2)

            # Find and click send button
            send_selectors = [
                'button[type="submit"]',
                'button.btn-primary',
                'input[type="submit"]',
                'button#message-send',
            ]

            send_button = None
            for selector in send_selectors:
                try:
                    send_button = self.page.query_selector(selector)
                    if send_button:
                        break
                except:
                    continue

            if not send_button:
                logger.error("Send button not found")
                self.db.log_message(
                    listing_id, message, False,
                    "Send button not found"
                )
                return False

            # Click send
            logger.info("Sending message...")
            send_button.click()
            random_delay(2, 3)

            # Check for success message
            success = False
            success_selectors = [
                '.messagebox--success',
                '.success-message',
                '[class*="success"]',
            ]

            for selector in success_selectors:
                try:
                    if self.page.query_selector(selector):
                        success = True
                        break
                except:
                    continue

            if success:
                logger.info(f"Message sent successfully to listing {listing_id}")
                self.db.log_message(listing_id, message, True)
                return True
            else:
                logger.warning("Could not confirm message was sent")
                # Still log as success since no error was detected
                self.db.log_message(listing_id, message, True)
                return True

        except Exception as e:
            logger.error(f"Error sending message: {e}")
            self.db.log_message(listing_id, message, False, str(e))
            return False

    def send_messages_batch(
        self,
        listings: list,
        template: Optional[str] = None,
        use_ai: bool = True,
        ai_style: str = "friendly",
        ai_intent: str = "interest",
        dry_run: bool = False,
        confirm: bool = True
    ) -> dict:
        """Send messages to multiple listings.

        Args:
            listings: List of listing dictionaries
            template: Message template (if not using AI)
            use_ai: Use AI to generate messages
            ai_style: AI message style (friendly, formal, casual)
            ai_intent: AI message intent (interest, offer, question, pickup)
            dry_run: If True, only simulate
            confirm: If True, ask for confirmation

        Returns:
            Dictionary with results
        """
        results = {
            'sent': 0,
            'skipped': 0,
            'failed': 0,
        }

        logger.info(f"Preparing to send messages to {len(listings)} listings")

        # Check if we can use AI
        if use_ai and not self.ai_generator:
            logger.warning("AI generator not available, falling back to template")
            use_ai = False

        if not use_ai and not template:
            logger.error("Either AI or template must be provided")
            return results

        for i, listing in enumerate(listings):
            listing_id = listing.get('id')
            listing_url = listing.get('url')

            if not listing_id or not listing_url:
                logger.warning(f"Skipping listing {i+1}: missing ID or URL")
                results['skipped'] += 1
                continue

            # Check if already contacted
            if self.db.was_message_sent(listing_id):
                logger.info(f"Skipping listing {i+1}/{len(listings)}: already contacted")
                results['skipped'] += 1
                continue

            # Check rate limit
            if not self.can_send_message():
                logger.warning("Rate limit reached, stopping batch")
                results['skipped'] += len(listings) - i
                break

            # Generate message
            if use_ai:
                try:
                    message = self.ai_generator.generate_message(
                        listing_data=listing,
                        message_style=ai_style,
                        intent=ai_intent
                    )
                except Exception as e:
                    logger.error(f"AI generation failed: {e}, using fallback")
                    message = format_message_template(
                        template=template or "Hallo! Ist {titel} noch verfügbar?",
                        title=listing.get('title', ''),
                        price=listing.get('price'),
                        seller_name=listing.get('seller_name'),
                        location=listing.get('location')
                    )
            else:
                # Format message from template
                message = format_message_template(
                    template=template,
                    title=listing.get('title', ''),
                    price=listing.get('price'),
                    seller_name=listing.get('seller_name'),
                    location=listing.get('location')
                )

            # Ask for confirmation if needed
            if confirm and not dry_run:
                logger.info(f"\nListing {i+1}/{len(listings)}:")
                logger.info(f"  Title: {listing.get('title')}")
                logger.info(f"  Price: {listing.get('price')}")
                logger.info(f"  URL: {listing_url}")
                logger.info(f"  Message: {message}")

                response = input("\nSend message? (y/n/q): ").lower()
                if response == 'q':
                    logger.info("Batch sending cancelled")
                    results['skipped'] += len(listings) - i
                    break
                elif response != 'y':
                    results['skipped'] += 1
                    continue

            # Send message
            success = self.send_message(
                listing_url=listing_url,
                message=message,
                listing_id=listing_id,
                dry_run=dry_run
            )

            if success:
                results['sent'] += 1
            else:
                results['failed'] += 1

            # Delay between messages
            if i < len(listings) - 1:
                logger.info("Waiting before next message...")
                random_delay(5, 10)

        logger.info(f"\nBatch complete: {results['sent']} sent, "
                   f"{results['skipped']} skipped, {results['failed']} failed")
        return results
