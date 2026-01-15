"""
Google ADK Agent Configuration
"""

from typing import Dict, List, Optional
from dataclasses import dataclass
from enum import Enum

class SearchType(Enum):
    """Search query types"""
    MANUFACTURER_RELIABILITY = "manufacturer_reliability"
    MODEL_SPECIFIC = "model_specific"
    CUSTOMER_COMPLAINTS = "customer_complaints"
    TECHNICAL_REVIEWS = "technical_reviews"
    WARRANTY_DATA = "warranty_data"

@dataclass
class AgentConfig:
    """Configuration for equipment intelligence agent"""
    
    # Search Configuration
    max_search_results: int = 10
    search_timeout: int = 30
    retry_attempts: int = 3
    
    # Data Sources
    enable_sentiment_analysis: bool = True
    enable_reliability_scoring: bool = True
    enable_complaint_analysis: bool = True
    
    # Scoring Weights
    reliability_weight: float = 0.4
    sentiment_weight: float = 0.3
    complaint_weight: float = 0.2
    review_weight: float = 0.1
    
    # Thresholds
    min_reliability_score: float = 0.3
    max_reliability_score: float = 1.5
    min_sentiment_score: float = -1.0
    max_sentiment_score: float = 1.0
    
    # API Configuration
    google_api_key: Optional[str] = None
    search_engine_id: Optional[str] = None
    
    # Cache Configuration
    enable_cache: bool = True
    cache_ttl_hours: int = 24
    
    # Logging
    enable_logging: bool = True
    log_level: str = "INFO"

# Default configuration - Add your Google API credentials here
DEFAULT_CONFIG = AgentConfig(
    google_api_key="AIzaSyCPLAVM6EXQtqqrRER8pmjdpaqQ-eiwmXg",  # Get from Google Cloud Console
    search_engine_id="9477de88b3e0b4c14",  # Get from Programmable Search Engine
)
