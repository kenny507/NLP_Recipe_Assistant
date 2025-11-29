"""
Verify that the project is set up correctly.
"""

import os
import sys
from pathlib import Path
import yaml

def check_file_exists(filepath, description):
    """Check if a file exists."""
    if Path(filepath).exists():
        print(f"✅ {description}: {filepath}")
        return True
    else:
        print(f"❌ {description}: {filepath} (NOT FOUND)")
        return False

def check_directory_exists(dirpath, description):
    """Check if a directory exists."""
    if Path(dirpath).exists():
        print(f"✅ {description}: {dirpath}")
        return True
    else:
        print(f"⚠️  {description}: {dirpath} (will be created automatically)")
        return False

def main():
    """Verify project setup."""
    print("="*50)
    print("Recipe Assistant - Setup Verification")
    print("="*50)
    print()
    
    all_good = True
    
    # Check configuration
    print("Configuration Files:")
    print("-" * 50)
    all_good &= check_file_exists("config.yaml", "Config file")
    all_good &= check_file_exists("requirements.txt", "Requirements file")
    
    # Check environment
    print("\nEnvironment:")
    print("-" * 50)
    env_file = Path(".env")
    if env_file.exists():
        print("✅ .env file exists")
        # Check if API key is set
        from dotenv import load_dotenv
        load_dotenv()
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key and api_key != "your_openai_api_key_here":
            print("✅ OPENAI_API_KEY is set")
        else:
            print("⚠️  OPENAI_API_KEY not set or using placeholder")
            all_good = False
    else:
        print("❌ .env file not found (create from .env.example)")
        all_good = False
    
    # Check source code
    print("\nSource Code:")
    print("-" * 50)
    source_files = [
        ("src/data_processing/preprocess.py", "Preprocessing script"),
        ("src/retrieval/bm25_retriever.py", "BM25 retriever"),
        ("src/retrieval/embedding_retriever.py", "Embedding retriever"),
        ("src/retrieval/hybrid_retriever.py", "Hybrid retriever"),
        ("src/rag/pipeline.py", "RAG pipeline"),
        ("src/rag/generator.py", "Response generator"),
        ("src/app/main.py", "CLI application"),
    ]
    
    for filepath, description in source_files:
        all_good &= check_file_exists(filepath, description)
    
    # Check data directories
    print("\nData Directories:")
    print("-" * 50)
    try:
        with open("config.yaml", 'r') as f:
            config = yaml.safe_load(f)
        check_directory_exists(config['data']['raw_dir'], "Raw data directory")
        check_directory_exists(config['data']['processed_dir'], "Processed data directory")
        check_directory_exists(config['data']['index_dir'], "Index directory")
    except Exception as e:
        print(f"⚠️  Could not check data directories: {e}")
    
    # Check Python packages
    print("\nPython Packages:")
    print("-" * 50)
    required_packages = [
        "openai",
        "faiss",
        "rank_bm25",
        "numpy",
        "pandas",
        "yaml",
        "streamlit",
        "dotenv"
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            if package == "yaml":
                __import__("yaml")
            elif package == "dotenv":
                __import__("dotenv")
            elif package == "faiss":
                import faiss
            else:
                __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} (not installed)")
            missing_packages.append(package)
            all_good = False
    
    # Summary
    print("\n" + "="*50)
    if all_good and not missing_packages:
        print("✅ Setup looks good! You can proceed with:")
        print("   1. Download datasets to data/raw/")
        print("   2. Run: python src/data_processing/preprocess.py")
        print("   3. Run: python src/retrieval/build_indices.py")
        print("   4. Test: python src/app/main.py --interactive")
    else:
        print("⚠️  Some issues found:")
        if missing_packages:
            print(f"   - Install missing packages: pip install {' '.join(missing_packages)}")
        if not all_good:
            print("   - Fix the issues above before proceeding")
    print("="*50)

if __name__ == "__main__":
    main()

