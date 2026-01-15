#!/usr/bin/env python3
"""
Direct Google Custom Search API Test
"""

import requests
import json

def test_google_search_api():
    """Test Google Custom Search API directly"""
    
    # Your API credentials
    API_KEY = "AIzaSyCPLAVM6EXQtqqrRER8pmjdpaqQ-eiwmXg"
    SEARCH_ENGINE_ID = "9477de88b3e0b4c14"
    
    # Test query
    query = "3D printer reliability issues"
    url = "https://www.googleapis.com/customsearch/v1"
    
    params = {
        'key': API_KEY,
        'cx': SEARCH_ENGINE_ID,
        'q': query,
        'num': 5  # Number of results
    }
    
    print("🚀 Testing Google Custom Search API")
    print(f"🔑 API Key: {API_KEY[:20]}...")
    print(f"🔍 Search Engine ID: {SEARCH_ENGINE_ID}")
    print(f"📝 Query: {query}")
    print("-" * 50)
    
    try:
        response = requests.get(url, params=params)
        print(f"📊 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            
            if 'items' in data:
                results = data['items']
                print(f"✅ Search successful! Found {len(results)} results")
                print()
                
                for i, result in enumerate(results[:3], 1):
                    print(f"📄 Result {i}:")
                    print(f"  Title: {result.get('title', 'N/A')}")
                    print(f"  URL: {result.get('link', 'N/A')}")
                    print(f"  Snippet: {result.get('snippet', 'N/A')[:100]}...")
                    print()
                
                print("🎯 Google Search API is working correctly!")
                return True
            else:
                print("⚠️ No results found")
                if 'error' in data:
                    print(f"Error: {data['error'].get('message', 'Unknown error')}")
                return False
                
        elif response.status_code == 403:
            print("❌ Authentication failed - Check API key or permissions")
            error_data = response.json()
            print(f"Error: {error_data.get('error', {}).get('message', 'Unknown error')}")
            return False
            
        else:
            print(f"❌ Request failed with status {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    success = test_google_search_api()
    
    if success:
        print("\n✅ Next steps:")
        print("1. Your Google Search API is working")
        print("2. The Google ADK integration should work")
        print("3. Test the enhanced predictions endpoint")
    else:
        print("\n❌ Troubleshooting:")
        print("1. Check if API key is valid")
        print("2. Verify Search Engine ID is correct")
        print("3. Ensure Custom Search API is enabled in Google Cloud Console")
        print("4. Check API quota limits")
