# Portfolio Projects AI

An intelligent tool that automatically generates detailed, multilingual case studies for your GitHub portfolio projects using AI-powered code analysis and RAG (Retrieval-Augmented Generation).

## Features

- **Two Output Modes**:
  - **Structured Mode**: JSON format optimized for Next.js portfolios (easy copy-paste)
  - **Markdown Mode**: General markdown case studies for any portfolio platform
- **Automated Code Analysis**: Deep analysis of your GitHub repositories using vector embeddings
- **Multilingual Support**: Generate case studies in multiple languages (English, French, etc.)
- **Smart Skip Logic**: Avoids re-processing already generated projects
- **RAG-Powered Insights**: Uses retrieval-augmented generation for accurate technical analysis
- **Comprehensive Output**:
  - Structured JSON for web consumption (structured mode)
  - Full markdown case studies for reference
  - Project metadata with stats and language breakdowns

## Prerequisites

- Python 3.8+
- GitHub Personal Access Token
- Google Gemini API Key

## Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd portfolio-projects-ai
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment variables:
```bash
cp .env.example .env
```

Edit `.env` and add your API keys:
```
GITHUB_TOKEN=your_github_token_here
GOOGLE_API_KEY=your_gemini_api_key_here
```

## Configuration

Edit `config/repos.yaml` to specify which repositories to analyze:

```yaml
locales:
  - en
  - fr

repositories:
  - owner: YourGitHubUsername
    repo: your-repo-name
    featured: true
    category: Web Development
    role: Full-Stack Developer
    image: /projects/your-repo-name.png
```

## Usage

The tool supports two output modes:

### Mode 1: Structured JSON (Default)
Perfect for Next.js portfolios with next-intl:

```bash
python src/main.py
# or explicitly:
python src/main.py --structured
```

### Mode 2: Markdown Case Studies
For general portfolios or direct copy-paste:

```bash
python src/main.py --markdown
```

### Command-Line Options

```bash
python src/main.py --help          # Show help
python src/main.py --structured    # JSON mode (default)
python src/main.py -s              # JSON mode (short)
python src/main.py --markdown      # Markdown mode
python src/main.py -m              # Markdown mode (short)
```

The tool will:
1. Check for already processed repositories
2. Analyze each configured repository
3. Generate case studies in all specified languages
4. Save outputs in the `output/` directory

## Output Structure

### Structured Mode Output

```
output/
├── messages/
│   ├── en/projects.json          ← Copy to your Next.js portfolio
│   └── fr/projects.json
├── full-case-studies/            ← Reference material
│   ├── en/*.md
│   └── fr/*.md
├── data/
│   └── projects-metadata.json    ← Copy to your Next.js portfolio
└── logs/
    └── generation_*.json
```

### Markdown Mode Output

```
output/
├── case-studies/
│   ├── en/
│   │   ├── project1.md          ← Ready-to-use case studies
│   │   ├── project2.md
│   │   └── ...
│   └── fr/
│       ├── project1.md
│       └── ...
├── data/
│   └── projects-metadata.json
└── logs/
    └── generation_*.json
```

## How It Works

1. **GitHub Metadata Fetching**: Retrieves repository information, stats, and README
2. **Code Analysis**: Fetches and analyzes repository files
3. **Vector Embeddings**: Creates embeddings for intelligent code search
4. **RAG Analysis**: Performs retrieval-augmented generation to understand:
   - Project structure
   - Technologies used
   - Features implemented
   - Architecture patterns
5. **AI Case Study Generation**: Uses Google Gemini to create detailed case studies
6. **Multi-language Output**: Generates content in all configured languages

## Smart Features

### Skip Already Processed Repos
The tool automatically detects previously generated projects by checking `output/data/projects-metadata.json`. Simply run the script again to process only new repositories.

### Two Output Modes Explained

#### Structured Mode (Default)
- Generates **JSON format** optimized for Next.js + next-intl
- Creates both structured JSON and full markdown reference files
- Perfect for **copy-paste into your Next.js portfolio**
- Two-step AI generation:
  1. Full analysis with comprehensive details
  2. Condensed into clean JSON structure

#### Markdown Mode
- Generates **standalone markdown files** for each project
- Perfect for **general portfolio platforms** (Hugo, Jekyll, Gatsby, etc.)
- Easy to copy-paste into any markdown-based system
- More narrative, story-driven case studies

## Tech Stack

- **Google Gemini AI**: For intelligent case study generation
- **LangChain**: RAG implementation and document processing
- **ChromaDB**: Vector store for code embeddings
- **GitHub API**: Repository data fetching
- **Sentence Transformers**: Code embedding generation

## Utility Scripts

- `src/simple_test.py`: Test your API keys and setup

```bash
python src/simple_test.py
```

## License

MIT

## Contributing

Contributions are welcome! Feel free to open issues or submit pull requests.
