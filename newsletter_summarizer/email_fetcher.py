"""IMAP email fetcher for Outlook."""

import email
import email.message
import imaplib
from dataclasses import dataclass
from email.header import decode_header
from typing import Optional

import html2text
from bs4 import BeautifulSoup


@dataclass
class EmailMessage:
    """Represents a fetched email message."""

    subject: str
    sender: str
    date: str
    body_text: str
    body_html: Optional[str] = None
    message_id: str = ""


class OutlookIMAPFetcher:
    """Fetches emails from Outlook via IMAP."""

    def __init__(
        self,
        email_address: str,
        password: Optional[str] = None,
        access_token: Optional[str] = None,
        imap_server: str = "outlook.office365.com",
        imap_port: int = 993,
    ):
        """
        Initialize IMAP fetcher.

        Args:
            email_address: User's email address
            password: Password for basic auth (legacy, optional)
            access_token: OAuth2 access token (preferred, optional)
            imap_server: IMAP server hostname
            imap_port: IMAP server port

        Either password or access_token must be provided.
        If access_token is provided, it takes precedence over password.
        """
        self.email_address = email_address
        self.password = password
        self.access_token = access_token
        self.imap_server = imap_server
        self.imap_port = imap_port
        self.connection: Optional[imaplib.IMAP4_SSL] = None

        if not password and not access_token:
            raise ValueError("Either password or access_token must be provided")

    def connect(self) -> None:
        """Establish IMAP connection to Outlook."""
        try:
            self.connection = imaplib.IMAP4_SSL(self.imap_server, self.imap_port)

            if self.access_token:
                # Use OAuth2 XOAUTH2 authentication
                self._authenticate_oauth2()
                print(
                    f"Connected to {self.imap_server} as {self.email_address} (OAuth2)"
                )
            else:
                # Fall back to basic auth (legacy)
                self.connection.login(self.email_address, self.password)
                print(
                    f"Connected to {self.imap_server} as {self.email_address} (Basic Auth)"
                )
        except imaplib.IMAP4.error as e:
            raise ConnectionError(f"Failed to connect to Outlook: {e}")

    def _authenticate_oauth2(self) -> None:
        """Authenticate using OAuth2 XOAUTH2 mechanism."""
        # Build XOAUTH2 authentication string
        # Format: user=<email>\x01auth=Bearer <token>\x01\x01
        auth_string = (
            f"user={self.email_address}\x01auth=Bearer {self.access_token}\x01\x01"
        )

        # IMAP authenticate expects a callable that returns the auth string
        def auth_handler(response):
            return auth_string.encode("utf-8")

        self.connection.authenticate("XOAUTH2", auth_handler)

    def disconnect(self) -> None:
        """Close the IMAP connection."""
        if self.connection:
            try:
                self.connection.logout()
            except:
                pass
            self.connection = None

    def list_folders(self) -> list[str]:
        """List all available folders."""
        if not self.connection:
            raise ConnectionError("Not connected. Call connect() first.")

        status, folders = self.connection.list()
        if status != "OK":
            return []

        folder_names = []
        for folder in folders:
            if folder:
                # Parse folder name from IMAP response
                decoded = folder.decode() if isinstance(folder, bytes) else folder
                # Extract folder name (last part after the delimiter)
                parts = decoded.split(' "/" ')
                if len(parts) >= 2:
                    folder_name = parts[-1].strip('"')
                    folder_names.append(folder_name)

        return folder_names

    def _select_folder(self, folder: str) -> bool:
        """Select a folder, trying various name formats."""
        folder_variants = [
            folder,
            f'"{folder}"',
            f"INBOX/{folder}",
            f'"INBOX/{folder}"',
        ]

        for variant in folder_variants:
            try:
                status, _ = self.connection.select(variant)
                if status == "OK":
                    return True
            except:
                continue

        return False

    def get_latest_email(self, folder: str) -> Optional[EmailMessage]:
        """Fetch the latest email from a specific folder."""
        if not self.connection:
            raise ConnectionError("Not connected. Call connect() first.")

        if not self._select_folder(folder):
            folders = self.list_folders()
            raise ValueError(
                f"Could not find folder '{folder}'. Available folders: {folders}"
            )

        # Search for all emails in the folder
        status, messages = self.connection.search(None, "ALL")
        if status != "OK" or not messages[0]:
            print(f"No emails found in folder '{folder}'")
            return None

        # Get the latest email (last in the list)
        email_ids = messages[0].split()
        if not email_ids:
            return None

        latest_id = email_ids[-1]

        # Fetch the email
        status, msg_data = self.connection.fetch(latest_id, "(RFC822)")
        if status != "OK":
            return None

        # Parse the email
        raw_email = msg_data[0][1]
        msg = email.message_from_bytes(raw_email)

        return self._parse_email(msg)

    def get_latest_emails(self, folder: str, count: int = 30) -> list[EmailMessage]:
        """Fetch the latest N emails from a specific folder."""
        if not self.connection:
            raise ConnectionError("Not connected. Call connect() first.")

        if not self._select_folder(folder):
            folders = self.list_folders()
            raise ValueError(
                f"Could not find folder '{folder}'. Available folders: {folders}"
            )

        # Search for all emails in the folder
        status, messages = self.connection.search(None, "ALL")
        if status != "OK" or not messages[0]:
            print(f"No emails found in folder '{folder}'")
            return []

        # Get the latest N emails (from the end of the list)
        email_ids = messages[0].split()
        if not email_ids:
            return []

        # Take the last 'count' emails, most recent first
        latest_ids = email_ids[-count:] if len(email_ids) >= count else email_ids
        latest_ids = list(reversed(latest_ids))  # Most recent first

        emails = []
        for i, email_id in enumerate(latest_ids, 1):
            try:
                status, msg_data = self.connection.fetch(email_id, "(RFC822)")
                if status != "OK":
                    continue

                raw_email = msg_data[0][1]
                msg = email.message_from_bytes(raw_email)
                parsed = self._parse_email(msg)
                emails.append(parsed)
                print(f"  Fetched {i}/{len(latest_ids)}: {parsed.subject[:50]}...")
            except Exception as e:
                print(f"  Failed to fetch email {email_id}: {e}")
                continue

        return emails

    def _decode_header_value(self, value: str) -> str:
        """Decode email header value."""
        if not value:
            return ""

        decoded_parts = decode_header(value)
        result = []
        for part, charset in decoded_parts:
            if isinstance(part, bytes):
                result.append(part.decode(charset or "utf-8", errors="replace"))
            else:
                result.append(part)
        return " ".join(result)

    def _parse_email(self, msg: email.message.Message) -> EmailMessage:
        """Parse an email message into our EmailMessage dataclass."""
        subject = self._decode_header_value(msg.get("Subject", ""))
        sender = self._decode_header_value(msg.get("From", ""))
        date = msg.get("Date", "")
        message_id = msg.get("Message-ID", "")

        body_text = ""
        body_html = None

        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                content_disposition = str(part.get("Content-Disposition", ""))

                # Skip attachments
                if "attachment" in content_disposition:
                    continue

                try:
                    payload = part.get_payload(decode=True)
                    if payload:
                        charset = part.get_content_charset() or "utf-8"
                        text = payload.decode(charset, errors="replace")

                        if content_type == "text/plain":
                            body_text = text
                        elif content_type == "text/html":
                            body_html = text
                except Exception:
                    continue
        else:
            content_type = msg.get_content_type()
            try:
                payload = msg.get_payload(decode=True)
                if payload:
                    charset = msg.get_content_charset() or "utf-8"
                    text = payload.decode(charset, errors="replace")

                    if content_type == "text/plain":
                        body_text = text
                    elif content_type == "text/html":
                        body_html = text
            except Exception:
                pass

        # If we only have HTML, convert to text
        if not body_text and body_html:
            body_text = self._html_to_text(body_html)

        return EmailMessage(
            subject=subject,
            sender=sender,
            date=date,
            body_text=body_text,
            body_html=body_html,
            message_id=message_id,
        )

    def _html_to_text(self, html_content: str) -> str:
        """Convert HTML to readable text."""
        # First, use BeautifulSoup to clean up the HTML
        soup = BeautifulSoup(html_content, "html.parser")

        # Remove script and style elements
        for element in soup(["script", "style", "head", "meta", "link"]):
            element.decompose()

        # Convert to text using html2text
        converter = html2text.HTML2Text()
        converter.ignore_links = False
        converter.ignore_images = True
        converter.ignore_emphasis = False
        converter.body_width = 0  # No wrapping

        text = converter.handle(str(soup))

        # Clean up excessive whitespace
        lines = [line.strip() for line in text.split("\n")]
        lines = [line for line in lines if line]  # Remove empty lines

        return "\n\n".join(lines)

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.disconnect()
        return False
