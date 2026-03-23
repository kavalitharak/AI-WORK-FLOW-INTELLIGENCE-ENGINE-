# 🧭 FeatureFlow AI

> **Upload your entire project. Describe a feature. Get a complete, conflict-free implementation workflow with visual flow map.**

---

## What It Does

FeatureFlow AI is designed for development teams where developers receive feature assignments but don't fully understand the project's architecture or how their feature fits in without breaking others.

**You upload:**
- All source files (`.py`, `.js`, `.ts`, `.jsx`, `.tsx`, etc.)
- Configuration files (`.env`, `.yaml`, `.json`, `.toml`)
- Documentation (`.md`, `.txt`, `.pdf`, `.docx`)
- Database schemas, API specs — everything

**You get:**
- ✅ Complete step-by-step workflow for any feature
- 📍 Exact UI placement recommendation ("put it in Dashboard > Settings Tab")  
- 🛡️ Conflict detection ("this feature will clash with Auth if you do X — here's how to fix it")
- 🔌 API endpoint design
- 🗄️ Database schema suggestions
- 🗺️ Visual interactive flow map
- 📚 Feature library with history

---

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Set up API keys

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Edit `.env`:

```env
NVIDIA_API_KEY=nvapi-your-key-here    # Get free at build.nvidia.com
HUGGINGFACE_API_KEY=hf_your-key-here  # Get free at huggingface.co
```

**Getting API Keys:**
- **NVIDIA:** Visit [build.nvidia.com](https://build.nvidia.com) → Sign up → API Keys → Create key
- **HuggingFace:** Visit [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens) → New Token

### 3. Run the app

```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501)

---

## Usage Flow

```
1. Upload Project     →  Drop all your project files
                         AI indexes every file and extracts feature areas

2. Analyze Feature    →  Enter feature name + sub-features
                         AI generates full conflict-free workflow

3. View Flow Map      →  See interactive visual graph of all features
                         Nodes = features, edges = dependencies/conflicts

4. Feature Library    →  Search, export, re-open any previous analysis
```

---

## Architecture

```
app.py                          # Main Streamlit entry + CSS
├── pages/
│   ├── upload_page.py          # File upload + project indexing
│   ├── analyze_page.py         # Feature analysis + result display
│   ├── flowmap_page.py         # Interactive visual flow map (Vis.js)
│   ├── library_page.py         # History + search + export
│   └── settings_page.py        # API keys + model config
└── utils/
    ├── llm_client.py           # NVIDIA + HuggingFace API calls
    ├── prompts.py              # All LLM prompt templates
    ├── file_processor.py       # Read .py/.md/.pdf/.docx/etc
    └── flow_builder.py         # Convert results to graph data
```

---

## LLM Strategy

| Task | Model | Why |
|------|-------|-----|
| Project indexing | HuggingFace (light) | Fast, cheap, good enough |
| Feature workflow analysis | NVIDIA (heavy) | Needs deep reasoning |
| Conflict detection | NVIDIA (heavy) | Critical accuracy needed |
| Quick metadata | HuggingFace (light) | No need for NVIDIA |

NVIDIA is only called when heavy reasoning is needed — saving costs and quota.

---

## Supported Models (NVIDIA)

- `meta/llama-3.3-70b-instruct` ← Default, best balance
- `meta/llama-3.1-405b-instruct` ← Most powerful
- `nvidia/llama-3.1-nemotron-70b-instruct` ← NVIDIA optimized
- `mistralai/mixtral-8x22b-instruct-v0.1`
- `google/gemma-2-27b-it`

## Supported Models (HuggingFace)

- `mistralai/Mistral-7B-Instruct-v0.3` ← Default
- `microsoft/phi-3-mini-128k-instruct`
- `Qwen/Qwen2.5-7B-Instruct`
- `google/gemma-2-2b-it`

---

## Tips

- Upload **everything** — even `.env` files (they help the AI understand your stack)
- Use the **Project Description** field to help the AI understand high-level context
- For large projects, set **Max Context Tokens** to 8000+ in Settings
- The **Flow Map** is most useful after analyzing 3+ features (shows relationships)
- Export reports as JSON to share workflows with your team

---

## Example Use Case

> Your team is building an e-commerce platform. A developer is assigned "Wishlist Feature" with sub-features: Add to Wishlist, Remove from Wishlist, Share Wishlist, Wishlist Notifications.

1. Upload: `models/user.py`, `models/product.py`, `routes/cart.py`, `routes/auth.py`, `frontend/dashboard.jsx`, `README.md`
2. Enter feature: "Wishlist" with sub-features listed above
3. Get: 12-step workflow, "Place in User Dashboard → My Account section", conflict warning about Cart model (resolved), 4 API endpoints, `wishlists` DB table, no test conflicts
4. See it on the Flow Map next to Cart, Auth, Orders
