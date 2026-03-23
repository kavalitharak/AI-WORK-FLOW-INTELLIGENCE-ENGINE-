"""
LLM Client
Handles all AI calls:
- NVIDIA NIM API for heavy analysis (workflow generation, conflict detection)
- HuggingFace Inference API for light tasks (indexing, quick summaries)

Key principle: Use NVIDIA only when needed (heavy/complex tasks).
Use HuggingFace for lighter indexing tasks.
"""

import json
import os
import re
import requests
import streamlit as st
from dotenv import load_dotenv
from utils.file_processor import truncate_context
from utils.prompts import (
    INDEX_PROJECT_PROMPT,
    ANALYZE_FEATURE_PROMPT,
    build_analyze_prompt,
    build_index_prompt,
)

# Ensure .env is loaded
load_dotenv()


# ── API Helpers ────────────────────────────────────────────────────────────────

def _get_nvidia_key() -> str:
    # Try session state first
    key = st.session_state.get("nvidia_api_key")
    
    # If not in session, try environment
    if not key:
        key = os.getenv("NVIDIA_API_KEY", "")
    
    # Strip any whitespace or quotes
    if key:
        key = key.strip().strip('"').strip("'")
    
    if not key:
        raise ValueError(
            "NVIDIA API key not set. Go to Settings → API Keys and enter your NVIDIA key. "
            "Get one free at https://build.nvidia.com"
        )
    return key


def _get_hf_key() -> str:
    # Try session state first
    key = st.session_state.get("hf_api_key")
    
    # If not in session, try environment
    if not key:
        key = os.getenv("HUGGINGFACE_API_KEY", "")
    
    # Strip any whitespace or quotes
    if key:
        key = key.strip().strip('"').strip("'")
    
    return key  # Optional — HF has some free endpoints without key


def _call_nvidia(prompt: str, system: str = "", model: str = None, max_tokens: int = 3000) -> str:
    """Call NVIDIA NIM API (OpenAI-compatible)."""
    api_key = _get_nvidia_key()
    model = model or st.session_state.get("primary_model", "meta/llama-3.3-70b-instruct")

    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": model,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": 0.2,
        "top_p": 0.9,
        "stream": False,
    }

    resp = requests.post(
        "https://integrate.api.nvidia.com/v1/chat/completions",
        headers=headers,
        json=payload,
        timeout=120,
    )
    resp.raise_for_status()
    data = resp.json()
    return data["choices"][0]["message"]["content"]


def _call_huggingface(prompt: str, model: str = None, max_tokens: int = 1500) -> str:
    """Call HuggingFace Inference API."""
    hf_key = _get_hf_key()
    model = model or st.session_state.get("light_model", "mistralai/Mistral-7B-Instruct-v0.3")

    headers = {"Content-Type": "application/json"}
    if hf_key:
        headers["Authorization"] = f"Bearer {hf_key}"

    payload = {
        "inputs": prompt,
        "parameters": {
            "max_new_tokens": max_tokens,
            "temperature": 0.2,
            "return_full_text": False,
        },
    }

    # HuggingFace Inference API endpoint
    url = f"https://api-inference.huggingface.co/models/{model}"

    resp = requests.post(url, headers=headers, json=payload, timeout=90)
    resp.raise_for_status()
    data = resp.json()

    if isinstance(data, list) and data:
        return data[0].get("generated_text", "")
    elif isinstance(data, dict):
        return data.get("generated_text", str(data))
    return str(data)


def _safe_parse_json(text: str) -> dict:
    """Safely parse JSON from LLM response, handling markdown fences."""
    # Remove markdown code fences
    text = re.sub(r"```(?:json)?\s*", "", text)
    text = re.sub(r"```\s*$", "", text, flags=re.MULTILINE)
    text = text.strip()

    # Find JSON object
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1:
        try:
            return json.loads(text[start:end+1])
        except json.JSONDecodeError:
            pass

    # Try to find JSON array
    start = text.find("[")
    end = text.rfind("]")
    if start != -1 and end != -1:
        try:
            return {"items": json.loads(text[start:end+1])}
        except json.JSONDecodeError:
            pass

    # Return as plain text wrapped in dict
    return {"raw_response": text, "error": "Could not parse JSON"}


# ── Core Functions ─────────────────────────────────────────────────────────────

def index_project_context(context: str) -> dict:
    """
    Light task: Index all features from project context.
    Uses HuggingFace first; falls back to NVIDIA if HF key is missing.
    """
    max_ctx = st.session_state.get("max_context_tokens", 5000)
    truncated = truncate_context(context, max_tokens=max_ctx)

    prompt = build_index_prompt(truncated)

    try:
        # Try HuggingFace first (light model, no NVIDIA cost)
        hf_key = _get_hf_key()
        if hf_key:
            raw = _call_huggingface(prompt, max_tokens=2000)
        else:
            # Fallback to NVIDIA for indexing (use lighter model if available)
            raw = _call_nvidia(
                prompt,
                system="You are a code analysis expert. Always respond with valid JSON only.",
                max_tokens=2000,
            )
    except Exception:
        # Final fallback
        raw = _call_nvidia(
            prompt,
            system="You are a code analysis expert. Always respond with valid JSON only.",
            max_tokens=2000,
        )

    parsed = _safe_parse_json(raw)

    # Normalize: expect {"features": {...}} or direct dict
    if "features" in parsed:
        return parsed["features"]
    elif "raw_response" in parsed:
        # LLM didn't return JSON — extract what we can
        return _fallback_feature_extract(parsed["raw_response"])
    return parsed


def analyze_feature_flow(
    feature_name: str,
    feature_description: str,
    sub_features: list,
    project_context: str,
    features_index: dict,
    options: dict,
) -> dict:
    """
    Heavy task: Full feature workflow analysis.
    Uses NVIDIA API (powerful model) for comprehensive analysis.
    """
    max_ctx = st.session_state.get("max_context_tokens", 6000)
    truncated_ctx = truncate_context(project_context, max_tokens=max_ctx)

    prompt = build_analyze_prompt(
        feature_name=feature_name,
        feature_description=feature_description,
        sub_features=sub_features,
        project_context=truncated_ctx,
        features_index=features_index,
        options=options,
    )

    system = """You are a senior software architect and feature workflow expert.
Your job is to analyze software features and generate comprehensive, conflict-free implementation workflows.
You have deep knowledge of software architecture, API design, database design, and UI/UX placement.
You MUST read the entire project codebase provided and ground every step in actual files and patterns found.
Always respond with valid JSON only — no markdown, no prose outside JSON."""

    # Scale token budget with analysis depth
    depth_tokens = {
        "Quick": 3000,
        "Standard": 5000,
        "Deep": 7000,
        "Comprehensive": 9000,
    }
    max_tok = depth_tokens.get(options.get("depth", "Standard"), 5000)

    # Heavy task → always use NVIDIA
    raw = _call_nvidia(prompt, system=system, max_tokens=max_tok)
    parsed = _safe_parse_json(raw)

    if "raw_response" in parsed or "error" in parsed:
        # Fallback: convert raw text to structured result
        return _fallback_analyze_result(parsed.get("raw_response", raw), feature_name, sub_features)

    return _normalize_analyze_result(parsed, feature_name, sub_features)


def _normalize_analyze_result(data: dict, feature_name: str, sub_features: list) -> dict:
    """Ensure the result has all expected keys, including new codebase_analysis fields."""
    defaults = {
        "codebase_analysis": {},
        "workflow_steps": [],
        "dependency_graph": {"nodes": [], "edges": []},
        "where_to_implement": {"summary": "", "layers": [], "do_not_touch": []},
        "sub_feature_flows": {},
        "ui_placement": {},
        "api_design": {},
        "db_design": {},
        "conflict_analysis": {"safe_to_implement": True, "conflicts": [], "compatible_features": []},
        "test_strategy": {},
        "implementation_order": [],
        "full_summary": "",
    }
    for key, val in defaults.items():
        if key not in data:
            data[key] = val
    for step in data.get("workflow_steps", []):
        step.setdefault("file_path", "")
        step.setdefault("action", "")
        step.setdefault("estimated_effort", "medium")
        step.setdefault("depends_on", [])
        step.setdefault("dependency_reason", "")
        step.setdefault("layer", "backend")
    return data


def _fallback_analyze_result(raw_text: str, feature_name: str, sub_features: list) -> dict:
    """When JSON parsing fails, wrap the raw text in a structured result."""
    # Split by lines and create basic workflow steps
    lines = [l.strip() for l in raw_text.split("\n") if l.strip() and len(l.strip()) > 10]
    steps = []
    for i, line in enumerate(lines[:10]):
        steps.append({
            "type": "action",
            "title": f"Step {i+1}",
            "description": line,
            "code_hint": "",
        })

    return {
        "workflow_steps": steps,
        "sub_feature_flows": {sf: {"steps": [{"title": sf, "description": "See full report"}]} for sf in sub_features},
        "ui_placement": {"primary_location": "See full report", "reasoning": raw_text[:200]},
        "api_design": {},
        "db_design": {},
        "conflict_analysis": {"safe_to_implement": True, "conflicts": [], "compatible_features": []},
        "test_strategy": {},
        "full_summary": raw_text,
    }


def _fallback_feature_extract(raw_text: str) -> dict:
    """Extract feature names from raw text when JSON parsing fails."""
    features = {}
    lines = raw_text.split("\n")
    current_feature = None
    for line in lines:
        line = line.strip()
        if line.startswith("-") or line.startswith("*") or line.startswith("•"):
            name = line.lstrip("-*• ").strip()
            if name and len(name) < 60:
                features[name] = {"description": "", "sub_features": [], "files": []}
                current_feature = name
        elif current_feature and line and not line.startswith("#"):
            if not features[current_feature]["description"]:
                features[current_feature]["description"] = line[:100]
    return features if features else {"Unknown": {"description": raw_text[:200], "sub_features": [], "files": []}}


# ── LLMClient Class for Chat Integration ──────────────────────────────────────

class LLMClient:
    """Wrapper class for LLM API calls."""
    
    def __init__(self):
        pass
    
    def generate_text(self, prompt: str, model: str = "nvidia", max_tokens: int = 500) -> str:
        """Generate text response from LLM."""
        try:
            if model == "nvidia":
                return _call_nvidia(prompt, max_tokens=max_tokens)
            else:
                return _call_huggingface(prompt, max_tokens=max_tokens)
        except Exception as e:
            return f"Error generating response: {str(e)}"
