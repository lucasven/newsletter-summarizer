"""Streamlit web interface for Newsletter Summarizer."""

import os
import subprocess
import sys
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv

from newsletter_summarizer.email_fetcher import OutlookIMAPFetcher
from newsletter_summarizer.oauth2_auth import OutlookOAuth2
from newsletter_summarizer.storage import EmailStorage
from newsletter_summarizer.summarizer import OpenRouterSummarizer

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Newsletter Summarizer",
    page_icon="📧",
    layout="wide",
)


def get_config() -> dict:
    """Load configuration from environment variables."""
    return {
        "openrouter_api_key": os.getenv("OPENROUTER_API_KEY"),
        "outlook_email": os.getenv("OUTLOOK_EMAIL"),
        "outlook_client_id": os.getenv("OUTLOOK_CLIENT_ID"),
        "outlook_password": os.getenv("OUTLOOK_PASSWORD"),
        "default_folder": os.getenv("NEWSLETTER_FOLDER", "Newsletters"),
    }


def get_oauth_token(config: dict) -> str | None:
    """Get OAuth2 token for Outlook."""
    if not config["outlook_client_id"]:
        return None

    try:
        oauth = OutlookOAuth2(
            client_id=config["outlook_client_id"],
            email=config["outlook_email"],
        )
        return oauth.get_access_token()
    except Exception as e:
        st.error(f"OAuth2 authentication failed: {e}")
        return None


def init_storage() -> EmailStorage:
    """Initialize email storage."""
    return EmailStorage()


def init_summarizer(config: dict) -> OpenRouterSummarizer | None:
    """Initialize the summarizer."""
    if not config["openrouter_api_key"]:
        return None
    return OpenRouterSummarizer(api_key=config["openrouter_api_key"])


def fetch_emails(config: dict, folder: str, count: int, storage: EmailStorage) -> int:
    """Fetch emails and store them in the database."""
    token = get_oauth_token(config)

    if token:
        fetcher = OutlookIMAPFetcher(
            email_address=config["outlook_email"],
            access_token=token,
        )
    elif config["outlook_password"]:
        fetcher = OutlookIMAPFetcher(
            email_address=config["outlook_email"],
            password=config["outlook_password"],
        )
    else:
        st.error("No authentication method configured. Set OUTLOOK_CLIENT_ID or OUTLOOK_PASSWORD.")
        return 0

    saved_count = 0
    try:
        with fetcher:
            emails = fetcher.get_latest_emails(folder, count)
            for email in emails:
                storage.save_email(email)
                saved_count += 1
    except Exception as e:
        st.error(f"Failed to fetch emails: {e}")

    return saved_count


def summarize_email_content(
    email_data: dict,
    summarizer: OpenRouterSummarizer,
    storage: EmailStorage,
    custom_prompt: str | None = None
) -> bool:
    """Summarize an email and save to storage."""
    try:
        result = summarizer.summarize(
            content=email_data["body_text"],
            subject=email_data["subject"],
            sender=email_data["sender"],
            custom_prompt=custom_prompt,
        )
        storage.save_summary(
            email_id=email_data["id"],
            summary=result.summary,
            model=result.model,
            custom_prompt=result.custom_prompt,
        )
        # Save AI-suggested tags
        if result.tags:
            storage.add_tags_to_email(email_data["id"], result.tags)
        return True
    except Exception as e:
        st.error(f"Summarization failed: {e}")
        return False


def render_sidebar(config: dict, storage: EmailStorage) -> list[str]:
    """Render the sidebar with controls. Returns list of selected tag names."""
    st.sidebar.title("Newsletter Summarizer")

    # Fetch controls
    folder = st.sidebar.text_input("Folder", value=config["default_folder"])
    count = st.sidebar.number_input("Count", min_value=1, max_value=100, value=10)

    has_email = bool(config["outlook_email"])
    has_auth = bool(config["outlook_client_id"] or config["outlook_password"])
    has_api_key = bool(config["openrouter_api_key"])

    if st.sidebar.button("Fetch Emails", type="primary", disabled=not (has_email and has_auth)):
        with st.spinner("Fetching emails..."):
            fetched = fetch_emails(config, folder, count, storage)
            if fetched > 0:
                st.sidebar.success(f"Fetched {fetched} emails")
                st.rerun()

    st.sidebar.divider()

    # Tag filter - show top tags by usage
    top_tags = storage.get_top_tags(limit=15)
    if top_tags:
        st.sidebar.markdown("**Filter by tags**")
        tag_options = [f"{t['name']} ({t['usage_count']})" for t in top_tags]
        tag_names = [t["name"] for t in top_tags]

        selected_display = st.sidebar.multiselect(
            "Select tags to filter",
            options=tag_options,
            default=[],
            label_visibility="collapsed",
            placeholder="All newsletters"
        )

        # Map display names back to actual tag names
        selected_tags = [tag_names[tag_options.index(d)] for d in selected_display]
    else:
        selected_tags = []

    st.sidebar.divider()

    # Stats (compact)
    stats = storage.get_stats()
    st.sidebar.caption(f"{stats['total_emails']} emails | {stats['summarized_emails']} summarized")

    # Summarize unsummarized
    unsummarized = storage.get_unsummarized_emails()
    if unsummarized:
        if st.sidebar.button(f"Summarize {len(unsummarized)} pending", disabled=not has_api_key):
            summarizer = init_summarizer(config)
            if summarizer:
                progress = st.sidebar.progress(0)
                for i, email in enumerate(unsummarized):
                    full_email = storage.get_email(email["id"])
                    summarize_email_content(full_email, summarizer, storage)
                    progress.progress((i + 1) / len(unsummarized))
                st.rerun()

    # Config status (minimal)
    if not (has_api_key and has_email and has_auth):
        st.sidebar.warning("Check .env config")

    return selected_tags


def render_tags(email: dict, storage: EmailStorage, key_prefix: str = ""):
    """Render tag chips with add/remove functionality."""
    tags = email.get("tags", [])

    # Inject custom CSS for pill-style buttons
    st.markdown("""
    <style>
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] > div > div > div > button {
        background-color: #3b82f6 !important;
        color: white !important;
        border: none !important;
        border-radius: 9999px !important;
        padding: 0.25rem 0.75rem !important;
        font-size: 0.875rem !important;
        white-space: nowrap !important;
    }
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] > div > div > div > button:hover {
        background-color: #2563eb !important;
    }
    </style>
    """, unsafe_allow_html=True)

    # Calculate number of columns needed (tags + add button)
    num_items = len(tags) + 1
    cols = st.columns(num_items + 4)  # Extra columns for spacing on right

    for i, tag in enumerate(tags):
        with cols[i]:
            if st.button(f"{tag['name']} ✕", key=f"{key_prefix}rm_{email['id']}_{tag['id']}", use_container_width=True):
                storage.remove_tag_from_email(email["id"], tag["id"])
                st.rerun()

    # Add button in the column right after tags
    with cols[len(tags)]:
        with st.popover("＋", use_container_width=True):
            all_tags = storage.get_all_tags()
            existing = [t["name"] for t in tags]
            available = [t["name"] for t in all_tags if t["name"] not in existing]

            new_tag = st.text_input("New tag", key=f"{key_prefix}newtag_{email['id']}", placeholder="e.g. tech")
            if available:
                selected = st.selectbox("Or existing", [""] + available, key=f"{key_prefix}seltag_{email['id']}")
            else:
                selected = ""

            if st.button("Add", key=f"{key_prefix}addtag_{email['id']}"):
                tag_to_add = new_tag.strip() or selected
                if tag_to_add:
                    storage.add_tags_to_email(email["id"], [tag_to_add])
                    st.rerun()


def render_reading_view(emails: list[dict], storage: EmailStorage, summarizer: OpenRouterSummarizer | None):
    """Render minimalist reading view - content only, expandable details."""
    if not emails:
        st.info("No emails found. Use the sidebar to fetch emails.")
        return

    # Custom CSS for cleaner reading experience
    st.markdown("""
    <style>
    .reading-summary {
        font-size: 1.1rem;
        line-height: 1.6;
        padding: 1rem 0;
    }
    </style>
    """, unsafe_allow_html=True)

    for email_preview in emails:
        email = storage.get_email(email_preview["id"])
        if not email:
            continue

        # Summary content (always visible)
        if email["summaries"]:
            st.markdown(email["summaries"][0]["summary_text"])
        else:
            st.markdown("*No summary yet*")

        # Expandable header with all controls
        with st.expander("Details", expanded=False):
            st.markdown(f"**{email['subject']}**")
            st.caption(f"{email['sender']} | {email['date']}")

            # Tags
            render_tags(email, storage, key_prefix="read_")

            # Action buttons
            col1, col2, col3 = st.columns([1, 1, 4])
            with col1:
                with st.popover("Summarize" if not email["summaries"] else "Re-summarize"):
                    custom_prompt = st.text_area(
                        "Custom prompt (optional)",
                        key=f"read_prompt_{email['id']}",
                        height=80,
                        placeholder="Leave empty for default, or enter custom instructions..."
                    )
                    if st.button("Go", key=f"read_go_{email['id']}", disabled=summarizer is None):
                        with st.spinner("Summarizing..."):
                            if summarize_email_content(
                                email, summarizer, storage,
                                custom_prompt=custom_prompt.strip() if custom_prompt.strip() else None
                            ):
                                st.rerun()
            with col2:
                if st.button("Delete", key=f"read_del_{email['id']}"):
                    storage.delete_email(email["id"])
                    st.rerun()

            # Original HTML
            if email["body_html"]:
                with st.expander("View original email"):
                    st.components.v1.html(
                        f'<div style="background:white;padding:10px;">{email["body_html"]}</div>',
                        height=500,
                        scrolling=True
                    )

        st.divider()


def render_email_list(emails: list[dict], storage: EmailStorage, summarizer: OpenRouterSummarizer | None):
    """Render the list of emails with summaries visible."""
    if not emails:
        st.info("No emails found. Use the sidebar to fetch emails.")
        return

    for email_preview in emails:
        email = storage.get_email(email_preview["id"])
        if not email:
            continue

        # Email card
        st.markdown(f"### {email['subject']}")
        st.caption(f"{email['sender']} | {email['date']}")

        # Tags (chip/pills)
        render_tags(email, storage, key_prefix="detail_")

        # Summary (directly visible)
        if email["summaries"]:
            st.markdown(email["summaries"][0]["summary_text"])
        else:
            st.info("No summary yet")

        # Action buttons in a row
        col1, col2, col3 = st.columns([1, 1, 4])
        with col1:
            with st.popover("Summarize" if not email["summaries"] else "Re-summarize"):
                custom_prompt = st.text_area(
                    "Custom prompt (optional)",
                    key=f"prompt_{email['id']}",
                    height=80,
                    placeholder="Leave empty for default, or enter custom instructions..."
                )
                if st.button("Go", key=f"go_{email['id']}", disabled=summarizer is None):
                    with st.spinner("Summarizing..."):
                        if summarize_email_content(
                            email, summarizer, storage,
                            custom_prompt=custom_prompt.strip() if custom_prompt.strip() else None
                        ):
                            st.rerun()
        with col2:
            if st.button("Delete", key=f"del_{email['id']}"):
                storage.delete_email(email["id"])
                st.rerun()

        # Original HTML (collapsed)
        if email["body_html"]:
            with st.expander("View original email"):
                st.components.v1.html(
                    f'<div style="background:white;padding:10px;">{email["body_html"]}</div>',
                    height=500,
                    scrolling=True
                )

        st.divider()


def main():
    """Main Streamlit app entry point."""
    config = get_config()
    storage = init_storage()
    summarizer = init_summarizer(config)

    # Sidebar (returns list of selected tags)
    selected_tags = render_sidebar(config, storage)

    # Main content
    st.title("Newsletters")

    # Search (stays above tabs)
    search_query = st.text_input("Search", placeholder="Search by subject, sender, or content...")

    # Get emails based on filters
    if search_query:
        emails = storage.search_emails(search_query)
    elif selected_tags:
        emails = storage.get_emails_by_tags(selected_tags)
    else:
        emails = storage.get_all_emails()

    # View tabs
    reading_tab, details_tab = st.tabs(["Reading", "Details"])

    with reading_tab:
        render_reading_view(emails, storage, summarizer)

    with details_tab:
        render_email_list(emails, storage, summarizer)


def run_streamlit():
    """Entry point that launches Streamlit properly."""
    import subprocess
    import sys
    from pathlib import Path

    app_path = Path(__file__).resolve()
    subprocess.run([sys.executable, "-m", "streamlit", "run", str(app_path)])


if __name__ == "__main__":
    main()
