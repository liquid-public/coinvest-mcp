"""Console entry point for the coinvest-mcp server (speaks MCP over stdio)."""

from __future__ import annotations

import sys

import anyio

from .config import ConfigError
from .server import run


def main() -> None:
    try:
        anyio.run(run)
    except ConfigError as exc:
        print(f"coinvest-mcp: {exc}", file=sys.stderr)
        raise SystemExit(2)
    except KeyboardInterrupt:
        raise SystemExit(0)


if __name__ == "__main__":
    main()
