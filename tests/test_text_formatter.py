# tests/test_text_formatter.py

import time

import pytest

from text_formatter import display_stream, display_text, smart_format_text


def test_smart_format_short():
    assert smart_format_text("hello world") == "hello world"


def test_smart_format_trims():
    text = "word " * 200
    result = smart_format_text(text, max_length=40)
    assert len(result) <= 43
    assert result.endswith("...")


@pytest.mark.parametrize("slashes", range(5))
@pytest.mark.parametrize("target", ["(https://example.com/a.png)", "[ref]", ""])
def test_display_text_shows_images_as_links(slashes, target):
    prefix = "\\" * slashes
    result = display_text(f"{prefix}![alt]{target}")
    assert result == f"{prefix}!\u200b[alt]{target}"


@pytest.mark.parametrize(
    "text",
    [
        "Wow! See [the guide](https://example.com) and `a[0] != b`.",
        "# Title\n\n- one\n- two\n\n```bash\naws s3 ls\n```\n\nDone!",
        "The word mermaid in a sentence, or ```mermaid``` inline.",
        "a\r\nb\n\n",
        "",
    ],
)
def test_display_text_keeps_other_text(text):
    assert display_text(text) == text
    assert "".join(display_stream(list(text))) == text


@pytest.mark.parametrize(
    "fence", ["```", "~~~", "`````", "- ```", "> ~~~", "[^~~~]: ```"]
)
@pytest.mark.parametrize("info", ["mermaid", " Mermaid x", "mer&#109;aid", "mermaid-x"])
def test_display_text_shows_diagrams_as_code(fence, info):
    lines = display_text(f"{fence}{info}\nflowchart TD\n```").splitlines()
    assert lines[0].endswith(f"{fence[-3:]}text {info}")
    assert lines[1:] == ["flowchart TD", "```"]


def test_display_stream_matches_display_text_at_every_split():
    text = (
        "a! ![x](u) \\![y][r] `c` ~~d~~\n````mermaid\nA\n````\n~~~mermaid\nB\n~~~\n!["
    )
    expected = display_text(text)
    assert "![" not in expected
    assert "".join(display_stream(text)) == expected
    for first in range(len(text) + 1):
        for second in range(first, len(text) + 1):
            chunks = [text[:first], text[first:second], "", text[second:]]
            assert "".join(display_stream(chunks)) == expected


def test_display_stream_does_not_hold_back_plain_text():
    chunks = ["Hello ", "world!", " Bye"]
    assert list(display_stream(chunks)) == ["Hello ", "world", "! Bye"]


@pytest.mark.parametrize(
    "unit",
    [
        "`",
        "~",
        "!",
        "&#",
        "&#0",
        "``` ",
        "~~~ ",
        "~~~`",
        "~~~ mermaid ",
        "``` mermaid ",
        "~~~&#109;",
        "~~~\n",
        "![",
    ],
)
@pytest.mark.parametrize("prefix", ["", "```", "~~~"])
@pytest.mark.parametrize("suffix", ["a", "a`", "mermaid\n"])
def test_long_text_is_formatted_promptly(prefix, unit, suffix):
    text = prefix + unit * (100_000 // len(unit)) + suffix
    started = time.perf_counter()
    expected = display_text(text)
    assert "".join(display_stream([text])) == expected
    assert "".join(display_stream(text)) == expected
    assert time.perf_counter() - started < 10
