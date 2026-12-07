"""Entry point for the autonauts-screen MCP server.

    python autonauts_screen_mcp.py             serve over stdio (what the AI client starts)
    python autonauts_screen_mcp.py --status    print one status report and exit
    python autonauts_screen_mcp.py --verify-log
"""

from __future__ import annotations

import argparse
import json
import os
import sys


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="autonauts-screen MCP server")
    parser.add_argument("--status", action="store_true",
                        help="print the status report and exit")
    parser.add_argument("--verify-log", action="store_true",
                        help="check the action log hash chain")
    parser.add_argument("--allowlist", help="path to the allowlist JSON")
    args = parser.parse_args(argv)

    if args.allowlist:
        os.environ["AUTONAUTS_ALLOWLIST_PATH"] = args.allowlist

    if args.verify_log:
        from autonauts_mcp import log
        ok, count, problem = log.verify_log()
        if ok:
            print(f"OK: {count} log entries verified")
        else:
            print(f"FAILED after {count} entries: {problem}")
        return 0 if ok else 1

    from autonauts_mcp import win32
    win32.make_dpi_aware()

    if args.status:
        from autonauts_mcp import server
        print(json.dumps(server.autonauts_status(), indent=2, default=str))
        return 0

    from autonauts_mcp.server import mcp
    mcp.run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
