# 🚀 FeatureFlow AI - Quick Reference Card

## ⚡ Quick Start (3 Steps)

```bash
# 1. Install
pip install -r requirements.txt

# 2. Configure (add your API keys)
copy .env.example .env

# 3. Run
streamlit run app.py
```

## 🔑 Get API Keys

| Provider | URL | Purpose |
|----------|-----|---------|
| NVIDIA | https://build.nvidia.com | Heavy analysis (required) |
| HuggingFace | https://huggingface.co/settings/tokens | Light indexing (optional) |

## 📁 Supported File Types

`.py` `.js` `.ts` `.jsx` `.tsx` `.md` `.txt` `.pdf` `.docx` `.json` `.yaml` `.yml` `.env` `.sql` `.html` `.css` `.toml` `.xml` `.csv`

## 🎯 Usage Flow

```
Upload → Index → Analyze → View Map → Export
```

## 📊 What You Get

| Output | Description |
|--------|-------------|
| Workflow | Step-by-step implementation guide |
| UI Placement | Exact dashboard location |
| API Design | Endpoint specifications |
| DB Schema | Table definitions |
| Conflicts | Detection + resolution |
| Tests | Unit/integration/E2E cases |
| Flow Map | Visual feature relationships |

## 🤖 LLM Usage

| Task | Model | Why |
|------|-------|-----|
| Indexing | HuggingFace | Fast, cheap |
| Workflow | NVIDIA | Deep reasoning |
| Conflicts | NVIDIA | Critical accuracy |

## 🎨 Pages

| Page | Purpose |
|------|---------|
| Upload | Upload all project files |
| Analyze | Generate feature workflow |
| Flow Map | Visual feature relationships |
| Library | History & search |
| Settings | API keys & config |

## 🔧 Configuration (.env)

```env
NVIDIA_API_KEY=nvapi-...
HUGGINGFACE_API_KEY=hf_...
PRIMARY_MODEL=meta/llama-3.3-70b-instruct
LIGHT_MODEL=mistralai/Mistral-7B-Instruct-v0.3
MAX_CONTEXT_TOKENS=6000
```

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| API Key Error | Check .env file, verify keys |
| Module Not Found | Run `pip install -r requirements.txt` |
| Port in Use | Run with `--server.port 8502` |
| Slow Analysis | Reduce MAX_CONTEXT_TOKENS |

## 📚 Documentation Files

| File | Content |
|------|---------|
| README.md | User guide |
| DOCUMENTATION.md | Complete technical docs |
| SETUP.md | Setup instructions |
| DEMO_EXAMPLE.md | Usage example |
| PROJECT_SUMMARY.md | Verification checklist |
| QUICK_REFERENCE.md | This file |

## ⚙️ Commands

```bash
# Run app
streamlit run app.py

# Run on different port
streamlit run app.py --server.port 8502

# Test setup
python test_setup.py

# Install dependencies
pip install -r requirements.txt

# Windows quick start
start.bat
```

## 🎯 Best Practices

1. ✅ Upload ALL files (including .env, docs)
2. ✅ Add project description
3. ✅ Enable conflict checking
4. ✅ List all sub-features
5. ✅ Review flow map after 3+ features
6. ✅ Export reports for team

## 📈 Typical Workflow Time

| Step | Time |
|------|------|
| Upload files | 1-2 min |
| AI indexing | 10-30 sec |
| Feature analysis | 20-60 sec |
| Review results | 5-10 min |
| **Total** | **~10 min** |

## 🎨 UI Features

- ✅ Dark techy theme
- ✅ Lottie animations
- ✅ Interactive flow map
- ✅ Responsive design
- ✅ Export to JSON
- ✅ Search & filter

## 🔒 Security

- API keys in .env (not committed)
- .gitignore configured
- No external data storage
- Local processing only

## 💡 Example

**Input:**
```
Feature: Wishlist System
Sub-features:
- Add to Wishlist
- Remove from Wishlist
- Share Wishlist
```

**Output:**
```
✅ 12-step workflow
📍 User Dashboard → My Account
🔌 4 API endpoints
🗄️ 1 DB table
⚠️ 0 conflicts
🧪 8 test cases
```

## 🆘 Need Help?

1. Check `DOCUMENTATION.md` for details
2. Run `python test_setup.py` to verify
3. Review `DEMO_EXAMPLE.md` for usage
4. Check `SETUP.md` for installation

---

**Print this card and keep it handy! 📌**
