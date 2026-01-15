"""
Integration of Google ADK Equipment Intelligence with Predictive Maintenance System
"""

import asyncio
import sys
import os
from typing import Dict, List, Any, Optional
from datetime import datetime

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from google_adk.agents.equipment_agent import EquipmentIntelligenceAgent, EquipmentResearchResult
from google_adk.agents.search_agent import GoogleSearchAgent
from google_adk.config.agent_config import AgentConfig
from google_adk.utils.data_processor import DataProcessor

class EnhancedPredictiveMaintenance:
    """Enhanced predictive maintenance with Google ADK integration"""
    
    def __init__(self, config: AgentConfig = None):
        self.config = config or AgentConfig()
        self.equipment_agent = EquipmentIntelligenceAgent(config)
        self.data_processor = DataProcessor()
        
        # Cache for research results
        self.research_cache = {}
        
    def enhance_rul_predictions(
        self, 
        equipment_data: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Enhance RUL predictions with Google ADK research (simplified synchronous version)"""
        print("🚀 Starting enhanced RUL prediction with Google ADK")
        print(f"📊 Processing {len(equipment_data)} equipment items")
        
        enhanced_results = []
        
        # Process equipment in batches to avoid rate limiting
        batch_size = 5
        for i in range(0, len(equipment_data), batch_size):
            batch = equipment_data[i:i + batch_size]
            print(f"🔍 Processing batch {i//batch_size + 1}: {len(batch)} equipment")
            
            # Research equipment batch (simplified synchronous version)
            batch_results = []
            for equipment in batch:
                result = self.equipment_agent.research_equipment(
                    equipment['equipment_id'],
                    equipment['manufacturer'],
                    equipment['model']
                )
                batch_results.append(result)
            
            # Enhance RUL predictions
            for equipment, research_result in zip(batch, batch_results):
                if isinstance(research_result, Exception):
                    print(f"❌ Research failed for {equipment.get('equipment_id', 'Unknown')}: {research_result}")
                    # Use original RUL without enhancement
                    enhanced_result = self._create_fallback_result(equipment)
                else:
                    # Apply RUL enhancement
                    enhanced_result = self._create_enhanced_result(equipment, research_result)
                
                enhanced_results.append(enhanced_result)
            
            # Small delay between batches to be respectful to APIs
            if i + batch_size < len(equipment_data):
                import time
                time.sleep(1)
        
        print(f"✅ Enhanced RUL prediction completed for {len(enhanced_results)} equipment")
        return enhanced_results
    
    def _create_enhanced_result(
        self, 
        equipment: Dict[str, Any], 
        research_result: EquipmentResearchResult
    ) -> Dict[str, Any]:
        """Create enhanced result with research data"""
        equipment_id = equipment.get('equipment_id', '')
        base_rul = equipment.get('rul_days', 0)
        
        # Calculate enhanced RUL
        enhanced_rul = self.equipment_agent.calculate_enhanced_rul(base_rul, research_result)
        
        # Create comprehensive result
        enhanced_result = equipment.copy()
        enhanced_result.update({
            'original_rul_days': base_rul,
            'enhanced_rul_days': enhanced_rul,
            'rul_enhancement_factor': research_result.enhanced_rul_factor,
            'reliability_metrics': research_result.reliability_metrics,
            'research_insights': research_result.key_insights,
            'research_timestamp': research_result.research_timestamp.isoformat(),
            'enhancement_applied': True,
            'data_sources': 'google_adk_research'
        })
        
        # Update predictive EOL based on enhanced RUL
        current_date = datetime.now()
        enhanced_eol = current_date + pd.Timedelta(days=enhanced_rul)
        enhanced_result['enhanced_predictive_eol'] = enhanced_eol.date()
        
        return enhanced_result
    
    def _create_fallback_result(self, equipment: Dict[str, Any]) -> Dict[str, Any]:
        """Create fallback result when research fails"""
        equipment_id = equipment.get('equipment_id', '')
        base_rul = equipment.get('rul_days', 0)
        
        fallback_result = equipment.copy()
        fallback_result.update({
            'original_rul_days': base_rul,
            'enhanced_rul_days': base_rul,  # No enhancement
            'rul_enhancement_factor': 1.0,
            'reliability_metrics': None,
            'research_insights': ['⚠️ Research failed - using original RUL'],
            'research_timestamp': datetime.now().isoformat(),
            'enhancement_applied': False,
            'data_sources': 'original_prediction_only'
        })
        
        return fallback_result
    
    async def get_equipment_intelligence_report(
        self, 
        equipment_id: str,
        manufacturer: str,
        model: str = None
    ) -> Dict[str, Any]:
        """Get detailed intelligence report for specific equipment"""
        print(f"🔍 Generating intelligence report for {equipment_id}")
        
        # Perform research
        research_result = await self.equipment_agent.research_equipment(
            equipment_id, manufacturer, model
        )
        
        # Create comprehensive report
        report = {
            "equipment_id": equipment_id,
            "manufacturer": manufacturer,
            "model": model,
            "research_timestamp": research_result.research_timestamp.isoformat(),
            "reliability_metrics": research_result.reliability_metrics,
            "key_insights": research_result.key_insights,
            "enhancement_factor": research_result.enhanced_rul_factor,
            "recommendations": self._generate_recommendations(research_result),
            "data_quality": self._assess_data_quality(research_result)
        }
        
        return report
    
    def _generate_recommendations(
        self, 
        research_result: EquipmentResearchResult
    ) -> List[str]:
        """Generate recommendations based on research results"""
        recommendations = []
        reliability = research_result.reliability_metrics
        
        # Reliability-based recommendations
        if reliability.overall_reliability_factor >= 1.2:
            recommendations.append("✅ Equipment shows excellent reliability - standard maintenance schedule")
        elif reliability.overall_reliability_factor >= 1.0:
            recommendations.append("✅ Equipment shows good reliability - regular monitoring")
        elif reliability.overall_reliability_factor >= 0.8:
            recommendations.append("⚠️ Equipment shows average reliability - increased monitoring")
        else:
            recommendations.append("❌ Equipment shows poor reliability - intensive monitoring")
        
        # Complaint-based recommendations
        if reliability.model_complaint_index > 0.2:
            recommendations.append("🔍 High complaint rate - investigate common failure modes")
        elif reliability.model_complaint_index > 0.1:
            recommendations.append("⚠️ Moderate complaint rate - monitor specific issues")
        
        # Warranty-based recommendations
        if reliability.warranty_claim_rate > 0.15:
            recommendations.append("📋 High warranty claim rate - review warranty terms")
        
        # Review-based recommendations
        if reliability.public_review_rating < 3.5:
            recommendations.append("⭐ Poor reviews - consider alternative manufacturers")
        elif reliability.public_review_rating < 4.0:
            recommendations.append("⚠️ Average reviews - monitor performance closely")
        
        return recommendations
    
    def _assess_data_quality(self, research_result: EquipmentResearchResult) -> Dict[str, Any]:
        """Assess quality of research data"""
        total_search_results = sum(len(results) for results in research_result.search_results.values())
        
        quality_assessment = {
            "total_search_results": total_search_results,
            "search_categories": len(research_result.search_results),
            "has_complaint_data": any("complaint" in category for category in research_result.search_results.keys()),
            "has_review_data": any("review" in category for category in research_result.search_results.keys()),
            "has_reliability_data": any("reliability" in category for category in research_result.search_results.keys()),
            "data_completeness": "high" if total_search_results > 20 else "medium" if total_search_results > 10 else "low"
        }
        
        return quality_assessment
    
    def get_integration_summary(self) -> Dict[str, Any]:
        """Get summary of integration capabilities"""
        return {
            "integration_name": "Google ADK Equipment Intelligence",
            "version": "1.0.0",
            "capabilities": [
                "Manufacturer reputation analysis",
                "Model-specific reliability scoring",
                "Customer complaint analysis",
                "Public review aggregation",
                "Warranty claim analysis",
                "Enhanced RUL prediction",
                "Real-time web research",
                "Sentiment analysis"
            ],
            "data_sources": [
                "Google Search API",
                "Industry review sites",
                "Customer complaint forums",
                "Technical publications",
                "Warranty databases"
            ],
            "enhancement_factors": {
                "excellent": 1.3,
                "good": 1.1,
                "average": 1.0,
                "poor": 0.8,
                "terrible": 0.6
            },
            "last_updated": datetime.now().isoformat()
        }

# Import pandas for Timedelta
try:
    import pandas as pd
except ImportError:
    # Fallback if pandas not available
    class pd:
        class Timedelta:
            def __init__(self, days):
                self.days = days
