"""
Analyze Feature Page
The core page: input a feature + sub-features, get full conflict-free workflow
"""

import streamlit as st
import json
import time
from utils.llm_client import analyze_feature_flow
from utils.flow_builder import build_flow_graph
from utils.project_store import save_workflow, get_workflow_by_name, get_full_context, get_stats


def render():
    st.markdown("## ⚡ Analyze Feature")
    st.markdown(
        "<p style='color:#8b949e'>Describe a feature and its sub-features. "
        "The AI will generate a complete implementation workflow that doesn't conflict "
        "with any existing features in your project.</p>",
        unsafe_allow_html=True,
    )

    if not st.session_state.get("project_context"):
        st.warning("⚠️ No project uploaded yet. Please go to **Upload Project** first.")
        st.info("💡 Or you can describe your project manually below and still get a workflow.")

    # ── Input Form ─────────────────────────────────────────────────────────────
    col1, col2 = st.columns([3, 2])

    with col1:
        st.markdown("### 🎯 Feature Details")

        feature_name = st.text_input(
            "Feature Name",
            placeholder="e.g. User Authentication, Payment Gateway, Notification System",
        )

        feature_description = st.text_area(
            "Feature Description",
            placeholder="Describe what this feature does, its purpose, and expected behavior...",
            height=120,
        )

        sub_features_raw = st.text_area(
            "Sub-Features (one per line)",
            placeholder="Login with email/password\nOAuth (Google, GitHub)\nJWT token management\nPassword reset flow\nSession management",
            height=130,
        )

        dashboard_hint = st.text_input(
            "Target Dashboard / Module (optional)",
            placeholder="e.g. Admin Panel, User Dashboard, Settings Page, API Layer",
        )

    with col2:
        st.markdown("### 🔧 Analysis Options")

        analysis_depth = st.select_slider(
            "Analysis Depth",
            options=["Quick", "Standard", "Deep", "Comprehensive"],
            value="Standard",
        )

        check_conflicts = st.checkbox("🛡️ Check for feature conflicts", value=True)
        suggest_location = st.checkbox("📍 Suggest UI placement", value=True)
        include_api = st.checkbox("🔌 Include API design", value=True)
        include_db = st.checkbox("🗄️ Include DB schema hints", value=True)
        include_tests = st.checkbox("🧪 Include test strategy", value=False)

        st.markdown("---")
        st.markdown("### 📊 Project Context")
        if st.session_state.get("project_context"):
            ctx_len = len(st.session_state.project_context)
            feat_count = len(st.session_state.get("features_index", {}))
            st.markdown(
                f"<span class='safe-tag'>✅ Project loaded</span><br>"
                f"<span style='color:#8b949e;font-size:0.8rem'>{ctx_len:,} chars indexed</span><br>"
                f"<span style='color:#8b949e;font-size:0.8rem'>{feat_count} features found</span>",
                unsafe_allow_html=True,
            )
        else:
            st.markdown("<span class='warn-tag'>⚠️ No project uploaded</span>", unsafe_allow_html=True)

    # ── Analyze Button ─────────────────────────────────────────────────────────
    st.markdown("---")
    if st.button("🧠 Generate Feature Workflow", use_container_width=True):
        if not feature_name:
            st.error("❌ Please enter a Feature Name.")
            return

        sub_features = [
            s.strip() for s in sub_features_raw.strip().split("\n") if s.strip()
        ]

        options = {
            "depth": analysis_depth,
            "check_conflicts": check_conflicts,
            "suggest_location": suggest_location,
            "include_api": include_api,
            "include_db": include_db,
            "include_tests": include_tests,
            "dashboard_hint": dashboard_hint,
        }

        # Check if this feature was already analyzed (recall from persistent store)
        existing = get_workflow_by_name(feature_name)
        if existing:
            st.info(
                f"💾 Found previous analysis for **{feature_name}** "
                f"(saved at {existing.get('timestamp', '?')}). Re-analyzing with latest project context..."
            )

        # Auto-load project context from store if session is empty
        project_ctx = st.session_state.get("project_context", "")
        if not project_ctx:
            store_stats = get_stats()
            if store_stats["available"] and store_stats["total"] > 0:
                project_ctx = get_full_context()
                st.session_state.project_context = project_ctx

        # Run analysis
        with st.spinner(f"🔍 Analyzing '{feature_name}' workflow..."):
            try:
                result = analyze_feature_flow(
                    feature_name=feature_name,
                    feature_description=feature_description,
                    sub_features=sub_features,
                    project_context=project_ctx,
                    features_index=st.session_state.get("features_index", {}),
                    options=options,
                )

                ts = time.strftime("%H:%M:%S")
                entry = {
                    "feature": feature_name,
                    "sub_features": sub_features,
                    "result": result,
                    "timestamp": ts,
                }
                # Persist to disk (overwrites previous entry for same feature)
                save_workflow(feature_name, sub_features, result, ts)
                # Update session history
                st.session_state.flow_history = [
                    h for h in st.session_state.flow_history
                    if h.get("feature", "").lower() != feature_name.lower()
                ]
                st.session_state.flow_history.append(entry)
                st.session_state.current_flow = entry

            except Exception as e:
                st.error(f"❌ Analysis failed: {str(e)}")
                st.info("💡 Check your API key in Settings.")
                return

        # ── Display Results ────────────────────────────────────────────────────
        _render_result(result, feature_name, sub_features)

    # ── Show last result if exists ─────────────────────────────────────────────
    elif st.session_state.get("current_flow"):
        entry = st.session_state.current_flow
        st.info(f"📌 Showing last analysis: **{entry['feature']}** at {entry['timestamp']}")
        _render_result(entry["result"], entry["feature"], entry["sub_features"])


def _render_result(result: dict, feature_name: str, sub_features: list):
    """Render the full analysis result."""

    tabs = st.tabs([
        "🗺️ Workflow",
        "🧠 Codebase Analysis",
        "📍 Placement",
        "🔌 API Design",
        "🗄️ Database",
        "🛡️ Conflicts",
        "🧪 Tests",
    ])

    # ── Tab 1: Workflow ────────────────────────────────────────────────────────
    with tabs[0]:
        workflow_steps = result.get("workflow_steps", [])
        n_conflicts    = len(result.get("conflict_analysis", {}).get("conflicts", []))

        # ── Summary header ─────────────────────────────────────────────────
        st.markdown(
            f"""<div style='background:#161b22;border:1px solid #30363d;border-radius:12px;
            padding:18px 22px;margin-bottom:24px;'>
                <div style='display:flex;align-items:center;gap:12px;margin-bottom:14px;'>
                    <div style='background:#00e5ff;width:4px;height:36px;border-radius:2px;'></div>
                    <div>
                        <div style='color:#00e5ff;font-family:Space Mono;font-size:18px;font-weight:700;'>{feature_name}</div>
                        <div style='color:#8b949e;font-size:12px;margin-top:2px;'>Implementation Workflow &bull; {len(workflow_steps)} Steps</div>
                    </div>
                </div>
                <div style='display:grid;grid-template-columns:repeat(3,1fr);gap:10px;'>
                    <div style='background:#0d1117;padding:10px 14px;border-radius:8px;border-left:3px solid #10b981;'>
                        <div style='color:#8b949e;font-size:10px;'>TOTAL STEPS</div>
                        <div style='color:#10b981;font-size:22px;font-weight:700;font-family:Space Mono;'>{len(workflow_steps)}</div>
                    </div>
                    <div style='background:#0d1117;padding:10px 14px;border-radius:8px;border-left:3px solid #7c3aed;'>
                        <div style='color:#8b949e;font-size:10px;'>SUB-FEATURES</div>
                        <div style='color:#a78bfa;font-size:22px;font-weight:700;font-family:Space Mono;'>{len(sub_features)}</div>
                    </div>
                    <div style='background:#0d1117;padding:10px 14px;border-radius:8px;border-left:3px solid {"#f85149" if n_conflicts else "#10b981"};'>
                        <div style='color:#8b949e;font-size:10px;'>CONFLICTS</div>
                        <div style='color:{"#f85149" if n_conflicts else "#10b981"};font-size:22px;font-weight:700;font-family:Space Mono;'>{n_conflicts}</div>
                    </div>
                </div>
            </div>""",
            unsafe_allow_html=True,
        )

        # ── Vertical pipeline rendered via components.v1.html ─────────────
        if workflow_steps:
            color_map = {
                "start":       "#10b981",
                "action":      "#00e5ff",
                "decision":    "#f0883e",
                "integration": "#7c3aed",
                "end":         "#f85149",
                "api":         "#4f46e5",
                "db":          "#0ea5e9",
                "frontend":    "#ec4899",
                "config":      "#f0883e",
                "test":        "#10b981",
            }

            def esc(t):
                return str(t).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace("'","&#39;")

            parts = []
            parts.append("""<!DOCTYPE html><html><head><meta charset='utf-8'>
<style>
body{margin:0;padding:10px 4px;background:#0d1117;font-family:Inter,Arial,sans-serif;}
.dot{width:14px;height:14px;border-radius:50%;border:2px solid #0d1117;flex-shrink:0;margin-top:3px;}
.line{width:2px;flex-shrink:0;margin:0 auto;}
.card{background:#161b22;border:1px solid #30363d;border-radius:8px;padding:14px 18px;margin-bottom:4px;}
.badge{border-radius:4px;padding:3px 10px;font-family:monospace;font-size:11px;font-weight:700;letter-spacing:.5px;color:#000;}
.divider{border-top:1px solid #30363d;margin:8px 0 10px;}
.title{color:#e6edf3;font-size:15px;font-weight:600;margin-bottom:5px;}
.desc{color:#8b949e;font-size:13px;line-height:1.7;}
.fpath{margin-top:6px;font-family:monospace;font-size:11px;color:#8b949e;}
.fpath span{color:#00e5ff;}
.code-label{color:#8b949e;font-size:10px;font-family:monospace;margin-bottom:4px;margin-top:10px;}
pre{margin:0;background:#0a0e14;border:1px solid #30363d;border-radius:6px;padding:10px 14px;
    font-family:monospace;font-size:12px;color:#00e5ff;white-space:pre-wrap;overflow-x:auto;line-height:1.6;}
.dep{margin-top:6px;display:flex;align-items:center;gap:6px;flex-wrap:wrap;}
.dep-label{color:#8b949e;font-size:10px;}
.dep-tag{background:#30363d;color:#00e5ff;border-radius:3px;padding:1px 6px;font-size:10px;font-family:monospace;}
.effort{border-radius:3px;padding:1px 7px;font-size:10px;margin-left:8px;border:1px solid;}
</style></head><body>""")

            for i, step in enumerate(workflow_steps):
                stype   = esc(step.get("type", "action").upper())
                color   = color_map.get(step.get("type", "action"), "#8b949e")
                title   = esc(step.get("title", ""))
                desc    = esc(step.get("description", ""))
                fpath   = esc(step.get("file_path", ""))
                code    = step.get("code_hint", "")
                deps    = step.get("depends_on", [])
                dep_rsn = esc(step.get("dependency_reason", ""))
                effort  = step.get("estimated_effort", "")
                is_last = (i == len(workflow_steps) - 1)
                total   = len(workflow_steps)

                effort_colors = {"low": "#10b981", "medium": "#f0883e", "high": "#f85149"}
                ec = effort_colors.get(effort, "")

                # row: dot + card side by side
                parts.append("<div style='display:flex;align-items:flex-start;gap:12px;'>")
                # left column: dot + connector
                parts.append("<div style='display:flex;flex-direction:column;align-items:center;width:14px;flex-shrink:0;'>")
                parts.append("<div class='dot' style='background:" + color + ";'></div>")
                if not is_last:
                    parts.append("<div class='line' style='height:100%;min-height:40px;background:linear-gradient(180deg," + color + ",#30363d);'></div>")
                parts.append("</div>")
                # right column: card
                parts.append("<div style='flex:1;'>")
                parts.append("<div class='card' style='border-left:3px solid " + color + ";'>")
                # badge row
                parts.append("<div style='display:flex;align-items:center;flex-wrap:wrap;gap:6px;margin-bottom:8px;'>")
                parts.append("<span class='badge' style='background:" + color + ";'>[ " + stype + " ]</span>")
                parts.append("<span style='color:#8b949e;font-size:11px;font-family:monospace;'>Step " + str(i+1) + " of " + str(total) + "</span>")
                if ec:
                    parts.append("<span class='effort' style='color:" + ec + ";border-color:" + ec + ";background:" + ec + "22;'>" + effort + "</span>")
                parts.append("</div>")
                parts.append("<div class='divider'></div>")
                parts.append("<div class='title'>" + title + "</div>")
                parts.append("<div class='desc'>" + desc + "</div>")
                if fpath:
                    parts.append("<div class='fpath'>&#128196; <span>" + fpath + "</span></div>")
                if deps:
                    parts.append("<div class='dep'><span class='dep-label'>depends on:</span>")
                    for d in deps:
                        parts.append("<span class='dep-tag'>step " + str(d) + "</span>")
                    if dep_rsn:
                        parts.append("<span style='color:#8b949e;font-size:10px;font-style:italic;'>&mdash; " + dep_rsn + "</span>")
                    parts.append("</div>")
                if code:
                    parts.append("<div class='code-label'>&#128221; Code Hint</div>")
                    parts.append("<pre>" + esc(code) + "</pre>")
                parts.append("</div>")  # card
                parts.append("</div>")  # right col
                parts.append("</div>")  # row

            parts.append("</body></html>")
            full_html = "".join(parts)
            height = max(500, len(workflow_steps) * 180)
            st.components.v1.html(full_html, height=height, scrolling=True)
        else:
            st.info("No workflow steps returned. Try a deeper analysis depth.")

        # ── Sub-feature breakdowns ─────────────────────────────────────────
        if sub_features:
            st.markdown("---")
            st.markdown("### ⚡ Sub-Feature Breakdowns")
            sub_results = result.get("sub_feature_flows", {})
            for sf in sub_features:
                with st.expander(f"⚡ {sf}"):
                    sf_data = sub_results.get(sf, {})
                    steps   = sf_data.get("steps", []) if sf_data else []
                    if steps:
                        for s in steps:
                            fpath = s.get("file_path", "")
                            code  = s.get("code_hint", "")
                            st.markdown(
                                f"**{s.get('title','')}** — {s.get('description','')}"
                                + (f"  \n`📄 {fpath}`" if fpath else ""),
                            )
                            if code:
                                st.code(code, language="python")
                    else:
                        st.write("See full report for details.")

    # ── Tab 2: Placement ───────────────────────────────────────────────────────
    with tabs[1]:
        placement = result.get("ui_placement", {})
        if placement:
            st.markdown("### 📍 Where to Place This Feature")

            primary = placement.get("primary_location", "")
            secondary = placement.get("secondary_locations", [])
            reasoning = placement.get("reasoning", "")

            st.markdown(
                f"""<div class='flow-card' style='border-left:3px solid #10b981'>
                <h3>Primary Location</h3>
                <p style='color:#10b981;font-size:1.1rem;font-family:Space Mono'>{primary}</p>
                <p style='color:#8b949e'>{reasoning}</p>
                </div>""",
                unsafe_allow_html=True,
            )

            if secondary:
                st.markdown("**Also relevant in:**")
                for loc in secondary:
                    st.markdown(
                        f"<span class='feature-tag sub-tag'>📍 {loc}</span>",
                        unsafe_allow_html=True,
                    )

            nav_path = placement.get("navigation_path", "")
            if nav_path:
                st.markdown("**Navigation Path:**")
                st.code(nav_path, language="text")

            component_suggestions = placement.get("components", [])
            if component_suggestions:
                st.markdown("**Suggested Components/Files:**")
                for comp in component_suggestions:
                    st.markdown(
                        f"""<div class='flow-card'>
                        <span style='color:#00e5ff;font-family:Space Mono;font-size:0.85rem'>📄 {comp.get("file","")}</span>
                        <p style='color:#8b949e;font-size:0.8rem;margin:0.3rem 0 0'>{comp.get("purpose","")}</p>
                        </div>""",
                        unsafe_allow_html=True,
                    )
        else:
            st.info("No placement data. Enable 'Suggest UI placement' option.")

    # ── Tab 3: API Design ──────────────────────────────────────────────────────
    with tabs[2]:
        api_design = result.get("api_design", {})
        if api_design:
            st.markdown("### 🔌 API Endpoints")
            endpoints = api_design.get("endpoints", [])
            for ep in endpoints:
                method_colors = {
                    "GET": "#10b981", "POST": "#4f46e5",
                    "PUT": "#f0883e", "DELETE": "#f85149", "PATCH": "#7c3aed"
                }
                method = ep.get("method", "GET")
                color = method_colors.get(method, "#8b949e")
                st.markdown(
                    f"""<div class='flow-card'>
                    <div style='display:flex;gap:1rem;align-items:center'>
                        <span style='background:{color};color:#fff;padding:2px 10px;
                              border-radius:4px;font-family:Space Mono;font-size:0.8rem;
                              font-weight:700'>{method}</span>
                        <span style='color:#00e5ff;font-family:Space Mono'>{ep.get("path","")}</span>
                    </div>
                    <p style='color:#8b949e;margin:0.4rem 0 0;font-size:0.85rem'>{ep.get("description","")}</p>
                    {_render_code_block(ep.get("request_body",""), lang="json") if ep.get("request_body") else ""}
                    </div>""",
                    unsafe_allow_html=True,
                )

            middleware = api_design.get("middleware", [])
            if middleware:
                st.markdown("**Required Middleware:**")
                for m in middleware:
                    st.markdown(f"- `{m}`")
        else:
            st.info("No API data. Enable 'Include API design' option.")

    # ── Tab 4: Database ────────────────────────────────────────────────────────
    with tabs[3]:
        db_design = result.get("db_design", {})
        if db_design:
            st.markdown("### 🗄️ Database Schema")
            tables = db_design.get("tables", [])
            for table in tables:
                with st.expander(f"📋 Table: {table.get('name','')}"):
                    fields = table.get("fields", [])
                    if fields:
                        field_text = "\n".join(
                            f"{f['name']:25} {f.get('type','VARCHAR'):20} {f.get('constraints','')}"
                            for f in fields
                        )
                        st.code(f"CREATE TABLE {table['name']} (\n  {field_text}\n)", language="sql")
                    notes = table.get("notes", "")
                    if notes:
                        st.info(notes)

            migrations = db_design.get("migration_notes", "")
            if migrations:
                st.markdown("**Migration Notes:**")
                st.info(migrations)
        else:
            st.info("No DB data. Enable 'Include DB schema hints' option.")

    # ── Tab 5: Conflicts ───────────────────────────────────────────────────────
    with tabs[4]:
        conflicts = result.get("conflict_analysis", {})
        if conflicts:
            safe = conflicts.get("safe_to_implement", True)
            if safe:
                st.success("✅ No conflicts detected — safe to implement!")
            else:
                st.error("⚠️ Potential conflicts found — review before implementing.")

            conflict_list = conflicts.get("conflicts", [])
            for c in conflict_list:
                severity = c.get("severity", "low")
                severity_colors = {"high": "#f85149", "medium": "#f0883e", "low": "#10b981"}
                color = severity_colors.get(severity, "#8b949e")
                st.markdown(
                    f"""<div class='flow-card' style='border-left:3px solid {color}'>
                    <span style='color:{color};font-family:Space Mono;font-size:0.8rem;
                          text-transform:uppercase'>{severity} severity</span>
                    <p style='color:#e6edf3;margin:0.3rem 0'><b>{c.get("feature","")}</b></p>
                    <p style='color:#8b949e;font-size:0.85rem'>{c.get("description","")}</p>
                    <p style='color:#10b981;font-size:0.85rem'>💡 {c.get("resolution","")}</p>
                    </div>""",
                    unsafe_allow_html=True,
                )

            safe_list = conflicts.get("compatible_features", [])
            if safe_list:
                st.markdown("**Compatible with:**")
                for sf in safe_list:
                    st.markdown(
                        f"<span class='safe-tag feature-tag'>✅ {sf}</span>",
                        unsafe_allow_html=True,
                    )
        else:
            st.info("No conflict data. Enable 'Check for feature conflicts' option.")

    # ── Tab 6: Tests ───────────────────────────────────────────────────────────
    with tabs[5]:
        tests = result.get("test_strategy", {})
        if tests:
            st.markdown("### 🧪 Test Strategy")
            for test_type, cases in tests.items():
                st.markdown(f"**{test_type.replace('_', ' ').title()}**")
                if isinstance(cases, list):
                    for case in cases:
                        st.markdown(f"- {case}")
                else:
                    st.write(cases)
        else:
            st.info("No test data. Enable 'Include test strategy' option.")




def _render_code_block(code: str, lang: str = "python") -> str:
    if not code:
        return ""
    escaped = code.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f"<pre style='background:#161b22;padding:0.6rem;border-radius:6px;font-size:0.78rem;color:#00e5ff;overflow-x:auto;margin-top:0.5rem'><code>{escaped}</code></pre>"
