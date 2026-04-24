"""
Multi-Agent Orchestrator
========================
Routes user queries to appropriate agents:
- Researcher: gathers data via SerpAPI or placeholder
- Analyst: analyzes sentiment and creates reports
- Knowledge Manager: manages RAG knowledge base
"""

import os
from typing import Dict, Any
from agents.researcher import Researcher
from agents.analyst import Analyst
from agents.knowledge_manager import KnowledgeManager

class Orchestrator:
    """Main orchestrator for multi-agent workflow."""
    
    def __init__(self):
        self.researcher = Researcher()
        self.analyst = Analyst()
        self.knowledge_manager = KnowledgeManager()
    
    def analyze_business(
        self,
        business_name: str,
        location: str = None,
        category: str = None,
        aspect: str = None
    ) -> Dict[str, Any]:
        """
        Main workflow: route query to appropriate agents.
        
        1. Validate input (ask for location if missing)
        2. Researcher gathers data
        3. Analyst creates sentiment report
        4. Knowledge Manager saves findings
        """
        
        # Validate location for specific business
        if business_name and not location:
            return {
                "error": "Location required",
                "message": f"Please provide the city or area for '{business_name}'."
            }
        
        # Gather data via researcher
        research_results = self.researcher.research(
            business_name=business_name,
            location=location,
            category=category,
            aspect=aspect
        )
        
        if "error" in research_results:
            return research_results
        
        # Analyze findings via analyst
        analysis = self.analyst.analyze(research_results)
        
        # Save to knowledge base
        self.knowledge_manager.save_results(analysis, source="orchestrator_workflow")
        
        return analysis
    
    def search_top_businesses(self, category: str, city: str) -> Dict[str, Any]:
        """Find top-rated businesses in a category/city."""
        return self.researcher.search_top_businesses(category, city)
    
    def build_knowledge_base(self, corpus_path: str = "data/") -> Dict[str, Any]:
        """Index files into knowledge base."""
        return self.knowledge_manager.build_index(corpus_path)
    
    def search_knowledge_base(self, query: str, top_k: int = 5) -> Dict[str, Any]:
        """Search knowledge base."""
        return self.knowledge_manager.search(query, top_k)
    
    def add_to_knowledge_base(self, text: str, source: str = "manual") -> Dict[str, Any]:
        """Add content to knowledge base."""
        return self.knowledge_manager.add_content(text, source)
    
    def get_knowledge_base_status(self) -> Dict[str, Any]:
        """Get knowledge base status."""
        return self.knowledge_manager.get_status()
