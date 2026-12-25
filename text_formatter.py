# text_formatter.py - Lightweight excerpt formatting

import html
import re
from typing import Iterable, Iterator

_LINE = re.compile(r"[^\r\n]+")
_FENCE = re.compile(r"~{3,}|`{3,}(?![^\r\n]*`)")
# Trailing text whose formatting depends on what the next chunk contains.
_PENDING = re.compile(r"(?:!|[`~]{1,2}|(?:`{3}|~{3})[^\r\n]*)\Z")


def smart_format_text(text: str, max_length: int = 600) -> str:
    """Collapse whitespace and trim to a readable excerpt."""
    if not text:
        return ""
    collapsed = " ".join(str(text).split())
    if len(collapsed) <= max_length:
        return collapsed
    trimmed = collapsed[:max_length].rsplit(" ", 1)[0]
    return trimmed + "..."


def _format_fence(match: "re.Match[str]") -> str:
    info = html.unescape(match.string[match.end() :]).lower()
    return match.group() + ("text " if "mermaid" in info else "")


def _format_line(match: "re.Match[str]") -> str:
    return _FENCE.sub(_format_fence, match.group()).replace("![", "!\u200b[")


def display_text(text: object) -> str:
    """Prepare text for Markdown display: images as links, diagrams as code.

    A zero-width space separates "!" from "[", so the result does not depend on
    any preceding backslashes. Diagram fences are relabelled as plain text.
    """
    return _LINE.sub(_format_line, "" if text is None else str(text))


def display_stream(chunks: Iterable[str]) -> Iterator[str]:
    """Apply display_text to streamed chunks, wherever they are split."""
    pending = ""
    for chunk in chunks:
        pending += chunk
        tail = _PENDING.search(pending)
        cut = tail.start() if tail else len(pending)
        if cut:
            yield display_text(pending[:cut])
            pending = pending[cut:]
    if pending:
        yield display_text(pending)
