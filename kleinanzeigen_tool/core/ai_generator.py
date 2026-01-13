"""AI-powered message generator using Anthropic Claude."""

import os
from typing import Optional, Dict, Any
import anthropic

from ..utils.logger import logger


class AIMessageGenerator:
    """Generates personalized messages using Claude AI."""

    def __init__(self, api_key: Optional[str] = None, model: str = "claude-3-5-sonnet-20241022"):
        """Initialize AI message generator.

        Args:
            api_key: Anthropic API key (or from ANTHROPIC_API_KEY env var)
            model: Claude model to use
        """
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        if not self.api_key:
            raise ValueError(
                "Anthropic API key required. Set ANTHROPIC_API_KEY environment variable "
                "or pass api_key parameter."
            )

        self.model = model
        self.client = anthropic.Anthropic(api_key=self.api_key)

    def generate_message(
        self,
        listing_data: Dict[str, Any],
        message_style: str = "friendly",
        intent: str = "interest",
        max_tokens: int = 300
    ) -> str:
        """Generate a personalized message for a listing.

        Args:
            listing_data: Dictionary with listing information
            message_style: Style of message (friendly, formal, casual)
            intent: Purpose of message (interest, offer, question, pickup)
            max_tokens: Maximum message length

        Returns:
            Generated message text
        """
        # Extract listing info
        title = listing_data.get('title', 'Artikel')
        price = listing_data.get('price')
        location = listing_data.get('location', '')
        description = listing_data.get('description', '')
        seller_name = listing_data.get('seller_name', '')

        # Build context
        context = f"Anzeige: {title}"
        if price:
            context += f"\nPreis: {price}€"
        if location:
            context += f"\nOrt: {location}"
        if description:
            context += f"\nBeschreibung: {description[:200]}"

        # Build prompt based on intent
        prompts = {
            "interest": "Schreibe eine höfliche Nachricht an den Verkäufer, um Interesse zu bekunden und zu fragen, ob der Artikel noch verfügbar ist.",
            "offer": "Schreibe eine höfliche Nachricht an den Verkäufer mit einem Kaufangebot.",
            "question": "Schreibe eine höfliche Nachricht mit einer Frage zum Artikel.",
            "pickup": "Schreibe eine höfliche Nachricht, um die Abholung des Artikels zu arrangieren."
        }

        prompt_text = prompts.get(intent, prompts["interest"])

        # Style guidelines
        style_guidelines = {
            "friendly": "Sei freundlich und persönlich, aber professionell.",
            "formal": "Sei formell und respektvoll.",
            "casual": "Sei locker und entspannt, aber höflich."
        }

        style_guide = style_guidelines.get(message_style, style_guidelines["friendly"])

        # Create system prompt
        system_prompt = f"""Du bist ein hilfreicher Assistent, der professionelle und höfliche Nachrichten für Kleinanzeigen.de generiert.

Regeln:
1. Schreibe auf Deutsch
2. Halte die Nachricht kurz und präzise (maximal 3-4 Sätze)
3. {style_guide}
4. Verwende eine angemessene Begrüßung (z.B. "Hallo", "Guten Tag")
5. Verwende eine angemessene Verabschiedung (z.B. "Viele Grüße", "Mit freundlichen Grüßen")
6. Sei konkret und gehe auf den spezifischen Artikel ein
7. WICHTIG: Gib NUR die Nachricht zurück, KEINE zusätzlichen Erklärungen oder Kommentare
8. Verwende KEINE Platzhalter wie [Name] - schreibe eine vollständige Nachricht"""

        # Create user prompt
        user_prompt = f"""{context}

{prompt_text}

Nachrichtenstil: {message_style}"""

        try:
            logger.info(f"Generating AI message (intent: {intent}, style: {message_style})...")

            # Call Claude API
            message = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                system=system_prompt,
                messages=[
                    {
                        "role": "user",
                        "content": user_prompt
                    }
                ]
            )

            # Extract text from response
            generated_text = message.content[0].text.strip()

            logger.info("AI message generated successfully")
            logger.debug(f"Generated message: {generated_text}")

            return generated_text

        except Exception as e:
            logger.error(f"Error generating AI message: {e}")
            # Fallback to simple template
            fallback = self._generate_fallback_message(listing_data, intent)
            logger.info("Using fallback message")
            return fallback

    def _generate_fallback_message(
        self,
        listing_data: Dict[str, Any],
        intent: str
    ) -> str:
        """Generate a simple fallback message if AI fails.

        Args:
            listing_data: Listing information
            intent: Message intent

        Returns:
            Simple fallback message
        """
        title = listing_data.get('title', 'Artikel')
        price = listing_data.get('price')

        fallback_messages = {
            "interest": f"Hallo!\n\nIch interessiere mich für {title}. Ist der Artikel noch verfügbar?\n\nViele Grüße",
            "offer": f"Hallo!\n\nIch habe Interesse an {title}. Wäre ein Preis von {price}€ in Ordnung?\n\nMit freundlichen Grüßen",
            "question": f"Hallo!\n\nIch habe eine Frage zu {title}. Könnten Sie mir mehr Informationen geben?\n\nViele Grüße",
            "pickup": f"Hallo!\n\nIch würde {title} gerne abholen. Wann wäre das möglich?\n\nViele Grüße"
        }

        return fallback_messages.get(intent, fallback_messages["interest"])

    def generate_batch_messages(
        self,
        listings: list,
        message_style: str = "friendly",
        intent: str = "interest"
    ) -> Dict[str, str]:
        """Generate messages for multiple listings.

        Args:
            listings: List of listing dictionaries
            message_style: Message style
            intent: Message intent

        Returns:
            Dictionary mapping listing IDs to generated messages
        """
        messages = {}

        for listing in listings:
            listing_id = listing.get('id')
            if not listing_id:
                continue

            try:
                message = self.generate_message(
                    listing_data=listing,
                    message_style=message_style,
                    intent=intent
                )
                messages[listing_id] = message
            except Exception as e:
                logger.error(f"Error generating message for listing {listing_id}: {e}")
                continue

        logger.info(f"Generated {len(messages)} AI messages")
        return messages
