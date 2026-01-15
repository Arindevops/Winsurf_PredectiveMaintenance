"""
Test Suite for Google ADK Equipment Intelligence Agents
"""

import asyncio
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from agents.equipment_agent import EquipmentIntelligenceAgent
from config.agent_config import AgentConfig

async def test_equipment_intelligence_agent():
    """Test the equipment intelligence agent"""
    print("🧪 Testing Equipment Intelligence Agent")
    print("=" * 50)
    
    # Initialize agent
    config = AgentConfig()
    agent = EquipmentIntelligenceAgent(config)
    
    # Test equipment data
    test_equipment = [
        {
            "equipment_id": "TEST-001",
            "manufacturer": "Stratasys",
            "model": "3D Printer"
        },
        {
            "equipment_id": "TEST-002", 
            "manufacturer": "ABB",
            "model": "Industrial Transformer"
        },
        {
            "equipment_id": "TEST-003",
            "manufacturer": "Nordson",
            "model": "Industrial Oven"
        }
    ]
    
    try:
        # Test batch research
        print("🔍 Testing batch equipment research...")
        results = await agent.batch_research_equipment(test_equipment)
        
        # Display results
        print(f"✅ Successfully researched {len(results)} equipment items")
        
        for result in results:
            print(f"\n📊 Equipment: {result.equipment_id}")
            print(f"🏭 Manufacturer: {result.manufacturer}")
            print(f"🔧 Model: {result.model}")
            print(f"📈 Reliability Factor: {result.enhanced_rul_factor:.2f}")
            print(f"💡 Key Insights: {len(result.key_insights)} found")
            
            for insight in result.key_insights[:3]:  # Show top 3 insights
                print(f"   - {insight}")
        
        # Test research summary
        print("\n📋 Research Summary:")
        summary = await agent.get_research_summary(results)
        print(f"   Total Equipment: {summary['total_equipment']}")
        print(f"   Avg Reliability: {summary['average_reliability_factor']}")
        print(f"   Reliability Distribution: {summary['reliability_distribution']}")
        
        print("\n✅ All tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

async def test_sentiment_analysis():
    """Test sentiment analysis functionality"""
    print("\n🧪 Testing Sentiment Analysis")
    print("=" * 30)
    
    from agents.sentiment_agent import SentimentAnalysisAgent
    
    agent = SentimentAnalysisAgent()
    
    test_texts = [
        "This equipment is excellent and very reliable with no issues",
        "Poor quality, frequent breakdowns and terrible customer service",
        "Average performance, some minor issues but generally acceptable",
        "Outstanding durability and highly recommended for industrial use"
    ]
    
    try:
        results = await agent.batch_analyze(test_texts)
        
        for i, (text, result) in enumerate(zip(test_texts, results)):
            print(f"\n📝 Test {i+1}:")
            print(f"   Text: {text[:50]}...")
            print(f"   Positive: {result.positive_score:.2f}")
            print(f"   Negative: {result.negative_score:.2f}")
            print(f"   Compound: {result.compound_score:.2f}")
            print(f"   Confidence: {result.confidence:.2f}")
        
        print("\n✅ Sentiment analysis tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Sentiment test failed: {e}")
        return False

async def test_reliability_scoring():
    """Test reliability scoring functionality"""
    print("\n🧪 Testing Reliability Scoring")
    print("=" * 30)
    
    from agents.reliability_agent import ReliabilityScoringAgent
    
    agent = ReliabilityScoringAgent()
    
    test_manufacturers = [
        {"manufacturer": "Stratasys", "model": "3D Printer"},
        {"manufacturer": "ABB", "model": "Transformer"},
        {"manufacturer": "Nordson", "model": "Oven"}
    ]
    
    try:
        for test_case in test_manufacturers:
            print(f"\n🏭 Testing: {test_case['manufacturer']} {test_case['model']}")
            
            metrics = await agent.calculate_reliability_metrics(
                test_case["manufacturer"],
                test_case["model"]
            )
            
            print(f"   Manufacturer Score: {metrics.manufacturer_reliability_score:.2f}")
            print(f"   Complaint Index: {metrics.model_complaint_index:.2f}")
            print(f"   Review Rating: {metrics.public_review_rating:.1f}/5.0")
            print(f"   Overall Factor: {metrics.overall_reliability_factor:.2f}")
        
        print("\n✅ Reliability scoring tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Reliability test failed: {e}")
        return False

async def run_all_tests():
    """Run all test suites"""
    print("🚀 Starting Google ADK Agent Test Suite")
    print("=" * 60)
    
    test_results = []
    
    # Run all tests
    test_results.append(await test_equipment_intelligence_agent())
    test_results.append(await test_sentiment_analysis())
    test_results.append(await test_reliability_scoring())
    
    # Summary
    passed_tests = sum(test_results)
    total_tests = len(test_results)
    
    print(f"\n📊 Test Suite Summary:")
    print(f"   Total Tests: {total_tests}")
    print(f"   Passed: {passed_tests}")
    print(f"   Failed: {total_tests - passed_tests}")
    print(f"   Success Rate: {(passed_tests/total_tests)*100:.1f}%")
    
    if passed_tests == total_tests:
        print("\n🎉 All tests passed! Google ADK integration is ready.")
    else:
        print("\n⚠️ Some tests failed. Check the errors above.")
    
    return passed_tests == total_tests

if __name__ == "__main__":
    asyncio.run(run_all_tests())
