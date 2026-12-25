# tests/test_streamlit_ui.py

from pathlib import Path
from types import SimpleNamespace

import pytest

IMAGE = "![alt](https://example.com/a.png)"
SHOWN = "!\u200b[alt](https://example.com/a.png)"


@pytest.mark.parametrize("cached", [True, False])
def test_generated_and_document_text_is_prepared_for_display(cached, monkeypatch):
    testing = pytest.importorskip("streamlit.testing.v1")
    import conversation
    import llm_factory
    import query_engine
    import response_cache

    stored = []
    citation = {"filename": IMAGE, "origin": "docs", "excerpt": f"excerpt {IMAGE}"}
    prepared = SimpleNamespace(
        citations=[SimpleNamespace(to_dict=lambda: citation)],
        source="docs",
        cached_answer=f"answer {IMAGE}" if cached else None,
        prompt="prompt",
        question="question",
        use_cache=True,
    )
    llm = SimpleNamespace(stream=lambda *args, **kwargs: iter(f"answer {IMAGE}"))
    monkeypatch.setattr(
        llm_factory, "provider_health", lambda *args: {"ok": True, "detail": IMAGE}
    )
    monkeypatch.setattr(llm_factory, "get_llm_client", lambda *args: llm)
    monkeypatch.setattr(query_engine, "prepare_query", lambda *args, **kwargs: prepared)
    monkeypatch.setattr(
        query_engine, "suggest_follow_ups", lambda *args: [f"more {IMAGE}"]
    )
    monkeypatch.setattr(
        response_cache.response_cache, "set", lambda *args: stored.append(args[1])
    )
    monkeypatch.setattr(
        conversation.ConversationMemory, "persist", lambda self, *args: None
    )

    script = Path(__file__).resolve().parents[1] / "streamlit_ui.py"
    app = testing.AppTest.from_file(str(script), default_timeout=60).run()
    app.chat_input[0].set_value("question").run()

    assert not app.exception
    shown = [item.value for item in [*app.markdown, *app.caption]]
    shown += [item.label for item in app.button]
    assert f"answer {SHOWN}" in shown
    assert f"excerpt {SHOWN}" in shown
    assert f"more {SHOWN}" in shown
    assert not any("![" in value for value in shown)
    assert app.session_state.messages[-1]["content"] == f"answer {IMAGE}"
    assert stored == ([] if cached else [f"answer {IMAGE}"])
