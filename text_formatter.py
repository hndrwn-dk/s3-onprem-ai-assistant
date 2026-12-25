# text_formatter.py - Lightweight excerpt formatting

import re
from typing import Iterable, Iterator, List

_LINE = re.compile(r"[^\r\n]+")
_FENCE = re.compile(r"~{3,}|`{3,}")
_UNFINISHED = re.compile(r"(?:!|[`~]{1,2})\Z")
# "mermaid", with each letter written directly or as a character reference.
_DIAGRAM = re.compile(
    "".join(
        f"(?:{c}|&#0{{0,7}}(?:{ord(c)}|{ord(c.upper())});?"
        f"|&#x0{{0,7}}(?:{ord(c):x}|{ord(c.upper()):x});?)"
        for c in "mermaid"
    ),
    re.IGNORECASE | re.ASCII,
)


def smart_format_text(text: str, max_length: int = 600) -> str:
    """Collapse whitespace and trim to a readable excerpt."""
    if not text:
        return ""
    collapsed = " ".join(str(text).split())
    if len(collapsed) <= max_length:
        return collapsed
    trimmed = collapsed[:max_length].rsplit(" ", 1)[0]
    return trimmed + "..."


def _format_line(match: "re.Match[str]") -> str:
    line = match.group()
    if "```" in line or "~~~" in line:
        diagram = max((found.start() for found in _DIAGRAM.finditer(line)), default=-1)
        # A backtick fence cannot be followed by another backtick on its line.
        backticks_end = line.rfind("`") + 1

        def relabel(fence: "re.Match[str]") -> str:
            run, end = fence.group(), fence.end()
            opens = run[0] == "~" or end == backticks_end
            return run + "text " if opens and end <= diagram else run

        line = _FENCE.sub(relabel, line)
    return line.replace("![", "!\u200b[")


def display_text(text: object) -> str:
    """Prepare text for Markdown display: images as links, diagrams as code.

    A zero-width space separates "!" from "[", so the result does not depend on
    any preceding backslashes. Diagram fences are relabelled as plain text.
    """
    return _LINE.sub(_format_line, "" if text is None else str(text))


def _split_point(text: str) -> int:
    """Return where the text that depends on the next chunk begins."""
    start = max(text.rfind("\n"), text.rfind("\r")) + 1
    fences = [
        at for at in (text.find("```", start), text.find("~~~", start)) if at >= 0
    ]
    if fences:
        return min(fences)
    tail = _UNFINISHED.search(text, max(start, len(text) - 2))
    return tail.start() if tail else len(text)


def display_stream(chunks: Iterable[str]) -> Iterator[str]:
    """Apply display_text to streamed chunks, wherever they are split."""
    held: List[str] = []
    in_fence_line = False
    for chunk in chunks:
        held.append(chunk)
        if in_fence_line and "\n" not in chunk and "\r" not in chunk:
            continue
        text = "".join(held)
        cut = _split_point(text)
        if cut:
            yield display_text(text[:cut])
        held = [text[cut:]]
        in_fence_line = len(text) - cut > 2
    rest = "".join(held)
    if rest:
        yield display_text(rest)
