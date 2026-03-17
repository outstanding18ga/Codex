from __future__ import annotations

from pathlib import Path

import msal
import requests

from app.config import Settings

GRAPH_BASE = "https://graph.microsoft.com/v1.0"


class OneDriveGraphClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        authority = f"https://login.microsoftonline.com/{settings.tenant_id}"
        self.app = msal.ConfidentialClientApplication(
            client_id=settings.client_id,
            authority=authority,
            client_credential=settings.client_secret,
        )

    def _headers(self) -> dict[str, str]:
        token = self.app.acquire_token_for_client(scopes=["https://graph.microsoft.com/.default"])
        if "access_token" not in token:
            raise RuntimeError(f"Token error: {token}")
        return {"Authorization": f"Bearer {token['access_token']}"}

    def _content_url(self, onedrive_path: str) -> str:
        return f"{GRAPH_BASE}/users/{self.settings.graph_user}/drive/root:/{onedrive_path}:/content"

    def download_file(self, onedrive_path: str, target: Path) -> None:
        response = requests.get(self._content_url(onedrive_path), headers=self._headers(), timeout=60)
        response.raise_for_status()
        target.write_bytes(response.content)

    def upload_file(self, onedrive_path: str, source: Path) -> None:
        response = requests.put(self._content_url(onedrive_path), headers=self._headers(), data=source.read_bytes(), timeout=60)
        response.raise_for_status()
