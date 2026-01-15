"""
Sentiment Analysis Agent for Equipment Reviews and Complaints
"""

import asyncio
import re
from typing import List, Dict, Tuple
from dataclasses import dataclass

@dataclass
class SentimentResult:
    """Sentiment analysis result"""
    positive_score: float
    negative_score: float
    neutral_score: float
    compound_score: float
    confidence: float
    key_phrases: List[str]

class SentimentAnalysisAgent:
    """Sentiment analysis for equipment reviews and complaints"""
    
    def __init__(self):
        # Positive and negative word lists for equipment analysis
        self.positive_words = {
            'excellent', 'reliable', 'durable', 'quality', 'efficient', 'effective',
            'robust', 'stable', 'consistent', 'high-performance', 'well-built',
            'satisfied', 'recommend', 'good', 'great', 'outstanding', 'superior',
            'long-lasting', 'dependable', 'sturdy', 'solid', 'professional'
        }
        
        self.negative_words = {
            'failure', 'breakdown', 'unreliable', 'poor', 'defective', 'malfunction',
            'issues', 'problems', 'complaints', 'disappointed', 'frustrated',
            'expensive', 'waste', 'terrible', 'awful', 'horrible', 'useless',
            'fragile', 'weak', 'inconsistent', 'unstable', 'slow', 'noisy',
            'overheating', 'leaking', 'corroded', 'worn-out', 'damaged'
        }
        
        self.technical_indicators = {
            'mtbf', 'failure_rate', 'lifespan', 'durability', 'reliability',
            'maintenance', 'warranty', 'specifications', 'performance', 'efficiency'
        }
    
    async def analyze_sentiment(self, text: str) -> SentimentResult:
        """Analyze sentiment of given text"""
        # Clean and preprocess text
        cleaned_text = self._preprocess_text(text)
        
        # Calculate sentiment scores
        positive_score = self._calculate_positive_score(cleaned_text)
        negative_score = self._calculate_negative_score(cleaned_text)
        neutral_score = 1.0 - positive_score - negative_score
        
        # Calculate compound score
        compound_score = positive_score - negative_score
        
        # Extract key phrases
        key_phrases = self._extract_key_phrases(cleaned_text)
        
        # Calculate confidence
        confidence = self._calculate_confidence(positive_score, negative_score, neutral_score)
        
        return SentimentResult(
            positive_score=positive_score,
            negative_score=negative_score,
            neutral_score=neutral_score,
            compound_score=compound_score,
            confidence=confidence,
            key_phrases=key_phrases
        )
    
    async def batch_analyze(self, texts: List[str]) -> List[SentimentResult]:
        """Analyze sentiment for multiple texts"""
        tasks = [self.analyze_sentiment(text) for text in texts]
        return await asyncio.gather(*tasks)
    
    def _preprocess_text(self, text: str) -> str:
        """Preprocess text for analysis"""
        # Convert to lowercase
        text = text.lower()
        
        # Remove special characters but keep spaces
        text = re.sub(r'[^a-z\s]', '', text)
        
        # Remove extra spaces
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def _calculate_positive_score(self, text: str) -> float:
        """Calculate positive sentiment score"""
        words = text.split()
        positive_count = sum(1 for word in words if word in self.positive_words)
        
        # Normalize by text length
        if len(words) == 0:
            return 0.0
        
        return min(positive_count / len(words), 1.0)
    
    def _calculate_negative_score(self, str) -> float:
        """Calculate negative sentiment score"""
        words = text.split()
        negative_count = sum(1 for word in words if word in self.negative_words)
        
        # Normalize by text length
        if len(words) == 0:
            return 0.0
        
        return min(negative_count / len(words), 1.0)
    
    def _extract_key_phrases(self, text: str) -> List[str]:
        """Extract key technical phrases from text"""
        phrases = []
        
        # Look for technical indicators
        for indicator in self.technical_indicators:
            if indicator.replace('_', ' ') in text:
                phrases.append(indicator.replace('_', ' '))
        
        # Look for common complaint patterns
        complaint_patterns = [
            'failure rate', 'break down', 'malfunction', 'stop working',
            'poor quality', 'defective parts', 'warranty claim',
            'customer service', 'technical support', 'maintenance cost'
        ]
        
        for pattern in complaint_patterns:
            if pattern in text:
                phrases.append(pattern)
        
        return phrases[:5]  # Return top 5 phrases
    
    def _calculate_confidence(self, pos_score: float, neg_score: float, neu_score: float) -> float:
        """Calculate confidence in sentiment analysis"""
        # Higher confidence when sentiment is clearly positive or negative
        if abs(pos_score - neg_score) > 0.3:
            return 0.8 + 0.2 * abs(pos_score - neg_score)
        else:
            return 0.6  # Lower confidence for neutral sentiment
    
    def get_reliability_multiplier(self, sentiment_result: SentimentResult) -> float:
        """Convert sentiment result to reliability multiplier"""
        # Map compound score to reliability multiplier
        compound_score = sentiment_result.compound_score
        
        if compound_score >= 0.5:
            return 1.2  # Excellent sentiment
        elif compound_score >= 0.2:
            return 1.1  # Good sentiment
        elif compound_score >= -0.2:
            return 1.0  # Neutral sentiment
        elif compound_score >= -0.5:
            return 0.8  # Poor sentiment
        else:
            return 0.6  # Very poor sentiment
