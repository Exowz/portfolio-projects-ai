"""
Full Generator - Combines GitHub data, code analysis (RAG), and AI generation
"""
import os
from pathlib import Path
from typing import Dict, List
import google.generativeai as genai
from dotenv import load_dotenv

from github_client import GitHubClient
from code_analyzer import CodeAnalyzer

load_dotenv()


class FullProjectGenerator:
    """Complete project generator with RAG analysis"""
    
    def __init__(self, model_name: str = 'gemini-3.0-flash'):
        """Initialize with Gemini AI"""
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key:
            raise ValueError("GOOGLE_API_KEY not found")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model_name)
        
        self.github_client = GitHubClient()
        self.code_analyzer = CodeAnalyzer()
        
        print(f"✅ Full Generator initialized with {model_name}")
    
    def generate_comprehensive_description(
        self,
        repo_summary: Dict,
        files: List[Dict],
        rag_analysis: Dict,
        language: str = 'en'
    ) -> str:
        """Generate description using actual code analysis"""
        
        language_names = {
            'en': 'English',
            'fr': 'French',
            'es': 'Spanish',
            'de': 'German'
        }
        
        target_language = language_names.get(language, 'English')
        
        # Build engaging portfolio prompt
        prompt = f"""You are writing an ENGAGING portfolio project showcase for a developer's personal website. This should tell a story and showcase skills, not just list features.

## Project: {repo_summary['name']}
**Live Site**: {repo_summary['homepage'] or 'In Development'}
**GitHub**: {repo_summary['html_url']}

## What the Code Reveals

### Structure & Organization
{rag_analysis['structure'][:1500]}

### Technologies Discovered
{rag_analysis['technologies'][:1500]}

### Implemented Features
{rag_analysis['features'][:1500]}

### Architecture Details
{rag_analysis['architecture'][:1500]}

### README Context
{repo_summary['readme'][:2000] if repo_summary['readme'] else 'Limited documentation'}

### Tech Stats
- Primary Language: {repo_summary['language']}
- Language Mix: {repo_summary['language_percentages']}
- Files Analyzed: {len(files)}
- Stars: {repo_summary['stars']}

---

Write a compelling portfolio project description in {target_language} that:

1. **Tells a Story** - Why was this built? What problem does it solve? Who is it for?
2. **Showcases Personality** - Use vivid language, especially about unique aspects (like the botanical theme)
3. **Demonstrates Skills** - Show technical sophistication without being dry
4. **Highlights Challenges** - Mention specific problems solved
5. **Shows Results** - Impact, performance, user experience

## Structure your response like this:

### 🎯 Project Overview
2-3 engaging paragraphs that tell the story. Make it vivid and interesting! Describe what makes this project special. Based on the code analysis, paint a picture of what using this site feels like. Don't just say "it's a website" - describe the experience.

### ✨ Standout Features
List 4-6 features, but write them engagingly:
- **Feature Name** - Don't just list it. Explain why it matters, how it works, what makes it cool. Reference specific code implementations found.

Example: 
❌ BAD: "Has a contact form"
✅ GOOD: "**Intelligent Contact System** - Built a custom SMTP integration that sends beautifully designed confirmation emails in both French and English. The system handles form validation, rate limiting, and provides instant user feedback with smooth animations."

### 🛠️ Technical Deep Dive
Write 2-3 interesting paragraphs about the implementation. Don't just list technologies - explain:
- Why these technologies were chosen
- How they work together
- Interesting technical decisions or patterns used
- Performance considerations
- What makes the architecture elegant or effective

Be specific! Reference actual code patterns found in the analysis.

### 💡 Challenges & Solutions
Describe 2-3 specific technical challenges and how they were solved. This shows problem-solving ability. Examples:
- "Creating smooth cross-page animations while maintaining performance"
- "Implementing a botanical component system that's both beautiful and performant"
- "Building a multilingual email system that gracefully handles both languages"

### 🎨 Design & User Experience
Describe the visual design and UX philosophy. Based on the botanical/garden theme found in the code, paint a picture of the aesthetic. How does it make users feel?

### 📊 Results & Impact
If possible based on context:
- Performance metrics
- User feedback
- Business impact for the client
- Learning outcomes for you as a developer

### 🚀 Tech Stack
List technologies, but organize them meaningfully:
- **Core**: Main frameworks/languages
- **Frontend**: UI libraries, styling
- **Backend/Infrastructure**: APIs, deployment, services
- **Development**: Tools, practices

**CRITICAL WRITING GUIDELINES:**
- Use active voice and strong verbs
- Be specific, not generic ("crafted a botanical animation system" not "made animations")
- Show personality and passion
- Balance technical depth with readability
- Make someone want to click the live link
- Avoid buzzwords without substance
- Don't say "comprehensive" or "robust" without explaining why

Write in {target_language}. Make this portfolio piece something a recruiter or potential client would be impressed by!"""

        try:
            print(f"   🤖 Generating engaging {target_language} description...")
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            print(f"   ❌ Error: {e}")
            return f"# {repo_summary['name']}\n\nError generating description"
    
    def generate_project(self, owner: str, repo: str, locales: List[str]) -> Dict:
        """Generate complete project data with RAG analysis"""
        print(f"\n{'='*60}")
        print(f"Generating Project: {owner}/{repo}")
        print(f"{'='*60}")
        
        # Step 1: Fetch GitHub metadata
        print("\n1️⃣ Fetching GitHub metadata...")
        repo_summary = self.github_client.get_project_summary(owner, repo)
        if not repo_summary:
            print("❌ Failed to fetch repository")
            return None
        
        # Step 2: Fetch and analyze code
        print("\n2️⃣ Fetching repository files...")
        files = self.code_analyzer.fetch_repo_files(owner, repo)
        if not files:
            print("⚠️ No files found, using README only")
            files = []
        
        # Step 3: Create vector store and RAG analysis
        rag_analysis = {}
        if files:
            print("\n3️⃣ Creating vector embeddings...")
            vector_store = self.code_analyzer.create_vector_store(files, repo)
            
            print("\n4️⃣ Performing RAG analysis...")
            rag_analysis = self.code_analyzer.analyze_with_rag(vector_store)
            
            # Cleanup
            vector_store.delete_collection()
        else:
            print("\n3️⃣ Skipping RAG analysis (no files)")
            rag_analysis = {
                'structure': 'No code files analyzed',
                'technologies': 'No code files analyzed',
                'features': 'No code files analyzed',
                'architecture': 'No code files analyzed'
            }
        
        # Step 4: Generate descriptions in all languages
        print(f"\n5️⃣ Generating descriptions in {len(locales)} languages...")
        descriptions = {}
        
        for locale in locales:
            print(f"\n   📝 Generating {locale.upper()}...")
            desc = self.generate_comprehensive_description(
                repo_summary, files, rag_analysis, locale
            )
            descriptions[locale] = desc
            print(f"   ✅ {locale.upper()} complete ({len(desc)} chars)")
        
        # Step 5: Build final project object
        project = {
            'id': repo,
            'name': repo_summary['name'],
            'description': repo_summary['description'],
            'descriptions': descriptions,
            'github_url': repo_summary['html_url'],
            'live_url': repo_summary['homepage'],
            'topics': repo_summary['topics'],
            'languages': repo_summary['languages'],
            'language_percentages': repo_summary['language_percentages'],
            'stats': {
                'stars': repo_summary['stars'],
                'forks': repo_summary['forks'],
                'watchers': repo_summary['watchers'],
                'files_analyzed': len(files)
            },
            'dates': {
                'created': repo_summary['created_at'],
                'updated': repo_summary['updated_at']
            }
        }
        
        print(f"\n{'='*60}")
        print(f"✅ Project generation complete!")
        print(f"{'='*60}")
        
        return project


# Test function
def test_full_generator():
    """Test the complete generator"""
    import json
    
    generator = FullProjectGenerator()
    
    # Generate for shiatsu-guyane
    project = generator.generate_project(
        owner='Exowz',
        repo='shiatsu-guyane',
        locales=['en', 'fr']
    )
    
    if not project:
        print("❌ Generation failed")
        return
    
    # Save results
    output_dir = Path('test-output')
    output_dir.mkdir(exist_ok=True)
    
    # Save each description
    for locale, description in project['descriptions'].items():
        output_file = output_dir / f"{project['id']}_full_{locale}.md"
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(f"# {project['name']}\n\n")
            f.write(description)
        print(f"\n✅ Saved: {output_file}")
    
    # Save full project data
    project_file = output_dir / f"{project['id']}_project.json"
    with open(project_file, 'w', encoding='utf-8') as f:
        json.dump(project, f, indent=2, ensure_ascii=False)
    print(f"✅ Saved project data: {project_file}")
    
    print("\n" + "="*60)
    print("🎉 Complete! Check test-output/ for results:")
    print(f"   - {project['id']}_full_en.md")
    print(f"   - {project['id']}_full_fr.md")
    print(f"   - {project['id']}_project.json")
    print("="*60)


if __name__ == '__main__':
    test_full_generator()