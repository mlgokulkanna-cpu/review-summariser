"""
Researcher Agent
================
Gathers business data via SerpAPI (or placeholder mocks for demo).
Searches for reviews, ratings, news, and safety alerts.
"""

import os
import requests
from typing import Dict, Any

SERPAPI_KEY = os.getenv("SERPAPI_KEY", "")

class Researcher:
    """Agent that gathers business intelligence."""
    
    def research(
        self,
        business_name: str,
        location: str = None,
        category: str = None,
        aspect: str = None
    ) -> Dict[str, Any]:
        """
        Main research workflow.
        - Specific business + location: search reviews & news
        - City + category: find top businesses
        - Aspect: include in search parameters
        """
        
        if business_name and location:
            return self.search_business_reviews(business_name, location, aspect)
        elif category and location:
            return self.search_top_businesses(category, location)
        else:
            return {
                "error": "Insufficient input",
                "message": "Provide either (business_name + location) or (category + city)"
            }
    
    def search_business_reviews(
        self,
        business_name: str,
        location: str,
        aspect: str = None
    ) -> Dict[str, Any]:
        """Search for reviews, ratings, and safety info about a business."""
        
        if not SERPAPI_KEY or SERPAPI_KEY == "your_serpapi_key_here":
            # Return mock data for demo
            return self._mock_business_reviews(business_name, location, aspect)
        
        # Real SerpAPI call
        query = f"{business_name} {location} reviews"
        if aspect:
            query += f" {aspect}"
        query += " safety health violations"
        
        params = {
            "engine": "google",
            "q": query,
            "location": location,
            "num": 10,
            "api_key": SERPAPI_KEY,
        }
        
        try:
            response = requests.get("https://serpapi.com/search", params=params, timeout=15)
            response.raise_for_status()
            data = response.json()
            
            return {
                "query": query,
                "business_name": business_name,
                "location": location,
                "organic_results": data.get("organic_results", [])[:6],
                "local_results": data.get("local_results", {}).get("places", [])[:5],
                "knowledge_graph": data.get("knowledge_graph", {}),
            }
        except requests.RequestException as e:
            return {"error": str(e), "query": query}
    
    def search_top_businesses(self, category: str, city: str) -> Dict[str, Any]:
        """Find top-rated businesses of a category in a city."""
        
        if not SERPAPI_KEY or SERPAPI_KEY == "your_serpapi_key_here":
            return self._mock_top_businesses(category, city)
        
        query = f"top rated {category} in {city}"
        params = {
            "engine": "google",
            "q": query,
            "location": city,
            "num": 10,
            "api_key": SERPAPI_KEY,
        }
        
        try:
            response = requests.get("https://serpapi.com/search", params=params, timeout=15)
            response.raise_for_status()
            data = response.json()
            
            return {
                "query": query,
                "category": category,
                "city": city,
                "organic_results": data.get("organic_results", [])[:8],
                "local_results": data.get("local_results", {}).get("places", [])[:8],
            }
        except requests.RequestException as e:
            return {"error": str(e), "query": query}
    
    @staticmethod
    def _mock_business_reviews(business_name: str, location: str, aspect: str = None) -> Dict[str, Any]:
        """Mock business reviews for demo (when API key not configured)."""
        return {
            "query": f"{business_name} {location} {aspect or 'reviews'}",
            "business_name": business_name,
            "location": location,
            "type": "mock_data",
            "organic_results": [
                {
                    "title": f"{business_name} - Reviews & Ratings",
                    "snippet": "★★★★☆ 4.5/5 stars. Great atmosphere and friendly staff. Some customers mention parking issues.",
                    "link": f"https://example.com/{business_name.replace(' ', '-')}"
                },
                {
                    "title": f"What people are saying about {business_name}",
                    "snippet": "Popular for food quality. Wait times can be long during peak hours.",
                    "link": "https://example.com/reviews"
                }
            ],
            "local_results": [
                {
                    "title": business_name,
                    "address": f"123 Main St, {location}",
                    "rating": 4.5,
                    "review_count": 342
                }
            ]
        }
    
    @staticmethod
    def _mock_top_businesses(category: str, city: str) -> Dict[str, Any]:
        """Mock top businesses for demo."""
        return {
            "query": f"top rated {category} in {city}",
            "category": category,
            "city": city,
            "type": "mock_data",
            "local_results": [
                {"title": f"Top {category} Place 1", "address": f"Main St, {city}", "rating": 4.8},
                {"title": f"Popular {category} Place 2", "address": f"Oak Ave, {city}", "rating": 4.6},
                {"title": f"Best Rated {category} Place 3", "address": f"Park Rd, {city}", "rating": 4.5},
            ]
        }
