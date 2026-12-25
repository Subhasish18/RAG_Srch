"""Unit tests for `/ask` route citation allowlist and response contracts."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from docsbot.api.dependencies import get_dense_retriever, get_llm_provider, get_vector_store
from docsbot.api.main import create_app
from docsbot.api.v1.routes.ask import _extract_verified_citations
from docsbot.core.types import RetrievalMode
from docsbot.llm.base import LLMProvider, LLMRequest, LLMResponse
from docsbot.schemas.chunk import DocChunk
from docsbot.schemas.retrieval import RetrievalResult, RetrievedChunk


def _sample_candidate(key: str = "tutorial/first-steps#0") -> RetrievedChunk:
    chunk = DocChunk(
        id="00000000-0000-0000-0000-000000000001",
        chunk_key=key,
        file_path="tutorial/first-steps.md",
        heading="First Steps",
        heading_path=["First Steps"],
        section_anchor="first-steps",
        section_url="https://fastapi.tiangolo.com/tutorial/first-steps/#first-steps",
        chunk_index=0,
        token_count=42,
        text="## First Steps\n\nCreate an app with `app = FastAPI()`.",
        has_code_block=False,
    )
    return RetrievedChunk(chunk=chunk, score=0.91, rank=1, source="dense")


class _FakeRetriever:
    def retrieve(self, query: str, top_k: int = 5) -> RetrievalResult:
        return RetrievalResult(
            query=query,
            mode=RetrievalMode.DENSE_ONLY,
            candidates=[_sample_candidate()],
            latency_ms=12.5,
        )


class _FakeLLM(LLMProvider):
    @property
    def provider_name(self) -> str:
        return "fake"

    @property
    def model_name(self) -> str:
        return "fake-model"

    def generate(self, request: LLMRequest) -> LLMResponse:
        return LLMResponse(
            text="Use `app = FastAPI()` [tutorial/first-steps#0]. Ignore [made-up/page#99].",
            provider="fake",
            model="fake-model",
            latency_ms=25.0,
        )


class _FakeStore:
    def health_check(self) -> tuple[bool, int | None]:
        return True, 123


@pytest.mark.unit
def test_extract_verified_citations_filters_fabricated_keys() -> None:
    cands = [_sample_candidate()]
    text = "Answer [tutorial/first-steps#0] and [tutorial/fake#9] and [tutorial/first-steps#0]."
    verified = _extract_verified_citations(text, cands)
    assert len(verified) == 1
    assert verified[0].chunk_key == "tutorial/first-steps#0"


@pytest.mark.unit
def test_ask_and_health_endpoints_with_fakes() -> None:
    app = create_app()
    app.dependency_overrides[get_dense_retriever] = _FakeRetriever
    app.dependency_overrides[get_llm_provider] = _FakeLLM
    app.dependency_overrides[get_vector_store] = _FakeStore

    client = TestClient(app)
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["indexed_points"] == 123

    resp = client.post("/ask", json={"question": "How do I create an app?", "include_chunks": True})
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["citations"]) == 1
    assert body["citations"][0]["chunk_key"] == "tutorial/first-steps#0"
    assert len(body["retrieved_chunks"]) == 1
    assert "X-Request-ID" in resp.headers
