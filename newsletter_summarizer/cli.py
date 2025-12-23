#!/usr/bin/env python3
"""CLI tool for summarizing newsletter emails."""

import argparse
import os
import sys
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

from .email_fetcher import EmailMessage, OutlookIMAPFetcher
from .storage import EmailStorage
from .summarizer import OpenRouterSummarizer, SummaryResult


def get_config() -> dict:
    """Load configuration from environment variables."""
    # Load .env file from the project directory
    env_path = Path(__file__).parent.parent / ".env"
    load_dotenv(env_path)

    config = {
        "openrouter_api_key": os.getenv("OPENROUTER_API_KEY"),
        "outlook_email": os.getenv("OUTLOOK_EMAIL"),
        "outlook_password": os.getenv("OUTLOOK_PASSWORD"),
        "outlook_client_id": os.getenv("OUTLOOK_CLIENT_ID"),
        "imap_server": os.getenv("OUTLOOK_IMAP_SERVER", "outlook.office365.com"),
        "imap_port": int(os.getenv("OUTLOOK_IMAP_PORT", "993")),
        "newsletter_folder": os.getenv("NEWSLETTER_FOLDER", "@NewsDev"),
    }

    # Validate required config
    missing = []
    if not config["openrouter_api_key"]:
        missing.append("OPENROUTER_API_KEY")
    if not config["outlook_email"]:
        missing.append("OUTLOOK_EMAIL")

    # Either OAuth2 client_id OR password is required
    if not config["outlook_client_id"] and not config["outlook_password"]:
        missing.append("OUTLOOK_CLIENT_ID (recommended) or OUTLOOK_PASSWORD")

    if missing:
        print(f"Error: Missing required environment variables: {', '.join(missing)}")
        print(f"Please copy .env.example to .env and fill in the values.")
        sys.exit(1)

    return config


def sanitize_filename(text: str, max_length: int = 50) -> str:
    """Create a safe filename from text."""
    # Remove or replace unsafe characters
    unsafe_chars = '<>:"/\\|?*'
    for char in unsafe_chars:
        text = text.replace(char, "")

    # Replace spaces and other chars with underscores
    text = text.replace(" ", "_").replace(".", "_")

    # Truncate if too long
    if len(text) > max_length:
        text = text[:max_length]

    return text.strip("_") or "newsletter"


def format_summary_markdown(email_data: dict, summary_text: str) -> str:
    """Format summary as markdown for export."""
    return f"""# {email_data['subject']}

**From:** {email_data['sender']}
**Date:** {email_data['date']}
**Summarized:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

---

## Summary

{summary_text}

---

<details>
<summary>Original Content (click to expand)</summary>

```
{email_data['body_text'][:5000]}{"..." if len(email_data['body_text']) > 5000 else ""}
```

</details>
"""


def format_batch_markdown(summaries: list[dict]) -> str:
    """Format batch summaries as markdown for export."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    md_content = f"""# Newsletter Summaries

**Generated:** {timestamp}
**Total Newsletters:** {len(summaries)}

---

"""
    for i, item in enumerate(summaries, 1):
        md_content += f"""## {i}. {item["subject"]}

**From:** {item["sender"]}
**Date:** {item["date"]}

{item["summary"]}

---

"""
    return md_content


def get_oauth_token(config: dict) -> str | None:
    """Get OAuth2 token if client_id is configured."""
    if not config["outlook_client_id"]:
        return None

    print(f"\nAuthenticating with OAuth2 ({config['outlook_email']})...")
    try:
        from .oauth2_auth import OutlookOAuth2

        oauth = OutlookOAuth2(
            client_id=config["outlook_client_id"],
            email=config["outlook_email"],
        )
        return oauth.get_access_token()
    except RuntimeError as e:
        print(f"\nOAuth2 authentication error: {e}")
        print("\nTroubleshooting tips:")
        print("1. Make sure your Azure app has IMAP.AccessAsUser.All permission")
        print("2. Check that the app supports personal Microsoft accounts")
        print("3. Try clearing the token cache: rm -rf ~/.newsletter-summarizer")
        sys.exit(1)


def handle_connection_error(e: Exception, access_token: str | None) -> None:
    """Handle connection errors with appropriate troubleshooting tips."""
    print(f"\nConnection error: {e}")
    if access_token:
        print("\nTroubleshooting tips (OAuth2):")
        print("1. Make sure your Azure app has IMAP.AccessAsUser.All permission")
        print("2. The token may have expired - try clearing cache:")
        print("   rm -rf ~/.newsletter-summarizer")
        print("3. Verify the app registration supports personal Microsoft accounts")
    else:
        print("\nTroubleshooting tips (Basic Auth):")
        print("1. Check your email and password in .env")
        print("2. For accounts with 2FA, use an App Password:")
        print("   https://account.live.com/proofs/AppPassword")
        print("3. Make sure IMAP is enabled in your Outlook settings")
        print("\nRecommended: Use OAuth2 instead by setting OUTLOOK_CLIENT_ID")
    sys.exit(1)


def run_single_mode(args, config: dict, access_token: str | None, storage: EmailStorage) -> None:
    """Run in single email mode."""
    folder = args.folder or config["newsletter_folder"]

    print("Connecting to Outlook IMAP server...")

    try:
        with OutlookIMAPFetcher(
            email_address=config["outlook_email"],
            password=config["outlook_password"],
            access_token=access_token,
            imap_server=config["imap_server"],
            imap_port=config["imap_port"],
        ) as fetcher:
            # If list-folders flag, show folders and exit
            if args.list_folders:
                print("\nAvailable folders:")
                folders = fetcher.list_folders()
                for f in sorted(folders):
                    print(f"  - {f}")
                return

            # Fetch the latest email
            print(f"Fetching latest email from '{folder}'...")
            email_msg = fetcher.get_latest_email(folder)

            if not email_msg:
                print(f"No emails found in folder '{folder}'")
                return

            print(f"\nFound email:")
            print(f"  Subject: {email_msg.subject}")
            print(f"  From: {email_msg.sender}")
            print(f"  Date: {email_msg.date}")

    except ConnectionError as e:
        handle_connection_error(e, access_token)
    except ValueError as e:
        print(f"\nFolder error: {e}")
        sys.exit(1)

    # Save email to storage
    email_id = storage.save_email(email_msg)
    print(f"\nEmail saved to database (ID: {email_id})")

    # Summarize the email
    print("\nGenerating summary with Gemini...")

    try:
        summarizer = OpenRouterSummarizer(api_key=config["openrouter_api_key"])

        result = summarizer.summarize(
            content=email_msg.body_text,
            subject=email_msg.subject,
            sender=email_msg.sender,
        )

        # Save summary to storage
        storage.save_summary(
            email_id=email_id,
            summary=result.summary,
            model=result.model,
            custom_prompt=result.custom_prompt,
        )

        # Save AI-suggested tags
        if result.tags:
            storage.add_tags_to_email(email_id, result.tags)

        print("\n" + "=" * 60)
        print("SUMMARY")
        print("=" * 60)
        print(result.summary)
        if result.tags:
            print(f"\nTags: {', '.join(result.tags)}")
        print("=" * 60)
        print(f"\nSummary saved to database")

        # Export to markdown if requested
        if args.format == "md":
            email_data = {
                "subject": email_msg.subject,
                "sender": email_msg.sender,
                "date": email_msg.date,
                "body_text": email_msg.body_text,
            }
            md_content = format_summary_markdown(email_data, result.summary)
            if args.output:
                output_path = Path(args.output)
                output_path.parent.mkdir(parents=True, exist_ok=True)
                output_path.write_text(md_content, encoding="utf-8")
                print(f"Markdown exported to: {output_path}")
            else:
                print("\n--- Markdown Export ---")
                print(md_content)

    except RuntimeError as e:
        print(f"\nSummarization error: {e}")
        sys.exit(1)


def run_batch_mode(args, config: dict, access_token: str | None, storage: EmailStorage) -> None:
    """Run in batch mode - process multiple emails."""
    folder = args.folder or config["newsletter_folder"]
    count = args.batch

    print(f"Connecting to Outlook IMAP server...")

    try:
        with OutlookIMAPFetcher(
            email_address=config["outlook_email"],
            password=config["outlook_password"],
            access_token=access_token,
            imap_server=config["imap_server"],
            imap_port=config["imap_port"],
        ) as fetcher:
            # Fetch the latest N emails
            print(f"Fetching latest {count} emails from '{folder}'...")
            emails = fetcher.get_latest_emails(folder, count)

            if not emails:
                print(f"No emails found in folder '{folder}'")
                return

            print(f"\nFetched {len(emails)} emails")

    except ConnectionError as e:
        handle_connection_error(e, access_token)
    except ValueError as e:
        print(f"\nFolder error: {e}")
        sys.exit(1)

    # Save emails to storage
    print(f"\nSaving emails to database...")
    email_ids = []
    for email_msg in emails:
        email_id = storage.save_email(email_msg)
        email_ids.append((email_id, email_msg))

    print(f"Saved {len(email_ids)} emails to database")

    # Summarize each email
    print(f"\nGenerating summaries with Gemini...")
    summarizer = OpenRouterSummarizer(api_key=config["openrouter_api_key"])

    summaries = []
    for i, (email_id, email_msg) in enumerate(email_ids, 1):
        print(f"  Summarizing {i}/{len(email_ids)}: {email_msg.subject[:40]}...")
        try:
            result = summarizer.summarize(
                content=email_msg.body_text,
                subject=email_msg.subject,
                sender=email_msg.sender,
            )

            storage.save_summary(
                email_id=email_id,
                summary=result.summary,
                model=result.model,
                custom_prompt=result.custom_prompt,
            )

            # Save AI-suggested tags
            if result.tags:
                storage.add_tags_to_email(email_id, result.tags)

            summaries.append({
                "subject": email_msg.subject,
                "sender": email_msg.sender,
                "date": email_msg.date,
                "summary": result.summary,
                "tags": result.tags,
            })
        except RuntimeError as e:
            print(f"    Failed to summarize: {e}")
            summaries.append({
                "subject": email_msg.subject,
                "sender": email_msg.sender,
                "date": email_msg.date,
                "summary": f"*Failed to generate summary: {e}*",
            })

    # Get stats
    stats = storage.get_stats()

    print("\n" + "=" * 60)
    print("BATCH PROCESSING COMPLETE")
    print("=" * 60)
    print(f"Processed: {len(emails)} emails")
    print(f"Total in database: {stats['total_emails']} emails, {stats['total_summaries']} summaries")
    print("=" * 60)

    # Export to markdown if requested
    if args.format == "md":
        md_content = format_batch_markdown(summaries)
        if args.output:
            output_path = Path(args.output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(md_content, encoding="utf-8")
            print(f"\nMarkdown exported to: {output_path}")
        else:
            print("\n--- Markdown Export ---")
            print(md_content)


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Summarize newsletter emails from Outlook"
    )
    parser.add_argument(
        "--folder",
        help="Override the newsletter folder (default from .env)",
        default=None,
    )
    parser.add_argument(
        "--list-folders",
        action="store_true",
        help="List all available folders and exit",
    )
    parser.add_argument(
        "--format",
        choices=["db", "md"],
        default="db",
        help="Output format: db (database, default) or md (markdown export)",
    )
    parser.add_argument(
        "--output",
        help="Output file path for markdown export (requires --format md)",
        default=None,
    )
    parser.add_argument(
        "--batch",
        type=int,
        metavar="N",
        help="Process the last N emails (batch mode)",
    )
    parser.add_argument(
        "--stats",
        action="store_true",
        help="Show database statistics and exit",
    )

    args = parser.parse_args()

    # Initialize storage
    storage = EmailStorage()

    # Show stats if requested
    if args.stats:
        stats = storage.get_stats()
        print("=" * 60)
        print("Database Statistics")
        print("=" * 60)
        print(f"Total emails: {stats['total_emails']}")
        print(f"Emails with summaries: {stats['summarized_emails']}")
        print(f"Total summaries: {stats['total_summaries']}")
        print("=" * 60)
        return

    # Load configuration
    config = get_config()

    print("=" * 60)
    print("Newsletter Summarizer")
    print("=" * 60)

    # Get OAuth token if configured
    access_token = get_oauth_token(config)
    if not access_token and config["outlook_password"]:
        print(f"\nUsing basic authentication ({config['outlook_email']})...")

    # Run in batch or single mode
    if args.batch:
        run_batch_mode(args, config, access_token, storage)
    else:
        run_single_mode(args, config, access_token, storage)


if __name__ == "__main__":
    main()
