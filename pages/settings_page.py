"""
Settings Page
Configure API keys, models, and preferences.
"""

import streamlit as st
import os


def render():
    st.markdown("## ⚙️ Settings")
    st.markdown(
        "<p style='color:#8b949e'>Configure your LLM backends and preferences. "
        "Settings are stored in session only — add to .env for persistence.</p>",
        unsafe_allow_html=True,
    )

    tab1, tab2, tab3 = st.tabs(["🔑 API Keys", "🤖 Model Config", "⚡ Preferences"])

    with tab1:
        st.markdown("### API Key Configuration")
        st.markdown(
            "<p style='color:#8b949e;font-size:0.85rem'>Keys are stored in session memory only. "
            "For persistence, add them to your <code>.env</code> file.</p>",
            unsafe_allow_html=True,
        )

        # Check .env for existing keys
        env_nvidia = os.getenv("NVIDIA_API_KEY", "")
        env_hf = os.getenv("HUGGINGFACE_API_KEY", "")

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("""
            <div class='flow-card'>
            <h3>🟢 NVIDIA API</h3>
            <p style='color:#8b949e;font-size:0.82rem'>
            Used for heavy analysis tasks — conflict detection, comprehensive workflow generation.
            Free tier available at <b>build.nvidia.com</b>
            </p>
            </div>
            """, unsafe_allow_html=True)

            nvidia_key = st.text_input(
                "NVIDIA API Key",
                value=st.session_state.get("nvidia_api_key", env_nvidia),
                type="password",
                placeholder="nvapi-...",
            )
            if nvidia_key:
                st.session_state["nvidia_api_key"] = nvidia_key
                st.success("✅ NVIDIA key set")

        with col2:
            st.markdown("""
            <div class='flow-card'>
            <h3>🤗 HuggingFace API</h3>
            <p style='color:#8b949e;font-size:0.82rem'>
            Used for feature indexing and quick analysis.
            Free tier available at <b>huggingface.co</b>
            </p>
            </div>
            """, unsafe_allow_html=True)

            hf_key = st.text_input(
                "HuggingFace API Key",
                value=st.session_state.get("hf_api_key", env_hf),
                type="password",
                placeholder="hf_...",
            )
            if hf_key:
                st.session_state["hf_api_key"] = hf_key
                st.success("✅ HuggingFace key set")

        st.markdown("---")
        st.markdown("### .env File Generator")
        st.markdown("<p style='color:#8b949e;font-size:0.82rem'>Copy this into your <code>.env</code> file:</p>", unsafe_allow_html=True)
        nv = st.session_state.get("nvidia_api_key", "your_nvidia_key_here")
        hf = st.session_state.get("hf_api_key", "your_hf_key_here")
        st.code(f"""# FeatureFlow AI - Environment Variables
NVIDIA_API_KEY={nv}
HUGGINGFACE_API_KEY={hf}

# Model Settings
PRIMARY_MODEL=meta/llama-3.3-70b-instruct
LIGHT_MODEL=microsoft/phi-3-mini-128k-instruct
USE_NVIDIA_FOR_HEAVY=true
MAX_CONTEXT_TOKENS=8000
""", language="bash")

    with tab2:
        st.markdown("### 🤖 Model Configuration")

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("""
            <div class='flow-card'>
            <h3>🧠 Primary Model (Heavy Tasks)</h3>
            <p style='color:#8b949e;font-size:0.82rem'>Used for: full workflow generation, conflict analysis, comprehensive reports</p>
            </div>
            """, unsafe_allow_html=True)

            primary_model = st.selectbox(
                "Primary Model",
                [
                    "meta/llama-3.3-70b-instruct (NVIDIA)",
                    "meta/llama-3.1-405b-instruct (NVIDIA)",
                    "google/gemma-2-27b-it (NVIDIA)",
                    "mistralai/mixtral-8x22b-instruct-v0.1 (NVIDIA)",
                    "nvidia/llama-3.1-nemotron-70b-instruct (NVIDIA)",
                ],
            )
            st.session_state["primary_model"] = primary_model.split(" ")[0]

        with col2:
            st.markdown("""
            <div class='flow-card'>
            <h3>⚡ Light Model (Quick Tasks)</h3>
            <p style='color:#8b949e;font-size:0.82rem'>Used for: feature indexing, quick summaries, metadata extraction</p>
            </div>
            """, unsafe_allow_html=True)

            light_model = st.selectbox(
                "Light Model",
                [
                    "microsoft/phi-3-mini-128k-instruct (HuggingFace)",
                    "mistralai/Mistral-7B-Instruct-v0.3 (HuggingFace)",
                    "google/gemma-2-2b-it (HuggingFace)",
                    "Qwen/Qwen2.5-7B-Instruct (HuggingFace)",
                    "meta/llama-3.2-3b-instruct (NVIDIA)",
                ],
            )
            st.session_state["light_model"] = light_model.split(" ")[0]

        st.markdown("### Context Settings")
        max_ctx = st.slider(
            "Max context tokens sent to LLM",
            min_value=1000,
            max_value=16000,
            value=st.session_state.get("max_context_tokens", 6000),
            step=500,
            help="Larger = more accurate but slower and may hit limits",
        )
        st.session_state["max_context_tokens"] = max_ctx

        st.markdown(
            f"<p style='color:#8b949e;font-size:0.82rem'>Estimated cost per analysis: "
            f"~{max_ctx // 1000 * 0.3:.2f} credits (varies by provider)</p>",
            unsafe_allow_html=True,
        )

    with tab3:
        st.markdown("### ⚡ Preferences")

        col1, col2 = st.columns(2)
        with col1:
            st.session_state["default_depth"] = st.select_slider(
                "Default Analysis Depth",
                options=["Quick", "Standard", "Deep", "Comprehensive"],
                value=st.session_state.get("default_depth", "Standard"),
            )
            st.session_state["auto_conflict_check"] = st.checkbox(
                "Auto-check conflicts",
                value=st.session_state.get("auto_conflict_check", True),
            )
            st.session_state["auto_placement"] = st.checkbox(
                "Auto-suggest UI placement",
                value=st.session_state.get("auto_placement", True),
            )

        with col2:
            st.session_state["show_code_hints"] = st.checkbox(
                "Show code hints in workflow",
                value=st.session_state.get("show_code_hints", True),
            )
            st.session_state["include_api_by_default"] = st.checkbox(
                "Include API design by default",
                value=st.session_state.get("include_api_by_default", True),
            )
            st.session_state["include_db_by_default"] = st.checkbox(
                "Include DB schema by default",
                value=st.session_state.get("include_db_by_default", True),
            )

        st.markdown("---")
        if st.button("💾 Save Preferences", use_container_width=True):
            st.success("✅ Preferences saved to session!")
