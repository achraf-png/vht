"""PlusVibe.ai REST API client."""

import time
from typing import Any, Optional

import requests

BASE_URL = "https://api.plusvibe.ai/api/v1"
_MIN_INTERVAL = 1.0 / 5  # 5 requests per second


class PlusVibeError(Exception):
    """Raised when the API returns a non-2xx response."""

    def __init__(self, status_code: int, message: str) -> None:
        self.status_code = status_code
        super().__init__(f"HTTP {status_code}: {message}")


class PlusVibeClient:
    """Client for the PlusVibe.ai REST API.

    Two separate API keys are supported:
    - ``account_api_key``: account-level key used for workspace management.
    - ``workspace_api_key``: workspace-level key used for campaigns, leads, etc.

    Both keys are sent automatically via the ``x-api-key`` header depending on
    which resource is being accessed.
    """

    def __init__(
        self,
        account_api_key: str,
        workspace_api_key: str,
        timeout: int = 30,
    ) -> None:
        self.account_api_key = account_api_key
        self.workspace_api_key = workspace_api_key
        self.timeout = timeout
        self._session = requests.Session()
        self._last_request_time: float = 0.0

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _throttle(self) -> None:
        """Enforce the 5 req/s rate limit."""
        elapsed = time.monotonic() - self._last_request_time
        if elapsed < _MIN_INTERVAL:
            time.sleep(_MIN_INTERVAL - elapsed)

    def _request(
        self,
        method: str,
        path: str,
        api_key: str,
        params: Optional[dict] = None,
        json: Optional[dict] = None,
    ) -> Any:
        self._throttle()
        url = f"{BASE_URL}/{path.lstrip('/')}"
        headers = {
            "x-api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        self._last_request_time = time.monotonic()
        response = self._session.request(
            method,
            url,
            headers=headers,
            params=params,
            json=json,
            timeout=self.timeout,
        )
        if not response.ok:
            raise PlusVibeError(response.status_code, response.text)
        if response.content:
            return response.json()
        return None

    def _account(self, method: str, path: str, **kwargs: Any) -> Any:
        return self._request(method, path, self.account_api_key, **kwargs)

    def _workspace(self, method: str, path: str, **kwargs: Any) -> Any:
        return self._request(method, path, self.workspace_api_key, **kwargs)

    # ------------------------------------------------------------------
    # Workspaces  (account-level key)
    # ------------------------------------------------------------------

    def list_workspaces(self) -> Any:
        """Return all workspaces for the account."""
        return self._account("GET", "/workspaces/")

    def add_workspace(self, name: str) -> Any:
        """Create a new workspace under the account."""
        return self._account("POST", "/workspaces/", json={"name": name})

    # ------------------------------------------------------------------
    # Campaigns  (workspace-level key)
    # ------------------------------------------------------------------

    def list_campaigns(self) -> Any:
        """Return all campaigns in the workspace."""
        return self._workspace("GET", "/campaigns/")

    def create_campaign(self, payload: dict) -> Any:
        """Create a new campaign.

        ``payload`` should contain at minimum: ``name``.
        """
        return self._workspace("POST", "/campaigns/", json=payload)

    def get_campaign_name(self, campaign_id: str) -> Any:
        return self._workspace("GET", f"/campaigns/{campaign_id}/name")

    def set_campaign_name(self, campaign_id: str, name: str) -> Any:
        return self._workspace("PATCH", f"/campaigns/{campaign_id}/name", json={"name": name})

    def get_campaign_status(self, campaign_id: str) -> Any:
        return self._workspace("GET", f"/campaigns/{campaign_id}/status")

    def activate_campaign(self, campaign_id: str) -> Any:
        return self._workspace("POST", f"/campaigns/{campaign_id}/activate")

    def pause_campaign(self, campaign_id: str) -> Any:
        return self._workspace("POST", f"/campaigns/{campaign_id}/pause")

    def update_campaign(self, campaign_id: str, payload: dict) -> Any:
        return self._workspace("PATCH", f"/campaigns/{campaign_id}/", json=payload)

    def delete_campaign(self, campaign_id: str) -> Any:
        return self._workspace("DELETE", f"/campaigns/{campaign_id}/")

    def get_campaign_email_accounts(self, campaign_id: str) -> Any:
        return self._workspace("GET", f"/campaigns/{campaign_id}/email-accounts")

    def get_campaign_emails(self, campaign_id: str) -> Any:
        return self._workspace("GET", f"/campaigns/{campaign_id}/emails")

    def create_subsequence(self, campaign_id: str, payload: dict) -> Any:
        """Create a new subsequence inside a campaign."""
        return self._workspace("POST", f"/campaigns/{campaign_id}/subsequences", json=payload)

    # ------------------------------------------------------------------
    # Leads  (workspace-level key)
    # ------------------------------------------------------------------

    def add_leads_to_campaign(self, campaign_id: str, leads: list[dict]) -> Any:
        """Add one or more leads to a campaign.

        Each lead dict should contain at minimum: ``email``.
        """
        return self._workspace("POST", f"/campaigns/{campaign_id}/leads", json={"leads": leads})

    def add_leads_to_subsequence(
        self, campaign_id: str, subsequence_id: str, leads: list[dict]
    ) -> Any:
        return self._workspace(
            "POST",
            f"/campaigns/{campaign_id}/subsequences/{subsequence_id}/leads",
            json={"leads": leads},
        )

    def get_lead(self, campaign_id: str, email: str) -> Any:
        return self._workspace("GET", f"/campaigns/{campaign_id}/leads/{email}")

    def delete_lead_from_campaign(self, campaign_id: str, email: str) -> Any:
        return self._workspace("DELETE", f"/campaigns/{campaign_id}/leads/{email}")

    def update_lead_variables(self, campaign_id: str, email: str, payload: dict) -> Any:
        """Update variables or labels for a lead in a campaign."""
        return self._workspace("PATCH", f"/campaigns/{campaign_id}/leads/{email}", json=payload)

    def fetch_workspace_leads(self, params: Optional[dict] = None) -> Any:
        """Fetch all leads in the workspace with optional filtering params."""
        return self._workspace("GET", "/leads/", params=params)

    def update_lead_status(self, email: str, status: str) -> Any:
        return self._workspace("PATCH", f"/leads/{email}/status", json={"status": status})

    def get_lead_counts(self) -> Any:
        """Return lead counts grouped by status."""
        return self._workspace("GET", "/leads/counts")

    # ------------------------------------------------------------------
    # Blocklist  (workspace-level key)
    # ------------------------------------------------------------------

    def get_blocklist(self) -> Any:
        return self._workspace("GET", "/blocklist/")

    # ------------------------------------------------------------------
    # Email  (workspace-level key)
    # ------------------------------------------------------------------

    def compose_email(self, payload: dict) -> Any:
        """Compose and send a new email."""
        return self._workspace("POST", "/emails/compose", json=payload)
