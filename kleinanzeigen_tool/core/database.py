"""Database manager for tracking listings and messages."""

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any
import json


class DatabaseManager:
    """Manages SQLite database for tracking."""

    def __init__(self, db_path: str = "kleinanzeigen.db"):
        """Initialize database manager.

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = Path(db_path)
        self.conn = None
        self._init_database()

    def _init_database(self):
        """Initialize database tables."""
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.row_factory = sqlite3.Row

        cursor = self.conn.cursor()

        # Listings table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS listings (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                price REAL,
                description TEXT,
                location TEXT,
                seller_name TEXT,
                seller_id TEXT,
                url TEXT,
                image_urls TEXT,
                created_date TEXT,
                first_seen TEXT NOT NULL,
                last_seen TEXT NOT NULL,
                data_json TEXT
            )
        """)

        # Messages table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                listing_id TEXT NOT NULL,
                message TEXT NOT NULL,
                sent_at TEXT NOT NULL,
                success BOOLEAN NOT NULL,
                error TEXT,
                FOREIGN KEY (listing_id) REFERENCES listings(id)
            )
        """)

        # Message rate limiting table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS message_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                listing_id TEXT NOT NULL
            )
        """)

        # Searches table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS searches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query TEXT NOT NULL,
                filters TEXT,
                executed_at TEXT NOT NULL,
                results_count INTEGER
            )
        """)

        self.conn.commit()

    def add_listing(self, listing_data: Dict[str, Any]) -> bool:
        """Add or update a listing.

        Args:
            listing_data: Dictionary with listing information

        Returns:
            True if listing was added/updated
        """
        cursor = self.conn.cursor()
        now = datetime.now().isoformat()

        # Check if listing exists
        cursor.execute("SELECT first_seen FROM listings WHERE id = ?",
                      (listing_data['id'],))
        existing = cursor.fetchone()

        if existing:
            first_seen = existing[0]
        else:
            first_seen = now

        # Convert lists to JSON strings
        image_urls = json.dumps(listing_data.get('image_urls', []))
        data_json = json.dumps(listing_data)

        cursor.execute("""
            INSERT OR REPLACE INTO listings
            (id, title, price, description, location, seller_name, seller_id,
             url, image_urls, created_date, first_seen, last_seen, data_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            listing_data['id'],
            listing_data.get('title'),
            listing_data.get('price'),
            listing_data.get('description'),
            listing_data.get('location'),
            listing_data.get('seller_name'),
            listing_data.get('seller_id'),
            listing_data.get('url'),
            image_urls,
            listing_data.get('created_date'),
            first_seen,
            now,
            data_json
        ))

        self.conn.commit()
        return True

    def listing_exists(self, listing_id: str) -> bool:
        """Check if listing already exists in database.

        Args:
            listing_id: Listing ID to check

        Returns:
            True if listing exists
        """
        cursor = self.conn.cursor()
        cursor.execute("SELECT id FROM listings WHERE id = ?", (listing_id,))
        return cursor.fetchone() is not None

    def was_message_sent(self, listing_id: str) -> bool:
        """Check if message was already sent to this listing.

        Args:
            listing_id: Listing ID to check

        Returns:
            True if message was sent
        """
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT id FROM messages WHERE listing_id = ? AND success = 1",
            (listing_id,)
        )
        return cursor.fetchone() is not None

    def log_message(self, listing_id: str, message: str,
                   success: bool, error: Optional[str] = None):
        """Log a sent message.

        Args:
            listing_id: Listing ID
            message: Message content
            success: Whether message was sent successfully
            error: Error message if failed
        """
        cursor = self.conn.cursor()
        now = datetime.now().isoformat()

        cursor.execute("""
            INSERT INTO messages (listing_id, message, sent_at, success, error)
            VALUES (?, ?, ?, ?, ?)
        """, (listing_id, message, now, success, error))

        if success:
            cursor.execute("""
                INSERT INTO message_log (timestamp, listing_id)
                VALUES (?, ?)
            """, (now, listing_id))

        self.conn.commit()

    def get_messages_sent_last_hour(self) -> int:
        """Get count of messages sent in the last hour.

        Returns:
            Number of messages sent in last hour
        """
        cursor = self.conn.cursor()
        one_hour_ago = datetime.now().replace(
            minute=datetime.now().minute - 60
        ).isoformat()

        cursor.execute("""
            SELECT COUNT(*) FROM message_log
            WHERE timestamp > ?
        """, (one_hour_ago,))

        result = cursor.fetchone()
        return result[0] if result else 0

    def get_all_listings(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get all listings from database.

        Args:
            limit: Maximum number of listings to return

        Returns:
            List of listing dictionaries
        """
        cursor = self.conn.cursor()

        if limit:
            cursor.execute("""
                SELECT * FROM listings
                ORDER BY last_seen DESC
                LIMIT ?
            """, (limit,))
        else:
            cursor.execute("SELECT * FROM listings ORDER BY last_seen DESC")

        rows = cursor.fetchall()
        listings = []

        for row in rows:
            listing = dict(row)
            # Parse JSON fields
            if listing.get('image_urls'):
                listing['image_urls'] = json.loads(listing['image_urls'])
            if listing.get('data_json'):
                listing['data_json'] = json.loads(listing['data_json'])
            listings.append(listing)

        return listings

    def log_search(self, query: str, filters: Dict[str, Any],
                   results_count: int):
        """Log a search query.

        Args:
            query: Search query
            filters: Applied filters
            results_count: Number of results found
        """
        cursor = self.conn.cursor()
        now = datetime.now().isoformat()

        cursor.execute("""
            INSERT INTO searches (query, filters, executed_at, results_count)
            VALUES (?, ?, ?, ?)
        """, (query, json.dumps(filters), now, results_count))

        self.conn.commit()

    def get_statistics(self) -> Dict[str, Any]:
        """Get database statistics.

        Returns:
            Dictionary with statistics
        """
        cursor = self.conn.cursor()

        # Total listings
        cursor.execute("SELECT COUNT(*) FROM listings")
        total_listings = cursor.fetchone()[0]

        # Messages sent
        cursor.execute("SELECT COUNT(*) FROM messages WHERE success = 1")
        messages_sent = cursor.fetchone()[0]

        # Messages failed
        cursor.execute("SELECT COUNT(*) FROM messages WHERE success = 0")
        messages_failed = cursor.fetchone()[0]

        # Total searches
        cursor.execute("SELECT COUNT(*) FROM searches")
        total_searches = cursor.fetchone()[0]

        return {
            'total_listings': total_listings,
            'messages_sent': messages_sent,
            'messages_failed': messages_failed,
            'total_searches': total_searches
        }

    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
