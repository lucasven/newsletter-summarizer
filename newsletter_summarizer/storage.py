"""SQLite storage layer for newsletter emails and summaries."""

import os
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional

from newsletter_summarizer.email_fetcher import EmailMessage


class EmailStorage:
    """SQLite-based storage for emails and their summaries."""

    def __init__(self, db_path: Optional[str] = None):
        """
        Initialize the email storage.

        Args:
            db_path: Path to SQLite database file.
                     Falls back to DB_PATH env var, then ~/.newsletter-summarizer/emails.db
        """
        if db_path is None:
            db_path = os.getenv("DB_PATH")
        if db_path is None:
            db_dir = Path.home() / ".newsletter-summarizer"
            db_dir.mkdir(parents=True, exist_ok=True)
            db_path = str(db_dir / "emails.db")

        self.db_path = db_path
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        """Get a database connection with row factory."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        """Initialize database tables if they don't exist."""
        with self._get_connection() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS emails (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    message_id TEXT UNIQUE,
                    subject TEXT,
                    sender TEXT,
                    date TEXT,
                    body_text TEXT,
                    body_html TEXT,
                    fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS summaries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email_id INTEGER REFERENCES emails(id) ON DELETE CASCADE,
                    summary_text TEXT,
                    model TEXT,
                    custom_prompt TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS tags (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    color TEXT DEFAULT '#6b7280'
                );

                CREATE TABLE IF NOT EXISTS email_tags (
                    email_id INTEGER REFERENCES emails(id) ON DELETE CASCADE,
                    tag_id INTEGER REFERENCES tags(id) ON DELETE CASCADE,
                    PRIMARY KEY (email_id, tag_id)
                );

                CREATE INDEX IF NOT EXISTS idx_emails_message_id ON emails(message_id);
                CREATE INDEX IF NOT EXISTS idx_summaries_email_id ON summaries(email_id);
                CREATE INDEX IF NOT EXISTS idx_email_tags_email_id ON email_tags(email_id);
            """)

    def save_email(self, email: EmailMessage) -> int:
        """
        Save an email to the database.

        Args:
            email: EmailMessage object to save

        Returns:
            The email's database ID (existing or newly created)
        """
        with self._get_connection() as conn:
            # Check if email already exists by message_id
            if email.message_id:
                cursor = conn.execute(
                    "SELECT id FROM emails WHERE message_id = ?",
                    (email.message_id,)
                )
                existing = cursor.fetchone()
                if existing:
                    return existing["id"]

            # Insert new email
            cursor = conn.execute(
                """
                INSERT INTO emails (message_id, subject, sender, date, body_text, body_html, fetched_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    email.message_id or None,
                    email.subject,
                    email.sender,
                    email.date,
                    email.body_text,
                    email.body_html,
                    datetime.now().isoformat(),
                )
            )
            return cursor.lastrowid

    def save_summary(
        self,
        email_id: int,
        summary: str,
        model: str,
        custom_prompt: Optional[str] = None
    ) -> int:
        """
        Save a summary for an email.

        Args:
            email_id: Database ID of the email
            summary: Summary text
            model: Model used for summarization
            custom_prompt: Custom prompt used (None for default)

        Returns:
            The summary's database ID
        """
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO summaries (email_id, summary_text, model, custom_prompt, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (email_id, summary, model, custom_prompt, datetime.now().isoformat())
            )
            return cursor.lastrowid

    def get_all_emails(self) -> list[dict]:
        """
        Get all emails with their latest summary.

        Returns:
            List of email dicts with subject, sender, date, and latest summary preview
        """
        with self._get_connection() as conn:
            cursor = conn.execute("""
                SELECT
                    e.id,
                    e.subject,
                    e.sender,
                    e.date,
                    e.fetched_at,
                    s.summary_text,
                    s.created_at as summary_created_at
                FROM emails e
                LEFT JOIN (
                    SELECT email_id, summary_text, created_at,
                           ROW_NUMBER() OVER (PARTITION BY email_id ORDER BY created_at DESC) as rn
                    FROM summaries
                ) s ON e.id = s.email_id AND s.rn = 1
                ORDER BY e.fetched_at DESC
            """)
            return [dict(row) for row in cursor.fetchall()]

    def get_email(self, email_id: int) -> Optional[dict]:
        """
        Get a single email with full content and all summaries.

        Args:
            email_id: Database ID of the email

        Returns:
            Email dict with full content and summaries list, or None if not found
        """
        with self._get_connection() as conn:
            # Get email
            cursor = conn.execute(
                "SELECT * FROM emails WHERE id = ?",
                (email_id,)
            )
            email_row = cursor.fetchone()
            if not email_row:
                return None

            email = dict(email_row)

            # Get all summaries for this email
            cursor = conn.execute(
                """
                SELECT id, summary_text, model, custom_prompt, created_at
                FROM summaries
                WHERE email_id = ?
                ORDER BY created_at DESC
                """,
                (email_id,)
            )
            email["summaries"] = [dict(row) for row in cursor.fetchall()]

            # Get tags for this email
            cursor = conn.execute(
                """
                SELECT t.id, t.name, t.color
                FROM tags t
                JOIN email_tags et ON t.id = et.tag_id
                WHERE et.email_id = ?
                ORDER BY t.name
                """,
                (email_id,)
            )
            email["tags"] = [dict(row) for row in cursor.fetchall()]

            return email

    def get_latest_summary(self, email_id: int) -> Optional[dict]:
        """
        Get the most recent summary for an email.

        Args:
            email_id: Database ID of the email

        Returns:
            Summary dict or None if no summaries exist
        """
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT id, summary_text, model, custom_prompt, created_at
                FROM summaries
                WHERE email_id = ?
                ORDER BY created_at DESC
                LIMIT 1
                """,
                (email_id,)
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    def search_emails(self, query: str) -> list[dict]:
        """
        Search emails by subject, sender, or body content.

        Args:
            query: Search query string

        Returns:
            List of matching email dicts
        """
        search_pattern = f"%{query}%"
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT
                    e.id,
                    e.subject,
                    e.sender,
                    e.date,
                    e.fetched_at,
                    s.summary_text
                FROM emails e
                LEFT JOIN (
                    SELECT email_id, summary_text,
                           ROW_NUMBER() OVER (PARTITION BY email_id ORDER BY created_at DESC) as rn
                    FROM summaries
                ) s ON e.id = s.email_id AND s.rn = 1
                WHERE e.subject LIKE ? OR e.sender LIKE ? OR e.body_text LIKE ?
                ORDER BY e.fetched_at DESC
                """,
                (search_pattern, search_pattern, search_pattern)
            )
            return [dict(row) for row in cursor.fetchall()]

    def get_unsummarized_emails(self) -> list[dict]:
        """
        Get emails that have no summaries.

        Returns:
            List of email dicts without summaries
        """
        with self._get_connection() as conn:
            cursor = conn.execute("""
                SELECT e.id, e.subject, e.sender, e.date, e.fetched_at
                FROM emails e
                LEFT JOIN summaries s ON e.id = s.email_id
                WHERE s.id IS NULL
                ORDER BY e.fetched_at DESC
            """)
            return [dict(row) for row in cursor.fetchall()]

    def delete_email(self, email_id: int) -> bool:
        """
        Delete an email and all its summaries.

        Args:
            email_id: Database ID of the email

        Returns:
            True if deleted, False if not found
        """
        with self._get_connection() as conn:
            # Delete summaries first (or rely on CASCADE)
            conn.execute("DELETE FROM summaries WHERE email_id = ?", (email_id,))
            cursor = conn.execute("DELETE FROM emails WHERE id = ?", (email_id,))
            return cursor.rowcount > 0

    def get_stats(self) -> dict:
        """
        Get storage statistics.

        Returns:
            Dict with total_emails, summarized_emails, total_summaries counts
        """
        with self._get_connection() as conn:
            cursor = conn.execute("SELECT COUNT(*) as count FROM emails")
            total_emails = cursor.fetchone()["count"]

            cursor = conn.execute("""
                SELECT COUNT(DISTINCT email_id) as count FROM summaries
            """)
            summarized_emails = cursor.fetchone()["count"]

            cursor = conn.execute("SELECT COUNT(*) as count FROM summaries")
            total_summaries = cursor.fetchone()["count"]

            return {
                "total_emails": total_emails,
                "summarized_emails": summarized_emails,
                "total_summaries": total_summaries,
            }

    # Tag methods

    def get_or_create_tag(self, name: str, conn=None) -> int:
        """Get tag ID by name, creating it if it doesn't exist."""
        name = name.lower().strip()

        def _do_get_or_create(c):
            cursor = c.execute("SELECT id FROM tags WHERE name = ?", (name,))
            row = cursor.fetchone()
            if row:
                return row["id"]
            cursor = c.execute("INSERT INTO tags (name) VALUES (?)", (name,))
            return cursor.lastrowid

        if conn:
            return _do_get_or_create(conn)
        else:
            with self._get_connection() as c:
                return _do_get_or_create(c)

    def add_tags_to_email(self, email_id: int, tag_names: list[str]) -> None:
        """Add multiple tags to an email."""
        with self._get_connection() as conn:
            for name in tag_names:
                if not name or not name.strip():
                    continue
                tag_id = self.get_or_create_tag(name, conn=conn)
                try:
                    conn.execute(
                        "INSERT OR IGNORE INTO email_tags (email_id, tag_id) VALUES (?, ?)",
                        (email_id, tag_id)
                    )
                except Exception:
                    pass  # Ignore duplicates

    def remove_tag_from_email(self, email_id: int, tag_id: int) -> bool:
        """Remove a tag from an email."""
        with self._get_connection() as conn:
            cursor = conn.execute(
                "DELETE FROM email_tags WHERE email_id = ? AND tag_id = ?",
                (email_id, tag_id)
            )
            return cursor.rowcount > 0

    def get_email_tags(self, email_id: int) -> list[dict]:
        """Get all tags for an email."""
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT t.id, t.name, t.color
                FROM tags t
                JOIN email_tags et ON t.id = et.tag_id
                WHERE et.email_id = ?
                ORDER BY t.name
                """,
                (email_id,)
            )
            return [dict(row) for row in cursor.fetchall()]

    def get_all_tags(self) -> list[dict]:
        """Get all existing tags."""
        with self._get_connection() as conn:
            cursor = conn.execute("SELECT id, name, color FROM tags ORDER BY name")
            return [dict(row) for row in cursor.fetchall()]

    def get_top_tags(self, limit: int = 15) -> list[dict]:
        """Get most-used tags sorted by usage count."""
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT t.id, t.name, t.color, COUNT(et.email_id) as usage_count
                FROM tags t
                JOIN email_tags et ON t.id = et.tag_id
                GROUP BY t.id
                ORDER BY usage_count DESC, t.name ASC
                LIMIT ?
                """,
                (limit,)
            )
            return [dict(row) for row in cursor.fetchall()]

    def get_emails_by_tag(self, tag_name: str) -> list[dict]:
        """Get all emails with a specific tag."""
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT
                    e.id,
                    e.subject,
                    e.sender,
                    e.date,
                    e.fetched_at,
                    s.summary_text
                FROM emails e
                JOIN email_tags et ON e.id = et.email_id
                JOIN tags t ON et.tag_id = t.id
                LEFT JOIN (
                    SELECT email_id, summary_text,
                           ROW_NUMBER() OVER (PARTITION BY email_id ORDER BY created_at DESC) as rn
                    FROM summaries
                ) s ON e.id = s.email_id AND s.rn = 1
                WHERE t.name = ?
                ORDER BY e.fetched_at DESC
                """,
                (tag_name.lower().strip(),)
            )
            return [dict(row) for row in cursor.fetchall()]

    def get_emails_by_tags(self, tag_names: list[str]) -> list[dict]:
        """Get all emails matching ANY of the given tags (OR logic)."""
        if not tag_names:
            return []

        # Normalize tag names
        normalized = [t.lower().strip() for t in tag_names if t]
        if not normalized:
            return []

        placeholders = ",".join("?" * len(normalized))
        with self._get_connection() as conn:
            cursor = conn.execute(
                f"""
                SELECT DISTINCT
                    e.id,
                    e.subject,
                    e.sender,
                    e.date,
                    e.fetched_at,
                    s.summary_text
                FROM emails e
                JOIN email_tags et ON e.id = et.email_id
                JOIN tags t ON et.tag_id = t.id
                LEFT JOIN (
                    SELECT email_id, summary_text,
                           ROW_NUMBER() OVER (PARTITION BY email_id ORDER BY created_at DESC) as rn
                    FROM summaries
                ) s ON e.id = s.email_id AND s.rn = 1
                WHERE t.name IN ({placeholders})
                ORDER BY e.fetched_at DESC
                """,
                normalized
            )
            return [dict(row) for row in cursor.fetchall()]
