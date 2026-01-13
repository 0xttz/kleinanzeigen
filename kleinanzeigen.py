#!/usr/bin/env python3
"""Kleinanzeigen Automation Tool - CLI Interface."""

import sys
import json
import csv
from pathlib import Path
from typing import Optional, List
import typer
from rich.console import Console
from rich.table import Table
from rich import print as rprint

from kleinanzeigen_tool.core.config import Config
from kleinanzeigen_tool.core.database import DatabaseManager
from kleinanzeigen_tool.core.browser import BrowserManager
from kleinanzeigen_tool.core.auth import AuthManager
from kleinanzeigen_tool.core.scraper import KleinanzeigenScraper
from kleinanzeigen_tool.core.messenger import MessageSender
from kleinanzeigen_tool.core.ai_generator import AIMessageGenerator
from kleinanzeigen_tool.utils.logger import setup_logger, logger

app = typer.Typer(
    name="kleinanzeigen",
    help="Automation tool for Kleinanzeigen.de with AI-powered messaging",
    add_completion=False
)
console = Console()


@app.command()
def search(
    query: str = typer.Argument(..., help="Search query"),
    max_price: Optional[int] = typer.Option(None, "--max-price", "-p", help="Maximum price"),
    min_price: Optional[int] = typer.Option(None, "--min-price", help="Minimum price"),
    location: Optional[str] = typer.Option(None, "--location", "-l", help="Location"),
    radius: Optional[int] = typer.Option(None, "--radius", "-r", help="Radius in km"),
    max_results: int = typer.Option(50, "--max-results", "-n", help="Maximum results"),
    max_days: Optional[int] = typer.Option(None, "--max-days", "-d", help="Max age in days"),
    exclude: Optional[List[str]] = typer.Option(None, "--exclude", "-e", help="Exclude keywords"),
    output: Optional[str] = typer.Option(None, "--output", "-o", help="Output file (JSON/CSV)"),
    save_db: bool = typer.Option(True, "--save-db/--no-save-db", help="Save to database"),
    headless: bool = typer.Option(True, "--headless/--show", help="Run browser in headless mode"),
    config_file: Optional[str] = typer.Option(None, "--config", "-c", help="Config file path"),
):
    """Search for listings with filters."""
    try:
        # Setup
        config = Config(config_file) if config_file else Config()
        db = DatabaseManager(config.database_path)

        # Override config with CLI args
        if location is None:
            location = config.location
        if radius is None:
            radius = config.radius_km
        if max_days is None:
            max_days = config.max_days_old
        if exclude is None:
            exclude = config.exclude_keywords

        console.print(f"[bold green]Searching for:[/bold green] {query}")
        if location:
            console.print(f"[cyan]Location:[/cyan] {location} ({radius}km radius)")
        if min_price or max_price:
            console.print(f"[cyan]Price:[/cyan] {min_price or 0} - {max_price or '∞'} €")

        # Start browser
        browser = BrowserManager(headless=headless)
        page = browser.start()

        # Create scraper
        scraper = KleinanzeigenScraper(page)

        # Search
        listings = scraper.search(
            query=query,
            location=location,
            radius_km=radius,
            min_price=min_price,
            max_price=max_price,
            max_results=max_results
        )

        # Apply filters
        if max_days:
            listings = scraper.filter_by_date(listings, max_days)

        if exclude:
            listings = scraper.filter_by_keywords(listings, exclude)

        # Display results
        console.print(f"\n[bold]Found {len(listings)} listings:[/bold]\n")

        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("ID", style="dim")
        table.add_column("Title", style="cyan")
        table.add_column("Price", justify="right", style="green")
        table.add_column("Location", style="yellow")
        table.add_column("Date", style="dim")

        for listing in listings:
            table.add_row(
                listing.get('id', 'N/A')[:8],
                listing.get('title', 'N/A')[:50],
                f"{listing.get('price', 0):.0f} €" if listing.get('price') else "VB",
                listing.get('location', 'N/A')[:30],
                listing.get('date_posted', 'N/A')
            )

        console.print(table)

        # Save to database
        if save_db:
            for listing in listings:
                db.add_listing(listing)
            console.print(f"\n[green]✓[/green] Saved {len(listings)} listings to database")

        # Export to file
        if output:
            output_path = Path(output)
            if output_path.suffix.lower() == '.json':
                with open(output_path, 'w', encoding='utf-8') as f:
                    json.dump(listings, f, indent=2, ensure_ascii=False)
            elif output_path.suffix.lower() == '.csv':
                with open(output_path, 'w', newline='', encoding='utf-8') as f:
                    if listings:
                        writer = csv.DictWriter(f, fieldnames=listings[0].keys())
                        writer.writeheader()
                        writer.writerows(listings)

            console.print(f"[green]✓[/green] Exported to {output}")

        # Log search
        db.log_search(query, {
            'location': location,
            'radius': radius,
            'min_price': min_price,
            'max_price': max_price,
        }, len(listings))

        # Cleanup
        browser.stop()
        db.close()

    except KeyboardInterrupt:
        console.print("\n[yellow]Cancelled by user[/yellow]")
        sys.exit(0)
    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")
        logger.exception(e)
        sys.exit(1)


@app.command()
def message(
    listing_id: Optional[str] = typer.Option(None, "--listing-id", "-i", help="Listing ID"),
    listing_url: Optional[str] = typer.Option(None, "--url", "-u", help="Listing URL"),
    template: Optional[str] = typer.Option(None, "--template", "-t", help="Message template file"),
    message_text: Optional[str] = typer.Option(None, "--message", "-m", help="Direct message text"),
    use_ai: bool = typer.Option(True, "--ai/--no-ai", help="Use AI to generate message"),
    ai_style: str = typer.Option("friendly", "--ai-style", help="AI style: friendly, formal, casual"),
    ai_intent: str = typer.Option("interest", "--ai-intent", help="AI intent: interest, offer, question, pickup"),
    dry_run: bool = typer.Option(False, "--dry-run", help="Simulate only"),
    headless: bool = typer.Option(True, "--headless/--show", help="Run browser in headless mode"),
    config_file: Optional[str] = typer.Option(None, "--config", "-c", help="Config file path"),
):
    """Send AI-generated or template message to a listing."""
    try:
        # Setup
        config = Config(config_file) if config_file else Config()
        db = DatabaseManager(config.database_path)

        # Validate inputs
        if not listing_url and not listing_id:
            console.print("[red]Error:[/red] Either --url or --listing-id is required")
            sys.exit(1)

        # Get listing data from database if only ID provided
        listing_data = None
        if listing_id and not listing_url:
            listings = db.get_all_listings()
            for listing in listings:
                if listing['id'] == listing_id:
                    listing_url = listing['url']
                    listing_data = listing
                    break

            if not listing_url:
                console.print(f"[red]Error:[/red] Listing {listing_id} not found in database")
                sys.exit(1)

        # Determine message generation method
        if message_text:
            # Direct message provided - don't use AI
            use_ai = False
        elif template:
            # Template provided - don't use AI
            template_path = Path(template)
            if not template_path.exists():
                console.print(f"[red]Error:[/red] Template file not found: {template}")
                sys.exit(1)
            with open(template_path, 'r', encoding='utf-8') as f:
                message_text = f.read().strip()
            use_ai = False

        console.print(f"[bold]Target listing:[/bold] {listing_url}")
        if dry_run:
            console.print("[yellow]DRY RUN MODE[/yellow]")
        if use_ai:
            console.print(f"[cyan]AI Mode:[/cyan] style={ai_style}, intent={ai_intent}")

        # Start browser
        browser = BrowserManager(headless=headless)
        page = browser.start()

        # Get listing details if needed for AI
        if use_ai and not listing_data:
            scraper = KleinanzeigenScraper(page)
            listing_data = scraper.get_listing_details(listing_url)
            if not listing_data:
                console.print("[yellow]Warning:[/yellow] Could not fetch listing details")

        # Generate AI message if enabled
        if use_ai:
            try:
                ai_gen = AIMessageGenerator(config.anthropic_api_key, config.ai_model)
                console.print("[cyan]Generating AI message...[/cyan]")
                message_text = ai_gen.generate_message(
                    listing_data=listing_data or {'url': listing_url, 'title': 'Artikel'},
                    message_style=ai_style,
                    intent=ai_intent
                )
                console.print(f"\n[green]AI Generated Message:[/green]")
                console.print(f"[dim]{message_text}[/dim]\n")
            except Exception as e:
                console.print(f"[red]AI Error:[/red] {e}")
                console.print("[yellow]Falling back to template[/yellow]")
                message_text = config.message_template
                use_ai = False

        # Login
        auth = AuthManager(page)
        if not auth.ensure_logged_in(config.kleinanzeigen_email, config.kleinanzeigen_password):
            console.print("[red]Error:[/red] Login failed")
            browser.stop()
            sys.exit(1)

        # Send message
        messenger = MessageSender(page, db, config.max_messages_per_hour)
        success = messenger.send_message(
            listing_url=listing_url,
            message=message_text,
            listing_id=listing_id,
            dry_run=dry_run
        )

        if success:
            console.print("[green]✓[/green] Message sent successfully!")
        else:
            console.print("[red]✗[/red] Failed to send message")

        # Save session
        browser.save_session()

        # Cleanup
        browser.stop()
        db.close()

    except KeyboardInterrupt:
        console.print("\n[yellow]Cancelled by user[/yellow]")
        sys.exit(0)
    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")
        logger.exception(e)
        sys.exit(1)


@app.command()
def auto(
    query: str = typer.Argument(..., help="Search query"),
    max_price: Optional[int] = typer.Option(None, "--max-price", "-p", help="Maximum price"),
    location: Optional[str] = typer.Option(None, "--location", "-l", help="Location"),
    auto_message: bool = typer.Option(False, "--auto-message", help="Automatically send messages"),
    use_ai: bool = typer.Option(True, "--ai/--no-ai", help="Use AI for messages"),
    ai_style: str = typer.Option("friendly", "--ai-style", help="AI style: friendly, formal, casual"),
    ai_intent: str = typer.Option("interest", "--ai-intent", help="AI intent: interest, offer, question, pickup"),
    template: Optional[str] = typer.Option(None, "--template", "-t", help="Message template (if not AI)"),
    dry_run: bool = typer.Option(False, "--dry-run", help="Simulate only"),
    no_confirm: bool = typer.Option(False, "--no-confirm", help="Don't ask for confirmation"),
    headless: bool = typer.Option(True, "--headless/--show", help="Run browser in headless mode"),
    config_file: Optional[str] = typer.Option(None, "--config", "-c", help="Config file path"),
):
    """Automated search and AI-powered messaging."""
    try:
        # Setup
        config = Config(config_file) if config_file else Config()
        db = DatabaseManager(config.database_path)

        # Load config
        if location is None:
            location = config.location

        # Load template if provided
        message_template = None
        if template:
            with open(template, 'r', encoding='utf-8') as f:
                message_template = f.read().strip()
        else:
            message_template = config.message_template

        console.print(f"[bold green]Auto mode:[/bold green] {query}")
        if dry_run:
            console.print("[yellow]DRY RUN MODE[/yellow]")
        if auto_message and use_ai:
            console.print(f"[cyan]AI Messaging:[/cyan] style={ai_style}, intent={ai_intent}")

        # Start browser
        browser = BrowserManager(headless=headless)
        page = browser.start()

        # Search
        scraper = KleinanzeigenScraper(page)
        listings = scraper.search(
            query=query,
            location=location,
            max_price=max_price,
            max_results=20
        )

        # Filter
        listings = scraper.filter_by_date(listings, config.max_days_old)
        listings = scraper.filter_by_keywords(listings, config.exclude_keywords)

        console.print(f"\n[bold]Found {len(listings)} listings[/bold]")

        # Save to DB
        for listing in listings:
            db.add_listing(listing)

        # Send messages if enabled
        if auto_message:
            # Login
            auth = AuthManager(page)
            if not auth.ensure_logged_in(config.kleinanzeigen_email, config.kleinanzeigen_password):
                console.print("[red]Error:[/red] Login required for messaging")
                browser.stop()
                sys.exit(1)

            # Initialize AI generator if enabled
            ai_generator = None
            if use_ai:
                try:
                    ai_generator = AIMessageGenerator(config.anthropic_api_key, config.ai_model)
                    console.print("[green]✓[/green] AI message generator initialized")
                except Exception as e:
                    console.print(f"[yellow]Warning:[/yellow] AI initialization failed: {e}")
                    console.print("[yellow]Falling back to template messages[/yellow]")
                    use_ai = False

            # Send messages
            messenger = MessageSender(page, db, config.max_messages_per_hour, ai_generator)
            results = messenger.send_messages_batch(
                listings=listings,
                template=message_template,
                use_ai=use_ai,
                ai_style=ai_style,
                ai_intent=ai_intent,
                dry_run=dry_run,
                confirm=not no_confirm
            )

            console.print(f"\n[bold]Results:[/bold]")
            console.print(f"  [green]Sent:[/green] {results['sent']}")
            console.print(f"  [yellow]Skipped:[/yellow] {results['skipped']}")
            console.print(f"  [red]Failed:[/red] {results['failed']}")

            # Save session
            browser.save_session()

        # Cleanup
        browser.stop()
        db.close()

    except KeyboardInterrupt:
        console.print("\n[yellow]Cancelled by user[/yellow]")
        sys.exit(0)
    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")
        logger.exception(e)
        sys.exit(1)


@app.command()
def stats():
    """Show database statistics."""
    try:
        db = DatabaseManager()
        stats = db.get_statistics()

        console.print("\n[bold]Database Statistics:[/bold]\n")

        table = Table(show_header=False)
        table.add_column("Metric", style="cyan")
        table.add_column("Value", justify="right", style="green")

        table.add_row("Total Listings", str(stats['total_listings']))
        table.add_row("Messages Sent", str(stats['messages_sent']))
        table.add_row("Messages Failed", str(stats['messages_failed']))
        table.add_row("Total Searches", str(stats['total_searches']))

        console.print(table)
        console.print()

        db.close()

    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)


@app.command()
def login(
    headless: bool = typer.Option(False, "--headless/--show", help="Run browser in headless mode"),
):
    """Login to Kleinanzeigen and save session."""
    try:
        config = Config()

        if not config.kleinanzeigen_email or not config.kleinanzeigen_password:
            console.print("[red]Error:[/red] KLEINANZEIGEN_EMAIL and KLEINANZEIGEN_PASSWORD must be set in .env")
            sys.exit(1)

        console.print("[bold]Logging in to Kleinanzeigen...[/bold]")

        # Start browser
        browser = BrowserManager(headless=headless)
        page = browser.start()

        # Login
        auth = AuthManager(page)
        success = auth.login(config.kleinanzeigen_email, config.kleinanzeigen_password)

        if success:
            browser.save_session()
            console.print("[green]✓[/green] Login successful! Session saved.")
        else:
            console.print("[red]✗[/red] Login failed")

        # Cleanup
        browser.stop()

    except KeyboardInterrupt:
        console.print("\n[yellow]Cancelled by user[/yellow]")
        sys.exit(0)
    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")
        logger.exception(e)
        sys.exit(1)


@app.command()
def version():
    """Show version information."""
    console.print("[bold]Kleinanzeigen Automation Tool[/bold]")
    console.print("Version: 1.0.0")
    console.print("AI-Powered with Claude (Anthropic)")
    console.print("Python Playwright Automation")


if __name__ == "__main__":
    app()
