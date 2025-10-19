"""
Code Analyzer - Fetches and analyzes repository code using RAG
"""
import os
import requests
from pathlib import Path
from typing import List, Dict
from dotenv import load_dotenv

# LangChain imports
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.docstore.document import Document

load_dotenv()


class CodeAnalyzer:
    """Analyzes repository code using RAG (Retrieval Augmented Generation)"""
    
    def __init__(self):
        self.token = os.getenv('GITHUB_TOKEN')
        self.headers = {}
        if self.token:
            self.headers['Authorization'] = f'token {self.token}'
        
        # Initialize embeddings for RAG
        print("🧠 Initializing embeddings model...")
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        
        # Text splitter for chunking code
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n\n", "\n", " ", ""]
        )
        
        print("✅ Code Analyzer initialized")
    
    def fetch_repo_tree(self, owner: str, repo: str, branch: str = "main") -> List[Dict]:
        """Fetch the entire repository file tree"""
        print(f"📂 Fetching repository tree for {owner}/{repo}...")
        
        # Try main branch first, then master
        for branch_name in [branch, "master", "main"]:
            url = f'https://api.github.com/repos/{owner}/{repo}/git/trees/{branch_name}?recursive=1'
            
            try:
                response = requests.get(url, headers=self.headers)
                if response.status_code == 200:
                    tree = response.json().get('tree', [])
                    print(f"✅ Found {len(tree)} items in repository (branch: {branch_name})")
                    return tree
            except Exception as e:
                continue
        
        print(f"❌ Could not fetch repository tree")
        return []
    
    def fetch_file_content(self, owner: str, repo: str, file_path: str) -> str:
        """Fetch content of a specific file"""
        url = f'https://api.github.com/repos/{owner}/{repo}/contents/{file_path}'
        
        try:
            response = requests.get(url, headers=self.headers)
            if response.status_code == 200:
                data = response.json()
                # GitHub returns base64 encoded content
                import base64
                content = base64.b64decode(data['content']).decode('utf-8', errors='ignore')
                return content
        except Exception as e:
            print(f"   ⚠️ Could not fetch {file_path}: {str(e)[:50]}")
        
        return ""
    
    def filter_relevant_files(self, tree: List[Dict]) -> List[Dict]:
        """Filter to get relevant code files, exclude dependencies"""
        relevant_extensions = {
            '.js', '.jsx', '.ts', '.tsx',  # JavaScript/TypeScript
            '.py',  # Python
            '.html', '.css', '.scss', '.sass',  # Web
            '.vue', '.svelte',  # Frameworks
            '.json', '.yaml', '.yml',  # Config
            '.md',  # Documentation
            '.php', '.java', '.go', '.rs', '.rb'  # Other languages
        }
        
        exclude_patterns = [
            'node_modules', 'venv', '__pycache__', 'dist', 'build',
            '.next', 'target', 'vendor', '.git',
            'package-lock.json', 'yarn.lock', 'pnpm-lock.yaml',
            '.min.js', '.min.css',  # Minified files
            'bundle.js', 'vendor.js'  # Bundles
        ]
        
        filtered = []
        for item in tree:
            # Only process files (blobs)
            if item['type'] != 'blob':
                continue
            
            path = item['path']
            
            # Check extension
            ext = Path(path).suffix.lower()
            if ext not in relevant_extensions:
                continue
            
            # Check exclude patterns
            if any(pattern in path for pattern in exclude_patterns):
                continue
            
            # Skip very large files (>200KB)
            if item.get('size', 0) > 200000:
                continue
            
            filtered.append(item)
        
        return filtered
    
    def fetch_repo_files(self, owner: str, repo: str) -> List[Dict]:
        """Fetch all relevant files from repository"""
        print(f"\n📁 Analyzing repository structure...")
        
        # Get file tree
        tree = self.fetch_repo_tree(owner, repo)
        if not tree:
            return []
        
        # Filter relevant files
        relevant_files = self.filter_relevant_files(tree)
        print(f"✅ Found {len(relevant_files)} relevant files to analyze")
        
        # Fetch file contents
        files_with_content = []
        print(f"📥 Fetching file contents...")
        
        for i, file_item in enumerate(relevant_files[:50], 1):  # Limit to 50 files for now
            if i % 10 == 0:
                print(f"   Progress: {i}/{min(50, len(relevant_files))} files...")
            
            content = self.fetch_file_content(owner, repo, file_item['path'])
            if content:
                files_with_content.append({
                    'path': file_item['path'],
                    'name': Path(file_item['path']).name,
                    'content': content,
                    'size': file_item.get('size', 0)
                })
        
        print(f"✅ Successfully fetched {len(files_with_content)} files")
        return files_with_content
    
    def create_vector_store(self, files: List[Dict], repo_name: str) -> Chroma:
        """Create vector store from repository files for RAG"""
        print(f"\n🧠 Creating vector embeddings...")
        
        documents = []
        
        for file in files:
            # Create metadata-rich documents
            metadata = {
                'source': file['path'],
                'filename': file['name'],
                'repository': repo_name,
                'file_type': Path(file['path']).suffix
            }
            
            # Split file content into chunks
            chunks = self.text_splitter.split_text(file['content'])
            
            for i, chunk in enumerate(chunks):
                doc = Document(
                    page_content=chunk,
                    metadata={**metadata, 'chunk': i}
                )
                documents.append(doc)
        
        print(f"   Created {len(documents)} document chunks")
        
        # Create vector store
        vector_store = Chroma.from_documents(
            documents=documents,
            embedding=self.embeddings,
            collection_name=f"repo_{repo_name.replace('-', '_')}"
        )
        
        print(f"✅ Vector store created successfully")
        return vector_store
    
    def analyze_with_rag(self, vector_store: Chroma) -> Dict:
        """Use RAG to analyze the codebase"""
        print(f"\n🤖 Analyzing codebase with RAG...")
        
        # Questions to ask about the codebase
        questions = {
            'structure': "What is the overall structure and organization of this codebase? What folders and files are most important?",
            'technologies': "What technologies, frameworks, and libraries are used in this project? List the main ones.",
            'features': "What are the main features and functionality implemented in this codebase?",
            'architecture': "Describe the architecture and design patterns used. How are components organized?"
        }
        
        analyses = {}
        
        for key, question in questions.items():
            print(f"   📝 Analyzing: {key}")
            # Search for relevant documents
            docs = vector_store.similarity_search(question, k=5)
            
            # Combine the relevant code snippets
            context = "\n\n".join([
                f"File: {doc.metadata['source']}\n{doc.page_content}"
                for doc in docs
            ])
            
            analyses[key] = context
        
        print(f"✅ RAG analysis complete")
        return analyses


# Test function
def test_code_analyzer():
    """Test the code analyzer"""
    from github_client import GitHubClient
    
    print("=" * 60)
    print("Testing Code Analyzer with RAG")
    print("=" * 60)
    
    github_client = GitHubClient()
    code_analyzer = CodeAnalyzer()
    
    # Test repository
    owner = "Exowz"
    repo = "shiatsu-guyane"
    
    # 1. Fetch basic repo info
    print("\n1️⃣ Fetching repository metadata...")
    repo_summary = github_client.get_project_summary(owner, repo)
    
    if not repo_summary:
        print("❌ Failed to fetch repository")
        return
    
    # 2. Fetch and analyze code files
    print("\n2️⃣ Fetching repository files...")
    files = code_analyzer.fetch_repo_files(owner, repo)
    
    if not files:
        print("❌ No files found")
        return
    
    # Show file breakdown
    file_types = {}
    for file in files:
        ext = Path(file['path']).suffix or 'no extension'
        file_types[ext] = file_types.get(ext, 0) + 1
    
    print(f"\n📊 File breakdown:")
    for ext, count in sorted(file_types.items(), key=lambda x: x[1], reverse=True):
        print(f"   {ext}: {count} files")
    
    # 3. Create vector store
    print("\n3️⃣ Creating vector embeddings for RAG...")
    vector_store = code_analyzer.create_vector_store(files, repo)
    
    # 4. Analyze with RAG
    print("\n4️⃣ Performing RAG analysis...")
    rag_analysis = code_analyzer.analyze_with_rag(vector_store)
    
    # Save results
    print("\n5️⃣ Saving analysis results...")
    output_dir = Path('test-output')
    output_dir.mkdir(exist_ok=True)
    
    # Save RAG analysis
    with open(output_dir / f'{repo}_rag_analysis.txt', 'w', encoding='utf-8') as f:
        f.write(f"RAG Analysis for {owner}/{repo}\n")
        f.write("=" * 60 + "\n\n")
        for key, analysis in rag_analysis.items():
            f.write(f"\n## {key.upper()}\n\n")
            f.write(analysis[:1000] + "...\n\n")  # Preview
    
    print(f"✅ Saved RAG analysis to test-output/{repo}_rag_analysis.txt")
    
    # Cleanup
    vector_store.delete_collection()
    
    print("\n" + "=" * 60)
    print("✅ Code Analyzer Test Complete!")
    print("=" * 60)
    print(f"\nAnalyzed {len(files)} files from {owner}/{repo}")
    print(f"Check test-output/{repo}_rag_analysis.txt for results")


if __name__ == '__main__':
    test_code_analyzer()