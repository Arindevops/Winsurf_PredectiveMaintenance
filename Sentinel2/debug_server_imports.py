#!/usr/bin/env python3
"""
Debug Google ADK Import Issues in Server Context
"""

import sys
import os

print("🔍 Python Path Analysis:")
for i, path in enumerate(sys.path):
    print(f"  {i}: {path}")

print("\n🔍 Testing Google ADK imports...")

# Test 1: Check if google_adk directory exists
google_adk_path = os.path.join(os.path.dirname(__file__), '..', '..', 'google_adk')
print(f"📁 Google ADK directory exists: {os.path.exists(google_adk_path)}")

# Test 2: Try adding to path
if google_adk_path not in sys.path:
    sys.path.insert(0, google_adk_path)
    print(f"✅ Added Google ADK to sys.path: {google_adk_path}")

# Test 3: Try importing with detailed error reporting
try:
    print("🔍 Attempting import of google_adk.integration...")
    from google_adk.integration import EnhancedPredictiveMaintenance
    print("✅ Successfully imported EnhancedPredictiveMaintenance")
    
    print("🔍 Attempting import of google_adk.config.agent_config...")
    from google_adk.config.agent_config import AgentConfig
    print("✅ Successfully imported AgentConfig")
    
    print("🔍 Attempting import of google_adk.agents.equipment_agent...")
    from google_adk.agents.equipment_agent import EquipmentIntelligenceAgent
    print("✅ Successfully imported EquipmentIntelligenceAgent")
    
    print("🔍 Attempting import of google_adk.agents.search_agent...")
    from google_adk.agents.search_agent import GoogleSearchAgent
    print("✅ Successfully imported GoogleSearchAgent")
    
    print("\n🎉 All Google ADK imports successful!")
    
    # Test 4: Try to instantiate
    print("🔍 Testing instantiation...")
    config = AgentConfig()
    enhanced = EnhancedPredictiveMaintenance(config)
    print("✅ Successfully instantiated EnhancedPredictiveMaintenance")
    
    print("\n✅ Google ADK is fully functional!")
    
except ImportError as e:
    print(f"❌ ImportError: {e}")
    print(f"❌ Error type: {type(e)}")
    print(f"❌ Error args: {e.args}")
    
except Exception as e:
    print(f"❌ General Error: {e}")
    print(f"❌ Error type: {type(e)}")
    print(f"❌ Error args: {e.args}")

print("\n🔍 Current working directory:", os.getcwd())
print("🔍 Script location:", os.path.dirname(__file__))
