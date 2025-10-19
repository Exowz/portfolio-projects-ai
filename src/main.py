"""
Main Generator - Processes all repositories from config and generates portfolio content
Supports two output modes:
  - 'structured': JSON format for Next.js portfolio (easy copy-paste)
  - 'markdown': General markdown case studies for portfolio
"""
import yaml
from pathlib import Path
from typing import List, Dict
import json
from datetime import datetime
import sys

from case_study_generator import CaseStudyGenerator
from full_generator import FullProjectGenerator


def load_config(config_path: str = 'config/repos.yaml') -> Dict:
    """Load configuration from YAML file"""
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    return config


def save_for_nextjs(projects: List[Dict], output_dir: str = 'output'):
    """Save projects in next-intl compatible format"""
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    
    if not projects:
        print("⚠️ No projects to save")
        return
    
    locales = list(projects[0].get('case_studies', {}).keys())
    
    print(f"\n📁 Saving for next-intl in {len(locales)} languages...")
    
    # Create directories
    for locale in locales:
        locale_dir = output_path / 'messages' / locale
        locale_dir.mkdir(parents=True, exist_ok=True)
        
        # Also create a directory for full case studies
        full_case_studies_dir = output_path / 'full-case-studies' / locale
        full_case_studies_dir.mkdir(parents=True, exist_ok=True)
        
        # Build projects for this locale
        locale_projects = {}
        
        for project in projects:
            project_id = project['id']
            case_study = project['case_studies'].get(locale, {}).copy()
            
            # Extract the full case study if it exists
            full_case_study = case_study.pop('_fullCaseStudy', None)
            
            # Save full case study as markdown for reference
            if full_case_study:
                full_file = full_case_studies_dir / f'{project_id}.md'
                with open(full_file, 'w', encoding='utf-8') as f:
                    f.write(full_case_study)
            
            # Store the structured version
            locale_projects[project_id] = case_study
        
        # Save structured JSON
        locale_file = locale_dir / 'projects.json'
        with open(locale_file, 'w', encoding='utf-8') as f:
            json.dump({'projects': locale_projects}, f, indent=2, ensure_ascii=False)
        
        print(f"   ✅ Saved {locale}/projects.json ({len(locale_projects)} projects)")
        print(f"   ✅ Saved full case studies to full-case-studies/{locale}/")
    
    # Save metadata
    metadata_dir = output_path / 'data'
    metadata_dir.mkdir(parents=True, exist_ok=True)
    
    metadata = []
    for project in projects:
        meta = {
            'id': project['id'],
            'name': project['name'],
            'description': project['description'],
            'category': project.get('category', 'Other'),
            'role': project.get('role', 'Developer'),
            'github_url': project['github_url'],
            'live_url': project['live_url'],
            'topics': project['topics'],
            'languages': project['languages'],
            'language_percentages': project['language_percentages'],
            'stats': project['stats'],
            'dates': project['dates'],
            'featured': project.get('featured', False),
            'image': project.get('image', f'/projects/{project["id"]}.png')
        }
        metadata.append(meta)
    
    metadata_file = metadata_dir / 'projects-metadata.json'
    with open(metadata_file, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
    
    print(f"   ✅ Saved projects-metadata.json")
    print("\n✅ All files saved!")


def load_processed_repos(output_dir: str = 'output') -> set:
    """Load set of already processed repository IDs"""
    metadata_file = Path(output_dir) / 'data' / 'projects-metadata.json'

    if not metadata_file.exists():
        return set()

    try:
        with open(metadata_file, 'r', encoding='utf-8') as f:
            metadata = json.load(f)
            return {project['id'] for project in metadata}
    except Exception as e:
        print(f"⚠️ Warning: Could not load processed repos: {e}")
        return set()


def save_markdown_output(projects: List[Dict], output_dir: str = 'output'):
    """Save projects in markdown format for general portfolio use"""
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)

    if not projects:
        print("⚠️ No projects to save")
        return

    locales = list(projects[0].get('descriptions', {}).keys())

    print(f"\n📁 Saving markdown files in {len(locales)} languages...")

    # Create directories for each locale
    for locale in locales:
        locale_dir = output_path / 'case-studies' / locale
        locale_dir.mkdir(parents=True, exist_ok=True)

        for project in projects:
            project_id = project['id']
            description = project['descriptions'].get(locale, '')

            # Save as markdown file
            md_file = locale_dir / f'{project_id}.md'
            with open(md_file, 'w', encoding='utf-8') as f:
                f.write(f"# {project['name']}\n\n")
                f.write(description)

        print(f"   ✅ Saved {len(projects)} markdown files to case-studies/{locale}/")

    # Save metadata
    metadata_dir = output_path / 'data'
    metadata_dir.mkdir(parents=True, exist_ok=True)

    metadata = []
    for project in projects:
        meta = {
            'id': project['id'],
            'name': project['name'],
            'description': project['description'],
            'github_url': project['github_url'],
            'live_url': project['live_url'],
            'topics': project['topics'],
            'languages': project['languages'],
            'language_percentages': project['language_percentages'],
            'stats': project['stats'],
            'dates': project['dates']
        }
        metadata.append(meta)

    metadata_file = metadata_dir / 'projects-metadata.json'
    with open(metadata_file, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    print(f"   ✅ Saved projects-metadata.json")
    print("\n✅ All markdown files saved!")


def save_generation_log(projects: List[Dict], output_dir: str = 'output', skipped: List[str] = None, mode: str = 'structured'):
    """Save a log of the generation process"""
    log_dir = Path(output_dir) / 'logs'
    log_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    log_file = log_dir / f'generation_{timestamp}.json'

    log_data = {
        'timestamp': datetime.now().isoformat(),
        'mode': mode,
        'total_projects': len(projects),
        'skipped_projects': skipped or [],
        'projects': [
            {
                'id': p['id'],
                'name': p['name'],
                'files_analyzed': p['stats']['files_analyzed'],
                'languages': list(p['languages'].keys())
            }
            for p in projects
        ]
    }

    with open(log_file, 'w', encoding='utf-8') as f:
        json.dump(log_data, f, indent=2, ensure_ascii=False)

    print(f"📝 Generation log saved: {log_file}")


def main(mode: str = 'structured'):
    """
    Main execution function

    Args:
        mode: Output mode - 'structured' (JSON for Next.js) or 'markdown' (general case studies)
    """
    print("=" * 70)
    print("🚀 PORTFOLIO PROJECTS AI - CASE STUDY GENERATOR")
    print("=" * 70)

    # Display mode
    mode_display = {
        'structured': '📦 Structured JSON (Next.js ready)',
        'markdown': '📝 Markdown Case Studies (general portfolio)'
    }
    print(f"\n🎯 Mode: {mode_display.get(mode, mode)}")

    # Load configuration
    print("\n📋 Loading configuration...")
    try:
        config = load_config()
    except FileNotFoundError:
        print("❌ Error: config/repos.yaml not found!")
        print("   Please create it with your repository configuration.")
        return
    except Exception as e:
        print(f"❌ Error loading config: {e}")
        return

    locales = config.get('locales', ['en'])
    repositories = config.get('repositories', [])

    if not repositories:
        print("❌ No repositories configured in repos.yaml")
        return

    print(f"   ✅ Found {len(repositories)} repositories")
    print(f"   🌍 Generating in: {', '.join(locales)}")

    # Load already processed repos
    print("\n🔍 Checking for already processed repositories...")
    processed_repos = load_processed_repos()
    if processed_repos:
        print(f"   ℹ️  Found {len(processed_repos)} already processed: {', '.join(processed_repos)}")
    else:
        print(f"   ℹ️  No previously processed repositories found")

    # Initialize generator based on mode
    print("\n🤖 Initializing AI generator...")
    if mode == 'structured':
        generator = CaseStudyGenerator()
    else:  # markdown mode
        generator = FullProjectGenerator()

    # Generate all projects
    print(f"\n{'='*70}")
    print("📦 Processing Repositories")
    print(f"{'='*70}")

    projects = []
    skipped_repos = []

    for i, repo_config in enumerate(repositories, 1):
        owner = repo_config.get('owner')
        repo = repo_config.get('repo')
        category = repo_config.get('category', 'Other')
        role = repo_config.get('role', 'Full-Stack Developer')
        featured = repo_config.get('featured', False)
        image = repo_config.get('image', f'/projects/{repo}.png')
        
        if not owner or not repo:
            print(f"\n⚠️ Skipping invalid config entry {i}")
            continue

        # Skip if already processed
        if repo in processed_repos:
            print(f"\n[{i}/{len(repositories)}] ⏭️  Skipping (already processed): {owner}/{repo}")
            skipped_repos.append(repo)
            continue

        print(f"\n[{i}/{len(repositories)}] Processing: {owner}/{repo}")
        print("-" * 70)

        try:
            if mode == 'structured':
                # Use CaseStudyGenerator for structured JSON output
                project = generator.generate_project_case_study(
                    owner=owner,
                    repo=repo,
                    locales=locales,
                    role=role,
                    category=category
                )

                if project:
                    project['featured'] = featured
                    project['image'] = image
                    projects.append(project)
                    print(f"✅ Successfully generated case study for {repo}")
                else:
                    print(f"❌ Failed to generate case study for {repo}")

            else:  # markdown mode
                # Use FullProjectGenerator for markdown output
                project = generator.generate_project(
                    owner=owner,
                    repo=repo,
                    locales=locales
                )

                if project:
                    projects.append(project)
                    print(f"✅ Successfully generated case study for {repo}")
                else:
                    print(f"❌ Failed to generate case study for {repo}")

        except Exception as e:
            print(f"❌ Error processing {repo}: {str(e)}")
            import traceback
            traceback.print_exc()
            continue
    
    # Save results
    if not projects:
        print("\n❌ No projects were successfully generated")
        return

    print(f"\n{'='*70}")
    print("💾 Saving Results")
    print(f"{'='*70}")

    if mode == 'structured':
        save_for_nextjs(projects)
        save_generation_log(projects, skipped=skipped_repos, mode=mode)

        # Summary for structured mode
        print(f"\n{'='*70}")
        print("🎉 GENERATION COMPLETE!")
        print(f"{'='*70}")
        print(f"\n📊 Summary:")
        print(f"   • Mode: Structured JSON (Next.js)")
        print(f"   • Total projects generated: {len(projects)}")
        if skipped_repos:
            print(f"   • Skipped (already processed): {len(skipped_repos)}")
        print(f"   • Languages: {', '.join(locales)}")
        print(f"   • Output directory: output/")
        print(f"\n📁 Generated files:")
        print(f"   • output/messages/[locale]/projects.json - Clean structured JSON")
        print(f"   • output/full-case-studies/[locale]/ - Full detailed markdown")
        print(f"   • output/data/projects-metadata.json - Project metadata")
        print(f"   • output/logs/ - Generation logs")
        print(f"\n📂 Output structure:")
        print(f"   output/")
        print(f"   ├── messages/")
        print(f"   │   ├── en/projects.json          ← Copy to your portfolio")
        print(f"   │   └── fr/projects.json")
        print(f"   ├── full-case-studies/            ← Reference material")
        print(f"   │   ├── en/*.md")
        print(f"   │   └── fr/*.md")
        print(f"   ├── data/")
        print(f"   │   └── projects-metadata.json    ← Copy to your portfolio")
        print(f"   └── logs/")
        print(f"       └── generation_*.json")
        print(f"\n✨ Your portfolio project data is ready!")
        print(f"   Copy output/messages/ and output/data/ to your Next.js portfolio.")
        print(f"{'='*70}")

    else:  # markdown mode
        save_markdown_output(projects)
        save_generation_log(projects, skipped=skipped_repos, mode=mode)

        # Summary for markdown mode
        print(f"\n{'='*70}")
        print("🎉 GENERATION COMPLETE!")
        print(f"{'='*70}")
        print(f"\n📊 Summary:")
        print(f"   • Mode: Markdown Case Studies")
        print(f"   • Total projects generated: {len(projects)}")
        if skipped_repos:
            print(f"   • Skipped (already processed): {len(skipped_repos)}")
        print(f"   • Languages: {', '.join(locales)}")
        print(f"   • Output directory: output/")
        print(f"\n📁 Generated files:")
        print(f"   • output/case-studies/[locale]/*.md - Individual case study files")
        print(f"   • output/data/projects-metadata.json - Project metadata")
        print(f"   • output/logs/ - Generation logs")
        print(f"\n📂 Output structure:")
        print(f"   output/")
        print(f"   ├── case-studies/")
        print(f"   │   ├── en/")
        print(f"   │   │   ├── {projects[0]['id']}.md")
        print(f"   │   │   └── ...")
        print(f"   │   └── fr/")
        print(f"   │       ├── {projects[0]['id']}.md")
        print(f"   │       └── ...")
        print(f"   ├── data/")
        print(f"   │   └── projects-metadata.json")
        print(f"   └── logs/")
        print(f"       └── generation_*.json")
        print(f"\n✨ Your case study markdown files are ready!")
        print(f"   Copy or reference from output/case-studies/ for your portfolio.")
        print(f"{'='*70}")


if __name__ == '__main__':
    import sys

    # Parse command-line arguments
    mode = 'structured'  # default mode

    if len(sys.argv) > 1:
        arg = sys.argv[1].lower()
        if arg in ['--markdown', '-m', 'markdown']:
            mode = 'markdown'
        elif arg in ['--structured', '-s', 'structured']:
            mode = 'structured'
        elif arg in ['--help', '-h', 'help']:
            print("\nUsage: python src/main.py [mode]")
            print("\nModes:")
            print("  --structured, -s    Generate structured JSON for Next.js (default)")
            print("  --markdown, -m      Generate markdown case studies for general portfolio")
            print("\nExamples:")
            print("  python src/main.py")
            print("  python src/main.py --structured")
            print("  python src/main.py --markdown")
            sys.exit(0)

    main(mode)