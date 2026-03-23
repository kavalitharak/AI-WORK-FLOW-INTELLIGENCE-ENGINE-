# Quick Setup Guide

## Prerequisites
- Python 3.8 or higher
- Internet connection (for API calls)

## Installation Steps

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure API Keys

Copy `.env.example` to `.env`:
```bash
copy .env.example .env
```

Edit `.env` and add your API keys:
- **NVIDIA API Key**: Get free at https://build.nvidia.com
- **HuggingFace API Key**: Get free at https://huggingface.co/settings/tokens

### 3. Run the Application

**Option A: Using the startup script (Windows)**
```bash
start.bat
```

**Option B: Manual start**
```bash
streamlit run app.py
```

The app will open at http://localhost:8501

## Usage Workflow

1. **Upload Project** → Upload all your project files (.py, .js, .env, .md, etc.)
2. **Analyze Feature** → Enter feature name and sub-features
3. **View Results** → Get complete workflow with UI placement, API design, DB schema
4. **Flow Map** → See visual map of all features and their relationships
5. **Library** → Access history of all analyzed features

## Key Features

✅ **Smart LLM Usage**
- NVIDIA API: Only for heavy analysis (workflow generation, conflict detection)
- HuggingFace API: For light tasks (indexing, quick summaries)

✅ **Conflict-Free Workflows**
- Analyzes existing features to prevent conflicts
- Suggests exact UI placement
- Provides resolution strategies for any conflicts

✅ **Complete Analysis**
- Step-by-step workflow
- API endpoint design
- Database schema suggestions
- Test strategy
- UI/UX placement recommendations

## Troubleshooting

**Issue: API Key Error**
- Make sure you've added your keys to `.env` file
- Check that keys are valid at the provider's website

**Issue: Module Not Found**
- Run: `pip install -r requirements.txt`

**Issue: Port Already in Use**
- Run: `streamlit run app.py --server.port 8502`

## Support

For issues or questions, check the README.md file.
