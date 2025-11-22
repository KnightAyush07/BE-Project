#!/usr/bin/env python3
"""
Setup script to download and install all required ML models and libraries.
This ensures spaCy, BERT, and Sentence-BERT models are properly installed.
"""

import subprocess
import sys
import os

def run_command(command, description):
    """Run a command and handle errors."""
    print(f"\n{'='*60}")
    print(f"📦 {description}")
    print(f"{'='*60}")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} - SUCCESS")
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} - FAILED")
        print(f"Error: {e.stderr}")
        return False

def check_python_package(package_name):
    """Check if a Python package is installed."""
    try:
        __import__(package_name)
        return True
    except ImportError:
        return False

def main():
    print("\n" + "="*60)
    print("🚀 AI Hiring Framework - Model Setup Script")
    print("="*60)
    print("\nThis script will download and install all required ML models:")
    print("  1. spaCy English model (en_core_web_sm)")
    print("  2. BERT NER model (dslim/bert-base-NER)")
    print("  3. Sentence-BERT model (all-MiniLM-L6-v2)")
    print("\n" + "="*60)
    
    # Step 1: Install Python packages from requirements.txt
    print("\n📋 Step 1: Installing Python packages from requirements.txt...")
    if os.path.exists("requirements.txt"):
        success = run_command(
            f"{sys.executable} -m pip install -r requirements.txt",
            "Installing packages from requirements.txt"
        )
        if not success:
            print("⚠️  Warning: Some packages may not have installed correctly")
    else:
        print("⚠️  Warning: requirements.txt not found")
    
    # Step 2: Download spaCy models (try medium first, fallback to small)
    print("\n📋 Step 2: Downloading spaCy English models...")
    if not check_python_package("spacy"):
        print("❌ spaCy is not installed. Please install it first:")
        print("   pip install spacy")
        return False
    
    # Try to download medium model first (better accuracy)
    print("Attempting to download spaCy medium model (better accuracy)...")
    success_md = run_command(
        f"{sys.executable} -m spacy download en_core_web_md",
        "Downloading spaCy model: en_core_web_md"
    )
    
    # Fallback to small model
    if not success_md:
        print("Falling back to small model...")
        success = run_command(
            f"{sys.executable} -m spacy download en_core_web_sm",
            "Downloading spaCy model: en_core_web_sm"
        )
        if not success:
            print("⚠️  Warning: spaCy model download failed. You may need to install it manually:")
            print("   python -m spacy download en_core_web_sm")
    
    # Step 3: Verify transformers is installed (for BERT)
    print("\n📋 Step 3: Verifying BERT/Transformers installation...")
    if not check_python_package("transformers"):
        print("❌ transformers is not installed. Installing...")
        run_command(
            f"{sys.executable} -m pip install transformers torch",
            "Installing transformers and torch"
        )
    else:
        print("✅ transformers is already installed")
    
    # Step 4: Pre-download BERT NER model (try better model first)
    print("\n📋 Step 4: Pre-downloading BERT NER model...")
    try:
        from transformers import pipeline
        print("Attempting to download better BERT NER model...")
        print("(This may take a few minutes on first run)...")
        try:
            # Try better model first
            ner_pipeline = pipeline(
                "ner",
                model="dbmdz/bert-large-cased-finetuned-conll03-english",
                aggregation_strategy="simple",
                device=-1
            )
            print("✅ BERT NER model (dbmdz/bert-large-cased) downloaded successfully")
        except Exception as e1:
            print(f"Falling back to base model: {e1}")
            ner_pipeline = pipeline(
                "ner",
                model="dslim/bert-base-NER",
                aggregation_strategy="simple"
            )
            print("✅ BERT NER model (dslim/bert-base-NER) downloaded successfully")
    except Exception as e:
        print(f"⚠️  Warning: BERT NER model download failed: {e}")
        print("   The model will be downloaded automatically on first use")
    
    # Step 5: Verify sentence-transformers is installed
    print("\n📋 Step 5: Verifying Sentence-BERT installation...")
    if not check_python_package("sentence_transformers"):
        print("❌ sentence-transformers is not installed. Installing...")
        run_command(
            f"{sys.executable} -m pip install sentence-transformers",
            "Installing sentence-transformers"
        )
    else:
        print("✅ sentence-transformers is already installed")
    
    # Step 6: Pre-download Sentence-BERT model (try better model first)
    print("\n📋 Step 6: Pre-downloading Sentence-BERT model...")
    try:
        from sentence_transformers import SentenceTransformer
        print("Attempting to download better Sentence-BERT model...")
        print("(This may take a few minutes on first run)...")
        try:
            # Try better model first (more accurate)
            model = SentenceTransformer('all-mpnet-base-v2')
            print("✅ Sentence-BERT model (all-mpnet-base-v2) downloaded successfully - High accuracy")
        except Exception as e1:
            print(f"Falling back to multilingual model: {e1}")
            try:
                model = SentenceTransformer('paraphrase-multilingual-mpnet-base-v2')
                print("✅ Sentence-BERT model (paraphrase-multilingual-mpnet-base-v2) downloaded")
            except Exception as e2:
                print(f"Falling back to fast model: {e2}")
                model = SentenceTransformer('all-MiniLM-L6-v2')
                print("✅ Sentence-BERT model (all-MiniLM-L6-v2) downloaded - Fast")
    except Exception as e:
        print(f"⚠️  Warning: Sentence-BERT model download failed: {e}")
        print("   The model will be downloaded automatically on first use")
    
    # Final verification
    print("\n" + "="*60)
    print("🔍 Final Verification")
    print("="*60)
    
    checks = {
        "spacy": check_python_package("spacy"),
        "transformers": check_python_package("transformers"),
        "sentence_transformers": check_python_package("sentence_transformers"),
        "sklearn": check_python_package("sklearn"),
        "numpy": check_python_package("numpy"),
        "PyPDF2": check_python_package("PyPDF2"),
    }
    
    all_good = True
    for package, installed in checks.items():
        status = "✅" if installed else "❌"
        print(f"{status} {package}")
        if not installed:
            all_good = False
    
    # Check spaCy model (try medium first, then small)
    try:
        import spacy
        try:
            nlp = spacy.load("en_core_web_md")
            print("✅ spaCy model (en_core_web_md) - loaded successfully")
        except OSError:
            nlp = spacy.load("en_core_web_sm")
            print("✅ spaCy model (en_core_web_sm) - loaded successfully")
    except OSError:
        print("❌ spaCy model - not found")
        all_good = False
    
    print("\n" + "="*60)
    if all_good:
        print("✅ All required libraries and models are installed!")
        print("🚀 You can now run the backend server with: python main.py")
    else:
        print("⚠️  Some components are missing. Please install them manually.")
    print("="*60 + "\n")
    
    return all_good

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

