#!/usr/bin/env python3
"""
Test Google ADK Integration
"""

import sys
import os

# Add paths
sys.path.append(os.path.join(os.path.dirname(__file__), 'google_adk'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

try:
    print("🔍 Testing Google ADK imports...")
    
    from google_adk.integration import EnhancedPredictiveMaintenance
    print("✅ EnhancedPredictiveMaintenance imported successfully")
    
    from google_adk.config.agent_config import AgentConfig
    print("✅ AgentConfig imported successfully")
    
    from google_adk.agents.equipment_agent import EquipmentIntelligenceAgent
    print("✅ EquipmentIntelligenceAgent imported successfully")
    
    from google_adk.agents.search_agent import GoogleSearchAgent
    print("✅ GoogleSearchAgent imported successfully")
    
    from google_adk.utils.data_processor import DataProcessor
    print("✅ DataProcessor imported successfully")
    
    print("\n🎉 All Google ADK imports successful!")
    
    # Test configuration
    config = AgentConfig()
    print(f"📋 Google API Key: {config.google_api_key[:20] if config.google_api_key else 'None'}...")
    print(f"🔍 Search Engine ID: {config.search_engine_id}")
    
    # Test enhanced maintenance
    enhanced = EnhancedPredictiveMaintenance(config)
    print("✅ EnhancedPredictiveMaintenance initialized")
    
    print("\n✅ Google ADK is fully available!")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("⚠️ Google ADK not available")
except Exception as e:
    print(f"❌ Error: {e}")
