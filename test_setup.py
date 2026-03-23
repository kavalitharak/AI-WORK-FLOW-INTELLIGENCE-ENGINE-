"""
Test Script - Verify FeatureFlow AI Setup
Run this to check if everything is configured correctly
"""

import sys
import os

def test_imports():
    """Test if all required packages are installed"""
    print("Testing imports...")
    try:
        import streamlit
        print("[OK] streamlit")
        import streamlit_lottie
        print("[OK] streamlit-lottie")
        import requests
        print("[OK] requests")
        from dotenv import load_dotenv
        print("[OK] python-dotenv")
        import pypdf
        print("[OK] pypdf")
        import docx
        print("[OK] python-docx")
        import pyvis
        print("[OK] pyvis")
        import networkx
        print("[OK] networkx")
        return True
    except ImportError as e:
        print(f"[FAIL] Import error: {e}")
        return False

def test_env_file():
    """Test if .env file exists and has keys"""
    print("\nTesting .env configuration...")
    if not os.path.exists(".env"):
        print("[WARN] .env file not found")
        print("   Copy .env.example to .env and add your API keys")
        return False
    
    from dotenv import load_dotenv
    load_dotenv()
    
    nvidia_key = os.getenv("NVIDIA_API_KEY", "")
    hf_key = os.getenv("HUGGINGFACE_API_KEY", "")
    
    if not nvidia_key or nvidia_key == "nvapi-your-key-here":
        print("[WARN] NVIDIA_API_KEY not set in .env")
    else:
        print("[OK] NVIDIA_API_KEY configured")
    
    if not hf_key or hf_key == "hf_your-key-here":
        print("[WARN] HUGGINGFACE_API_KEY not set in .env")
    else:
        print("[OK] HUGGINGFACE_API_KEY configured")
    
    return True

def test_directory_structure():
    """Test if directory structure is correct"""
    print("\nTesting directory structure...")
    required_dirs = ["pages", "utils"]
    required_files = [
        "app.py",
        "pages/upload_page.py",
        "pages/analyze_page.py",
        "pages/flowmap_page.py",
        "pages/library_page.py",
        "pages/settings_page.py",
        "utils/llm_client.py",
        "utils/prompts.py",
        "utils/file_processor.py",
        "utils/flow_builder.py",
    ]
    
    all_good = True
    for d in required_dirs:
        if os.path.isdir(d):
            print(f"[OK] {d}/")
        else:
            print(f"[FAIL] {d}/ not found")
            all_good = False
    
    for f in required_files:
        if os.path.isfile(f):
            print(f"[OK] {f}")
        else:
            print(f"[FAIL] {f} not found")
            all_good = False
    
    return all_good

def test_module_imports():
    """Test if custom modules can be imported"""
    print("\nTesting custom module imports...")
    try:
        from utils.llm_client import index_project_context, analyze_feature_flow
        print("[OK] utils.llm_client")
        from utils.prompts import build_index_prompt, build_analyze_prompt
        print("[OK] utils.prompts")
        from utils.file_processor import process_uploaded_files
        print("[OK] utils.file_processor")
        from utils.flow_builder import build_flow_graph
        print("[OK] utils.flow_builder")
        return True
    except ImportError as e:
        print(f"[FAIL] Module import error: {e}")
        return False

def main():
    print("=" * 50)
    print("FeatureFlow AI - Setup Verification")
    print("=" * 50)
    print()
    
    results = []
    results.append(("Package Imports", test_imports()))
    results.append(("Directory Structure", test_directory_structure()))
    results.append(("Module Imports", test_module_imports()))
    results.append(("Environment Config", test_env_file()))
    
    print("\n" + "=" * 50)
    print("Summary")
    print("=" * 50)
    
    for name, passed in results:
        status = "[PASS]" if passed else "[FAIL]"
        print(f"{status} - {name}")
    
    all_passed = all(r[1] for r in results)
    
    print("\n" + "=" * 50)
    if all_passed:
        print("SUCCESS! All tests passed! You're ready to run:")
        print("   streamlit run app.py")
    else:
        print("WARNING: Some tests failed. Please fix the issues above.")
        print("   Run: pip install -r requirements.txt")
        print("   And configure your .env file")
    print("=" * 50)

if __name__ == "__main__":
    main()
