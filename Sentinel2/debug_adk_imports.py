#!/usr/bin/env python3
"""
Debug Google ADK Import Issues
"""

import sys
import os

# Add paths
sys.path.append(os.path.join(os.path.dirname(__file__), 'google_adk'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

print("🔍 Python Path:")
for p in sys.path:
    print(f"  {p}")

print("\n🔍 Testing imports step by step...")

try:
    print("1. Testing config import...")
    from google_adk.config.agent_config import AgentConfig
    print("✅ AgentConfig imported")
    
    print("2. Testing integration import...")
    from google_adk.integration import EnhancedPredictiveMaintenance
    print("✅ EnhancedPredictiveMaintenance imported")
    
    print("3. Testing agents import...")
    from google_adk.agents.equipment_agent import EquipmentIntelligenceAgent
    print("✅ EquipmentIntelligenceAgent imported")
    
    print("4. Testing search agent import...")
    from google_adk.agents.search_agent import GoogleSearchAgent
    print("✅ GoogleSearchAgent imported")
    
    print("5. Testing utils import...")
    from google_adk.utils.data_processor import DataProcessor
    print("✅ DataProcessor imported")
    
    print("\n🎉 All imports successful!")
    
    # Test instantiation
    config = AgentConfig()
    print(f"📋 Config created with API key: {bool(config.google_api_key)}")
    
    enhanced = EnhancedPredictiveMaintenance(config)
    print("✅ EnhancedPredictiveMaintenance instantiated")
    
    print("\n✅ Google ADK is fully working!")
    
except ImportError as e:
    print(f"❌ Import Error: {e}")
    print(f"❌ Error Type: {type(e)}")
    import traceback
    traceback.print_exc()
except Exception as e:
    print(f"❌ General Error: {e}")
    print(f"❌ Error Type: {type(e)}")
    import traceback
    traceback.print_exc()
