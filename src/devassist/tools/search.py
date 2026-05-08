import httpx

from devassist.config import settings


TAVILY_URL = "https://api.tavily.com/search"
DDG_URL = "https://api.duckduckgo.com/"
MAX_RESULTS_CAP = 10


class MissingApiKey(Exception):
    """Raised when no Tavily key is set and the DuckDuckGo fallback is disabled."""


class ProviderError(Exception):
    """Raised when an upstream search provider returns an error or is unreachable."""


class RateLimited(ProviderError):
    """Raised when the provider rate-limits the request (HTTP 429)."""


def web_search_impl(
    query: str,
    max_results: int = 5,
    timeout_seconds: int | None = None,
) -> dict:
    """
    Search the web for `query` and return a normalized result envelope:

        {"query": str, "source": "tavily"|"ddg",
         "results": [{"title": str, "url": str, "snippet": str}, ...]}

    Tries Tavily first when an API key is configured. If Tavily fails (network
    error, 4xx/5xx, rate limit) and the DuckDuckGo fallback is enabled, falls
    back to DDG. Raises MissingApiKey only when neither path is available.
    """
    max_results = max(1, min(max_results, MAX_RESULTS_CAP))
    timeout = timeout_seconds or settings.web_search_timeout_seconds
    api_key = settings.tavily_api_key
    ddg_enabled = settings.duckduckgo_fallback

    if not api_key and not ddg_enabled:
        raise MissingApiKey(
            "No Tavily API key configured and DuckDuckGo fallback is disabled."
        )

    if api_key:
        try:
            return _tavily_search(query, api_key, max_results, timeout)
        except ProviderError:
            if not ddg_enabled:
                raise

    return _ddg_search(query, max_results, timeout)


def _tavily_search(query: str, api_key: str, max_results: int, timeout: float) -> dict:
    headers = {"Authorization": f"Bearer {api_key}"}
    payload = {"query": query, "max_results": max_results}
    try:
        resp = httpx.post(TAVILY_URL, json=payload, headers=headers, timeout=timeout)
    except httpx.HTTPError as exc:
        raise ProviderError(f"Tavily request failed: {exc}") from exc

    if resp.status_code == 429:
        raise RateLimited("Tavily rate-limited the request")
    if resp.status_code >= 400:
        raise ProviderError(f"Tavily returned HTTP {resp.status_code}")

    data = resp.json()
    raw = data.get("results", []) or []
    return {
        "query": query,
        "source": "tavily",
        "results": [_normalize_tavily(item) for item in raw[:max_results]],
    }


def _ddg_search(query: str, max_results: int, timeout: float) -> dict:
    params = {"q": query, "format": "json", "no_html": 1, "skip_disambig": 1}
    try:
        resp = httpx.get(DDG_URL, params=params, timeout=timeout)
    except httpx.HTTPError as exc:
        raise ProviderError(f"DuckDuckGo request failed: {exc}") from exc

    if resp.status_code == 429:
        raise RateLimited("DuckDuckGo rate-limited the request")
    if resp.status_code >= 400:
        raise ProviderError(f"DuckDuckGo returned HTTP {resp.status_code}")

    data = resp.json()
    raw = data.get("results") or data.get("RelatedTopics") or []
    return {
        "query": query,
        "source": "ddg",
        "results": [_normalize_ddg(item) for item in raw[:max_results]],
    }


def _normalize_tavily(item: dict) -> dict:
    # Tavily returns {"title", "url", "content", "score", ...}; map content->snippet.
    return {
        "title": item.get("title", ""),
        "url": item.get("url", ""),
        "snippet": item.get("content") or item.get("snippet") or "",
    }


def _normalize_ddg(item: dict) -> dict:
    # DDG instant-answer RelatedTopics: {"FirstURL", "Text", ...}.
    # Text often looks like "Title - description"; split once on " - " for a title.
    text = item.get("Text") or item.get("snippet") or ""
    title = item.get("title") or (text.split(" - ", 1)[0] if text else "")
    return {
        "title": title,
        "url": item.get("FirstURL") or item.get("url") or "",
        "snippet": text,
    }
