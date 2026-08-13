import abc
import httpx
from typing import List, Dict, Any
from pydantic import BaseModel
from app.core.config import settings
from app.utils.logger import logger

class SearchResult(BaseModel):
    title: str
    url: str
    content: str
    score: float = 0.0

class SearchProvider(abc.ABC):
    @abc.abstractmethod
    def search(self, query: str, max_results: int = 5) -> List[SearchResult]:
        pass

class MockSearchProvider(SearchProvider):
    def search(self, query: str, max_results: int = 5) -> List[SearchResult]:
        return [
            SearchResult(title="Mock Vendor", url="https://mock.com", content="Mock vendor selling requested items.", score=0.9)
        ]

class TavilySearchProvider(SearchProvider):
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or settings.TAVILY_API_KEY
        self.base_url = "https://api.tavily.com/search"

    def search(self, query: str, max_results: int = 5) -> List[SearchResult]:
        if not self.api_key:
            logger.warning("No TAVILY_API_KEY configured. Falling back to mock results.")
            return MockSearchProvider().search(query, max_results)

        try:
            with httpx.Client() as client:
                response = client.post(
                    self.base_url,
                    json={
                        "api_key": self.api_key,
                        "query": query,
                        "search_depth": "basic",
                        "max_results": max_results,
                    },
                    timeout=10.0
                )
                response.raise_for_status()
                data = response.json()
                results = []
                for res in data.get("results", []):
                    results.append(SearchResult(
                        title=res.get("title", ""),
                        url=res.get("url", ""),
                        content=res.get("content", ""),
                        score=res.get("score", 0.0)
                    ))
                return results
        except Exception as e:
            logger.error(f"Tavily search failed: {e}")
            return []

class FirecrawlSearchProvider(SearchProvider):
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or settings.FIRECRAWL_API_KEY
        self.base_url = "https://api.firecrawl.dev/v1/search"

    def search(self, query: str, max_results: int = 5) -> List[SearchResult]:
        if not self.api_key:
            logger.warning("No FIRECRAWL_API_KEY configured. Falling back to mock results.")
            return MockSearchProvider().search(query, max_results)

        try:
            with httpx.Client() as client:
                response = client.post(
                    self.base_url,
                    json={
                        "query": query,
                        "limit": max_results,
                    },
                    headers={
                        "Authorization": f"Bearer {self.api_key}"
                    },
                    timeout=10.0
                )
                response.raise_for_status()
                data = response.json()
                results = []
                for res in data.get("data", []):
                    results.append(SearchResult(
                        title=res.get("title", ""),
                        url=res.get("url", ""),
                        content=res.get("description", ""),
                        score=0.9
                    ))
                return results
        except Exception as e:
            logger.error(f"Firecrawl search failed: {e}")
            return []
