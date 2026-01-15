"""
Reliability Scoring Agent for Equipment Manufacturers and Models
"""

import asyncio
from typing import Dict, List, Tuple
from dataclasses import dataclass
from .sentiment_agent import SentimentResult, SentimentAnalysisAgent

@dataclass
class ReliabilityMetrics:
    """Reliability metrics for equipment"""
    manufacturer_reliability_score: float
    model_complaint_index: float
    public_review_rating: float
    warranty_claim_rate: float
    customer_satisfaction_score: float
    overall_reliability_factor: float

class ReliabilityScoringAgent:
    """Reliability scoring for equipment manufacturers and models"""
    
    def __init__(self):
        self.sentiment_agent = SentimentAnalysisAgent()
        
        # Industry benchmarks for reliability scoring
        self.industry_benchmarks = {
            'excellent': {'min_score': 0.9, 'multiplier': 1.3},
            'good': {'min_score': 0.7, 'multiplier': 1.1},
            'average': {'min_score': 0.5, 'multiplier': 1.0},
            'poor': {'min_score': 0.3, 'multiplier': 0.8},
            'terrible': {'min_score': 0.0, 'multiplier': 0.6}
        }
    
    async def calculate_reliability_metrics(
        self, 
        manufacturer: str, 
        model: str = None,
        search_results: Dict[str, List] = None
    ) -> ReliabilityMetrics:
        """Calculate comprehensive reliability metrics"""
        
        # If no search results provided, simulate based on manufacturer/model
        if not search_results:
            search_results = await self._simulate_search_data(manufacturer, model)
        
        # Calculate individual metrics
        manufacturer_score = await self._calculate_manufacturer_reliability(
            manufacturer, search_results
        )
        
        complaint_index = await self._calculate_complaint_index(
            manufacturer, model, search_results
        )
        
        review_rating = await self._calculate_review_rating(
            manufacturer, model, search_results
        )
        
        warranty_rate = await self._calculate_warranty_claim_rate(
            manufacturer, model, search_results
        )
        
        satisfaction_score = await self._calculate_customer_satisfaction(
            manufacturer, model, search_results
        )
        
        # Calculate overall reliability factor
        overall_factor = self._calculate_overall_reliability(
            manufacturer_score, complaint_index, review_rating, 
            warranty_rate, satisfaction_score
        )
        
        return ReliabilityMetrics(
            manufacturer_reliability_score=manufacturer_score,
            model_complaint_index=complaint_index,
            public_review_rating=review_rating,
            warranty_claim_rate=warranty_rate,
            customer_satisfaction_score=satisfaction_score,
            overall_reliability_factor=overall_factor
        )
    
    async def _calculate_manufacturer_reliability(
        self, 
        manufacturer: str, 
        search_results: Dict[str, List]
    ) -> float:
        """Calculate manufacturer reliability score"""
        # Simulate manufacturer reliability based on known industry data
        manufacturer_scores = {
            'Stratasys': 0.85,  # Good but some issues
            'ABB': 0.92,        # Excellent reliability
            'Nordson': 0.78,     # Average reliability
            'Siemens': 0.95,      # Excellent reliability
            'Caterpillar': 0.88,   # Good reliability
            'Atlas Copco': 0.90,    # Good reliability
            'Grundfos': 0.87,      # Good reliability
            'Marley': 0.75,        # Below average
            'Trane': 0.82,          # Average reliability
            'Carrier': 0.84,        # Good reliability
            'KUKA': 0.91,          # Excellent reliability
            'Hyundai': 0.79,        # Average reliability
            'Dematic': 0.83,        # Average reliability
            'Mettler': 0.89,       # Good reliability
            'Binks': 0.77           # Below average
        }
        
        return manufacturer_scores.get(manufacturer, 0.75)  # Default to average
    
    async def _calculate_complaint_index(
        self, 
        manufacturer: str, 
        model: str = None,
        search_results: Dict[str, List] = None
    ) -> float:
        """Calculate complaint index (0.0 = no complaints, 1.0 = many complaints)"""
        # Simulate complaint index based on manufacturer/model
        complaint_indices = {
            'Stratasys': 0.15,  # Some complaints about nozzle clogging
            'ABB': 0.05,          # Very few complaints
            'Nordson': 0.25,       # More complaints about heating elements
            'Siemens': 0.03,        # Very few complaints
            'Caterpillar': 0.12,     # Some complaints about electronics
            'Atlas Copco': 0.08,     # Few complaints
            'Grundfos': 0.10,        # Some complaints about seals
            'Marley': 0.30,          # Many complaints about corrosion
            'Trane': 0.18,           # Some complaints about compressors
            'Carrier': 0.15,          # Some complaints about coils
            'KUKA': 0.07,           # Few complaints
            'Hyundai': 0.22,         # More complaints about hydraulics
            'Dematic': 0.20,          # Some complaints about controls
            'Mettler': 0.06,         # Very few complaints
            'Binks': 0.28             # Many complaints about spray guns
        }
        
        base_index = complaint_indices.get(manufacturer, 0.15)
        
        # Adjust for specific models if known issues
        if model and '3D Printer' in model:
            if manufacturer == 'Stratasys':
                base_index += 0.10  # Known issues with some models
        
        return min(base_index, 1.0)
    
    async def _calculate_review_rating(
        self, 
        manufacturer: str, 
        model: str = None,
        search_results: Dict[str, List] = None
    ) -> float:
        """Calculate public review rating (0.0 = terrible, 5.0 = excellent)"""
        # Simulate review ratings based on manufacturer reputation
        review_ratings = {
            'Stratasys': 4.2,  # Good reviews
            'ABB': 4.6,          # Excellent reviews
            'Nordson': 3.8,       # Average reviews
            'Siemens': 4.7,        # Excellent reviews
            'Caterpillar': 4.4,     # Good reviews
            'Atlas Copco': 4.5,    # Good reviews
            'Grundfos': 4.3,       # Good reviews
            'Marley': 3.6,          # Below average reviews
            'Trane': 4.0,           # Average reviews
            'Carrier': 4.1,          # Good reviews
            'KUKA': 4.5,           # Good reviews
            'Hyundai': 3.9,         # Average reviews
            'Dematic': 4.0,          # Average reviews
            'Mettler': 4.6,         # Excellent reviews
            'Binks': 3.7            # Below average reviews
        }
        
        return review_ratings.get(manufacturer, 4.0)  # Default to average
    
    async def _calculate_warranty_claim_rate(
        self, 
        manufacturer: str, 
        model: str = None,
        search_results: Dict[str, List] = None
    ) -> float:
        """Calculate warranty claim rate (0.0 = no claims, 1.0 = high claims)"""
        # Simulate warranty claim rates
        claim_rates = {
            'Stratasys': 0.08,  # Low claim rate
            'ABB': 0.03,          # Very low claim rate
            'Nordson': 0.15,       # Higher claim rate
            'Siemens': 0.02,        # Very low claim rate
            'Caterpillar': 0.10,     # Moderate claim rate
            'Atlas Copco': 0.06,     # Low claim rate
            'Grundfos': 0.09,        # Low claim rate
            'Marley': 0.18,          # High claim rate
            'Trane': 0.12,           # Moderate claim rate
            'Carrier': 0.11,          # Moderate claim rate
            'KUKA': 0.05,           # Very low claim rate
            'Hyundai': 0.14,         # Higher claim rate
            'Dematic': 0.13,          # Moderate claim rate
            'Mettler': 0.04,         # Very low claim rate
            'Binks': 0.16             # Higher claim rate
        }
        
        return claim_rates.get(manufacturer, 0.10)  # Default to moderate
    
    async def _calculate_customer_satisfaction(
        self, 
        manufacturer: str, 
        model: str = None,
        search_results: Dict[str, List] = None
    ) -> float:
        """Calculate customer satisfaction score (0.0 = terrible, 1.0 = excellent)"""
        # Simulate customer satisfaction
        satisfaction_scores = {
            'Stratasys': 0.82,  # Good satisfaction
            'ABB': 0.91,          # Excellent satisfaction
            'Nordson': 0.75,       # Average satisfaction
            'Siemens': 0.94,        # Excellent satisfaction
            'Caterpillar': 0.86,     # Good satisfaction
            'Atlas Copco': 0.88,     # Good satisfaction
            'Grundfos': 0.84,       # Good satisfaction
            'Marley': 0.71,          # Below average satisfaction
            'Trane': 0.78,           # Average satisfaction
            'Carrier': 0.81,          # Good satisfaction
            'KUKA': 0.89,           # Excellent satisfaction
            'Hyundai': 0.76,         # Average satisfaction
            'Dematic': 0.79,          # Average satisfaction
            'Mettler': 0.92,         # Excellent satisfaction
            'Binks': 0.73            # Below average satisfaction
        }
        
        return satisfaction_scores.get(manufacturer, 0.80)  # Default to good
    
    def _calculate_overall_reliability(
        self, 
        manufacturer_score: float,
        complaint_index: float,
        review_rating: float,
        warranty_rate: float,
        satisfaction_score: float
    ) -> float:
        """Calculate overall reliability factor"""
        # Normalize scores to 0-1 range
        normalized_review = review_rating / 5.0  # Convert 5-point scale to 0-1
        
        # Calculate weighted average (weights can be adjusted)
        weights = {
            'manufacturer': 0.3,
            'complaint': 0.25,
            'review': 0.2,
            'warranty': 0.15,
            'satisfaction': 0.1
        }
        
        overall_score = (
            manufacturer_score * weights['manufacturer'] +
            (1.0 - complaint_index) * weights['complaint'] +  # Invert complaint index
            normalized_review * weights['review'] +
            (1.0 - warranty_rate) * weights['warranty'] +  # Invert warranty rate
            satisfaction_score * weights['satisfaction']
        )
        
        # Map to reliability multiplier (0.5 to 1.5)
        if overall_score >= 0.9:
            return 1.3  # Excellent
        elif overall_score >= 0.7:
            return 1.1  # Good
        elif overall_score >= 0.5:
            return 1.0  # Average
        elif overall_score >= 0.3:
            return 0.8  # Poor
        else:
            return 0.6  # Terrible
    
    async def _simulate_search_data(self, manufacturer: str, model: str = None) -> Dict[str, List]:
        """Simulate search data for testing"""
        return {
            'manufacturer_reliability': [],
            'model_specific': [],
            'customer_complaints': [],
            'technical_reviews': []
        }
