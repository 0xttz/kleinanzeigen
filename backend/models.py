from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime
from enum import Enum


class QueryStatus(str, Enum):
    ACTIVE = "active"
    PAUSED = "paused"
    STOPPED = "stopped"


class SearchQuery(BaseModel):
    """Configuration for a Kleinanzeigen search query"""
    id: Optional[str] = None
    keywords: str = Field(..., description="Search keywords")
    location: Optional[str] = Field(None, description="Location to search in")
    radius: Optional[int] = Field(None, description="Search radius in km")
    category: Optional[str] = Field(None, description="Category ID")
    price_min: Optional[float] = Field(None, description="Minimum price")
    price_max: Optional[float] = Field(None, description="Maximum price")
    status: QueryStatus = Field(default=QueryStatus.ACTIVE)
    created_at: datetime = Field(default_factory=datetime.now)

    # Lowball strategy
    lowball_percentage: float = Field(
        default=50.0,
        description="Percentage of asking price to offer (e.g., 50 = 50% of price)"
    )
    custom_message_template: Optional[str] = Field(
        None,
        description="Custom message template (uses AI if not provided)"
    )


class Listing(BaseModel):
    """A Kleinanzeigen listing"""
    id: str
    title: str
    price: Optional[float]
    location: Optional[str]
    url: str
    description: Optional[str] = None
    posted_date: Optional[str] = None
    images: List[str] = Field(default_factory=list)
    contacted: bool = False
    contact_sent_at: Optional[datetime] = None


class ContactAttempt(BaseModel):
    """Record of a contact attempt"""
    listing_id: str
    query_id: str
    message: str
    offer_price: Optional[float]
    sent_at: datetime = Field(default_factory=datetime.now)
    status: str = "sent"  # sent, replied, no_response


class QueryStats(BaseModel):
    """Statistics for a query"""
    query_id: str
    total_listings_found: int = 0
    total_contacted: int = 0
    total_responses: int = 0
    success_rate: float = 0.0
    last_checked: Optional[datetime] = None
