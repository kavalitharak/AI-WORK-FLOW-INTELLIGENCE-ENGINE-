"""
Flow Map Page
Interactive visual flow map using custom HTML rendering.
"""

import streamlit as st
import json
import os
import tempfile


def render():
    st.markdown("## 🗺️ Feature Flow Map")
    st.markdown(
        "<p style='color:#8b949e'>Visual map of all features and their relationships in your project. "
        "Click a feature to see its workflow. Edges show dependencies and conflicts.</p>",
        unsafe_allow_html=True,
    )

    flow_history = st.session_state.get("flow_history", [])
    features_index = st.session_state.get("features_index", {})

    if not features_index and not flow_history:
        _render_empty_state()
        return

    # Build combined feature data
    all_features = _build_feature_data(features_index, flow_history)

    # Controls
    col1, col2, col3 = st.columns(3)
    with col1:
        view_mode = st.selectbox("View Mode", ["📊 Flow Diagram", "🕸️ Network Graph", "📋 Hierarchy Tree"])
    with col2:
        filter_type = st.selectbox("Filter", ["All Features", "Analyzed Only", "Conflicts Only"])
    with col3:
        highlight = st.selectbox(
            "Highlight", ["None"] + list(all_features.keys())
        )

    st.markdown("---")

    if "Flow Diagram" in view_mode:
        _render_flow_diagram(all_features, highlight)
    elif "Network Graph" in view_mode:
        _render_network_graph(all_features, highlight)
    else:
        _render_hierarchy_tree(all_features)


def _build_feature_data(features_index: dict, flow_history: list) -> dict:
    """Merge indexed features with analyzed flows."""
    all_features = {}

    # From indexed features
    for fname, fdata in features_index.items():
        all_features[fname] = {
            "name": fname,
            "description": fdata.get("description", ""),
            "sub_features": fdata.get("sub_features", []),
            "files": fdata.get("files", []),
            "analyzed": False,
            "conflicts": [],
            "placement": "",
            "workflow_steps": [],
        }

    # Enrich from flow history
    for entry in flow_history:
        fname = entry["feature"]
        result = entry.get("result", {})
        if fname not in all_features:
            all_features[fname] = {
                "name": fname,
                "description": "",
                "sub_features": entry.get("sub_features", []),
                "files": [],
                "analyzed": True,
                "conflicts": [],
                "placement": "",
                "workflow_steps": [],
            }
        all_features[fname]["analyzed"] = True
        conflict_data = result.get("conflict_analysis", {})
        all_features[fname]["conflicts"] = [
            c.get("feature", "") for c in conflict_data.get("conflicts", [])
        ]
        placement = result.get("ui_placement", {})
        all_features[fname]["placement"] = placement.get("primary_location", "")
        all_features[fname]["workflow_steps"] = result.get("workflow_steps", [])

    return all_features


def _render_flow_diagram(all_features: dict, highlight: str):
    """Render as a vertical flowchart with features and sub-features flowing top to bottom."""

    sorted_features = sorted(
        all_features.items(),
        key=lambda x: (not x[1]["analyzed"], -len(x[1].get("sub_features", []))),
    )

    color_palette = {
        "analyzed": "#00e5ff",
        "indexed": "#8b949e",
        "conflict": "#f85149",
        "sub_feature": "#a78bfa",
        "safe": "#10b981",
    }

    flow_items = []
    
    for idx, (fname, fdata) in enumerate(sorted_features):
        is_analyzed = fdata["analyzed"]
        has_conflicts = bool(fdata["conflicts"])
        is_highlighted = fname == highlight
        
        node_color = color_palette["analyzed"] if is_analyzed else color_palette["indexed"]
        border_color = color_palette["conflict"] if has_conflicts else node_color
        
        highlight_style = "box-shadow: 0 0 20px rgba(0,229,255,0.5);" if is_highlighted else ""
        
        flow_items.append(f"""
        <div style='display:flex;flex-direction:column;align-items:center;margin-bottom:20px;'>
            <!-- Main Feature Box -->
            <div style='background:#161b22;border:2px solid {border_color};border-radius:12px;
                        padding:16px 24px;min-width:300px;max-width:500px;text-align:center;
                        {highlight_style}transition:all 0.3s;position:relative;'>
                <div style='color:{node_color};font-family:Space Mono;font-size:15px;font-weight:700;'>
                    {fname}
                </div>
                <div style='color:#8b949e;font-size:11px;margin-top:6px;'>
                    {fdata.get('description', '')[:100] if fdata.get('description') else 'Feature'}
                </div>
                {"<div style='position:absolute;top:8px;right:8px;background:#f8514922;color:#f85149;border:1px solid #f85149;border-radius:12px;padding:2px 8px;font-size:9px;'>⚠️ CONFLICT</div>" if has_conflicts else ""}
                {"<div style='position:absolute;top:8px;left:8px;background:#00e5ff22;color:#00e5ff;border:1px solid #00e5ff;border-radius:12px;padding:2px 8px;font-size:9px;'>✓ ANALYZED</div>" if is_analyzed else ""}
            </div>
        """)
        
        flow_items.append("""
            <div style='width:2px;height:30px;background:#30363d;margin:8px 0;'></div>
            <div style='width:0;height:0;border-left:8px solid transparent;border-right:8px solid transparent;
                        border-top:12px solid #30363d;margin-bottom:8px;'></div>
        """)
        
        sub_features = fdata.get("sub_features", [])
        if sub_features:
            if len(sub_features) > 1:
                sub_cols = []
                for sf in sub_features[:4]:
                    sub_cols.append(f"""
                    <div style='flex:1;min-width:180px;max-width:220px;'>
                        <div style='background:#1c1f26;border:1px solid {color_palette["sub_feature"]};
                                    border-radius:8px;padding:12px;text-align:center;'>
                            <div style='color:{color_palette["sub_feature"]};font-size:12px;font-weight:600;'>
                                {sf[:40]}
                            </div>
                        </div>
                    </div>
                    """)
                
                flow_items.append(f"""
                <div style='display:flex;gap:16px;justify-content:center;flex-wrap:wrap;margin-bottom:20px;'>
                    {' '.join(sub_cols)}
                </div>
                """)
            else:
                flow_items.append(f"""
                <div style='background:#1c1f26;border:1px solid {color_palette["sub_feature"]};
                            border-radius:8px;padding:12px;min-width:250px;max-width:400px;text-align:center;
                            margin-bottom:20px;'>
                    <div style='color:{color_palette["sub_feature"]};font-size:12px;font-weight:600;'>
                        {sub_features[0]}
                    </div>
                </div>
                """)
            
            if idx < len(sorted_features) - 1:
                flow_items.append("""
                <div style='width:2px;height:30px;background:#30363d;margin:8px 0;'></div>
                <div style='width:0;height:0;border-left:8px solid transparent;border-right:8px solid transparent;
                            border-top:12px solid #30363d;margin-bottom:8px;'></div>
                """)
        elif idx < len(sorted_features) - 1:
            flow_items.append("""
            <div style='width:2px;height:30px;background:#30363d;margin:8px 0;'></div>
            <div style='width:0;height:0;border-left:8px solid transparent;border-right:8px solid transparent;
                        border-top:12px solid #30363d;margin-bottom:8px;'></div>
            """)
        
        flow_items.append("</div>")
    
    flow_html = "".join(flow_items)
    
    legend_html = f"""
    <div style='display:flex;gap:20px;padding:16px;background:#161b22;border:1px solid #30363d;
                border-radius:10px;margin-bottom:30px;flex-wrap:wrap;align-items:center;justify-content:center;'>
        <div style='display:flex;align-items:center;gap:8px;font-size:11px;color:#8b949e;'>
            <div style='width:16px;height:16px;border-radius:3px;background:{color_palette["analyzed"]};border:2px solid {color_palette["analyzed"]};'></div>
            Analyzed Feature
        </div>
        <div style='display:flex;align-items:center;gap:8px;font-size:11px;color:#8b949e;'>
            <div style='width:16px;height:16px;border-radius:3px;background:#161b22;border:2px solid {color_palette["indexed"]};'></div>
            Indexed Feature
        </div>
        <div style='display:flex;align-items:center;gap:8px;font-size:11px;color:#8b949e;'>
            <div style='width:16px;height:16px;border-radius:3px;background:#161b22;border:2px solid {color_palette["conflict"]};'></div>
            Has Conflicts
        </div>
        <div style='display:flex;align-items:center;gap:8px;font-size:11px;color:#8b949e;'>
            <div style='width:16px;height:16px;border-radius:3px;background:{color_palette["sub_feature"]};'></div>
            Sub-feature
        </div>
    </div>
    """
    
    info_panel = ""
    if highlight and highlight in all_features:
        hf = all_features[highlight]
        steps = hf.get("workflow_steps", [])
        placement = hf.get("placement", "")
        conflicts = hf.get("conflicts", [])
        
        step_items = "".join(
            f"""<div style='margin-bottom:12px;'>
                <div style='display:flex;align-items:center;gap:10px;'>
                    <div style='background:#00e5ff;color:#000;border-radius:4px;padding:4px 8px;
                                font-size:11px;font-weight:700;min-width:30px;text-align:center;'>
                        {j+1}
                    </div>
                    <div style='flex:1;'>
                        <div style='color:#e6edf3;font-size:13px;font-weight:600;margin-bottom:4px;'>
                            {s.get('title','')}
                        </div>
                        <div style='color:#8b949e;font-size:11px;line-height:1.5;'>
                            {s.get('description','')[:150]}
                        </div>
                    </div>
                </div>
                {"<div style='width:2px;height:20px;background:#30363d;margin-left:15px;'></div>" if j < len(steps) - 1 else ""}
            </div>"""
            for j, s in enumerate(steps)
        )
        
        conflict_info = ""
        if conflicts:
            conflict_info = f"""
            <div style='background:#f8514922;border:1px solid #f85149;border-radius:8px;padding:12px;margin-top:12px;'>
                <div style='color:#f85149;font-size:12px;font-weight:600;margin-bottom:8px;'>⚠️ Conflicts Detected:</div>
                <div style='display:flex;gap:8px;flex-wrap:wrap;'>
                    {' '.join([f"<span style='background:#f85149;color:#fff;border-radius:12px;padding:4px 10px;font-size:10px;'>{c}</span>" for c in conflicts])}
                </div>
            </div>
            """
        
        info_panel = f"""
        <div style='background:#161b22;border:2px solid #00e5ff;border-radius:12px;
                    padding:24px;margin-top:30px;max-width:900px;margin-left:auto;margin-right:auto;'>
            <div style='display:flex;align-items:center;gap:12px;margin-bottom:20px;
                        padding-bottom:16px;border-bottom:2px solid #30363d;'>
                <div style='background:#00e5ff;width:12px;height:12px;border-radius:50%;'></div>
                <div style='color:#00e5ff;font-family:Space Mono;font-size:18px;font-weight:700;'>
                    {highlight} - Detailed Workflow
                </div>
            </div>
            {"<div style='color:#8b949e;font-size:12px;margin-bottom:16px;padding:10px;background:#0d1117;border-radius:6px;border-left:3px solid #00e5ff;'>📍 Placement: " + placement + "</div>" if placement else ""}
            {conflict_info}
            <div style='color:#e6edf3;font-size:13px;font-weight:600;margin:20px 0 16px;'>
                📋 Workflow Steps:
            </div>
            <div style='background:#0d1117;border-radius:8px;padding:16px;'>
                {step_items if steps else '<p style="color:#8b949e;font-size:12px;font-style:italic;text-align:center;padding:20px;">Not yet analyzed. Go to Analyze Feature to generate workflow.</p>'}
            </div>
        </div>
        """
    
    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  body {{ margin:0; background:#0d1117; font-family:Inter,sans-serif; padding:20px; }}
  .flow-container {{ max-width:1000px; margin:0 auto; }}
</style>
</head>
<body>
<div class="flow-container">
  {legend_html}
  <div style='display:flex;flex-direction:column;align-items:center;'>
    {flow_html}
  </div>
  {info_panel}
</div>
</body>
</html>"""

    st.components.v1.html(html, height=1000, scrolling=True)


def _render_network_graph(all_features: dict, highlight: str):
    """Render a layered architecture-style diagram."""

    groups = {}
    for fname, fdata in all_features.items():
        placement = fdata.get("placement", "General") or "General"
        if placement not in groups:
            groups[placement] = []
        groups[placement].append(fname)

    group_colors = {
        "Admin Panel": "#7c3aed",
        "User Dashboard": "#00e5ff",
        "API Layer": "#4f46e5",
        "Settings Page": "#10b981",
        "General": "#8b949e",
        "Auth": "#f0883e",
        "Payment": "#ec4899",
    }

    html_parts = []
    for group, feats in groups.items():
        color = group_colors.get(group, "#8b949e")
        feat_html = "".join(
            f"""<div style='background:#0d1117;border:1px solid {color};border-radius:8px;
                padding:8px 12px;margin:6px;display:inline-block;cursor:pointer;
                transition:all 0.2s;{"box-shadow:0 0 12px " + color + "44" if f == highlight else ""}'>
                <span style='color:{color};font-family:Space Mono;font-size:12px'>⚡ {f}</span>
                {"<span style='color:#f85149;font-size:10px;margin-left:4px'>⚠️</span>" if all_features[f]["conflicts"] else ""}
            </div>"""
            for f in feats
        )
        html_parts.append(
            f"""<div style='border:1px solid {color}33;border-radius:12px;padding:16px;margin-bottom:16px;
                background:rgba(22,27,34,0.6)'>
                <div style='color:{color};font-family:Space Mono;font-size:11px;
                     text-transform:uppercase;letter-spacing:1px;margin-bottom:8px'>
                    📍 {group}
                </div>
                {feat_html}
            </div>"""
        )

    combined = "\n".join(html_parts)
    html = f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8">
<style>body{{margin:0;background:#0d1117;font-family:Inter,sans-serif;padding:16px;}}</style>
</head>
<body>{combined}</body>
</html>"""

    st.components.v1.html(html, height=500, scrolling=True)


def _render_hierarchy_tree(all_features: dict):
    """Render collapsible hierarchy tree."""
    for fname, fdata in all_features.items():
        analyzed = fdata["analyzed"]
        conflicts = fdata["conflicts"]
        subs = fdata.get("sub_features", [])
        placement = fdata.get("placement", "")

        icon = "✅" if analyzed else "⬜"
        conflict_badge = f"<span style='color:#f85149;font-size:0.78rem'>⚠️ {len(conflicts)} conflict(s)</span>" if conflicts else "<span style='color:#10b981;font-size:0.78rem'>✅ Safe</span>"

        with st.expander(f"{icon} {fname} {'🔍' if analyzed else ''}"):
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"**Description:** {fdata.get('description','—')[:120]}")
                if placement:
                    st.markdown(f"**Placement:** `{placement}`")
                if subs:
                    st.markdown("**Sub-features:**")
                    for sf in subs:
                        st.markdown(
                            f"<span class='feature-tag sub-tag'>⚡ {sf}</span>",
                            unsafe_allow_html=True,
                        )
            with col2:
                st.markdown(f"**Status:** {conflict_badge}", unsafe_allow_html=True)
                if conflicts:
                    st.markdown("**Conflicting with:**")
                    for c in conflicts:
                        st.markdown(f"<span class='warn-tag feature-tag'>⚠️ {c}</span>", unsafe_allow_html=True)
                files = fdata.get("files", [])
                if files:
                    st.markdown("**Files:**")
                    for f in files[:4]:
                        st.markdown(f"`{f}`")


def _render_empty_state():
    st.markdown("""
    <div style='padding:3rem 1rem;text-align:center'>
        <h2 style='color:#8b949e;font-family:Space Mono'>🗺️ No Features Mapped Yet</h2>
        <p style='color:#8b949e'>Upload your project and analyze some features to see the flow map.</p>
        <p style='color:#00e5ff;margin-top:1.5rem'>→ Start with <b>Upload Project</b></p>
    </div>
    """, unsafe_allow_html=True)
