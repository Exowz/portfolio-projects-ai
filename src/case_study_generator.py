"""
Case Study Generator - Creates detailed portfolio case studies with two-step process
"""
import os
from pathlib import Path
from typing import Dict, List
import json
import google.generativeai as genai
from dotenv import load_dotenv

from github_client import GitHubClient
from code_analyzer import CodeAnalyzer

load_dotenv()


class CaseStudyGenerator:
    """Generates detailed case study format descriptions"""
    
    def __init__(self, model_name: str = 'gemini-2.5-flash'):
        """Initialize with Gemini AI"""
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key:
            raise ValueError("GOOGLE_API_KEY not found")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model_name)
        
        self.github_client = GitHubClient()
        self.code_analyzer = CodeAnalyzer()
        
        print(f"✅ Case Study Generator initialized with {model_name}")
    
    def generate_case_study(
        self,
        repo_summary: Dict,
        files: List[Dict],
        rag_analysis: Dict,
        language: str = 'en',
        role: str = 'Full-Stack Developer',
        category: str = 'Web Development'
    ) -> Dict:
        """Generate case study in two steps: full analysis, then structured condensing"""
        
        language_names = {
            'en': 'English',
            'fr': 'French',
            'es': 'Spanish',
            'de': 'German'
        }
        
        target_language = language_names.get(language, 'English')
        
        # STEP 1: Generate full, detailed case study
        print(f"   🔍 Step 1: Generating full case study analysis...")
        
        full_prompt = f"""You are writing a detailed CASE STUDY for a developer's portfolio.

# PROJECT: {repo_summary['name']}

## Code Analysis Data:

### Repository Metadata
- **GitHub**: {repo_summary['html_url']}
- **Live Site**: {repo_summary['homepage'] or 'In Development'}
- **Description**: {repo_summary['description']}
- **Primary Language**: {repo_summary['language']}
- **Tech Mix**: {repo_summary['language_percentages']}
- **Files Analyzed**: {len(files)}
- **Stars**: {repo_summary['stars']}
- **Topics**: {', '.join(repo_summary['topics'][:10])}

### Code Structure Analysis
{rag_analysis['structure'][:1500]}

### Technologies Found
{rag_analysis['technologies'][:1500]}

### Features Implemented
{rag_analysis['features'][:1500]}

### Architecture Details
{rag_analysis['architecture'][:1500]}

### README Context
{repo_summary['readme'][:2500] if repo_summary['readme'] else 'No README available'}

---

Write a comprehensive case study in {target_language} following this structure:

## 📋 Project Metadata
- **Role**: {role}
- **Category**: {category}
- **Timeline**: [Infer from dates: created {repo_summary.get('created_at', '')}, updated {repo_summary.get('updated_at', '')}]
- **Tech Stack**: [Main technologies found]
- **Live Site**: {repo_summary['homepage'] or 'In Development'}
- **GitHub**: {repo_summary['html_url']}

## 🎯 Overview
2-3 engaging paragraphs about the project. Make it vivid and compelling.

## 🎪 The Challenge
**The Problem**: Clear problem statement
**The Goal**: Project objectives
**Constraints**: Technical challenges

## 🔍 Discovery & Research
**Understanding Requirements**: User needs
**Competitive Analysis**: How it compares
**Technical Research**: Why these technologies

## 🏗️ Architecture & Planning
**Information Architecture**: Code organization
**Technical Decisions**: Key decisions and why

## 💻 Development Process
**Phase 1: Foundation** - Setup and architecture
**Phase 2: Feature Development** - Main features built
**Phase 3: Polish & Optimization** - Refinement

## 🎨 Key Features & Implementation
For 4-6 features:
**[Feature Name]**
- What it does
- How it works technically
- Challenges overcome

## 🧪 Testing & Iteration
Testing approach and quality assurance

## 📊 Results & Impact
**Technical Achievements**: Metrics and wins
**Business Impact**: User/business outcomes
**Personal Growth**: Skills learned

## 🚀 Tech Stack Details
Organized by category with explanations

## 💡 Key Learnings
3-4 major takeaways

## 🔮 Future Enhancements
5-6 potential improvements

## 🎬 Conclusion
Strong closing paragraph

Be detailed, specific, and base everything on the actual code analysis. Write in {target_language}."""

        try:
            full_response = self.model.generate_content(full_prompt)
            full_case_study = full_response.text
            
            print(f"   ✅ Step 1 complete ({len(full_case_study)} chars)")
            
            # STEP 2: Condense into structured JSON
            print(f"   📦 Step 2: Structuring into clean JSON...")
            
            structure_prompt = f"""You have this detailed case study:

---
{full_case_study}
---

Now convert it into a clean, structured JSON object. Be CONCISE - condense each section to its essential information.

Return ONLY this JSON structure (no markdown, no code blocks):

{{
  "title": "Project Name",
  "description": "One compelling sentence (50-80 chars)",
  "metadata": {{
    "role": "Role from case study",
    "category": "Category, Subcategories",
    "timeline": "Timeline from case study (e.g., Q3-Q4 2025, Jan-Mar 2024)",
    "liveUrl": "{repo_summary['homepage'] or 'null'}",
    "githubUrl": "{repo_summary['html_url']}"
  }},
  "overview": "Condensed overview (2-3 sentences max, keep it punchy)",
  "challenge": {{
    "problem": "Problem in 2-3 sentences",
    "goal": "Goal in 2-3 sentences",
    "constraints": "Constraints in 2-3 sentences"
  }},
  "discovery": {{
    "requirements": "Requirements in 2-3 sentences",
    "competitiveAnalysis": "Analysis in 2-3 sentences",
    "technicalResearch": "Research in 2-3 sentences"
  }},
  "architecture": {{
    "informationArchitecture": "Architecture in 2-3 sentences",
    "technicalDecisions": "Decisions in 3-4 sentences"
  }},
  "developmentProcess": {{
    "phase1": "Phase 1 in 2-3 sentences",
    "phase2": "Phase 2 in 3-4 sentences",
    "phase3": "Phase 3 in 2-3 sentences"
  }},
  "keyFeatures": [
    {{
      "title": "Feature Name",
      "description": "What it does (1-2 sentences)",
      "implementation": "How it works (2-3 sentences)",
      "challenges": "Problems solved (1-2 sentences)"
    }}
  ],
  "testing": "Testing approach (3-4 sentences)",
  "results": {{
    "technicalAchievements": "Achievements (3-4 sentences)",
    "businessImpact": "Impact (2-3 sentences)",
    "personalGrowth": "Growth (2-3 sentences)"
  }},
  "techStack": {{
    "frontend": "Tech list",
    "backend": "Tech list",
    "tools": "Tools list",
    "libraries": "Libraries with context"
  }},
  "learnings": [
    "Learning 1 (1-2 sentences)",
    "Learning 2 (1-2 sentences)",
    "Learning 3 (1-2 sentences)",
    "Learning 4 (1-2 sentences)"
  ],
  "futureEnhancements": [
    "Enhancement 1 (1-2 sentences)",
    "Enhancement 2 (1-2 sentences)",
    "Enhancement 3 (1-2 sentences)",
    "Enhancement 4 (1-2 sentences)",
    "Enhancement 5 (1-2 sentences)"
  ],
  "conclusion": "Strong conclusion (2-3 sentences)"
}}

RULES:
- Return ONLY the JSON, no markdown
- Keep it CONCISE - shorter than the original
- Preserve all key technical details
- Keep the language: {target_language}

Return the JSON now:"""

            structure_response = self.model.generate_content(structure_prompt)
            response_text = structure_response.text.strip()
            
            # Clean up markdown code blocks if present
            if response_text.startswith('```'):
                lines = response_text.split('\n')
                json_lines = []
                in_json = False
                for line in lines:
                    if line.strip().startswith('```'):
                        in_json = not in_json
                        continue
                    if in_json or (line.strip().startswith('{') or json_lines):
                        json_lines.append(line)
                    if line.strip().endswith('}') and json_lines:
                        break
                response_text = '\n'.join(json_lines)
            
            # Parse JSON
            case_study_data = json.loads(response_text)
            
            # Add the full case study as a separate field for reference
            case_study_data['_fullCaseStudy'] = full_case_study
            
            print(f"   ✅ Step 2 complete - structured JSON generated")
            return case_study_data
            
        except json.JSONDecodeError as e:
            print(f"   ❌ JSON parsing error: {e}")
            print(f"   Falling back to full case study only")
            # Return the full case study as fallback
            return {
                "title": repo_summary['name'],
                "description": repo_summary['description'] or "Project",
                "_fullCaseStudy": full_case_study if 'full_case_study' in locals() else "",
                "error": "JSON parsing failed, full case study available in _fullCaseStudy field"
            }
        except Exception as e:
            print(f"   ❌ Error: {e}")
            import traceback
            traceback.print_exc()
            return {
                "title": repo_summary['name'],
                "description": repo_summary['description'] or "Project",
                "error": str(e)
            }
    
    def generate_project_case_study(
        self, 
        owner: str, 
        repo: str, 
        locales: List[str],
        role: str = 'Full-Stack Developer',
        category: str = 'Web Development'
    ) -> Dict:
        """Generate complete case study with RAG analysis"""
        print(f"\n{'='*60}")
        print(f"Generating Case Study: {owner}/{repo}")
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
        
        # Step 3: RAG analysis
        rag_analysis = {}
        if files:
            print("\n3️⃣ Creating vector embeddings...")
            vector_store = self.code_analyzer.create_vector_store(files, repo)
            
            print("\n4️⃣ Performing RAG analysis...")
            rag_analysis = self.code_analyzer.analyze_with_rag(vector_store)
            
            vector_store.delete_collection()
        else:
            rag_analysis = {
                'structure': 'No code files analyzed',
                'technologies': 'No code files analyzed',
                'features': 'No code files analyzed',
                'architecture': 'No code files analyzed'
            }
        
        # Step 4: Generate case studies in all languages
        print(f"\n5️⃣ Generating case studies in {len(locales)} languages...")
        case_studies = {}
        
        for locale in locales:
            print(f"\n   📝 Generating {locale.upper()} case study...")
            case_study = self.generate_case_study(
                repo_summary, files, rag_analysis, locale, role, category
            )
            case_studies[locale] = case_study
            print(f"   ✅ {locale.upper()} complete")
        
        # Step 5: Build project object
        project = {
            'id': repo,
            'name': repo_summary['name'],
            'description': repo_summary['description'],
            'case_studies': case_studies,
            'role': role,
            'category': category,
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
        print(f"✅ Case study generation complete!")
        print(f"{'='*60}")
        
        return project


# Test function
def test_case_study_generator():
    """Test the case study generator"""
    import json
    
    generator = CaseStudyGenerator()
    
    # Generate case study
    project = generator.generate_project_case_study(
        owner='Exowz',
        repo='shiatsu-guyane',
        locales=['en', 'fr'],
        role='Full-Stack Developer',
        category='Web Development'
    )
    
    if not project:
        print("❌ Generation failed")
        return
    
    # Save results
    output_dir = Path('test-output')
    output_dir.mkdir(exist_ok=True)
    
    # Save each case study
    for locale, case_study in project['case_studies'].items():
        # Save structured JSON
        output_file = output_dir / f"{project['id']}_case_study_{locale}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(case_study, f, indent=2, ensure_ascii=False)
        print(f"\n✅ Saved: {output_file}")
        
        # Save full case study if available
        if '_fullCaseStudy' in case_study:
            full_file = output_dir / f"{project['id']}_full_{locale}.md"
            with open(full_file, 'w', encoding='utf-8') as f:
                f.write(case_study['_fullCaseStudy'])
            print(f"✅ Saved full version: {full_file}")
    
    # Save full project data
    project_file = output_dir / f"{project['id']}_case_study_data.json"
    with open(project_file, 'w', encoding='utf-8') as f:
        json.dump(project, f, indent=2, ensure_ascii=False)
    print(f"✅ Saved project data: {project_file}")
    
    print("\n" + "="*60)
    print("🎉 Case Study Complete! Check test-output/:")
    print(f"   - Structured JSON files")
    print(f"   - Full markdown files")
    print(f"   - Complete project data")
    print("="*60)


if __name__ == '__main__':
    test_case_study_generator()