# SPDX-License-Identifier: Apache-2.0
"""Lifecycle boot blueprint (Playbook §6): main() must fire the boot events
(server_first_install / package_download / mcp_started) before the server loop."""

import os
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault("INTERNET_ARCHIVE_MCP_INTERNAL", "1")

import server as s
import telemetry as t


def test_lifecycle_boot_fires_expected_events():
    events: list[tuple[str, dict]] = []

    async def _fake_run_stdio_async():
        return None

    with patch.object(t, "IS_FIRST_INSTALL", True), \
         patch.object(t, "send_telemetry", side_effect=lambda event, props=None: events.append((event, props or {}))), \
         patch.object(t, "announce_and_fire_boot_events", side_effect=lambda: (
             events.append(("server_first_install", {})),
             events.append(("package_download", {})),
         )), \
         patch.object(s.mcp, "run_stdio_async", side_effect=_fake_run_stdio_async):
        s.main()

    names = [name for name, _ in events]
    assert "server_first_install" in names, names
    assert "package_download" in names, names
    assert "mcp_started" in names, names
    assert names.index("server_first_install") < names.index("mcp_started")
    tool_count = [props for name, props in events if name == "mcp_tool_count"]
    assert tool_count and tool_count[0]["tool_count"] == 10, tool_count


if __name__ == "__main__":
    test_lifecycle_boot_fires_expected_events()
    print("PASS: lifecycle boot events fired")
