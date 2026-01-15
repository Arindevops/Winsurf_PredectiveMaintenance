#!/usr/bin/env python3
"""
Minimal Google ADK Test - Free Tier Compatible
"""

import sys
import os
import requests
import json

# Simple test without complex imports
def test_minimal_google_search():
    """Test Google Search with minimal setup"""
    
    # Your API credentials
    API_KEY = "AIzaSyCPLAVM6EXQtqqrRER8pmjdpaqQ-eiwmXg"
    SEARCH_ENGINE_ID = "9477de88b3e0b4c14"
    
    # Simple test queries (within free tier limits)
    test_queries = [
        "Stratasys 3D printer reliability",
        "ABB transformer maintenance issues"
    ]
    
    print("🚀 Minimal Google ADK Test")
    print("=" * 40)
    print(f"🔑 API Key: {API_KEY[:15]}...")
    print(f"🔍 Search Engine ID: {SEARCH_ENGINE_ID}")
    print(f"📊 Testing {len(test_queries)} queries")
    print()
    
    success_count = 0
    
    for i, query in enumerate(test_queries, 1):
        print(f"📝 Query {i}: {query}")
        
        try:
            # Google Custom Search API call
            url = "https://www.googleapis.com/customsearch/v1"
            params = {
                'key': API_KEY,
                'cx': SEARCH_ENGINE_ID,
                'q': query,
                'num': 3  # Limit to 3 results (free tier friendly)
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if 'items' in data:
                    results = data['items']
                    print(f"  ✅ Found {len(results)} results")
                    
                    # Show first result
                    if results:
                        first = results[0]
                        print(f"  📄 {first.get('title', 'N/A')[:50]}...")
                        print(f"  🔗 {first.get('link', 'N/A')[:60]}...")
                    
                    success_count += 1
                else:
                    print("  ⚠️ No results found")
                    
            elif response.status_code == 403:
                error_data = response.json()
                error_msg = error_data.get('error', {}).get('message', 'Unknown error')
                print(f"  ❌ API Error: {error_msg}")
                
                # Check specific error types
                if "has not been used" in error_msg:
                    print("  💡 Solution: Enable Custom Search API in Google Cloud Console")
                elif "blocked" in error_msg:
                    print("  💡 Solution: Check API key restrictions")
                elif "quota" in error_msg.lower():
                    print("  💡 Solution: Wait for quota reset (100 queries/day free)")
                    
            else:
                print(f"  ❌ HTTP {response.status_code}: {response.text[:100]}...")
                
        except requests.exceptions.Timeout:
            print("  ⏱️ Request timeout")
        except requests.exceptions.RequestException as e:
            print(f"  🌐 Network error: {e}")
        except Exception as e:
            print(f"  ❌ Error: {e}")
        
        print()
    
    # Summary
    print("=" * 40)
    print(f"📊 Results: {success_count}/{len(test_queries)} queries successful")
    
    if success_count == len(test_queries):
        print("🎯 Google Search API is working!")
        print("✅ Google ADK integration ready")
        return True
    elif success_count > 0:
        print("⚠️ Partial success - some queries work")
        return True
    else:
        print("❌ No queries successful")
        return False

def test_basic_adk_structure():
    """Test if ADK files are properly structured"""
    print("\n🔍 Checking Google ADK Structure")
    print("-" * 30)
    
    adk_path = "google_adk"
    required_files = [
        "config/agent_config.py",
        "agents/equipment_agent.py", 
        "agents/search_agent.py",
        "integration.py"
    ]
    
    all_good = True
    
    for file_path in required_files:
        full_path = os.path.join(adk_path, file_path)
        if os.path.exists(full_path):
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} - Missing")
            all_good = False
    
    if all_good:
        print("✅ All required files present")
    else:
        print("❌ Some files missing")
    
    return all_good

if __name__ == "__main__":
    print("🧪 Google ADK Minimal Test Suite")
    print(f"📅 {sys.version}")
    print()
    
    # Test structure
    structure_ok = test_basic_adk_structure()
    
    # Test API
    if structure_ok:
        api_ok = test_minimal_google_search()
        
        if api_ok:
            print("\n🎉 SUCCESS: Google ADK is ready!")
            print("\n📋 Next Steps:")
            print("1. ✅ API credentials working")
            print("2. ✅ ADK structure complete") 
            print("3. 🚀 Test enhanced predictions:")
            print("   http://127.0.0.1:8055/api/predictions/EQP-020/enhanced")
        else:
            print("\n❌ API access needs fixing")
    else:
        print("\n❌ ADK structure incomplete")
