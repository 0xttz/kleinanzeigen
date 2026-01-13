from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic_settings import BaseSettings
from typing import List, Dict
import uuid
from datetime import datetime
import asyncio

from .models import (
    SearchQuery,
    Listing,
    ContactAttempt,
    QueryStats,
    QueryStatus
)
from .scraper import KleinanzeigenScraper
from .anthropic_client import LowballMessageGenerator


class Settings(BaseSettings):
    anthropic_api_key: str
    host: str = "0.0.0.0"
    port: int = 8000
    frontend_url: str = "http://localhost:5173"

    class Config:
        env_file = ".env"


# Initialize
settings = Settings()
app = FastAPI(title="Kleinanzeigen Lowball Bot")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url, "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage (replace with database in production)
queries: Dict[str, SearchQuery] = {}
listings: Dict[str, List[Listing]] = {}  # query_id -> listings
contact_attempts: List[ContactAttempt] = []
stats: Dict[str, QueryStats] = {}

# Background task flag
background_tasks_running = {}

# Initialize clients
scraper = KleinanzeigenScraper()
message_generator = LowballMessageGenerator(settings.anthropic_api_key)


@app.get("/")
async def root():
    return {
        "message": "Kleinanzeigen Lowball Bot API",
        "status": "running",
        "active_queries": len([q for q in queries.values() if q.status == QueryStatus.ACTIVE])
    }


@app.post("/queries", response_model=SearchQuery)
async def create_query(query: SearchQuery):
    """Create a new search query"""
    query.id = str(uuid.uuid4())
    query.created_at = datetime.now()
    queries[query.id] = query

    # Initialize stats
    stats[query.id] = QueryStats(query_id=query.id)
    listings[query.id] = []

    return query


@app.get("/queries", response_model=List[SearchQuery])
async def get_queries():
    """Get all queries"""
    return list(queries.values())


@app.get("/queries/{query_id}", response_model=SearchQuery)
async def get_query(query_id: str):
    """Get a specific query"""
    if query_id not in queries:
        raise HTTPException(status_code=404, detail="Query not found")
    return queries[query_id]


@app.put("/queries/{query_id}", response_model=SearchQuery)
async def update_query(query_id: str, query: SearchQuery):
    """Update a query"""
    if query_id not in queries:
        raise HTTPException(status_code=404, detail="Query not found")

    query.id = query_id
    queries[query_id] = query
    return query


@app.delete("/queries/{query_id}")
async def delete_query(query_id: str):
    """Delete a query"""
    if query_id not in queries:
        raise HTTPException(status_code=404, detail="Query not found")

    # Stop background task if running
    if query_id in background_tasks_running:
        background_tasks_running[query_id] = False

    del queries[query_id]
    if query_id in listings:
        del listings[query_id]
    if query_id in stats:
        del stats[query_id]

    return {"status": "deleted"}


@app.post("/queries/{query_id}/start")
async def start_query(query_id: str, background_tasks: BackgroundTasks):
    """Start monitoring a query"""
    if query_id not in queries:
        raise HTTPException(status_code=404, detail="Query not found")

    query = queries[query_id]
    query.status = QueryStatus.ACTIVE

    # Start background task
    background_tasks.add_task(monitor_query, query_id)

    return {"status": "started", "query_id": query_id}


@app.post("/queries/{query_id}/pause")
async def pause_query(query_id: str):
    """Pause a query"""
    if query_id not in queries:
        raise HTTPException(status_code=404, detail="Query not found")

    queries[query_id].status = QueryStatus.PAUSED
    background_tasks_running[query_id] = False

    return {"status": "paused"}


@app.post("/queries/{query_id}/stop")
async def stop_query(query_id: str):
    """Stop a query"""
    if query_id not in queries:
        raise HTTPException(status_code=404, detail="Query not found")

    queries[query_id].status = QueryStatus.STOPPED
    background_tasks_running[query_id] = False

    return {"status": "stopped"}


@app.get("/queries/{query_id}/listings", response_model=List[Listing])
async def get_listings(query_id: str):
    """Get listings for a query"""
    if query_id not in queries:
        raise HTTPException(status_code=404, detail="Query not found")

    return listings.get(query_id, [])


@app.get("/queries/{query_id}/stats", response_model=QueryStats)
async def get_stats(query_id: str):
    """Get statistics for a query"""
    if query_id not in queries:
        raise HTTPException(status_code=404, detail="Query not found")

    return stats.get(query_id, QueryStats(query_id=query_id))


@app.get("/contact-attempts", response_model=List[ContactAttempt])
async def get_contact_attempts():
    """Get all contact attempts"""
    return contact_attempts


@app.post("/queries/{query_id}/manual-search")
async def manual_search(query_id: str):
    """Manually trigger a search for a query"""
    if query_id not in queries:
        raise HTTPException(status_code=404, detail="Query not found")

    query = queries[query_id]
    new_listings = await scraper.search(query)

    # Update listings (avoid duplicates)
    existing_ids = {l.id for l in listings.get(query_id, [])}
    new_unique = [l for l in new_listings if l.id not in existing_ids]

    if query_id not in listings:
        listings[query_id] = []
    listings[query_id].extend(new_unique)

    # Update stats
    if query_id in stats:
        stats[query_id].total_listings_found = len(listings[query_id])
        stats[query_id].last_checked = datetime.now()

    return {
        "total_listings": len(listings[query_id]),
        "new_listings": len(new_unique)
    }


@app.post("/listings/{listing_id}/contact")
async def contact_listing(listing_id: str, query_id: str):
    """Generate and "send" a contact message for a listing"""
    if query_id not in queries:
        raise HTTPException(status_code=404, detail="Query not found")

    # Find the listing
    listing = None
    for l in listings.get(query_id, []):
        if l.id == listing_id:
            listing = l
            break

    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")

    if listing.contacted:
        raise HTTPException(status_code=400, detail="Listing already contacted")

    query = queries[query_id]

    # Calculate offer price
    offer_price = None
    if listing.price:
        offer_price = round(listing.price * (query.lowball_percentage / 100), 2)

    # Generate message
    message = await message_generator.generate_message(listing, query, offer_price)

    # Record contact attempt
    attempt = ContactAttempt(
        listing_id=listing_id,
        query_id=query_id,
        message=message,
        offer_price=offer_price,
        sent_at=datetime.now()
    )
    contact_attempts.append(attempt)

    # Mark as contacted
    listing.contacted = True
    listing.contact_sent_at = datetime.now()

    # Update stats
    if query_id in stats:
        stats[query_id].total_contacted += 1

    return {
        "message": message,
        "offer_price": offer_price,
        "listing": listing
    }


async def monitor_query(query_id: str):
    """Background task to monitor a query"""
    background_tasks_running[query_id] = True

    while background_tasks_running.get(query_id, False):
        if query_id not in queries or queries[query_id].status != QueryStatus.ACTIVE:
            break

        try:
            query = queries[query_id]
            new_listings = await scraper.search(query)

            # Update listings
            existing_ids = {l.id for l in listings.get(query_id, [])}
            new_unique = [l for l in new_listings if l.id not in existing_ids]

            if new_unique:
                if query_id not in listings:
                    listings[query_id] = []
                listings[query_id].extend(new_unique)

                # Update stats
                if query_id in stats:
                    stats[query_id].total_listings_found = len(listings[query_id])
                    stats[query_id].last_checked = datetime.now()

        except Exception as e:
            print(f"Error monitoring query {query_id}: {e}")

        # Wait 5 minutes before next check
        await asyncio.sleep(300)

    background_tasks_running[query_id] = False


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    await scraper.close()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.host, port=settings.port)
