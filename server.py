"""MCP server exposing housing_supply_rules.md over Streamable HTTP.

Designed for Render (or any HTTP host). Honors $PORT and binds 0.0.0.0.
Clients connect at:  https://<service>.onrender.com/mcp
"""

from __future__ import annotations

import os
from pathlib import Path

from mcp.server.fastmcp import FastMCP

DOC_PATH = Path(__file__).parent / "housing_supply_rules.md"
DOC_TEXT = DOC_PATH.read_text(encoding="utf-8")

mcp = FastMCP(
    "housing-supply-rules",
    host="0.0.0.0",
    port=int(os.environ.get("PORT", "8000")),
)


@mcp.resource("doc://housing-supply-rules")
def full_doc() -> str:
    """The complete housing supply rules document."""
    return DOC_TEXT


@mcp.tool()
def search_rules(query: str, max_chars: int = 4000) -> str:
    """Return paragraphs of the housing supply rules that contain `query`.

    Case-insensitive substring match. Results are joined with separators
    and truncated to `max_chars` so they fit in a tool response.
    """
    if not query.strip():
        return "Empty query."

    q = query.lower()
    hits = [p for p in DOC_TEXT.split("\n\n") if q in p.lower()]
    if not hits:
        return f"No matches for {query!r}."

    joined = "\n\n---\n\n".join(hits)
    if len(joined) > max_chars:
        joined = joined[:max_chars] + "\n\n… [truncated]"
    return joined


@mcp.tool()
def get_section(heading: str) -> str:
    """Return the section whose markdown heading contains `heading`.

    Matches the first `#`/`##`/`###` line containing the substring
    (case-insensitive) and returns everything up to the next heading
    of the same or higher level.
    """
    if not heading.strip():
        return "Empty heading."

    needle = heading.lower()
    lines = DOC_TEXT.splitlines()
    start = -1
    start_level = 0

    for i, line in enumerate(lines):
        if line.startswith("#"):
            level = len(line) - len(line.lstrip("#"))
            title = line.lstrip("#").strip().lower()
            if needle in title:
                start = i
                start_level = level
                break

    if start == -1:
        return f"No heading found containing {heading!r}."

    end = len(lines)
    for j in range(start + 1, len(lines)):
        line = lines[j]
        if line.startswith("#"):
            level = len(line) - len(line.lstrip("#"))
            if level <= start_level:
                end = j
                break

    return "\n".join(lines[start:end])


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
