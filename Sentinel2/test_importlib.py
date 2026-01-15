#!/usr/bin/env python3
"""
Test importlib approach for Google ADK
"""

import os
import sys
import importlib.util

def test_importlib():
    """Test importlib approach for Google ADK"""
    print("🔍 Testing importlib approach for Google ADK...")
    
    # Add google_adk to Python path dynamically
    google_adk_path = os.path.join(os.path.dirname(__file__), 'google_adk')
    print(f"📁 Google ADK path: {google_adk_path}")
    print(f"📁 Google ADK exists: {os.path.exists(google_adk_path)}")
    
    try:
        # Use importlib to load the integration module directly
        integration_path = os.path.join(google_adk_path, 'integration.py')
        print(f"📁 Integration path: {integration_path}")
        print(f"📁 Integration exists: {os.path.exists(integration_path)}")
        
        spec = importlib.util.spec_from_file_location("integration", integration_path)
        integration_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(integration_module)
        
        # Import config
        config_path = os.path.join(google_adk_path, 'config', 'agent_config.py')
        print(f"📁 Config path: {config_path}")
        print(f"📁 Config exists: {os.path.exists(config_path)}")
        
        spec_config = importlib.util.spec_from_file_location("agent_config", config_path)
        config_module = importlib.util.module_from_spec(spec_config)
        spec_config.loader.exec_module(config_module)
        
        AgentConfig = config_module.AgentConfig
        EnhancedPredictiveMaintenance = integration_module.EnhancedPredictiveMaintenance
        
        print("✅ Google ADK components imported successfully!")
        
        # Test instantiation
        config = AgentConfig(
            google_api_key="test_key",
            search_engine_id="test_id"
        )
        enhanced = EnhancedPredictiveMaintenance(config)
        print("✅ Google ADK instantiated successfully!")
        
        return True
        
    except Exception as e:
        print(f"❌ Import failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_importlib()
    if success:
        print("🎉 Importlib approach works!")
    else:
        print("❌ Importlib approach failed!")
