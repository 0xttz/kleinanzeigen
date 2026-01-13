"""Helper utilities for the application."""

import random
import time
from typing import Optional
from fake_useragent import UserAgent


def random_delay(min_seconds: float = 3.0, max_seconds: float = 8.0):
    """Sleep for a random duration.

    Args:
        min_seconds: Minimum delay in seconds
        max_seconds: Maximum delay in seconds
    """
    delay = random.uniform(min_seconds, max_seconds)
    time.sleep(delay)


def get_random_user_agent() -> str:
    """Get a random user agent string.

    Returns:
        Random user agent
    """
    try:
        ua = UserAgent()
        return ua.random
    except Exception:
        # Fallback user agent
        return (
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
            'AppleWebKit/537.36 (KHTML, like Gecko) '
            'Chrome/121.0.0.0 Safari/537.36'
        )


def format_price(price: Optional[float]) -> str:
    """Format price for display.

    Args:
        price: Price value

    Returns:
        Formatted price string
    """
    if price is None:
        return "VB"
    if price == 0:
        return "Zu verschenken"
    return f"{price:.2f} €"


def format_message_template(
    template: str,
    title: str,
    price: Optional[float] = None,
    seller_name: Optional[str] = None,
    location: Optional[str] = None
) -> str:
    """Format message template with placeholders.

    Args:
        template: Message template string
        title: Listing title
        price: Listing price
        seller_name: Seller name
        location: Location

    Returns:
        Formatted message
    """
    replacements = {
        '{titel}': title,
        '{title}': title,
        '{preis}': format_price(price),
        '{price}': format_price(price),
        '{verkäufer}': seller_name or 'dort',
        '{seller}': seller_name or 'there',
        '{ort}': location or '',
        '{location}': location or ''
    }

    message = template
    for placeholder, value in replacements.items():
        message = message.replace(placeholder, value)

    return message


def sanitize_filename(filename: str) -> str:
    """Sanitize filename by removing invalid characters.

    Args:
        filename: Original filename

    Returns:
        Sanitized filename
    """
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    return filename


def extract_listing_id_from_url(url: str) -> Optional[str]:
    """Extract listing ID from Kleinanzeigen URL.

    Args:
        url: Listing URL

    Returns:
        Listing ID or None
    """
    if not url:
        return None

    # Example: https://www.kleinanzeigen.de/s-anzeige/iphone-13/123456789-123-456
    parts = url.rstrip('/').split('/')
    if len(parts) > 0:
        last_part = parts[-1]
        # Extract number before first dash
        if '-' in last_part:
            return last_part.split('-')[0]
    return None
