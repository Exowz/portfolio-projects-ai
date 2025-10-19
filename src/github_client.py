"""
GitHub API client for fetching repository information
"""
import os
import requests
from typing import Dict, List, Optional
from dotenv import load_dotenv

load_dotenv()


class GitHubClient:
    """Client for interacting with GitHub API"""
    
    def __init__(self):
        self.token = os.getenv('GITHUB_TOKEN')
        self.headers = {}
        if self.token:
            self.headers['Authorization'] = f'token {self.token}'
    
    def fetch_repo_details(self, owner: str, repo: str) -> Optional[Dict]:
        """Fetch repository metadata"""
        url = f'https://api.github.com/repos/{owner}/{repo}'
        
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"❌ Error fetching repo details: {e}")
            return None
    
    def fetch_repo_readme(self, owner: str, repo: str) -> Optional[str]:
        """Fetch README content from repository"""
        url = f'https://api.github.com/repos/{owner}/{repo}/readme'
        headers = {**self.headers, 'Accept': 'application/vnd.github.raw'}
        
        try:
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            return response.text
        except requests.exceptions.RequestException as e:
            print(f"❌ Error fetching README: {e}")
            return None
    
    def fetch_repo_languages(self, owner: str, repo: str) -> Dict:
        """Fetch programming languages used in repository"""
        url = f'https://api.github.com/repos/{owner}/{repo}/languages'
        
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"❌ Error fetching languages: {e}")
            return {}
    
    def fetch_repo_topics(self, owner: str, repo: str) -> List[str]:
        """Fetch repository topics/tags"""
        repo_data = self.fetch_repo_details(owner, repo)
        return repo_data.get('topics', []) if repo_data else []
    
    def calculate_language_percentages(self, languages: Dict) -> Dict[str, str]:
        """Calculate percentage breakdown of languages"""
        if not languages:
            return {}
        
        total_bytes = sum(languages.values())
        percentages = {}
        
        for lang, bytes_count in languages.items():
            percentage = (bytes_count / total_bytes) * 100
            percentages[lang] = f"{percentage:.1f}%"
        
        return percentages
    
    def get_project_summary(self, owner: str, repo: str) -> Dict:
        """Get comprehensive project summary"""
        print(f"\n📦 Fetching data for {owner}/{repo}...")
        
        # Fetch all data
        repo_data = self.fetch_repo_details(owner, repo)
        if not repo_data:
            return None
        
        readme = self.fetch_repo_readme(owner, repo)
        languages = self.fetch_repo_languages(owner, repo)
        
        summary = {
            'name': repo_data.get('name'),
            'full_name': repo_data.get('full_name'),
            'description': repo_data.get('description'),
            'html_url': repo_data.get('html_url'),
            'homepage': repo_data.get('homepage'),
            'topics': repo_data.get('topics', []),
            'language': repo_data.get('language'),
            'languages': languages,
            'language_percentages': self.calculate_language_percentages(languages),
            'stars': repo_data.get('stargazers_count', 0),
            'forks': repo_data.get('forks_count', 0),
            'watchers': repo_data.get('watchers_count', 0),
            'open_issues': repo_data.get('open_issues_count', 0),
            'created_at': repo_data.get('created_at'),
            'updated_at': repo_data.get('updated_at'),
            'pushed_at': repo_data.get('pushed_at'),
            'readme': readme,
            'readme_length': len(readme) if readme else 0
        }
        
        print(f"✅ Successfully fetched {repo}")
        print(f"   Description: {summary['description']}")
        print(f"   Stars: {summary['stars']}")
        print(f"   Languages: {', '.join(languages.keys())}")
        
        return summary


# Test function
def test_github_client():
    """Test the GitHub client with a real repository"""
    client = GitHubClient()
    
    # Test with langchain repo
    print("=" * 60)
    print("Testing GitHub Client")
    print("=" * 60)
    
    summary = client.get_project_summary('langchain-ai', 'langchain')
    
    if summary:
        print(f"\n📊 Summary:")
        print(f"   Name: {summary['name']}")
        print(f"   Description: {summary['description']}")
        print(f"   Stars: ⭐ {summary['stars']}")
        print(f"   Forks: 🔱 {summary['forks']}")
        print(f"   Primary Language: {summary['language']}")
        print(f"   All Languages: {summary['language_percentages']}")
        print(f"   Topics: {', '.join(summary['topics'][:5])}...")
        print(f"   README Length: {summary['readme_length']} characters")
        print(f"   URL: {summary['html_url']}")
        print("\n✅ GitHub Client working perfectly!")
    else:
        print("\n❌ GitHub Client test failed")


if __name__ == '__main__':
    test_github_client()