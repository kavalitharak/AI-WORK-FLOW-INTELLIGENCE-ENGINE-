"""
Feature Library Page
History of all analyzed features, searchable and exportable.
"""

import streamlit as st
import json
import time


def render():
    st.markdown("## 📚 Feature Library")
    st.markdown(
        "<p style='color:#8b949e'>All analyzed features and their workflows. "
        "Search, filter, and re-open any previous analysis.</p>",
        unsafe_allow_html=True,
    )

    flow_history = st.session_state.get("flow_history", [])
    features_index = st.session_state.get("features_index", {})

    # Search
    search = st.text_input("🔍 Search features...", placeholder="Type a feature or sub-feature name")

    tab1, tab2 = st.tabs(["⚡ Analyzed Flows", "📂 Indexed Features"])

    with tab1:
        if not flow_history:
            st.info("No features analyzed yet. Go to **Analyze Feature** to get started.")
        else:
            filtered = flow_history
            if search:
                filtered = [
                    h for h in flow_history
                    if search.lower() in h["feature"].lower()
                    or any(search.lower() in sf.lower() for sf in h.get("sub_features", []))
                ]

            st.markdown(f"**{len(filtered)} flow(s) found**")

            for i, entry in enumerate(reversed(filtered)):
                fname = entry["feature"]
                subs = entry.get("sub_features", [])
                result = entry.get("result", {})
                timestamp = entry.get("timestamp", "")

                conflict_data = result.get("conflict_analysis", {})
                has_conflicts = bool(conflict_data.get("conflicts"))
                placement = result.get("ui_placement", {}).get("primary_location", "")
                steps_count = len(result.get("workflow_steps", []))

                status_color = "#f85149" if has_conflicts else "#10b981"
                status_text = "⚠️ Conflicts" if has_conflicts else "✅ Clean"

                col1, col2, col3 = st.columns([3, 1, 1])
                with col1:
                    st.markdown(
                        f"""<div class='flow-card'>
                        <div style='display:flex;justify-content:space-between;align-items:flex-start'>
                            <div>
                                <span style='color:#00e5ff;font-family:Space Mono;font-size:0.9rem'>
                                    ⚡ {fname}
                                </span>
                                <span style='color:#8b949e;font-size:0.75rem;margin-left:8px'>
                                    🕐 {timestamp}
                                </span>
                            </div>
                            <span style='color:{status_color};font-size:0.8rem'>{status_text}</span>
                        </div>
                        <p style='color:#8b949e;font-size:0.8rem;margin:6px 0 4px'>
                            {"📍 " + placement if placement else ""}
                            {" · " + str(steps_count) + " workflow steps" if steps_count else ""}
                        </p>
                        {''.join(f"<span class='feature-tag sub-tag' style='font-size:0.7rem'>{sf}</span>" for sf in subs[:5])}
                        </div>""",
                        unsafe_allow_html=True,
                    )

                with col2:
                    if st.button("🔍 View", key=f"view_{i}"):
                        st.session_state.current_flow = entry
                        st.info("→ Switch to **Analyze Feature** tab to see this flow.")

                with col3:
                    report_json = json.dumps(result, indent=2)
                    st.download_button(
                        "📥 Export",
                        data=report_json,
                        file_name=f"{fname.replace(' ','_')}_flow.json",
                        mime="application/json",
                        key=f"dl_{i}",
                    )

    with tab2:
        if not features_index:
            st.info("No features indexed. Upload a project first.")
        else:
            filtered_index = features_index
            if search:
                filtered_index = {
                    k: v for k, v in features_index.items()
                    if search.lower() in k.lower()
                    or search.lower() in v.get("description", "").lower()
                    or any(search.lower() in sf.lower() for sf in v.get("sub_features", []))
                }

            st.markdown(f"**{len(filtered_index)} feature area(s)**")

            cols = st.columns(2)
            for i, (fname, fdata) in enumerate(filtered_index.items()):
                with cols[i % 2]:
                    subs = fdata.get("sub_features", [])
                    desc = fdata.get("description", "")[:100]
                    files = fdata.get("files", [])

                    analyzed = fname in [h["feature"] for h in flow_history]
                    badge = "<span class='safe-tag feature-tag' style='font-size:0.7rem'>✅ Analyzed</span>" if analyzed else "<span class='warn-tag feature-tag' style='font-size:0.7rem'>⬜ Not yet</span>"

                    st.markdown(
                        f"""<div class='flow-card'>
                        <div style='display:flex;justify-content:space-between;align-items:center'>
                            <span style='color:#00e5ff;font-family:Space Mono;font-size:0.85rem'>
                                ⚡ {fname}
                            </span>
                            {badge}
                        </div>
                        <p style='color:#8b949e;font-size:0.8rem;margin:6px 0'>{desc}</p>
                        {''.join(f"<span class='feature-tag sub-tag' style='font-size:0.7rem'>{sf}</span>" for sf in subs[:4])}
                        {'<p style="color:#30363d;font-size:0.75rem;margin:6px 0 0">' + " · ".join(files[:3]) + '</p>' if files else ''}
                        </div>""",
                        unsafe_allow_html=True,
                    )

    # Clear history
    st.markdown("---")
    col1, col2 = st.columns([3, 1])
    with col2:
        if st.button("🗑️ Clear History", type="secondary"):
            st.session_state.flow_history = []
            st.session_state.current_flow = None
            st.success("History cleared.")
            st.rerun()

    # Export all
    with col1:
        if flow_history:
            all_data = {
                "features_index": features_index,
                "flow_history": [
                    {"feature": h["feature"], "sub_features": h.get("sub_features", []),
                     "timestamp": h.get("timestamp", ""), "result": h["result"]}
                    for h in flow_history
                ]
            }
            st.download_button(
                "📦 Export All Flows",
                data=json.dumps(all_data, indent=2),
                file_name="feature_flows_export.json",
                mime="application/json",
            )
