"""Web scraper for Kleinanzeigen listings."""

import re
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from urllib.parse import urlencode, quote_plus
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeout

from ..utils.logger import logger
from ..utils.helpers import random_delay, extract_listing_id_from_url


class KleinanzeigenScraper:
    """Scraper for Kleinanzeigen.de."""

    BASE_URL = "https://www.kleinanzeigen.de"

    def __init__(self, page: Page):
        """Initialize scraper.

        Args:
            page: Playwright page object
        """
        self.page = page

    def build_search_url(
        self,
        query: str,
        location: Optional[str] = None,
        radius_km: Optional[int] = None,
        min_price: Optional[int] = None,
        max_price: Optional[int] = None,
        category: Optional[str] = None
    ) -> str:
        """Build search URL with filters.

        Args:
            query: Search query
            location: Location filter
            radius_km: Radius in kilometers
            min_price: Minimum price
            max_price: Maximum price
            category: Category filter

        Returns:
            Search URL
        """
        # Start with search path
        path = f"/s-{quote_plus(query)}"

        # Build query parameters
        params = {}

        if min_price is not None:
            params['priceFrom'] = min_price

        if max_price is not None:
            params['priceTo'] = max_price

        if location:
            params['locationStr'] = location

        if radius_km:
            params['distance'] = radius_km

        # Build URL
        url = f"{self.BASE_URL}{path}"
        if params:
            url += f"?{urlencode(params)}"

        return url

    def search(
        self,
        query: str,
        location: Optional[str] = None,
        radius_km: Optional[int] = None,
        min_price: Optional[int] = None,
        max_price: Optional[int] = None,
        max_results: int = 50
    ) -> List[Dict[str, Any]]:
        """Search for listings.

        Args:
            query: Search query
            location: Location filter
            radius_km: Radius in kilometers
            min_price: Minimum price
            max_price: Maximum price
            max_results: Maximum number of results

        Returns:
            List of listing dictionaries
        """
        url = self.build_search_url(
            query=query,
            location=location,
            radius_km=radius_km,
            min_price=min_price,
            max_price=max_price
        )

        logger.info(f"Searching: {url}")
        self.page.goto(url, wait_until='domcontentloaded')
        random_delay(2, 3)

        listings = []

        try:
            # Wait for search results
            self.page.wait_for_selector('article.aditem', timeout=10000)

            # Get all listing articles
            articles = self.page.query_selector_all('article.aditem')
            logger.info(f"Found {len(articles)} listings on page")

            for article in articles[:max_results]:
                try:
                    listing_data = self._extract_listing_preview(article)
                    if listing_data:
                        listings.append(listing_data)
                except Exception as e:
                    logger.error(f"Error extracting listing: {e}")
                    continue

        except PlaywrightTimeout:
            logger.warning("No search results found or timeout")
        except Exception as e:
            logger.error(f"Search error: {e}")

        logger.info(f"Extracted {len(listings)} listings")
        return listings

    def _extract_listing_preview(self, article) -> Optional[Dict[str, Any]]:
        """Extract listing data from search result article.

        Args:
            article: Article element

        Returns:
            Listing data dictionary
        """
        try:
            # Get listing URL
            link_element = article.query_selector('a.ellipsis')
            if not link_element:
                return None

            url = link_element.get_attribute('href')
            if url and not url.startswith('http'):
                url = self.BASE_URL + url

            # Extract ID from URL
            listing_id = extract_listing_id_from_url(url)

            # Get title
            title_element = article.query_selector('.ellipsis')
            title = title_element.inner_text().strip() if title_element else None

            # Get price
            price = None
            price_element = article.query_selector('.aditem-main--middle--price-shipping--price')
            if price_element:
                price_text = price_element.inner_text().strip()
                # Extract number from price text
                price_match = re.search(r'(\d+(?:[.,]\d+)?)', price_text.replace('.', '').replace(',', '.'))
                if price_match:
                    try:
                        price = float(price_match.group(1))
                    except ValueError:
                        pass

            # Get location
            location = None
            location_element = article.query_selector('.aditem-main--top--left')
            if location_element:
                location = location_element.inner_text().strip()

            # Get description preview
            description = None
            desc_element = article.query_selector('.aditem-main--middle--description')
            if desc_element:
                description = desc_element.inner_text().strip()

            # Get image URL
            image_urls = []
            img_element = article.query_selector('.galleryimage-element img')
            if img_element:
                img_src = img_element.get_attribute('src')
                if img_src:
                    image_urls.append(img_src)

            # Get date posted (relative)
            date_posted = None
            date_element = article.query_selector('.aditem-main--top--right')
            if date_element:
                date_posted = date_element.inner_text().strip()

            return {
                'id': listing_id,
                'title': title,
                'price': price,
                'location': location,
                'description': description,
                'url': url,
                'image_urls': image_urls,
                'date_posted': date_posted,
                'created_date': datetime.now().isoformat(),
            }

        except Exception as e:
            logger.error(f"Error extracting listing preview: {e}")
            return None

    def get_listing_details(self, listing_url: str) -> Optional[Dict[str, Any]]:
        """Get detailed information for a listing.

        Args:
            listing_url: Listing URL

        Returns:
            Detailed listing data
        """
        try:
            logger.info(f"Getting details for: {listing_url}")
            self.page.goto(listing_url, wait_until='domcontentloaded')
            random_delay(2, 3)

            # Extract listing ID
            listing_id = extract_listing_id_from_url(listing_url)

            # Get title
            title = None
            title_element = self.page.query_selector('#viewad-title')
            if title_element:
                title = title_element.inner_text().strip()

            # Get price
            price = None
            price_element = self.page.query_selector('#viewad-price')
            if price_element:
                price_text = price_element.inner_text().strip()
                price_match = re.search(r'(\d+(?:[.,]\d+)?)', price_text.replace('.', '').replace(',', '.'))
                if price_match:
                    try:
                        price = float(price_match.group(1))
                    except ValueError:
                        pass

            # Get description
            description = None
            desc_element = self.page.query_selector('#viewad-description-text')
            if desc_element:
                description = desc_element.inner_text().strip()

            # Get location
            location = None
            location_element = self.page.query_selector('#viewad-locality')
            if location_element:
                location = location_element.inner_text().strip()

            # Get seller info
            seller_name = None
            seller_element = self.page.query_selector('#viewad-contact-name')
            if seller_element:
                seller_name = seller_element.inner_text().strip()

            # Get all images
            image_urls = []
            img_elements = self.page.query_selector_all('.galleryimage-large img')
            for img in img_elements:
                img_src = img.get_attribute('src')
                if img_src and img_src not in image_urls:
                    image_urls.append(img_src)

            # Get creation date
            created_date = None
            date_element = self.page.query_selector('#viewad-extra-info')
            if date_element:
                date_text = date_element.inner_text()
                # Try to extract date
                # Format could be: "Erstellt: 13.01.2024"
                date_match = re.search(r'(\d{2}\.\d{2}\.\d{4})', date_text)
                if date_match:
                    created_date = date_match.group(1)

            return {
                'id': listing_id,
                'title': title,
                'price': price,
                'description': description,
                'location': location,
                'seller_name': seller_name,
                'url': listing_url,
                'image_urls': image_urls,
                'created_date': created_date,
                'scraped_at': datetime.now().isoformat(),
            }

        except Exception as e:
            logger.error(f"Error getting listing details: {e}")
            return None

    def filter_by_date(
        self,
        listings: List[Dict[str, Any]],
        max_days_old: int
    ) -> List[Dict[str, Any]]:
        """Filter listings by age.

        Args:
            listings: List of listings
            max_days_old: Maximum age in days

        Returns:
            Filtered listings
        """
        filtered = []
        cutoff_date = datetime.now() - timedelta(days=max_days_old)

        for listing in listings:
            date_posted = listing.get('date_posted', '')

            # Parse relative dates (e.g., "Heute", "Gestern", "Vor 2 Tagen")
            is_recent = False

            if 'Heute' in date_posted or 'heute' in date_posted:
                is_recent = True
            elif 'Gestern' in date_posted or 'gestern' in date_posted:
                if max_days_old >= 1:
                    is_recent = True
            elif 'Vor' in date_posted or 'vor' in date_posted:
                # Extract number of days
                days_match = re.search(r'(\d+)', date_posted)
                if days_match:
                    days = int(days_match.group(1))
                    if days <= max_days_old:
                        is_recent = True

            if is_recent:
                filtered.append(listing)

        logger.info(f"Filtered {len(filtered)}/{len(listings)} listings by date")
        return filtered

    def filter_by_keywords(
        self,
        listings: List[Dict[str, Any]],
        exclude_keywords: List[str]
    ) -> List[Dict[str, Any]]:
        """Filter out listings containing exclude keywords.

        Args:
            listings: List of listings
            exclude_keywords: Keywords to exclude

        Returns:
            Filtered listings
        """
        if not exclude_keywords:
            return listings

        filtered = []
        exclude_lower = [k.lower() for k in exclude_keywords]

        for listing in listings:
            title = (listing.get('title') or '').lower()
            description = (listing.get('description') or '').lower()
            text = f"{title} {description}"

            # Check if any exclude keyword is in text
            if not any(keyword in text for keyword in exclude_lower):
                filtered.append(listing)

        logger.info(f"Filtered {len(filtered)}/{len(listings)} listings by keywords")
        return filtered
