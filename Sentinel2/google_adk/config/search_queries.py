"""
Predefined search queries for equipment intelligence research
"""

from typing import Dict, List
from .agent_config import SearchType

class SearchQueries:
    """Predefined search query templates"""
    
    @staticmethod
    def get_manufacturer_queries(manufacturer: str) -> List[str]:
        """Get queries for manufacturer research"""
        return [
            f"{manufacturer} industrial equipment reliability reviews",
            f"{manufacturer} customer complaints failures",
            f"{manufacturer} warranty claims statistics",
            f"{manufacturer} industry reputation quality",
            f"{manufacturer} equipment failure rate",
            f"{manufacturer} maintenance issues problems",
            f"{manufacturer} product quality standards"
        ]
    
    @staticmethod
    def get_model_queries(manufacturer: str, model: str) -> List[str]:
        """Get queries for model-specific research"""
        return [
            f"{manufacturer} {model} failure rate issues",
            f"{manufacturer} {model} user reviews complaints",
            f"{manufacturer} {model} lifespan durability",
            f"{manufacturer} {model} maintenance problems",
            f"{manufacturer} {model} technical specifications",
            f"{manufacturer} {model} common issues problems",
            f"{manufacturer} {model} reliability statistics"
        ]
    
    @staticmethod
    def get_complaint_queries(manufacturer: str, model: str = None) -> List[str]:
        """Get queries for complaint analysis"""
        base_queries = [
            f"{manufacturer} customer complaints forum",
            f"{manufacturer} product reviews negative",
            f"{manufacturer} warranty claims issues",
            f"{manufacturer} service complaints",
            f"{manufacturer} quality problems"
        ]
        
        if model:
            model_queries = [
                f"{manufacturer} {model} complaints",
                f"{manufacturer} {model} issues problems",
                f"{manufacturer} {model} failures",
                f"{manufacturer} {model} defects"
            ]
            return base_queries + model_queries
        
        return base_queries
    
    @staticmethod
    def get_review_queries(manufacturer: str, model: str = None) -> List[str]:
        """Get queries for review analysis"""
        if model:
            return [
                f"{manufacturer} {model} technical review",
                f"{manufacturer} {model} expert evaluation",
                f"{manufacturer} {model} performance analysis",
                f"{manufacturer} {model} industry rating"
            ]
        else:
            return [
                f"{manufacturer} equipment reviews",
                f"{manufacturer} industry analysis",
                f"{manufacturer} quality assessment",
                f"{manufacturer} reliability rating"
            ]
    
    @staticmethod
    def get_warranty_queries(manufacturer: str, model: str = None) -> List[str]:
        """Get queries for warranty data"""
        if model:
            return [
                f"{manufacturer} {model} warranty claim rate",
                f"{manufacturer} {model} warranty statistics",
                f"{manufacturer} {model} service life warranty"
            ]
        else:
            return [
                f"{manufacturer} warranty claim statistics",
                f"{manufacturer} product warranty data",
                f"{manufacturer} warranty failure rate"
            ]
