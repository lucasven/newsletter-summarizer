"""OAuth2 authentication for Microsoft/Outlook accounts using MSAL."""

import json
import os
from pathlib import Path
from typing import Optional

import msal


class OutlookOAuth2:
    """Handles OAuth2 authentication for Outlook IMAP access."""

    # Microsoft OAuth2 endpoints for personal accounts
    AUTHORITY = "https://login.microsoftonline.com/consumers"

    # Scopes required for IMAP access
    # Note: offline_access is automatically requested by MSAL for refresh tokens
    SCOPES = [
        "https://outlook.office.com/IMAP.AccessAsUser.All",
    ]

    def __init__(
        self,
        client_id: str,
        email: str,
        token_cache_dir: Optional[Path] = None,
    ):
        """
        Initialize OAuth2 handler.

        Args:
            client_id: Azure app registration client ID
            email: User's email address (used as login hint)
            token_cache_dir: Directory to store token cache.
                             Falls back to TOKEN_CACHE_DIR env var, then ~/.newsletter-summarizer
        """
        self.client_id = client_id
        self.email = email

        # Set up token cache directory
        if token_cache_dir is None:
            env_cache_dir = os.getenv("TOKEN_CACHE_DIR")
            if env_cache_dir:
                token_cache_dir = Path(env_cache_dir)
            else:
                token_cache_dir = Path.home() / ".newsletter-summarizer"
        token_cache_dir.mkdir(parents=True, exist_ok=True)
        self.token_cache_dir = token_cache_dir
        self.token_cache_path = token_cache_dir / "token_cache.json"

        # Initialize MSAL token cache
        self._cache = msal.SerializableTokenCache()
        self._load_token_cache()

        # Create public client application (no client secret for personal accounts)
        self._app = msal.PublicClientApplication(
            client_id=self.client_id,
            authority=self.AUTHORITY,
            token_cache=self._cache,
        )

    def _load_token_cache(self) -> None:
        """Load token cache from disk if it exists."""
        if self.token_cache_path.exists():
            try:
                self._cache.deserialize(self.token_cache_path.read_text())
            except (json.JSONDecodeError, Exception):
                # If cache is corrupted, start fresh
                pass

    def _save_token_cache(self) -> None:
        """Save token cache to disk."""
        if self._cache.has_state_changed:
            self.token_cache_dir.mkdir(parents=True, exist_ok=True)
            self.token_cache_path.write_text(self._cache.serialize())

    def get_access_token(self) -> str:
        """
        Get a valid access token, refreshing if necessary.

        Returns:
            Valid access token string

        Raises:
            RuntimeError: If unable to obtain a token
        """
        # First, try to get token silently (from cache or refresh token)
        accounts = self._app.get_accounts(username=self.email)

        if accounts:
            result = self._app.acquire_token_silent(
                scopes=self.SCOPES,
                account=accounts[0],
            )
            if result and "access_token" in result:
                self._save_token_cache()
                return result["access_token"]

        # If silent acquisition failed, need interactive login
        result = self._acquire_token_interactive()

        if result and "access_token" in result:
            self._save_token_cache()
            return result["access_token"]

        # Handle errors
        error = result.get("error", "unknown_error") if result else "no_result"
        error_desc = (
            result.get("error_description", "No description")
            if result
            else "Authentication failed"
        )
        raise RuntimeError(f"Failed to obtain access token: {error} - {error_desc}")

    def _acquire_token_interactive(self) -> dict:
        """
        Acquire token via interactive browser flow.

        Returns:
            MSAL token response dict
        """
        print("\nOpening browser for Microsoft authentication...")
        print("Please sign in with your Microsoft account.")
        print(f"(Account: {self.email})\n")

        # Use device code flow as fallback if browser flow fails
        # This works better in CLI environments
        result = self._app.acquire_token_interactive(
            scopes=self.SCOPES,
            login_hint=self.email,
            prompt="select_account",
        )

        return result

    def clear_cache(self) -> None:
        """Clear the token cache (forces re-authentication on next use)."""
        if self.token_cache_path.exists():
            self.token_cache_path.unlink()
        self._cache = msal.SerializableTokenCache()
        self._app = msal.PublicClientApplication(
            client_id=self.client_id,
            authority=self.AUTHORITY,
            token_cache=self._cache,
        )
        print("Token cache cleared. You will need to re-authenticate on next run.")
