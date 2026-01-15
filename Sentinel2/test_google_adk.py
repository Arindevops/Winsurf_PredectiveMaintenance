"""
Test Script for Google ADK Enhanced Predictions
"""

import asyncio
import sys
import os
import requests
import json
from datetime import datetime

# Add parent directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from services.predictive_maintenance import PredictiveMaintenanceService

async def test_enhanced_predictions():
    """Test enhanced predictions with Google ADK"""
    print("🚀 Testing Google ADK Enhanced Predictions")
    print("=" * 60)
    
    # Initialize service
    service = PredictiveMaintenanceService()
    
    # Test specific equipment
    test_equipment_ids = ["EQP-020", "EQP-021", "EQP-016"]
    
    try:
        # Train models first
        print("🔧 Training models...")
        service.train(
            "Data_Set/equipment_data.csv",
            "Data_Set/maintenance_log.csv", 
            "Data_Set/incident_log.csv"
        )
        
        # Test standard predictions
        print("\n📊 Standard Predictions:")
        print("-" * 30)
        for equipment_id in test_equipment_ids:
            try:
                predictions = service.predict_metrics(
                    "Data_Set/equipment_data.csv",
                    "Data_Set/maintenance_log.csv",
                    "Data_Set/incident_log.csv",
                    [equipment_id]
                )
                
                if predictions:
                    pred = predictions[0]
                    print(f"{equipment_id}:")
                    print(f"  RUL: {pred.rul_days} days")
                    print(f"  Manufacture EOL: {pred.manufacture_eol}")
                    print(f"  Predictive EOL: {pred.predictive_eol}")
                    print(f"  Failure Probability: {pred.failure_probability:.2f}")
                    print()
            except Exception as e:
                print(f"❌ Error with {equipment_id}: {e}")
        
        # Test enhanced predictions
        print("\n🚀 Enhanced Predictions (Google ADK):")
        print("-" * 40)
        for equipment_id in test_equipment_ids:
            try:
                predictions = await service.predict_metrics_enhanced([equipment_id])
                
                if predictions:
                    pred = predictions[0]
                    print(f"{equipment_id}:")
                    print(f"  Original RUL: {pred.original_rul_days} days")
                    print(f"  Enhanced RUL: {pred.rul_days} days")
                    print(f"  RUL Change: {pred.rul_days - pred.original_rul_days:+d} days")
                    print(f"  Enhancement Factor: {pred.rul_enhancement_factor:.2f}")
                    print(f"  Manufacture EOL: {pred.manufacture_eol}")
                    print(f"  Enhanced Predictive EOL: {pred.predictive_eol}")
                    print(f"  Data Sources: {pred.data_sources}")
                    print(f"  Research Applied: {pred.enhancement_applied}")
                    
                    # Show key insights
                    if hasattr(pred, 'research_insights'):
                        print("  Key Insights:")
                        for insight in pred.research_insights[:3]:
                            print(f"    - {insight}")
                    print()
            except Exception as e:
                print(f"❌ Error with {equipment_id}: {e}")
        
        # Test API endpoints
        print("\n🌐 Testing API Endpoints:")
        print("-" * 30)
        
        base_url = "http://127.0.0.1:8000"
        
        for equipment_id in test_equipment_ids:
            try:
                # Test standard endpoint
                response = requests.get(f"{base_url}/api/predictions/{equipment_id}")
                if response.status_code == 200:
                    data = response.json()
                    print(f"✅ Standard API {equipment_id}: {data.get('rul_days', 'N/A')} days RUL")
                else:
                    print(f"❌ Standard API {equipment_id}: {response.status_code}")
            except Exception as e:
                print(f"❌ Standard API Error {equipment_id}: {e}")
        
        for equipment_id in test_equipment_ids:
            try:
                # Test enhanced endpoint
                response = requests.get(f"{base_url}/api/predictions/{equipment_id}/enhanced")
                if response.status_code == 200:
                    data = response.json()
                    print(f"✅ Enhanced API {equipment_id}: {data.get('rul_days', 'N/A')} days RUL")
                    if data.get('enhancement_applied'):
                        print(f"    Enhancement Factor: {data.get('rul_enhancement_factor', 'N/A')}")
                else:
                    print(f"❌ Enhanced API {equipment_id}: {response.status_code}")
            except Exception as e:
                print(f"❌ Enhanced API Error {equipment_id}: {e}")
        
        print("\n🎉 Google ADK Integration Test Complete!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

async def test_research_capabilities():
    """Test Google ADK research capabilities"""
    print("\n🔍 Testing Google ADK Research Capabilities")
    print("=" * 50)
    
    try:
        # Import Google ADK agents
        sys.path.append(os.path.join(os.path.dirname(__file__), 'google_adk'))
        from agents.equipment_agent import EquipmentIntelligenceAgent
        from config.agent_config import AgentConfig
        
        # Initialize agent
        config = AgentConfig()
        agent = EquipmentIntelligenceAgent(config)
        
        # Test research for specific equipment
        test_cases = [
            {"equipment_id": "TEST-001", "manufacturer": "Stratasys", "model": "3D Printer"},
            {"equipment_id": "TEST-002", "manufacturer": "ABB", "model": "Transformer"},
            {"equipment_id": "TEST-003", "manufacturer": "Nordson", "model": "Oven"}
        ]
        
        for test_case in test_cases:
            print(f"\n🔍 Researching {test_case['equipment_id']}: {test_case['manufacturer']} {test_case['model']}")
            
            try:
                result = await agent.research_equipment(
                    test_case["equipment_id"],
                    test_case["manufacturer"],
                    test_case["model"]
                )
                
                print(f"  Reliability Factor: {result.enhanced_rul_factor:.2f}")
                print(f"  Key Insights: {len(result.key_insights)} found")
                
                for insight in result.key_insights[:2]:
                    print(f"    - {insight}")
                    
            except Exception as e:
                print(f"  ❌ Error: {e}")
        
        print("\n✅ Research capabilities test completed!")
        
    except ImportError:
        print("⚠️ Google ADK not available - skipping research test")
    except Exception as e:
        print(f"❌ Research test failed: {e}")

async def main():
    """Main test function"""
    print("🧪 Google ADK Integration Test Suite")
    print(f"📅 Started at: {datetime.now().isoformat()}")
    print("=" * 60)
    
    # Test enhanced predictions
    await test_enhanced_predictions()
    
    # Test research capabilities
    await test_research_capabilities()
    
    print("\n🎯 All tests completed!")
    print("\n📋 Next Steps:")
    print("1. Install Google ADK dependencies: pip install -r google_adk/requirements.txt")
    print("2. Configure Google API credentials in agent_config.py")
    print("3. Test with real Google Search API")
    print("4. Deploy to production environment")

if __name__ == "__main__":
    asyncio.run(main())
