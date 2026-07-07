"""Environment-driven configuration for the coinvest-mcp server.

One running server == one Liquid user (the token's owner). All identity and
account scoping happens server-side from the token; nothing here selects
*whose* data to access.
"""

from __future__ import annotations

import os
from dataclasses import dataclass


class ConfigError(RuntimeError):
    """Raised when required configuration is missing or invalid."""


_TRUTHY = {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Config:
    base_url: str
    token: str
    read_only: bool
    timeout: float

    @classmethod
    def from_env(cls) -> "Config":
        base_url = os.environ.get("COINVEST_URL", "").strip().rstrip("/")
        token = os.environ.get("COINVEST_MCP_TOKEN", "").strip()
        if not base_url:
            raise ConfigError(
                "COINVEST_URL is required (e.g. https://coinvest.liquid.trade)"
            )
        if not token:
            raise ConfigError(
                "COINVEST_MCP_TOKEN is required (generate one in the Liquid web app)"
            )
        read_only = os.environ.get("COINVEST_READONLY", "").strip().lower() in _TRUTHY
        try:
            timeout = float(os.environ.get("COINVEST_TIMEOUT", "30"))
        except ValueError as exc:
            raise ConfigError("COINVEST_TIMEOUT must be a number (seconds)") from exc
        return cls(
            base_url=base_url,
            token=token,
            read_only=read_only,
            timeout=timeout,
        )
