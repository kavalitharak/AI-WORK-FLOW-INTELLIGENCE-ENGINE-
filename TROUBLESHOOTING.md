# 🔧 Troubleshooting Guide - FeatureFlow AI

## ✅ FIXED: API Key Loading Issue

### Problem
Error: "NVIDIA API key not set. Go to Settings → API Keys..."

### Root Cause
The app wasn't loading the `.env` file at startup.

### Solution Applied
1. Added `from dotenv import load_dotenv` to `app.py`
2. Added `load_dotenv()` call at app startup
3. Added same to `utils/llm_client.py` as fallback
4. Improved key parsing to strip quotes and whitespace

### Verification
Run this command to verify your API keys are loaded:
```bash
python test_api_keys.py
```

Expected output:
```
[OK] NVIDIA_API_KEY loaded
  Length: 70 characters
  Starts with: nvapi-...
  
[OK] HUGGINGFACE_API_KEY loaded
  Length: 37 characters
  Starts with: hf_...
```

---

## 🚀 How to Run the App (Step by Step)

### Step 1: Verify Setup
```bash
python test_setup.py
```
All tests should pass.

### Step 2: Verify API Keys
```bash
python test_api_keys.py
```
Both keys should be loaded.

### Step 3: Start the App
```bash
streamlit run app.py
```

### Step 4: Open Browser
The app will automatically open at: http://localhost:8501

If it doesn't open automatically, manually navigate to that URL.

---

## 🐛 Common Issues & Solutions

### Issue 1: "NVIDIA API key not set"

**Symptoms:**
- Error when uploading files
- Error when analyzing features

**Solutions:**

1. **Check .env file exists:**
   ```bash
   dir .env
   ```
   If not found, copy from example:
   ```bash
   copy .env.example .env
   ```

2. **Check .env format (NO QUOTES):**
   ```env
   # WRONG (with quotes)
   NVIDIA_API_KEY="nvapi-..."
   
   # CORRECT (no quotes)
   NVIDIA_API_KEY=nvapi-...
   ```

3. **Verify keys are loaded:**
   ```bash
   python test_api_keys.py
   ```

4. **Restart the app:**
   - Stop: Press Ctrl+C
   - Start: `streamlit run app.py`

---

### Issue 2: Module Not Found

**Symptoms:**
- ImportError: No module named 'xyz'

**Solution:**
```bash
pip install -r requirements.txt
```

Or install specific missing package:
```bash
pip install pypdf python-docx pyvis networkx streamlit-lottie
```

---

### Issue 3: Port Already in Use

**Symptoms:**
- Error: "Address already in use"

**Solution:**
Run on different port:
```bash
streamlit run app.py --server.port 8502
```

Then open: http://localhost:8502

---

### Issue 4: Slow Analysis

**Symptoms:**
- Analysis takes too long
- Timeout errors

**Solutions:**

1. **Reduce context size:**
   Edit `.env`:
   ```env
   MAX_CONTEXT_TOKENS=3000
   ```

2. **Upload fewer files initially:**
   - Start with core files only
   - Add more files later

3. **Use lighter model:**
   Edit `.env`:
   ```env
   PRIMARY_MODEL=meta/llama-3.2-3b-instruct
   ```

---

### Issue 5: No Features Detected

**Symptoms:**
- "Found 0 feature areas"
- Empty feature index

**Solutions:**

1. **Add project description:**
   - Fill in the "Project Description" field
   - Describe your tech stack

2. **Upload more files:**
   - Include README.md
   - Include main source files
   - Include configuration files

3. **Check file formats:**
   - Supported: .py, .js, .ts, .md, .txt, .pdf, .docx, .json, .yaml, .env

---

### Issue 6: API Rate Limit

**Symptoms:**
- Error: "Rate limit exceeded"
- 429 status code

**Solutions:**

1. **Wait a few minutes**
   - Free tier has rate limits
   - Try again after 5-10 minutes

2. **Use HuggingFace for indexing:**
   - Make sure HUGGINGFACE_API_KEY is set
   - System will use HF for light tasks

3. **Reduce frequency:**
   - Don't analyze too many features at once
   - Wait between analyses

---

### Issue 7: Invalid API Key

**Symptoms:**
- Error: "Invalid API key"
- 401 Unauthorized

**Solutions:**

1. **Verify key at provider:**
   - NVIDIA: https://build.nvidia.com
   - HuggingFace: https://huggingface.co/settings/tokens

2. **Check for typos:**
   - Run: `python test_api_keys.py`
   - Verify the key starts correctly

3. **Regenerate key:**
   - Go to provider website
   - Create new API key
   - Update .env file

---

### Issue 8: Lottie Animations Not Showing

**Symptoms:**
- No animations on upload page
- Blank spaces where animations should be

**Solutions:**

1. **Check internet connection:**
   - Lottie files load from CDN
   - Need active internet

2. **Install streamlit-lottie:**
   ```bash
   pip install streamlit-lottie
   ```

3. **Restart app:**
   ```bash
   streamlit run app.py
   ```

---

### Issue 9: Flow Map Not Rendering

**Symptoms:**
- Blank flow map page
- JavaScript errors

**Solutions:**

1. **Check browser console:**
   - Press F12
   - Look for errors

2. **Try different browser:**
   - Chrome (recommended)
   - Firefox
   - Edge

3. **Clear browser cache:**
   - Ctrl+Shift+Delete
   - Clear cache and reload

---

### Issue 10: File Upload Fails

**Symptoms:**
- Can't upload files
- Upload button doesn't work

**Solutions:**

1. **Check file size:**
   - Streamlit has 200MB default limit
   - Split large files

2. **Check file format:**
   - See supported formats in QUICK_REFERENCE.md
   - Try uploading one file at a time

3. **Restart app:**
   ```bash
   streamlit run app.py
   ```

---

## 🔍 Diagnostic Commands

### Check Everything
```bash
python test_setup.py
```

### Check API Keys Only
```bash
python test_api_keys.py
```

### Check Python Version
```bash
python --version
```
Need: Python 3.8 or higher

### Check Installed Packages
```bash
pip list | findstr streamlit
pip list | findstr pypdf
pip list | findstr pyvis
```

### Check .env File
```bash
type .env
```

---

## 📞 Still Having Issues?

### 1. Run Full Diagnostic
```bash
python test_setup.py
python test_api_keys.py
```

### 2. Check Documentation
- **[QUICK_REFERENCE.md](QUICK_REFERENCE.md)** - Quick fixes
- **[DOCUMENTATION.md](DOCUMENTATION.md)** - Detailed info
- **[INDEX.md](INDEX.md)** - Find specific topics

### 3. Verify Environment
```bash
# Check Python version
python --version

# Check pip version
pip --version

# Check if .env exists
dir .env

# Check if all files are in place
dir pages
dir utils
```

### 4. Clean Reinstall
```bash
# Remove old packages
pip uninstall streamlit streamlit-lottie pypdf python-docx pyvis networkx -y

# Reinstall everything
pip install -r requirements.txt

# Verify
python test_setup.py
```

---

## ✅ Success Checklist

Before running the app, verify:

- [ ] Python 3.8+ installed
- [ ] All packages installed (`pip install -r requirements.txt`)
- [ ] `.env` file exists
- [ ] API keys in `.env` (no quotes)
- [ ] `python test_setup.py` passes all tests
- [ ] `python test_api_keys.py` shows keys loaded
- [ ] Directory structure correct (pages/, utils/)

If all checked, run:
```bash
streamlit run app.py
```

---

## 🎉 Everything Working?

Great! Now you can:
1. Upload your project files
2. Analyze features
3. View flow maps
4. Export workflows

Enjoy using FeatureFlow AI! 🚀
