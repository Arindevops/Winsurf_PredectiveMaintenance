#!/usr/bin/env python3
"""
Test individual Google ADK agent imports
"""

import sys
import os

# Add google_adk to path
google_adk_path = os.path.join(os.path.dirname(__file__), '..', '..', 'google_adk')
if google_adk_path not in sys.path:
    sys.path.insert(0, google_adk_path)

print("🔍 Testing individual agent imports...")

try:
    print("🔍 Importing equipment_agent...")
    from google_adk.agents.equipment_agent import EquipmentIntelligenceAgent
    print("✅ EquipmentIntelligenceAgent imported")
    
    print("🔍 Importing search_agent...")
    from google_adk.agents.search_agent import GoogleSearchAgent
    print("✅ GoogleSearchAgent imported")
    
    print("🔍 Importing sentiment_agent...")
    from google_adk.agents.sentiment_agent import SentimentAnalysisAgent
    print("✅ SentimentAnalysisAgent imported")
    
    print("🔍 Importing reliability_agent...")
    from google_adk.agents.reliability_agent import ReliabilityScoringAgent
    print("✅ ReliabilityScoringAgent imported")
    
    print("\n🎉 All agent imports successful!")
    
except ImportError as e:
    print(f"❌ ImportError: {e}")
    import traceback
    traceback.print_exc()
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
