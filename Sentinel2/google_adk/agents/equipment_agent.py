"""
Main Equipment Intelligence Agent using Google ADK
"""

import asyncio
import json
import os
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, date

from .search_agent import GoogleSearchAgent, SearchResult
from .sentiment_agent import SentimentAnalysisAgent
from .reliability_agent import ReliabilityScoringAgent, ReliabilityMetrics
from google_adk.config.agent_config import AgentConfig, SearchType
from google_adk.config.search_queries import SearchQueries

@dataclass
class EquipmentResearchResult:
    """Complete equipment research result"""
    equipment_id: str
    manufacturer: str
    model: str
    research_timestamp: datetime
    reliability_metrics: ReliabilityMetrics
    search_results: Dict[str, List[SearchResult]]
    enhanced_rul_factor: float
    key_insights: List[str]

class EquipmentIntelligenceAgent:
    """Main equipment intelligence agent using Google ADK"""
    
    def __init__(self, config: AgentConfig = None):
        self.config = config or AgentConfig()
        self.search_agent = GoogleSearchAgent(config)
        self.sentiment_agent = SentimentAnalysisAgent()
        self.reliability_agent = ReliabilityScoringAgent()
        
    async def research_equipment(
        self, 
        equipment_id: str,
        manufacturer: str,
        model: str = None
    ) -> EquipmentResearchResult:
        """Perform comprehensive equipment research"""
        
        print(f"🔍 Starting research for {equipment_id}: {manufacturer} {model or ''}")
        
        # Step 1: Generate search queries
        queries = self._generate_search_queries(manufacturer, model)
        
        # Step 2: Execute searches (simplified synchronous version)
        search_results = {}
        for query in queries:
            search_results[query] = self.search_agent.search(query)
        
        # Step 3: Analyze sentiment of search results (simplified)
        sentiment_results = self._analyze_search_sentiments(search_results)
        
        # Step 4: Calculate reliability metrics (simplified synchronous version)
        reliability_metrics = self.reliability_agent.calculate_reliability_metrics(
            manufacturer, model, search_results
        )
        
        # Step 5: Generate key insights
        key_insights = self._extract_key_insights(
            search_results, sentiment_results, reliability_metrics
        )
        
        # Step 6: Calculate enhanced RUL factor
        enhanced_rul_factor = reliability_metrics.overall_reliability_factor
        
        # Step 7: Create result
        result = EquipmentResearchResult(
            equipment_id=equipment_id,
            manufacturer=manufacturer,
            model=model or "",
            research_timestamp=datetime.now(),
            reliability_metrics=reliability_metrics,
            search_results=search_results,
            enhanced_rul_factor=enhanced_rul_factor,
            key_insights=key_insights
        )
        
        print(f"✅ Research completed for {equipment_id}")
        print(f"📊 Reliability Factor: {enhanced_rul_factor:.2f}")
        print(f"🔍 Key Insights: {len(key_insights)} found")
        
        # Store research results to file
        await self._store_research_results(result)
        
        return result
    
    async def batch_research_equipment(
        self, 
        equipment_list: List[Dict[str, str]]
    ) -> List[EquipmentResearchResult]:
        """Research multiple equipment items"""
        print(f"🔍 Starting batch research for {len(equipment_list)} equipment items")
        
        tasks = []
        for equipment in equipment_list:
            task = self.research_equipment(
                equipment['equipment_id'],
                equipment['manufacturer'],
                equipment.get('model')
            )
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter out exceptions
        valid_results = [
            result for result in results 
            if not isinstance(result, Exception)
        ]
        
        print(f"✅ Batch research completed: {len(valid_results)}/{len(equipment_list)} successful")
        return valid_results
    
    def _generate_search_queries(
        self, 
        manufacturer: str, 
        model: str = None
    ) -> List[str]:
        """Generate comprehensive search queries"""
        queries = []
        
        # Manufacturer reliability queries
        queries.extend(SearchQueries.get_manufacturer_queries(manufacturer))
        
        # Model-specific queries
        if model:
            queries.extend(SearchQueries.get_model_queries(manufacturer, model))
        
        # Complaint analysis queries
        queries.extend(SearchQueries.get_complaint_queries(manufacturer, model))
        
        # Review analysis queries
        queries.extend(SearchQueries.get_review_queries(manufacturer, model))
        
        # Warranty data queries
        queries.extend(SearchQueries.get_warranty_queries(manufacturer, model))
        
        return queries
    
    def _analyze_search_sentiments(
        self, 
        search_results: Dict[str, List[SearchResult]]
    ) -> Dict[str, List]:
        """Analyze sentiment of all search results (simplified synchronous version)"""
        sentiment_results = {}
        
        for query_type, results in search_results.items():
            if results:
                # Extract text from search results
                texts = [result.snippet for result in results]
                
                # Simple sentiment analysis (simplified)
                query_sentiments = []
                for text in texts:
                    # Basic sentiment analysis
                    positive_words = ['good', 'excellent', 'reliable', 'durable', 'effective', 'quality']
                    negative_words = ['bad', 'poor', 'unreliable', 'failure', 'issue', 'problem']
                    
                    text_lower = text.lower()
                    positive_count = sum(1 for word in positive_words if word in text_lower)
                    negative_count = sum(1 for word in negative_words if word in text_lower)
                    
                    if positive_count > negative_count:
                        sentiment = 'positive'
                    elif negative_count > positive_count:
                        sentiment = 'negative'
                    else:
                        sentiment = 'neutral'
                    
                    query_sentiments.append({
                        'text': text,
                        'sentiment': sentiment,
                        'positive_score': positive_count / max(positive_count + negative_count, 1),
                        'negative_score': negative_count / max(positive_count + negative_count, 1)
                    })
                
                sentiment_results[query_type] = query_sentiments
        
        return sentiment_results
    
    def _extract_key_insights(
        self, 
        search_results: Dict[str, List[SearchResult]],
        sentiment_results: Dict[str, List],
        reliability_metrics: ReliabilityMetrics
    ) -> List[str]:
        """Extract key insights from research data"""
        insights = []
        
        # Reliability insights
        if reliability_metrics.manufacturer_reliability_score >= 0.9:
            insights.append("✅ Excellent manufacturer reputation")
        elif reliability_metrics.manufacturer_reliability_score >= 0.7:
            insights.append("✅ Good manufacturer reputation")
        elif reliability_metrics.manufacturer_reliability_score >= 0.5:
            insights.append("⚠️ Average manufacturer reputation")
        else:
            insights.append("❌ Poor manufacturer reputation")
        
        # Complaint insights
        if reliability_metrics.model_complaint_index <= 0.1:
            insights.append("✅ Very few customer complaints")
        elif reliability_metrics.model_complaint_index <= 0.2:
            insights.append("⚠️ Moderate customer complaints")
        else:
            insights.append("❌ High customer complaints")
        
        # Review insights
        if reliability_metrics.public_review_rating >= 4.5:
            insights.append("✅ Excellent public reviews")
        elif reliability_metrics.public_review_rating >= 4.0:
            insights.append("✅ Good public reviews")
        elif reliability_metrics.public_review_rating >= 3.5:
            insights.append("⚠️ Average public reviews")
        else:
            insights.append("❌ Poor public reviews")
        
        # Warranty insights
        if reliability_metrics.warranty_claim_rate <= 0.05:
            insights.append("✅ Very low warranty claim rate")
        elif reliability_metrics.warranty_claim_rate <= 0.10:
            insights.append("✅ Low warranty claim rate")
        elif reliability_metrics.warranty_claim_rate <= 0.15:
            insights.append("⚠️ Moderate warranty claim rate")
        else:
            insights.append("❌ High warranty claim rate")
        
        # Overall factor insight
        if reliability_metrics.overall_reliability_factor >= 1.2:
            insights.append("🚀 Equipment likely to exceed expected lifespan")
        elif reliability_metrics.overall_reliability_factor >= 1.0:
            insights.append("✅ Equipment expected to meet expected lifespan")
        elif reliability_metrics.overall_reliability_factor >= 0.8:
            insights.append("⚠️ Equipment may have shorter than expected lifespan")
        else:
            insights.append("❌ Equipment likely to have significantly reduced lifespan")
        
        return insights
    
    def get_rul_enhancement_factor(self, research_result: EquipmentResearchResult) -> float:
        """Get RUL enhancement factor for equipment"""
        return research_result.enhanced_rul_factor
    
    def calculate_enhanced_rul(
        self, 
        base_rul: int, 
        research_result: EquipmentResearchResult
    ) -> int:
        """Calculate enhanced RUL based on research results"""
        enhancement_factor = research_result.enhanced_rul_factor
        
        # Apply enhancement factor
        enhanced_rul = int(base_rul * enhancement_factor)
        
        # Ensure reasonable bounds
        min_rul = max(30, base_rul * 0.3)  # At least 30 days, max 70% reduction
        max_rul = base_rul * 2.0  # Max double the base RUL
        
        enhanced_rul = max(min_rul, min(enhanced_rul, max_rul))
        
        print(f"📈 RUL Enhancement: {base_rul} → {enhanced_rul} (factor: {enhancement_factor:.2f})")
        
        return enhanced_rul
    
    async def get_research_summary(
        self, 
        research_results: List[EquipmentResearchResult]
    ) -> Dict[str, any]:
        """Get summary of research results"""
        if not research_results:
            return {"error": "No research results available"}
        
        # Calculate averages
        avg_reliability = sum(
            r.reliability_metrics.overall_reliability_factor 
            for r in research_results
        ) / len(research_results)
        
        # Count by reliability category
        excellent_count = sum(
            1 for r in research_results 
            if r.reliability_metrics.overall_reliability_factor >= 1.2
        )
        good_count = sum(
            1 for r in research_results 
            if 1.0 <= r.reliability_metrics.overall_reliability_factor < 1.2
        )
        average_count = sum(
            1 for r in research_results 
            if 0.8 <= r.reliability_metrics.overall_reliability_factor < 1.0
        )
        poor_count = sum(
            1 for r in research_results 
            if r.reliability_metrics.overall_reliability_factor < 0.8
        )
        
        return {
            "total_equipment": len(research_results),
            "average_reliability_factor": round(avg_reliability, 2),
            "reliability_distribution": {
                "excellent": excellent_count,
                "good": good_count,
                "average": average_count,
                "poor": poor_count
            },
            "research_timestamp": datetime.now().isoformat(),
            "top_manufacturers": self._get_top_manufacturers(research_results),
            "key_insights": self._get_top_insights(research_results)
        }
    
    def _get_top_manufacturers(
        self, 
        research_results: List[EquipmentResearchResult]
    ) -> List[Dict[str, any]]:
        """Get top manufacturers by reliability"""
        manufacturer_scores = {}
        
        for result in research_results:
            manufacturer = result.manufacturer
            score = result.reliability_metrics.overall_reliability_factor
            
            if manufacturer not in manufacturer_scores:
                manufacturer_scores[manufacturer] = []
            manufacturer_scores[manufacturer].append(score)
        
        # Calculate averages and sort
        manufacturer_averages = []
        for manufacturer, scores in manufacturer_scores.items():
            avg_score = sum(scores) / len(scores)
            manufacturer_averages.append({
                "manufacturer": manufacturer,
                "average_score": round(avg_score, 2),
                "equipment_count": len(scores)
            })
        
        return sorted(
            manufacturer_averages, 
            key=lambda x: x["average_score"], 
            reverse=True
        )[:5]  # Top 5
    
    def _get_top_insights(
        self, 
        research_results: List[EquipmentResearchResult]
    ) -> List[str]:
        """Get most common insights across all equipment"""
        all_insights = []
        for result in research_results:
            all_insights.extend(result.key_insights)
        
        # Count insight frequency
        insight_counts = {}
        for insight in all_insights:
            insight_counts[insight] = insight_counts.get(insight, 0) + 1
        
        # Sort by frequency and return top insights
        sorted_insights = sorted(
            insight_counts.items(), 
            key=lambda x: x[1], 
            reverse=True
        )
        
        return [insight for insight, count in sorted_insights[:10]]
    
    async def _store_research_results(self, result: EquipmentResearchResult):
        """Store equipment research results to Data_Set folder organized by manufacturer"""
        try:
            # Create manufacturer directory structure
            data_set_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'Data_Set')
            manufacturer_path = os.path.join(data_set_path, result.manufacturer)
            os.makedirs(manufacturer_path, exist_ok=True)
            
            # Create filename with timestamp and equipment ID
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"equipment_research_{result.equipment_id}_{timestamp}.json"
            filepath = os.path.join(manufacturer_path, filename)
            
            # Prepare data for storage
            research_data = {
                "equipment_id": result.equipment_id,
                "manufacturer": result.manufacturer,
                "model": result.model,
                "research_timestamp": result.research_timestamp.isoformat(),
                "reliability_metrics": {
                    "overall_score": result.reliability_metrics.overall_score,
                    "manufacturer_reliability": result.reliability_metrics.manufacturer_reliability,
                    "model_reliability": result.reliability_metrics.model_reliability,
                    "sentiment_score": result.reliability_metrics.sentiment_score,
                    "complaint_frequency": result.reliability_metrics.complaint_frequency,
                    "technical_review_score": result.reliability_metrics.technical_review_score
                },
                "enhanced_rul_factor": result.enhanced_rul_factor,
                "key_insights": result.key_insights,
                "search_results_summary": {
                    query_type: len(results) for query_type, results in result.search_results.items()
                },
                "total_search_results": sum(len(results) for results in result.search_results.values())
            }
            
            # Save to file
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(research_data, f, indent=2, ensure_ascii=False)
            
            print(f"💾 Stored equipment research to: {result.manufacturer}/{filename}")
            
        except Exception as e:
            print(f"❌ Failed to store research results: {e}")
