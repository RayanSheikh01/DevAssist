import pytest
import respx
from httpx import Response

from devassist.config import settings
from devassist.tools.search import (
    MAX_RESULTS_CAP,
    MissingApiKey,
    ProviderError,
    RateLimited,
    web_search_impl,
)


@pytest.fixture
def tavily_only(monkeypatch):
    """Tavily key set, DDG fallback OFF — only Tavily can run."""
    monkeypatch.setattr(settings, "tavily_api_key", "test-key")
    monkeypatch.setattr(settings, "duckduckgo_fallback", False)


@pytest.fixture
def tavily_with_fallback(monkeypatch):
    """Tavily key set, DDG fallback ON — DDG runs if Tavily fails."""
    monkeypatch.setattr(settings, "tavily_api_key", "test-key")
    monkeypatch.setattr(settings, "duckduckgo_fallback", True)


@pytest.fixture
def ddg_only(monkeypatch):
    """No Tavily key, DDG fallback ON — only DDG can run."""
    monkeypatch.setattr(settings, "tavily_api_key", None)
    monkeypatch.setattr(settings, "duckduckgo_fallback", True)


@pytest.fixture
def nothing_configured(monkeypatch):
    """No Tavily key, no DDG fallback — must raise MissingApiKey."""
    monkeypatch.setattr(settings, "tavily_api_key", None)
    monkeypatch.setattr(settings, "duckduckgo_fallback", False)


@respx.mock
def test_tavily_success_returns_normalized_shape(tavily_only):
    tavily_payload = {
        "results": [
            {"title": "FastMCP", "url": "https://x/1", "content": "snippet 1", "score": 0.9},
            {"title": "MCP spec", "url": "https://x/2", "content": "snippet 2", "score": 0.8},
        ]
    }
    route = respx.post("https://api.tavily.com/search").mock(
        return_value=Response(200, json=tavily_payload)
    )

    result = web_search_impl("test query")

    assert route.called
    assert result == {
        "query": "test query",
        "source": "tavily",
        "results": [
            {"title": "FastMCP", "url": "https://x/1", "snippet": "snippet 1"},
            {"title": "MCP spec", "url": "https://x/2", "snippet": "snippet 2"},
        ],
    }


@respx.mock
def test_tavily_provider_error_no_fallback(tavily_only):
    respx.post("https://api.tavily.com/search").mock(return_value=Response(500))

    with pytest.raises(ProviderError):
        web_search_impl("test query")


@respx.mock
def test_tavily_rate_limited_no_fallback(tavily_only):
    respx.post("https://api.tavily.com/search").mock(return_value=Response(429))

    with pytest.raises(RateLimited):
        web_search_impl("test query")


@respx.mock
def test_tavily_failure_falls_back_to_ddg(tavily_with_fallback):
    respx.post("https://api.tavily.com/search").mock(return_value=Response(500))
    respx.get("https://api.duckduckgo.com/").mock(
        return_value=Response(
            200,
            json={
                "RelatedTopics": [
                    {"Text": "Python - general-purpose language", "FirstURL": "https://python.org"}
                ]
            },
        )
    )

    result = web_search_impl("test query")

    assert result == {
        "query": "test query",
        "source": "ddg",
        "results": [
            {
                "title": "Python",
                "url": "https://python.org",
                "snippet": "Python - general-purpose language",
            }
        ],
    }


@respx.mock
def test_ddg_used_when_no_tavily_key(ddg_only):
    route = respx.get("https://api.duckduckgo.com/").mock(
        return_value=Response(
            200,
            json={
                "RelatedTopics": [
                    {"Text": "FastMCP - MCP server framework", "FirstURL": "https://fastmcp.dev"}
                ]
            },
        )
    )

    result = web_search_impl("fastmcp")

    assert route.called
    assert result == {
        "query": "fastmcp",
        "source": "ddg",
        "results": [
            {
                "title": "FastMCP",
                "url": "https://fastmcp.dev",
                "snippet": "FastMCP - MCP server framework",
            }
        ],
    }


@respx.mock
def test_ddg_provider_error(ddg_only):
    respx.get("https://api.duckduckgo.com/").mock(return_value=Response(500))

    with pytest.raises(ProviderError):
        web_search_impl("test query")


def test_missing_api_key_when_nothing_configured(nothing_configured):
    with pytest.raises(MissingApiKey):
        web_search_impl("test query")


@respx.mock
def test_max_results_clamped_to_cap(tavily_only):
    """Spec: max_results capped at 10. Provider must be told the capped value."""
    captured = {}

    def _capture(request):
        import json
        captured["payload"] = json.loads(request.content)
        return Response(200, json={"results": []})

    respx.post("https://api.tavily.com/search").mock(side_effect=_capture)

    web_search_impl("q", max_results=999)

    assert captured["payload"]["max_results"] == MAX_RESULTS_CAP
