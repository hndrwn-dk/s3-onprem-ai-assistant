# tests/test_hardening.py

import importlib.util
import json
import threading
from unittest.mock import patch

import pytest

from fast_pdf_search import collect_pdf_matches
from llm_factory import (
    LLMError,
    get_llm_client,
    provider_health,
    resolve_settings,
)

AZURE = {
    "provider": "azure",
    "api_key": "test-value",
    "azure_deployment": "demo",
}


def _write_pdf(path, text):
    from pypdf import PdfWriter
    from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

    writer = PdfWriter()
    page = writer.add_blank_page(width=300, height=300)
    font = DictionaryObject(
        {
            NameObject("/Type"): NameObject("/Font"),
            NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica"),
        }
    )
    page[NameObject("/Resources")] = DictionaryObject(
        {NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})}
    )
    stream = DecodedStreamObject()
    stream.set_data(f"BT /F1 12 Tf 20 200 Td ({text}) Tj ET".encode())
    page[NameObject("/Contents")] = writer._add_object(stream)
    with open(path, "wb") as handle:
        writer.write(handle)


def test_pdf_search_finds_text(tmp_path, monkeypatch):
    (tmp_path / "docs").mkdir()
    _write_pdf(tmp_path / "docs" / "guide.pdf", "purge a versioned bucket")
    monkeypatch.chdir(tmp_path)
    hits = collect_pdf_matches("versioned")
    assert [(hit["file"], hit["page"]) for hit in hits] == [("guide.pdf", 1)]


@patch("llm_factory.requests.get")
def test_azure_health_requires_https(mock_get):
    health = provider_health({**AZURE, "azure_endpoint": "http://azure.example.com"})
    assert health["ok"] is False
    assert "https://" in health["detail"]
    mock_get.assert_not_called()


@patch("llm_factory.requests.get")
def test_azure_health_accepts_https(mock_get):
    mock_get.return_value.status_code = 200
    health = provider_health({**AZURE, "azure_endpoint": "https://azure.example.com"})
    assert health["ok"] is True


def test_azure_request_requires_https():
    pytest.importorskip("openai")
    client = get_llm_client({**AZURE, "azure_endpoint": "http://azure.example.com"})
    with pytest.raises(LLMError, match="https://"):
        client.invoke("hello")


def test_cors_denies_unlisted_origins():
    pytest.importorskip("fastapi")
    pytest.importorskip("langchain_huggingface")
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    import api

    options = next(
        m.kwargs for m in api.app.user_middleware if "allow_origins" in m.kwargs
    )
    app = FastAPI()
    app.add_middleware(
        api.CORSMiddleware,
        **{**options, "allow_origins": ["https://app.example.com"]},
    )
    preflight = {
        "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "X-API-Key, Content-Type",
    }
    with TestClient(app) as client:
        denied = client.options(
            "/ask", headers={"Origin": "https://other.example", **preflight}
        )
        allowed = client.options(
            "/ask", headers={"Origin": "https://app.example.com", **preflight}
        )
    assert "access-control-allow-origin" not in denied.headers
    assert allowed.status_code == 200
    assert allowed.headers["access-control-allow-origin"] == "https://app.example.com"
    assert "access-control-allow-credentials" not in allowed.headers


def test_index_build_writes_json_chunks(tmp_path, monkeypatch):
    pytest.importorskip("faiss")
    pytest.importorskip("langchain_huggingface")
    from langchain_core.documents import Document
    from langchain_core.embeddings import DeterministicFakeEmbedding
    from langchain_community.vectorstores import FAISS

    import build_embeddings_all as build

    monkeypatch.chdir(tmp_path)
    docs = [Document(page_content="purge a bucket", metadata={"source": "a.txt"})]
    embeddings = DeterministicFakeEmbedding(size=8)
    monkeypatch.setattr(build, "ensure_documents_for_embedding", lambda: True)
    monkeypatch.setattr(build, "load_documents_from_path", lambda: docs)
    monkeypatch.setattr(build, "HuggingFaceEmbeddings", lambda **kwargs: embeddings)

    assert build.build_vector_index() is True
    lines = (tmp_path / build.CHUNKS_PATH).read_text(encoding="utf-8").splitlines()
    assert json.loads(lines[0]) == {
        "text": "purge a bucket",
        "metadata": {"source": "a.txt"},
    }
    store = FAISS.load_local(
        str(tmp_path / build.VECTOR_INDEX_PATH),
        embeddings,
        allow_dangerous_deserialization=True,
    )
    assert store.similarity_search("purge a bucket", k=1)[0].metadata == {
        "source": "a.txt"
    }


@pytest.mark.parametrize(
    "provider, key_name, url_field, url_name",
    [
        ("openai", "OPENAI_API_KEY", "base_url", "OPENAI_BASE_URL"),
        ("groq", "GROQ_API_KEY", "base_url", "GROQ_BASE_URL"),
        (
            "openai_compat",
            "OPENAI_COMPAT_API_KEY",
            "base_url",
            "OPENAI_COMPAT_BASE_URL",
        ),
        ("azure", "AZURE_OPENAI_API_KEY", "azure_endpoint", "AZURE_OPENAI_ENDPOINT"),
    ],
)
def test_configured_key_stays_with_configured_endpoint(
    monkeypatch, provider, key_name, url_field, url_name
):
    configured = "https://llm.example.com/v1"
    monkeypatch.setattr(f"llm_factory.{key_name}", "configured-key")
    monkeypatch.setattr(f"llm_factory.{url_name}", configured)

    def key(**overrides):
        return resolve_settings({"provider": provider, **overrides})["api_key"]

    assert key() == "configured-key"
    assert key(**{url_field: configured + "/"}) == "configured-key"
    assert key(**{url_field: "https://other.example/v1"}) == ""
    assert key(**{url_field: "https://other.example/v1", "api_key": "own"}) == "own"


def test_vector_store_first_load_completes(monkeypatch):
    pytest.importorskip("langchain_community")
    pytest.importorskip("langchain_huggingface")
    import utils

    # A private copy of the module keeps the shared ModelCache state and lock untouched.
    spec = importlib.util.find_spec("model_cache")
    model_cache = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(model_cache)
    cache = model_cache.ModelCache
    embeddings, store = object(), object()
    loads = []

    class FakeFAISS:
        @staticmethod
        def load_local(path, loaded_embeddings, **kwargs):
            loads.append(loaded_embeddings)
            return store

    monkeypatch.setattr(utils, "check_vector_index_exists", lambda: True)
    monkeypatch.setattr(model_cache, "FAISS", FakeFAISS)
    monkeypatch.setattr(model_cache, "HuggingFaceEmbeddings", lambda **kw: embeddings)
    assert cache._embeddings is None

    results = []
    worker = threading.Thread(
        target=lambda: results.append(cache.get_vector_store()), daemon=True
    )
    worker.start()
    worker.join(timeout=10)

    assert not worker.is_alive(), "get_vector_store() did not finish"
    assert results == [store]
    assert loads == [embeddings]
