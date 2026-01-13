import httpx
from bs4 import BeautifulSoup
from typing import List, Optional
from .models import Listing, SearchQuery
import re
from urllib.parse import urlencode, urljoin


class KleinanzeigenScraper:
    """Scraper for Kleinanzeigen.de"""

    BASE_URL = "https://www.kleinanzeigen.de"
    SEARCH_URL = f"{BASE_URL}/s-suchanfrage.html"

    def __init__(self):
        self.client = httpx.AsyncClient(
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            },
            follow_redirects=True,
            timeout=30.0
        )

    async def search(self, query: SearchQuery) -> List[Listing]:
        """Search for listings based on query parameters"""
        params = self._build_search_params(query)
        url = f"{self.SEARCH_URL}?{urlencode(params)}"

        try:
            response = await self.client.get(url)
            response.raise_for_status()
            return self._parse_listings(response.text)
        except Exception as e:
            print(f"Error scraping: {e}")
            return []

    def _build_search_params(self, query: SearchQuery) -> dict:
        """Build search parameters from query"""
        params = {
            "keywords": query.keywords,
        }

        if query.location:
            params["locationStr"] = query.location

        if query.radius:
            params["radius"] = query.radius

        if query.category:
            params["categoryId"] = query.category

        if query.price_min is not None:
            params["minPrice"] = int(query.price_min)

        if query.price_max is not None:
            params["maxPrice"] = int(query.price_max)

        # Sort by newest first
        params["sortingField"] = "SORTING_DATE"

        return params

    def _parse_listings(self, html: str) -> List[Listing]:
        """Parse listings from HTML"""
        soup = BeautifulSoup(html, 'html.parser')
        listings = []

        # Find all listing articles
        articles = soup.find_all('article', class_='aditem')

        for article in articles:
            try:
                listing = self._parse_single_listing(article)
                if listing:
                    listings.append(listing)
            except Exception as e:
                print(f"Error parsing listing: {e}")
                continue

        return listings

    def _parse_single_listing(self, article) -> Optional[Listing]:
        """Parse a single listing article"""
        # Get listing ID
        listing_id = article.get('data-adid')
        if not listing_id:
            return None

        # Get title and URL
        title_elem = article.find('a', class_='ellipsis')
        if not title_elem:
            return None

        title = title_elem.text.strip()
        url = urljoin(self.BASE_URL, title_elem.get('href', ''))

        # Get price
        price = None
        price_elem = article.find('p', class_='aditem-main--middle--price-shipping--price')
        if price_elem:
            price_text = price_elem.text.strip()
            # Extract numbers from price
            numbers = re.findall(r'\d+\.?\d*', price_text.replace('.', '').replace(',', '.'))
            if numbers:
                try:
                    price = float(numbers[0])
                except ValueError:
                    pass

        # Get location
        location = None
        location_elem = article.find('div', class_='aditem-main--top--left')
        if location_elem:
            location = location_elem.text.strip()

        # Get description
        description = None
        desc_elem = article.find('p', class_='aditem-main--middle--description')
        if desc_elem:
            description = desc_elem.text.strip()

        # Get image
        images = []
        img_elem = article.find('img', class_='imagebox')
        if img_elem and img_elem.get('src'):
            images.append(img_elem.get('src'))

        return Listing(
            id=listing_id,
            title=title,
            price=price,
            location=location,
            url=url,
            description=description,
            images=images
        )

    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()
