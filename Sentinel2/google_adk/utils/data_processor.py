"""
Data Processing Utilities for Equipment Intelligence
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Tuple, Optional
from datetime import datetime, timedelta
import json
import re

class DataProcessor:
    """Data processing utilities for equipment intelligence"""
    
    @staticmethod
    def clean_search_results(search_results: List[Dict]) -> List[Dict]:
        """Clean and standardize search results"""
        cleaned_results = []
        
        for result in search_results:
            if not isinstance(result, dict):
                continue
                
            cleaned = {
                "title": result.get("title", "").strip(),
                "url": result.get("url", "").strip(),
                "snippet": result.get("snippet", "").strip(),
                "relevance_score": float(result.get("relevance_score", 0.0)),
                "source": result.get("source", "unknown").lower(),
                "word_count": len(result.get("snippet", "").split())
            }
            
            # Only include results with meaningful content
            if cleaned["title"] and cleaned["snippet"]:
                cleaned_results.append(cleaned)
        
        return cleaned_results
    
    @staticmethod
    def aggregate_sentiment_scores(sentiment_results: List[Dict]) -> Dict[str, float]:
        """Aggregate sentiment scores from multiple sources"""
        if not sentiment_results:
            return {"positive": 0.0, "negative": 0.0, "neutral": 0.0, "compound": 0.0}
        
        total_positive = sum(r.get("positive_score", 0.0) for r in sentiment_results)
        total_negative = sum(r.get("negative_score", 0.0) for r in sentiment_results)
        total_neutral = sum(r.get("neutral_score", 0.0) for r in sentiment_results)
        total_compound = sum(r.get("compound_score", 0.0) for r in sentiment_results)
        
        count = len(sentiment_results)
        
        return {
            "positive": total_positive / count,
            "negative": total_negative / count,
            "neutral": total_neutral / count,
            "compound": total_compound / count,
            "confidence": sum(r.get("confidence", 0.0) for r in sentiment_results) / count
        }
    
    @staticmethod
    def calculate_reliability_trend(
        historical_data: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Calculate reliability trends over time"""
        if not historical_data:
            return {"trend": "no_data", "slope": 0.0}
        
        # Extract dates and scores
        dates = []
        scores = []
        
        for data_point in historical_data:
            if "timestamp" in data_point and "reliability_score" in data_point:
                dates.append(pd.to_datetime(data_point["timestamp"]))
                scores.append(data_point["reliability_score"])
        
        if len(dates) < 2:
            return {"trend": "insufficient_data", "slope": 0.0}
        
        # Calculate trend using linear regression
        df = pd.DataFrame({"date": dates, "score": scores})
        df["days_since_start"] = (df["date"] - df["date"].min()).dt.days
        
        # Simple linear regression
        correlation = np.corrcoef(df["days_since_start"], df["score"])[0, 1]
        
        if correlation > 0.1:
            trend = "improving"
        elif correlation < -0.1:
            trend = "declining"
        else:
            trend = "stable"
        
        return {
            "trend": trend,
            "correlation": correlation,
            "data_points": len(dates),
            "date_range": {
                "start": dates[0].isoformat(),
                "end": dates[-1].isoformat()
            }
        }
    
    @staticmethod
    def extract_key_metrics(
        reliability_metrics: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Extract key metrics from reliability data"""
        return {
            "overall_score": reliability_metrics.get("overall_reliability_factor", 1.0),
            "manufacturer_score": reliability_metrics.get("manufacturer_reliability_score", 0.75),
            "complaint_index": reliability_metrics.get("model_complaint_index", 0.15),
            "review_rating": reliability_metrics.get("public_review_rating", 4.0),
            "warranty_rate": reliability_metrics.get("warranty_claim_rate", 0.10),
            "satisfaction_score": reliability_metrics.get("customer_satisfaction_score", 0.80),
            "risk_level": DataProcessor._determine_risk_level(
                reliability_metrics.get("overall_reliability_factor", 1.0)
            )
        }
    
    @staticmethod
    def _determine_risk_level(reliability_factor: float) -> str:
        """Determine risk level based on reliability factor"""
        if reliability_factor >= 1.2:
            return "LOW"
        elif reliability_factor >= 1.0:
            return "MEDIUM-LOW"
        elif reliability_factor >= 0.8:
            return "MEDIUM"
        elif reliability_factor >= 0.6:
            return "MEDIUM-HIGH"
        else:
            return "HIGH"
    
    @staticmethod
    def create_enhanced_rul_report(
        equipment_id: str,
        base_rul: int,
        enhanced_rul: int,
        reliability_factor: float,
        research_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create comprehensive RUL enhancement report"""
        rul_change = enhanced_rul - base_rul
        rul_change_percent = (rul_change / base_rul) * 100 if base_rul > 0 else 0
        
        return {
            "equipment_id": equipment_id,
            "base_rul": base_rul,
            "enhanced_rul": enhanced_rul,
            "rul_change": rul_change,
            "rul_change_percent": round(rul_change_percent, 1),
            "reliability_factor": round(reliability_factor, 2),
            "enhancement_reason": DataProcessor._get_enhancement_reason(reliability_factor),
            "key_insights": research_data.get("key_insights", []),
            "data_sources": research_data.get("search_results", {}),
            "recommendation": DataProcessor._get_recommendation(reliability_factor, rul_change),
            "generated_at": datetime.now().isoformat()
        }
    
    @staticmethod
    def _get_enhancement_reason(reliability_factor: float) -> str:
        """Get reason for RUL enhancement"""
        if reliability_factor >= 1.2:
            return "Excellent manufacturer reputation and low complaint rates suggest extended lifespan"
        elif reliability_factor >= 1.1:
            return "Good reliability indicators suggest equipment may exceed expected lifespan"
        elif reliability_factor >= 0.9:
            return "Average reliability - expected lifespan"
        elif reliability_factor >= 0.7:
            return "Below average reliability - reduced lifespan expected"
        else:
            return "Poor reliability indicators suggest significantly reduced lifespan"
    
    @staticmethod
    def _get_recommendation(reliability_factor: float, rul_change: int) -> str:
        """Get maintenance recommendation based on RUL enhancement"""
        if reliability_factor >= 1.1 and rul_change > 0:
            return "Extended monitoring recommended - equipment performing better than expected"
        elif reliability_factor >= 0.9 and abs(rul_change) < 100:
            return "Standard maintenance schedule appropriate"
        elif reliability_factor < 0.8 or rul_change < -365:
            return "Increased monitoring and preventive maintenance recommended"
        else:
            return "Regular monitoring recommended"
    
    @staticmethod
    def cache_research_results(
        equipment_id: str,
        research_data: Dict[str, Any],
        cache_duration_hours: int = 24
    ) -> bool:
        """Cache research results for future use"""
        try:
            cache_file = f"cache_{equipment_id}.json"
            cache_data = {
                "equipment_id": equipment_id,
                "research_data": research_data,
                "cached_at": datetime.now().isoformat(),
                "expires_at": (datetime.now() + timedelta(hours=cache_duration_hours)).isoformat()
            }
            
            with open(cache_file, 'w') as f:
                json.dump(cache_data, f, indent=2)
            
            return True
        except Exception as e:
            print(f"❌ Cache error for {equipment_id}: {e}")
            return False
    
    @staticmethod
    def get_cached_research_results(equipment_id: str) -> Optional[Dict[str, Any]]:
        """Get cached research results if available and not expired"""
        try:
            cache_file = f"cache_{equipment_id}.json"
            
            with open(cache_file, 'r') as f:
                cache_data = json.load(f)
            
            # Check if cache is still valid
            expires_at = datetime.fromisoformat(cache_data["expires_at"])
            if datetime.now() < expires_at:
                return cache_data["research_data"]
            else:
                return None
        except Exception:
            return None
    
    @staticmethod
    def format_research_summary(
        research_results: List[Dict[str, Any]]
    ) -> str:
        """Format research results for display"""
        if not research_results:
            return "No research results available"
        
        summary_lines = [
            "📊 Equipment Intelligence Research Summary",
            "=" * 50,
            f"Total Equipment Researched: {len(research_results)}",
            ""
        ]
        
        # Aggregate statistics
        total_enhancements = sum(1 for r in research_results if r.get("rul_change", 0) != 0)
        avg_reliability = sum(r.get("reliability_factor", 1.0) for r in research_results) / len(research_results)
        
        summary_lines.extend([
            f"Equipment with Enhanced RUL: {total_enhancements}",
            f"Average Reliability Factor: {avg_reliability:.2f}",
            "",
            "📈 RUL Changes:",
            "-" * 20
        ])
        
        # Top changes
        sorted_changes = sorted(
            research_results, 
            key=lambda x: abs(x.get("rul_change", 0)), 
            reverse=True
        )[:5]
        
        for result in sorted_changes:
            equipment_id = result.get("equipment_id", "Unknown")
            base_rul = result.get("base_rul", 0)
            enhanced_rul = result.get("enhanced_rul", 0)
            change = result.get("rul_change", 0)
            change_percent = result.get("rul_change_percent", 0)
            
            summary_lines.append(
                f"{equipment_id}: {base_rul} → {enhanced_rul} days "
                f"({change_percent:+.1f}%)"
            )
        
        return "\n".join(summary_lines)
