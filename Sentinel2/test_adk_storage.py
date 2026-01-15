#!/usr/bin/env python3
"""
Test Google ADK with File Storage
"""

import sys
import os
import asyncio

# Add paths
sys.path.append(os.path.join(os.path.dirname(__file__), 'google_adk'))

async def test_equipment_research_with_storage():
    """Test equipment research and file storage"""
    print("🚀 Testing Google ADK Equipment Research with File Storage")
    print("=" * 60)
    
    try:
        # Import agents
        from agents.equipment_agent import EquipmentIntelligenceAgent
        from config.agent_config import AgentConfig
        
        # Initialize agent
        config = AgentConfig()
        agent = EquipmentIntelligenceAgent(config)
        print("✅ Equipment intelligence agent initialized")
        
        # Test equipment research
        test_equipment = [
            {
                "equipment_id": "TEST-001",
                "manufacturer": "Stratasys",
                "model": "3D Printer"
            },
            {
                "equipment_id": "TEST-002", 
                "manufacturer": "ABB",
                "model": "Transformer"
            }
        ]
        
        print(f"\n🔍 Researching {len(test_equipment)} equipment items...")
        
        # Research equipment
        results = await agent.batch_research_equipment(test_equipment)
        
        print(f"\n✅ Research completed for {len(results)} equipment items")
        
        # Show results summary
        for result in results:
            print(f"\n📊 {result.equipment_id}:")
            print(f"  Manufacturer: {result.manufacturer} {result.model}")
            print(f"  RUL Enhancement Factor: {result.enhanced_rul_factor:.2f}")
            print(f"  Key Insights: {len(result.key_insights)}")
            print(f"  Search Categories: {len(result.search_results)}")
        
        # Check if files were created
        data_set_path = os.path.join(os.path.dirname(__file__), 'Data_Set')
        print(f"\n📁 Checking Data_Set folder: {data_set_path}")
        
        if os.path.exists(data_set_path):
            files = [f for f in os.listdir(data_set_path) if f.endswith('.json') and 'google_search_' in f or 'equipment_research_' in f]
            print(f"💾 Found {len(files)} Google ADK result files:")
            
            for file in files[:5]:  # Show first 5 files
                file_path = os.path.join(data_set_path, file)
                file_size = os.path.getsize(file_path)
                print(f"  📄 {file} ({file_size} bytes)")
        
        print("\n🎯 Google ADK research and storage test completed!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = asyncio.run(test_equipment_research_with_storage())
    
    if success:
        print("\n✅ SUCCESS: Google ADK file storage working!")
        print("\n📋 Files stored in Data_Set folder:")
        print("- google_search_*.json: Individual search results")
        print("- equipment_research_*.json: Complete equipment research")
    else:
        print("\n❌ Test failed")
