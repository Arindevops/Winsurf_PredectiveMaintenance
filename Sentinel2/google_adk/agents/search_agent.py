"""
Google Search Agent using Google ADK
"""

import asyncio
import aiohttp
import json
import os
from datetime import datetime
from typing import List, Dict, Optional, Any
from dataclasses import dataclass

@dataclass
class SearchResult:
    """Search result data structure"""
    title: str
    url: str
    snippet: str
    relevance_score: float
    source: str

class GoogleSearchAgent:
    """Google ADK Search Integration Agent"""
    
    def __init__(self, config=None):
        self.config = config
        self.session = None
        self.base_url = "https://www.googleapis.com/customsearch/v1"
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    def search(self, query: str, num_results: int = 10) -> List[SearchResult]:
        """Perform Google search and return results (simplified synchronous version)"""
        try:
            # Use actual Google API
            results = self._make_google_request(query, num_results)
            
            # Store results to file
            self._store_search_results(query, results)
            
            return results
            
        except Exception as e:
            print(f"❌ Search error for query '{query}': {e}")
            return []
    
    async def multi_query(self, queries: List[str]) -> Dict[str, List[SearchResult]]:
        """Perform multiple searches concurrently"""
        tasks = [self.search(query) for query in queries]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        return {
            query: result if not isinstance(result, Exception) else []
            for query, result in zip(queries, results)
        }
    
    def _simulate_search(self, query: str, num_results: int) -> List[SearchResult]:
        """Simulate search results (replace with actual Google ADK)"""
        # This is a placeholder - in production, use Google ADK API
        import time
        time.sleep(0.1)  # Simulate network delay
        
        # Simulate different results based on query content
        if "complaint" in query.lower() or "negative" in query.lower():
            return [
                SearchResult(
                    title=f"Customer complaints about {query.split()[0]} equipment",
                    url="https://example.com/complaints",
                    snippet="Users report various issues with equipment reliability and durability...",
                    relevance_score=0.8,
                    source="forum"
                ),
                SearchResult(
                    title=f"Quality issues with {query.split()[0]} products",
                    url="https://example.com/quality",
                    snippet="Analysis shows higher than expected failure rates...",
                    relevance_score=0.7,
                    source="review"
                )
            ]
        elif "reliability" in query.lower() or "review" in query.lower():
            return [
                SearchResult(
                    title=f"{query.split()[0]} Equipment Reliability Analysis",
                    url="https://example.com/reliability",
                    snippet="Industry analysis shows moderate reliability scores...",
                    relevance_score=0.9,
                    source="industry"
                ),
                SearchResult(
                    title=f"Technical Review: {query}",
                    url="https://example.com/technical",
                    snippet="Expert evaluation reveals good build quality...",
                    relevance_score=0.8,
                    source="technical"
                )
            ]
        else:
            return [
                SearchResult(
                    title=f"General information about {query}",
                    url="https://example.com/general",
                    snippet="Basic product information and specifications...",
                    relevance_score=0.6,
                    source="general"
                )
            ]
    
    def _make_google_request(self, query: str, num_results: int) -> List[SearchResult]:
        """Make actual Google API request using requests (simpler)"""
        import requests
        
        params = {
            'key': self.config.google_api_key if self.config else 'YOUR_API_KEY',
            'cx': self.config.search_engine_id if self.config else 'YOUR_SEARCH_ENGINE_ID',
            'q': query,
            'num': min(num_results, 10)
        }
        
        try:
            response = requests.get(self.base_url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                return self._extract_search_results(data, query)
            else:
                print(f"❌ Google API error: {response.status_code}")
                return self._simulate_search(query, num_results)
        except Exception as e:
            print(f"❌ Google request failed: {e}")
            return self._simulate_search(query, num_results)
    
    def _extract_search_results(self, api_response: Dict[str, Any], query: str) -> List[SearchResult]:
        """Extract search results from Google API response"""
        results = []
        
        for item in api_response.get('items', []):
            result = SearchResult(
                title=item.get('title', ''),
                url=item.get('link', ''),
                snippet=item.get('snippet', ''),
                relevance_score=self._calculate_relevance(item),
                source=self._determine_source(item.get('link', ''))
            )
            results.append(result)
        
        return results
    
    def _calculate_relevance(self, item: Dict[str, Any]) -> float:
        """Calculate relevance score for search result"""
        # Simple relevance calculation based on title and snippet
        title = item.get('title', '').lower()
        snippet = item.get('snippet', '').lower()
        
        # Higher relevance for technical/official sources
        if 'wikipedia' in item.get('link', ''):
            return 0.6
        elif 'gov' in item.get('link', ''):
            return 0.8
        elif 'edu' in item.get('link', ''):
            return 0.9
        else:
            return 0.7
    
    def _determine_source(self, url: str) -> str:
        """Determine source type from URL"""
        if 'wikipedia' in url:
            return 'wikipedia'
        elif 'gov' in url:
            return 'government'
        elif 'edu' in url:
            return 'academic'
        elif 'forum' in url or 'reddit' in url:
            return 'forum'
        elif 'review' in url:
            return 'review'
        else:
            return 'general'
    
    def _store_search_results(self, query: str, results: List[SearchResult]):
        """Store search results to Data_Set folder organized by manufacturer"""
        try:
            # Extract manufacturer from query (first word or common manufacturers)
            manufacturer = self._extract_manufacturer_from_query(query)
            
            # Create manufacturer directory structure
            data_set_path = r"C:\Users\Arindam\Code\CascadeProjects\windsurf-project\Sentinel\Sentinel2\Data_Set"
            manufacturer_path = os.path.join(data_set_path, manufacturer)
            os.makedirs(manufacturer_path, exist_ok=True)
            
            # Create filename with timestamp and query
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_query = "".join(c for c in query if c.isalnum() or c in (' ', '-', '_')).rstrip()
            safe_query = safe_query[:50]  # Limit length
            filename = f"google_search_{safe_query}_{timestamp}.json"
            filepath = os.path.join(manufacturer_path, filename)
            
            # Prepare data for storage
            search_data = {
                "query": query,
                "timestamp": datetime.now().isoformat(),
                "num_results": len(results),
                "results": [
                    {
                        "title": result.title,
                        "url": result.url,
                        "snippet": result.snippet,
                        "relevance_score": result.relevance_score,
                        "source": result.source
                    }
                    for result in results
                ]
            }
            
            # Save to file
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(search_data, f, indent=2, ensure_ascii=False)
            
            print(f"💾 Stored search results to: {manufacturer}/{filename}")
            
        except Exception as e:
            print(f"❌ Failed to store search results: {e}")
    
    def _extract_manufacturer_from_query(self, query: str) -> str:
        """Extract manufacturer name from query for folder organization"""
        # Common manufacturer names to look for
        manufacturers = {
            'stratasys': 'Stratasys',
            'abb': 'ABB',
            'siemens': 'Siemens',
            'ge': 'GE',
            'nordson': 'Nordson',
            'honeywell': 'Honeywell',
            'rockwell': 'Rockwell',
            'schneider': 'Schneider',
            'philips': 'Philips',
            'bosch': 'Bosch'
        }
        
        query_lower = query.lower()
        
        # Check for manufacturer names in query
        for manufacturer_key, manufacturer_name in manufacturers.items():
            if manufacturer_key in query_lower:
                return manufacturer_name
        
        # Default folder for unknown manufacturers
        return 'Other_Manufacturers'
