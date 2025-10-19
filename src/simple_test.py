"""
Simple test to verify everything is set up correctly
"""
import os
from dotenv import load_dotenv
import requests
import google.generativeai as genai

# Load environment variables
load_dotenv()

def test_github_api():
    """Test GitHub API access"""
    print("Testing GitHub API...")
    token = os.getenv('GITHUB_TOKEN')
    
    if not token:
        print("❌ No GitHub token found in .env file")
        return False
    
    headers = {'Authorization': f'token {token}'}
    
    # Test with a public repo
    response = requests.get(
        'https://api.github.com/repos/langchain-ai/langchain',
        headers=headers
    )
    
    if response.status_code == 200:
        print("✅ GitHub API working!")
        print(f"   Test repo: {response.json()['full_name']}")
        print(f"   Rate limit remaining: {response.headers.get('X-RateLimit-Remaining')}")
        return True
    else:
        print(f"❌ GitHub API failed: {response.status_code}")
        print(f"   Response: {response.text}")
        return False

def test_gemini_api():
    """Test Google Gemini API access"""
    print("\nTesting Google Gemini API...")
    
    api_key = os.getenv('GOOGLE_API_KEY')
    
    if not api_key:
        print("❌ No Google API key found in .env file")
        return False
    
    try:
        # Configure Gemini
        genai.configure(api_key=api_key)
        
        # Try Gemini 2.5 Flash first (faster, cheaper)
        model_names_to_try = [
            'gemini-2.5-flash',
            'gemini-2.5-pro',
            'models/gemini-2.5-flash',
            'models/gemini-2.5-pro'
        ]
        
        for model_name in model_names_to_try:
            try:
                print(f"   Trying model: {model_name}")
                model = genai.GenerativeModel(model_name)
                
                response = model.generate_content(
                    "Say 'Hello from Gemini!' if you can read this."
                )
                
                print("✅ Google Gemini API working!")
                print(f"   Model used: {model_name}")
                print(f"   Gemini says: {response.text}")
                return True
            except Exception as e:
                print(f"   ❌ {model_name} failed: {str(e)[:80]}...")
                continue
        
        print("❌ All model attempts failed")
        return False
        
    except Exception as e:
        print(f"❌ Gemini API configuration failed: {str(e)}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("Portfolio Projects AI - Setup Test")
    print("=" * 60)
    
    github_ok = test_github_api()
    gemini_ok = test_gemini_api()
    
    print("\n" + "=" * 60)
    if github_ok and gemini_ok:
        print("✅ All systems ready!")
        print("   You can proceed to build the generator.")
        print("   Using: Google Gemini 2.5 Flash/Pro")
    else:
        print("❌ Some systems failed.")
        print("   Please check your .env file and API keys.")
    print("=" * 60)

if __name__ == '__main__':
    main()