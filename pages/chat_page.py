"""
AI Chat Assistant Page
Conversational interface for querying project knowledge
"""

import streamlit as st
from utils.project_store import get_full_context, get_stats, get_features_index, get_all_workflows
from utils.llm_client import _call_nvidia
import json


def render():
    st.markdown("## 💬 AI Project Assistant")
    st.markdown(
        "<p style='color:#8b949e'>Ask anything about your project — features, workflows, conflicts, architecture. "
        "The AI answers using your actual uploaded files.</p>",
        unsafe_allow_html=True,
    )

    store_stats = get_stats()
    features = get_features_index()
    workflows = get_all_workflows()

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("📁 Files in Store", store_stats.get("total", 0))
    with col2:
        st.metric("⚡ Features Indexed", len(features))
    with col3:
        st.metric("🔄 Workflows Saved", len(workflows))

    st.markdown("---")

    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    # Display chat history
    for msg in st.session_state.chat_messages:
        role = msg["role"]
        message = msg["message"]
        if role == "user":
            st.markdown(
                f"<div style='background:#161b22;border-left:3px solid #00e5ff;padding:12px;"
                f"margin:8px 0;border-radius:8px;'>"
                f"<div style='color:#00e5ff;font-size:11px;font-weight:600;margin-bottom:4px;'>YOU</div>"
                f"<div style='color:#e6edf3;font-size:13px;'>{message}</div></div>",
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f"<div style='background:#0d1117;border-left:3px solid #a78bfa;padding:12px;"
                f"margin:8px 0;border-radius:8px;'>"
                f"<div style='color:#a78bfa;font-size:11px;font-weight:600;margin-bottom:4px;'>AI ASSISTANT</div>"
                f"<div style='color:#e6edf3;font-size:13px;line-height:1.6;'>{message}</div></div>",
                unsafe_allow_html=True,
            )

    st.markdown("---")

    col1, col2 = st.columns([5, 1])
    with col1:
        user_input = st.text_input(
            "Ask about your project...",
            key="chat_input",
            placeholder="e.g. What features are implemented? How does Auth work? What conflicts exist?",
        )
    with col2:
        send = st.button("Send", use_container_width=True)

    if send and user_input:
        st.session_state.chat_messages.append({"role": "user", "message": user_input})
        with st.spinner("Thinking..."):
            response = _generate_response(user_input)
        st.session_state.chat_messages.append({"role": "assistant", "message": response})
        st.rerun()

    # Quick actions
    st.markdown("### ⚡ Quick Questions")
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("📊 What features exist?", use_container_width=True):
            _quick_ask("List all features found in my project with a brief description of each.")
    with col2:
        if st.button("🔄 Show analyzed workflows", use_container_width=True):
            _quick_ask("What features have been analyzed so far and what are their key workflow steps?")
    with col3:
        if st.button("⚠️ Any conflicts?", use_container_width=True):
            _quick_ask("Are there any conflicts detected between features in my project? Summarize them.")


def _generate_response(user_query: str) -> str:
    """Generate AI response grounded in actual project data."""
    project_ctx = st.session_state.get("project_context", "")
    if not project_ctx:
        store_stats = get_stats()
        if store_stats["available"] and store_stats["total"] > 0:
            project_ctx = get_full_context()

    features = get_features_index()
    workflows = get_all_workflows()

    features_summary = ""
    if features:
        lines = [f"- {name}: {data.get('description', '')[:80]}" for name, data in list(features.items())[:15]]
        features_summary = "INDEXED FEATURES:\n" + "\n".join(lines)

    workflows_summary = ""
    if workflows:
        lines = []
        for w in workflows:
            conflicts = w.get("result", {}).get("conflict_analysis", {}).get("conflicts", [])
            lines.append(f"- {w['feature']} (analyzed {w.get('timestamp','?')}, {len(conflicts)} conflicts)")
        workflows_summary = "ANALYZED WORKFLOWS:\n" + "\n".join(lines)

    # Truncate project context to avoid token overflow
    ctx_snippet = project_ctx[:4000] if project_ctx else "No project files uploaded yet."

    prompt = f"""You are an AI assistant with full knowledge of the user's project.
Answer the question using ONLY the project data provided below. Be specific and reference actual files/features.

{features_summary}

{workflows_summary}

PROJECT FILES (excerpt):
{ctx_snippet}

USER QUESTION: {user_query}

Answer concisely and accurately based on the project data above."""

    try:
        return _call_nvidia(prompt, max_tokens=600)
    except Exception as e:
        return f"Error: {str(e)}. Check your NVIDIA API key in Settings."


def _quick_ask(question: str):
    st.session_state.chat_messages.append({"role": "user", "message": question})
    response = _generate_response(question)
    st.session_state.chat_messages.append({"role": "assistant", "message": response})
    st.rerun()
