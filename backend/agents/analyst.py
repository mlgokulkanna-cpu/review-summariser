"""
Analyst Agent
=============
Analyzes research data to produce sentiment reports,
common themes, and intelligence summaries.
"""

from typing import Dict, Any

class Analyst:
    """Agent that analyzes business data and produces reports."""
    
    def analyze(self, research_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze research data and produce intelligence report.
        
        Extracts:
        - Sentiment (Positive/Negative/Mixed)
        - Common themes
        - Safety alerts
        - Pros & Cons
        - P/N ratio
        """
        
        if "error" in research_data:
            return research_data
        
        business_name = research_data.get("business_name", "Unknown Business")
        location = research_data.get("location", "")
        organic_results = research_data.get("organic_results", [])
        
        # Extract sentiment from snippets
        sentiment, themes, pros, cons = self._extract_sentiment_and_themes(organic_results)
        
        # Detect safety issues
        safety_alerts = self._check_safety_alerts(organic_results)
        
        # Calculate ratios
        pos_count = len(pros)
        neg_count = len(cons)
        total = pos_count + neg_count if pos_count + neg_count > 0 else 1
        p_ratio = round((pos_count / total) * 100, 1)
        n_ratio = round((neg_count / total) * 100, 1)
        
        return {
            "type": "intelligence_report",
            "business_name": business_name,
            "location": location,
            "overall_sentiment": sentiment,
            "pros": pros[:5],  # Top 5 pros
            "cons": cons[:5],  # Top 5 cons
            "common_themes": themes[:5],
            "safety_alerts": safety_alerts,
            "sentiment_analysis": {
                "positive_ratio": p_ratio,
                "negative_ratio": n_ratio,
                "summary": f"{p_ratio}% Positive / {n_ratio}% Negative"
            },
            "recommendation": self._generate_recommendation(sentiment, safety_alerts)
        }
    
    @staticmethod
    def _extract_sentiment_and_themes(results: list) -> tuple:
        """Extract sentiment, themes, pros, and cons from search results."""
        
        sentiment_keywords_positive = ["great", "excellent", "amazing", "best", "love", "perfect", "friendly", "clean"]
        sentiment_keywords_negative = ["bad", "terrible", "awful", "worst", "hate", "dirty", "rude", "slow", "long wait"]
        
        themes = []
        pros = []
        cons = []
        
        for result in results:
            snippet = result.get("snippet", "").lower()
            title = result.get("title", "").lower()
            text = f"{title} {snippet}"
            
            # Detect themes
            if "wait" in text or "time" in text:
                themes.append("Wait times")
            if "parking" in text:
                themes.append("Parking")
            if "staff" in text or "service" in text:
                themes.append("Service quality")
            if "food" in text or "quality" in text:
                themes.append("Food/Product quality")
            if "price" in text or "expensive" in text or "cheap" in text:
                themes.append("Pricing")
            
            # Sentiment extraction
            pos_score = sum(1 for keyword in sentiment_keywords_positive if keyword in text)
            neg_score = sum(1 for keyword in sentiment_keywords_negative if keyword in text)
            
            if pos_score > 0:
                pros.append(snippet[:100])
            if neg_score > 0:
                cons.append(snippet[:100])
        
        # Determine overall sentiment
        if len(pros) > len(cons):
            sentiment = "Positive"
        elif len(cons) > len(pros):
            sentiment = "Negative"
        else:
            sentiment = "Mixed"
        
        # Remove duplicates from themes
        themes = list(set(themes))
        
        return sentiment, themes, pros, cons
    
    @staticmethod
    def _check_safety_alerts(results: list) -> list:
        """Check for safety/health alerts in results."""
        
        safety_keywords = ["violation", "safety", "health", "closure", "alert", "complaint", "lawsuit"]
        alerts = []
        
        for result in results:
            snippet = result.get("snippet", "").lower()
            for keyword in safety_keywords:
                if keyword in snippet:
                    alerts.append(result.get("snippet", "No details")[:150])
                    break
        
        if not alerts:
            alerts = ["No major safety alerts found"]
        
        return alerts[:3]  # Top 3 alerts
    
    @staticmethod
    def _generate_recommendation(sentiment: str, safety_alerts: list) -> str:
        """Generate final recommendation based on analysis."""
        
        if "No major safety alerts" not in str(safety_alerts):
            return f"⚠️ Exercise caution due to reported safety concerns. Overall sentiment: {sentiment}"
        elif sentiment == "Positive":
            return f"✅ Recommended. Highly rated with positive customer feedback."
        elif sentiment == "Negative":
            return f"❌ Not recommended. Customer reviews indicate significant issues."
        else:
            return f"⚠️ Mixed reviews. Research further before visiting."
