"""PlusVibe.ai integration entry point.

Loads credentials from .env and verifies connectivity by listing
workspaces (account-level) and campaigns (workspace-level).
"""

import json
import os
import sys

from dotenv import load_dotenv

from plusvibe import PlusVibeClient
from plusvibe.client import PlusVibeError

load_dotenv()


def main() -> None:
    account_key = os.environ.get("PLUSVIBE_ACCOUNT_API_KEY", "")
    workspace_key = os.environ.get("PLUSVIBE_WORKSPACE_API_KEY", "")

    if not account_key or not workspace_key:
        print("ERROR: Missing API keys. Check your .env file.", file=sys.stderr)
        sys.exit(1)

    client = PlusVibeClient(
        account_api_key=account_key,
        workspace_api_key=workspace_key,
    )

    # --- Workspaces (account-level) ---
    print("=== Workspaces ===")
    try:
        workspaces = client.list_workspaces()
        print(json.dumps(workspaces, indent=2))
    except PlusVibeError as exc:
        print(f"Could not fetch workspaces: {exc}")

    # --- Campaigns (workspace-level) ---
    print("\n=== Campaigns ===")
    try:
        campaigns = client.list_campaigns()
        print(json.dumps(campaigns, indent=2))
    except PlusVibeError as exc:
        print(f"Could not fetch campaigns: {exc}")

    # --- Lead counts ---
    print("\n=== Lead Counts ===")
    try:
        counts = client.get_lead_counts()
        print(json.dumps(counts, indent=2))
    except PlusVibeError as exc:
        print(f"Could not fetch lead counts: {exc}")


if __name__ == "__main__":
    main()
