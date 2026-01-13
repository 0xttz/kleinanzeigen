from anthropic import AsyncAnthropic
from .models import Listing, SearchQuery
from typing import Optional
import os


class LowballMessageGenerator:
    """Generate lowball offer messages using Claude"""

    def __init__(self, api_key: str):
        self.client = AsyncAnthropic(api_key=api_key)

    async def generate_message(
        self,
        listing: Listing,
        query: SearchQuery,
        offer_price: float
    ) -> str:
        """Generate a personalized lowball offer message"""

        # If custom template is provided, use it
        if query.custom_message_template:
            return query.custom_message_template.format(
                title=listing.title,
                price=listing.price,
                offer=offer_price,
                location=listing.location or "N/A"
            )

        # Otherwise use Claude to generate
        prompt = self._build_prompt(listing, query, offer_price)

        try:
            message = await self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=500,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            return message.content[0].text.strip()
        except Exception as e:
            print(f"Error generating message: {e}")
            # Fallback to simple template
            return self._fallback_message(listing, offer_price)

    def _build_prompt(self, listing: Listing, query: SearchQuery, offer_price: float) -> str:
        """Build the prompt for Claude"""
        return f"""Schreibe eine kurze, freundliche Nachricht auf Deutsch für eine Kleinanzeige.

Artikel: {listing.title}
Angebotspreis: {listing.price}€ (falls angegeben)
Mein Angebot: {offer_price}€
Standort: {listing.location or "Nicht angegeben"}
Beschreibung: {listing.description[:200] if listing.description else "Keine Beschreibung"}

Anforderungen:
- Kurz und direkt (2-3 Sätze maximal)
- Freundlich aber bestimmt
- Gib einen konkreten Grund für das niedrigere Angebot (z.B. Abholung, schnelle Zahlung, etc.)
- Kein Fluchen oder unhöfliche Sprache
- Keine Erklärungen, nur die Nachricht selbst

Schreibe NUR die Nachricht, keine Erklärungen davor oder danach."""

    def _fallback_message(self, listing: Listing, offer_price: float) -> str:
        """Simple fallback message if API fails"""
        return f"""Hallo,

ich interessiere mich für "{listing.title}". Würden Sie {offer_price}€ akzeptieren? Ich kann sofort abholen und bar zahlen.

Viele Grüße"""
