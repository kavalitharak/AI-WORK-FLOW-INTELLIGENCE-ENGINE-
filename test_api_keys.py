"""
Quick test to verify API keys are loaded correctly
"""

import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()

print("=" * 60)
print("API Key Test")
print("=" * 60)

# Check NVIDIA key
nvidia_key = os.getenv("NVIDIA_API_KEY", "")
if nvidia_key:
    # Strip quotes and whitespace
    nvidia_key = nvidia_key.strip().strip('"').strip("'")
    print(f"[OK] NVIDIA_API_KEY loaded")
    print(f"  Length: {len(nvidia_key)} characters")
    print(f"  Starts with: {nvidia_key[:10]}...")
    print(f"  Ends with: ...{nvidia_key[-10:]}")
else:
    print("[FAIL] NVIDIA_API_KEY not found")

print()

# Check HuggingFace key
hf_key = os.getenv("HUGGINGFACE_API_KEY", "")
if hf_key:
    # Strip quotes and whitespace
    hf_key = hf_key.strip().strip('"').strip("'")
    print(f"[OK] HUGGINGFACE_API_KEY loaded")
    print(f"  Length: {len(hf_key)} characters")
    print(f"  Starts with: {hf_key[:10]}...")
    print(f"  Ends with: ...{hf_key[-10:]}")
else:
    print("[FAIL] HUGGINGFACE_API_KEY not found")

print()
print("=" * 60)

if nvidia_key and hf_key:
    print("SUCCESS! Both API keys are loaded correctly.")
    print("You can now run: streamlit run app.py")
elif nvidia_key:
    print("NVIDIA key loaded. HuggingFace key missing (optional).")
    print("You can now run: streamlit run app.py")
else:
    print("ERROR: NVIDIA API key is missing!")
    print("Please check your .env file.")

print("=" * 60)
