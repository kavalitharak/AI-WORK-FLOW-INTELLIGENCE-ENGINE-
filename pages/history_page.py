"""
Feature History Page
Shows full history of every analyzed feature from the very first one.
Each entry shows: timestamp, sub-features, workflow steps, conflicts, placement, API, DB.
Supports search, delete single, clear all, and re-open any workflow.
"""

import streamlit as st
import json
from utils.project_store import get_all_workflows, delete_workflow, clear_all_workflows


def render():
    st.markdown("## 📜 Feature Analysis History")
    st.markdown(
        "<p style='color:#8b949e'>Every feature analyzed from the very beginning — "
        "full workflow, dependencies, conflicts, placement. Click any entry to expand.</p>",
        unsafe_allow_html=True,
    )

    all_workflows = get_all_workflows()  # oldest first from file

    if not all_workflows:
        st.markdown("""
        <div style='text-align:center;padding:4rem 2rem;background:#161b22;
                    border:1px dashed #30363d;border-radius:12px;margin-top:2rem'>
            <div style='font-size:3rem;margin-bottom:1rem'>📭</div>
            <h3 style='color:#8b949e;font-family:Space Mono'>No History Yet</h3>
            <p style='color:#8b949e;font-size:0.9rem'>
                Go to <b style='color:#00e5ff'>Analyze Feature</b> and generate your first workflow.
            </p>
        </div>
        """, unsafe_allow_html=True)
        return

    # ── Top bar: stats + search + clear all ───────────────────────────────────
    col_stat, col_search, col_clear = st.columns([2, 3, 1])
    with col_stat:
        st.markdown(
            f"""<div style='background:#161b22;border:1px solid #10b981;border-radius:8px;
                padding:10px 16px;'>
                <span style='color:#10b981;font-weight:700;font-size:13px;'>
                    📊 {len(all_workflows)} Feature(s) Analyzed
                </span>
            </div>""",
            unsafe_allow_html=True,
        )
    with col_search:
        search = st.text_input("🔍 Search features", placeholder="Type feature name...",
                               label_visibility="collapsed", key="history_search")
    with col_clear:
        if st.button("🗑️ Clear All", use_container_width=True, type="primary", key="clear_all_history"):
            st.session_state["confirm_clear_history"] = True

    # Confirm clear all
    if st.session_state.get("confirm_clear_history"):
        st.markdown("""
        <div style='background:#1a0a0a;border:2px solid #f85149;border-radius:8px;
                    padding:12px 16px;margin:8px 0'>
            <span style='color:#f85149;font-weight:700'>
                ⚠️ This will permanently delete ALL workflow history!
            </span>
        </div>
        """, unsafe_allow_html=True)
        c1, c2, _ = st.columns([1, 1, 4])
        with c1:
            if st.button("✅ Yes, Delete All", key="confirm_clear_hist_yes", use_container_width=True):
                clear_all_workflows()
                st.session_state.flow_history = []
                st.session_state.current_flow = None
                st.session_state.confirm_clear_history = False
                st.success("✅ All history cleared.")
                st.rerun()
        with c2:
            if st.button("❌ Cancel", key="confirm_clear_hist_no", use_container_width=True):
                st.session_state.confirm_clear_history = False
                st.rerun()

    st.markdown("---")

    # Filter by search
    filtered = [
        w for w in all_workflows
        if search.lower() in w.get("feature", "").lower()
    ] if search else all_workflows

    if not filtered:
        st.info(f"No features matching **{search}**")
        return

    # ── Render each workflow entry (oldest → newest) ───────────────────────────
    for idx, entry in enumerate(filtered):
        feature_name = entry.get("feature", "Unknown")
        timestamp    = entry.get("timestamp", "—")
        sub_features = entry.get("sub_features", [])
        result       = entry.get("result", {})
        steps        = result.get("workflow_steps", [])
        conflicts    = result.get("conflict_analysis", {}).get("conflicts", [])
        safe         = result.get("conflict_analysis", {}).get("safe_to_implement", True)
        placement    = result.get("ui_placement", {}).get("primary_location", "")
        impl_order   = result.get("implementation_order", [])
        framework    = result.get("codebase_analysis", {}).get("detected_framework", "")
        db_detected  = result.get("codebase_analysis", {}).get("detected_db", "")

        conflict_badge = (
            f"<span style='background:#f8514922;color:#f85149;border:1px solid #f85149;"
            f"border-radius:12px;padding:2px 10px;font-size:11px;'>⚠️ {len(conflicts)} conflict(s)</span>"
            if conflicts else
            "<span style='background:#10b98122;color:#10b981;border:1px solid #10b981;"
            "border-radius:12px;padding:2px 10px;font-size:11px;'>✅ Safe</span>"
        )

        entry_num = len(all_workflows) - list(all_workflows).index(entry) if entry in all_workflows else idx + 1

        with st.expander(
            f"#{len(all_workflows) - idx}  ·  {feature_name}  ·  🕐 {timestamp}  ·  {len(steps)} steps",
            expanded=(idx == len(filtered) - 1)  # auto-expand latest
        ):
            # ── Header row ────────────────────────────────────────────────────
            st.markdown(
                f"""<div style='background:#0d1117;border:1px solid #30363d;border-radius:10px;
                    padding:16px 20px;margin-bottom:16px;'>
                    <div style='display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px;'>
                        <div>
                            <span style='color:#00e5ff;font-family:Space Mono;font-size:18px;font-weight:700;'>
                                {feature_name}
                            </span>
                            <span style='color:#8b949e;font-size:12px;margin-left:12px;'>🕐 {timestamp}</span>
                        </div>
                        <div style='display:flex;gap:8px;flex-wrap:wrap;align-items:center;'>
                            {conflict_badge}
                            {f"<span style='background:#00e5ff22;color:#00e5ff;border:1px solid #00e5ff;border-radius:12px;padding:2px 10px;font-size:11px;'>{framework}</span>" if framework else ""}
                            {f"<span style='background:#7c3aed22;color:#a78bfa;border:1px solid #7c3aed;border-radius:12px;padding:2px 10px;font-size:11px;'>🗄️ {db_detected}</span>" if db_detected else ""}
                        </div>
                    </div>
                    <div style='display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:10px;margin-top:14px;'>
                        <div style='background:#161b22;padding:10px;border-radius:6px;border-left:3px solid #10b981;'>
                            <div style='color:#8b949e;font-size:10px;'>Steps</div>
                            <div style='color:#10b981;font-size:20px;font-weight:700;font-family:Space Mono;'>{len(steps)}</div>
                        </div>
                        <div style='background:#161b22;padding:10px;border-radius:6px;border-left:3px solid #7c3aed;'>
                            <div style='color:#8b949e;font-size:10px;'>Sub-Features</div>
                            <div style='color:#a78bfa;font-size:20px;font-weight:700;font-family:Space Mono;'>{len(sub_features)}</div>
                        </div>
                        <div style='background:#161b22;padding:10px;border-radius:6px;border-left:3px solid #f85149;'>
                            <div style='color:#8b949e;font-size:10px;'>Conflicts</div>
                            <div style='color:#f85149;font-size:20px;font-weight:700;font-family:Space Mono;'>{len(conflicts)}</div>
                        </div>
                        <div style='background:#161b22;padding:10px;border-radius:6px;border-left:3px solid #00e5ff;'>
                            <div style='color:#8b949e;font-size:10px;'>Placement</div>
                            <div style='color:#00e5ff;font-size:11px;font-family:Space Mono;margin-top:4px;'>{placement[:40] + "…" if len(placement) > 40 else placement or "—"}</div>
                        </div>
                    </div>
                </div>""",
                unsafe_allow_html=True,
            )

            # ── Sub-features ──────────────────────────────────────────────────
            if sub_features:
                st.markdown(
                    "<div style='margin-bottom:12px;'>"
                    + "".join(
                        f"<span style='background:#7c3aed22;color:#a78bfa;border:1px solid #7c3aed;"
                        f"border-radius:12px;padding:3px 12px;font-size:12px;margin:3px;display:inline-block;'>"
                        f"⚡ {sf}</span>"
                        for sf in sub_features
                    )
                    + "</div>",
                    unsafe_allow_html=True,
                )

            # ── Full workflow timeline ─────────────────────────────────────────
            if steps:
                st.markdown("<div style='color:#e6edf3;font-size:13px;font-weight:600;margin:12px 0 8px;'>📋 Full Workflow Timeline</div>", unsafe_allow_html=True)

                color_map = {
                    "start": "#10b981", "action": "#00e5ff", "decision": "#f0883e",
                    "integration": "#7c3aed", "end": "#f85149", "api": "#4f46e5",
                    "db": "#0ea5e9", "frontend": "#ec4899", "config": "#f0883e", "test": "#10b981",
                }
                layer_map = {
                    "database": "🗄️", "backend": "⚙️", "api": "🔌",
                    "frontend": "🖥️", "config": "🔧", "test": "🧪",
                }

                timeline_html = "<div style='padding-left:20px;'>"
                for i, step in enumerate(steps):
                    stype  = step.get("type", "action")
                    layer  = step.get("layer", "")
                    color  = color_map.get(stype, "#8b949e")
                    licon  = layer_map.get(layer, "")
                    fpath  = step.get("file_path", "")
                    action = step.get("action", "")
                    effort = step.get("estimated_effort", "")
                    deps   = step.get("depends_on", [])
                    dep_reason = step.get("dependency_reason", "")
                    code   = step.get("code_hint", "")

                    effort_color = {"low": "#10b981", "medium": "#f0883e", "high": "#f85149"}.get(effort, "#8b949e")
                    action_color = {"CREATE_FILE": "#10b981", "MODIFY_FILE": "#f0883e",
                                    "ADD_ROUTE": "#4f46e5", "ADD_MODEL": "#0ea5e9",
                                    "ADD_COMPONENT": "#ec4899"}.get(action, "#8b949e")

                    dep_html = ""
                    if deps:
                        dep_html = (
                            f"<div style='margin-top:6px;display:flex;align-items:center;gap:6px;flex-wrap:wrap;'>"
                            f"<span style='color:#8b949e;font-size:10px;'>depends on:</span>"
                            + "".join(f"<span style='background:#30363d;color:#00e5ff;border-radius:4px;padding:1px 7px;font-size:10px;font-family:Space Mono;'>step {d}</span>" for d in deps)
                            + (f"<span style='color:#8b949e;font-size:10px;font-style:italic;'>— {dep_reason}</span>" if dep_reason else "")
                            + "</div>"
                        )

                    code_html = ""
                    if code:
                        escaped = code.replace("<", "&lt;").replace(">", "&gt;")
                        code_html = f"<pre style='background:#0d1117;border:1px solid #30363d;border-radius:6px;padding:10px;font-size:11px;color:#00e5ff;white-space:pre-wrap;margin-top:8px;font-family:Space Mono;overflow-x:auto;'>{escaped}</pre>"

                    connector = f"<div style='width:2px;height:20px;background:linear-gradient(180deg,{color},#30363d);margin-left:-1px;margin-bottom:0;'></div>" if i < len(steps) - 1 else ""

                    timeline_html += f"""
                    <div style='position:relative;margin-bottom:4px;'>
                        <div style='position:absolute;left:-20px;top:14px;width:12px;height:12px;
                             background:{color};border:2px solid #0d1117;border-radius:50%;'></div>
                        <div style='background:#161b22;border:1px solid #30363d;border-radius:8px;
                             padding:12px 16px;margin-bottom:4px;'>
                            <div style='display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:6px;'>
                                <span style='background:{color};color:#000;border-radius:4px;padding:2px 8px;
                                      font-size:10px;font-weight:700;font-family:Space Mono;text-transform:uppercase;'>{stype}</span>
                                <span style='color:#8b949e;font-size:11px;font-family:Space Mono;'>Step {i+1}</span>
                                {f"<span style='color:#8b949e;font-size:11px;'>{licon} {layer}</span>" if layer else ""}
                                {f"<span style='background:{action_color}22;color:{action_color};border:1px solid {action_color};border-radius:4px;padding:1px 7px;font-size:10px;'>{action}</span>" if action else ""}
                                {f"<span style='background:{effort_color}22;color:{effort_color};border-radius:4px;padding:1px 7px;font-size:10px;'>{effort} effort</span>" if effort else ""}
                            </div>
                            <div style='color:#e6edf3;font-size:14px;font-weight:600;margin-bottom:4px;'>{step.get("title","")}</div>
                            <div style='color:#8b949e;font-size:13px;line-height:1.6;'>{step.get("description","")}</div>
                            {f"<div style='margin-top:6px;'><span style='color:#8b949e;font-size:10px;'>📄 </span><span style='color:#00e5ff;font-size:11px;font-family:Space Mono;'>{fpath}</span></div>" if fpath else ""}
                            {dep_html}
                            {code_html}
                        </div>
                        {connector}
                    </div>
                    """
                timeline_html += "</div>"
                st.markdown(timeline_html, unsafe_allow_html=True)

            # ── Implementation order ───────────────────────────────────────────
            if impl_order:
                st.markdown("<div style='color:#e6edf3;font-size:13px;font-weight:600;margin:16px 0 8px;'>🗂️ Implementation Order</div>", unsafe_allow_html=True)
                order_html = "".join(
                    f"<div style='background:#161b22;border-left:3px solid #00e5ff;border-radius:4px;"
                    f"padding:8px 12px;margin:4px 0;color:#8b949e;font-size:12px;font-family:Space Mono;'>{o}</div>"
                    for o in impl_order
                )
                st.markdown(order_html, unsafe_allow_html=True)

            # ── Conflicts ─────────────────────────────────────────────────────
            if conflicts:
                st.markdown("<div style='color:#f85149;font-size:13px;font-weight:600;margin:16px 0 8px;'>⚠️ Conflicts Detected</div>", unsafe_allow_html=True)
                for c in conflicts:
                    sev = c.get("severity", "low")
                    sev_color = {"high": "#f85149", "medium": "#f0883e", "low": "#10b981"}.get(sev, "#8b949e")
                    st.markdown(
                        f"""<div style='background:#161b22;border-left:3px solid {sev_color};
                            border-radius:6px;padding:10px 14px;margin:4px 0;'>
                            <span style='color:{sev_color};font-size:10px;text-transform:uppercase;
                                  font-family:Space Mono;font-weight:700;'>{sev}</span>
                            <span style='color:#e6edf3;font-size:13px;font-weight:600;margin-left:8px;'>{c.get("feature","")}</span>
                            <div style='color:#8b949e;font-size:12px;margin-top:4px;'>{c.get("description","")}</div>
                            <div style='color:#10b981;font-size:12px;margin-top:4px;'>💡 {c.get("resolution","")}</div>
                        </div>""",
                        unsafe_allow_html=True,
                    )

            # ── Action buttons ─────────────────────────────────────────────────
            st.markdown("<div style='margin-top:16px;'></div>", unsafe_allow_html=True)
            col_open, col_export, col_del = st.columns([2, 2, 1])
            with col_open:
                if st.button(f"🔁 Re-open in Analyze", key=f"reopen_{idx}", use_container_width=True):
                    st.session_state.current_flow = entry
                    st.session_state.current_page = "⚡ Analyze Feature"
                    st.rerun()
            with col_export:
                st.download_button(
                    "📥 Export JSON",
                    data=json.dumps(entry, indent=2),
                    file_name=f"workflow_{feature_name.replace(' ', '_')}.json",
                    mime="application/json",
                    key=f"export_{idx}",
                    use_container_width=True,
                )
            with col_del:
                if st.button("🗑️", key=f"del_hist_{idx}", help=f"Delete {feature_name}", use_container_width=True):
                    delete_workflow(feature_name)
                    st.session_state.flow_history = [
                        h for h in st.session_state.get("flow_history", [])
                        if h.get("feature", "").lower() != feature_name.lower()
                    ]
                    st.success(f"Deleted: {feature_name}")
                    st.rerun()
