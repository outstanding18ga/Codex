from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(slots=True)
class Settings:
    tenant_id: str
    client_id: str
    client_secret: str
    graph_user: str
    openai_api_key: str
    openai_model: str = "gpt-4o-mini"

    @classmethod
    def from_env(cls) -> "Settings":
        required = {
            "tenant_id": os.getenv("AZURE_TENANT_ID", ""),
            "client_id": os.getenv("AZURE_CLIENT_ID", ""),
            "client_secret": os.getenv("AZURE_CLIENT_SECRET", ""),
            "graph_user": os.getenv("GRAPH_USER_ID", ""),
            "openai_api_key": os.getenv("OPENAI_API_KEY", ""),
        }
        missing = [k for k, v in required.items() if not v]
        if missing:
            keys = ", ".join(missing)
            raise RuntimeError(f"Missing required environment variables: {keys}")

        return cls(
            tenant_id=required["tenant_id"],
            client_id=required["client_id"],
            client_secret=required["client_secret"],
            graph_user=required["graph_user"],
            openai_api_key=required["openai_api_key"],
            openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        )
