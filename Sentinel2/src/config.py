"""
Sentinel2 Configuration File
"""

import os
from typing import Optional

class SentinelConfig:
    """Main configuration class for Sentinel2"""
    
    def __init__(self):
        # Google ADK Configuration
        self.GOOGLE_ADK_ENABLED = os.getenv('GOOGLE_ADK_ENABLED', 'false').lower() == 'true'
        self.GOOGLE_ADK_API_KEY = os.getenv('GOOGLE_ADK_API_KEY', None)
        self.GOOGLE_ADK_SEARCH_ENGINE_ID = os.getenv('GOOGLE_ADK_SEARCH_ENGINE_ID', None)
        
        # Server Configuration
        self.HOST = os.getenv('HOST', '127.0.0.1')
        self.PORT = int(os.getenv('PORT', 8055))
        
        # Model Configuration
        self.USE_LSTM_MODELS = os.getenv('USE_LSTM_MODELS', 'true').lower() == 'true'
        
        # Data Storage Configuration
        self.STORE_SEARCH_RESULTS = os.getenv('STORE_SEARCH_RESULTS', 'true').lower() == 'true'
        self.DATA_SET_PATH = os.getenv('DATA_SET_PATH', 'Data_Set')
        self.USE_EXPANDED_DATASET = os.getenv('USE_EXPANDED_DATASET', 'false').lower() == 'true'
        
        print(f"🔧 Configuration loaded:")
        print(f"  🌐 Google ADK Enabled: {self.GOOGLE_ADK_ENABLED}")
        print(f"  🧠 LSTM Models: {self.USE_LSTM_MODELS}")
        print(f"  💾 Store Search Results: {self.STORE_SEARCH_RESULTS}")
        print(f"  📁 Data Set Path: {self.DATA_SET_PATH}")
    
    @classmethod
    def get_config(cls) -> 'SentinelConfig':
        """Get singleton configuration instance"""
        if not hasattr(cls, '_instance'):
            cls._instance = cls()
        return cls._instance
    
    def enable_google_adk(self, api_key: str, search_engine_id: str):
        """Enable Google ADK with credentials"""
        self.GOOGLE_ADK_ENABLED = True
        self.GOOGLE_ADK_API_KEY = api_key
        self.GOOGLE_ADK_SEARCH_ENGINE_ID = search_engine_id
        print("✅ Google ADK enabled in configuration")
    
    def disable_google_adk(self):
        """Disable Google ADK"""
        self.GOOGLE_ADK_ENABLED = False
        print("❌ Google ADK disabled in configuration")

# Global configuration instance
config = SentinelConfig.get_config()
