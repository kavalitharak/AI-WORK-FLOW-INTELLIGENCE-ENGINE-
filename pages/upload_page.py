"""
Upload Project Page
Supports:
1. Drag & drop file upload (individual files)
2. Local folder/file path input (recursive folder scanning)
Files stored permanently in TinyDB with full relative paths preserved.
"""

import streamlit as st
from pathlib import Path
from utils.file_processor import process_uploaded_files, scan_local_folder, SKIP_DIRS, SUPPORTED_EXTENSIONS
from utils.llm_client import index_project_context
from utils.project_store import save_file, get_all_files, get_full_context, get_filenames, clear_store, get_stats, save_features_index, delete_file

try:
    from tinydb import TinyDB, Query
    TINYDB_OK = True
except ImportError:
    TINYDB_OK = False


def _delete_single_file(filename: str):
    """Delete a single file from the persistent store."""
    delete_file(filename)
    all_stored = get_all_files()
    st.session_state.uploaded_files = [f["filename"] for f in all_stored]
    st.session_state.project_context = get_full_context()
    st.session_state.raw_files = {f["filename"]: f["content"] for f in all_stored}


def _load_stored_into_session():
    """On page load, restore stored files into session state if not already there."""
    stats = get_stats()
    if stats["available"] and stats["total"] > 0:
        stored_names = get_filenames()
        existing = set(st.session_state.get("uploaded_files", []))
        st.session_state.uploaded_files = list(existing | set(stored_names))
        if not st.session_state.get("project_context"):
            st.session_state.project_context = get_full_context()
        if not st.session_state.get("raw_files"):
            st.session_state.raw_files = {f["filename"]: f["content"] for f in get_all_files()}


def _store_and_index(file_contents: dict, project_desc: str = ""):
    """Shared logic: persist files to TinyDB, build context, run AI indexing (training)."""
    if not file_contents:
        st.warning("⚠️ No supported files found.")
        return

    import hashlib as _hl
    existing_files = {f["filename"]: f for f in get_all_files()}
    new_count = updated_count = skipped_count = 0

    with st.spinner(f"💾 Storing {len(file_contents)} file(s)..."):
        for fname, content in file_contents.items():
            file_ext = fname.rsplit(".", 1)[-1] if "." in fname else "txt"
            new_id = _hl.md5(f"{fname}{content[:300]}".encode()).hexdigest()
            if fname not in existing_files:
                new_count += 1
            elif existing_files[fname].get("doc_id") != new_id:
                updated_count += 1
            else:
                skipped_count += 1
            save_file(filename=fname, content=content, file_type=file_ext)

    context_parts = []
    if project_desc:
        context_parts.append(f"PROJECT DESCRIPTION:\n{project_desc}\n")
    all_stored = get_all_files()
    for stored in all_stored:
        context_parts.append(f"\n--- FILE: {stored['filename']} ---\n{stored['content']}\n")
    full_context = "\n".join(context_parts)

    st.session_state.uploaded_files = [f["filename"] for f in all_stored]
    st.session_state.project_context = full_context
    st.session_state.raw_files = {f["filename"]: f["content"] for f in all_stored}

    with st.spinner("🧠 AI is building feature index from ALL stored files..."):
        features = index_project_context(full_context)
        st.session_state.features_index = features
        save_features_index(features)

    new_stats = get_stats()
    parts = []
    if new_count:     parts.append(f"{new_count} new")
    if updated_count: parts.append(f"{updated_count} updated")
    if skipped_count: parts.append(f"{skipped_count} unchanged (skipped)")
    st.success(
        f"✅ Done! {', '.join(parts) or 'No changes'}. "
        f"Total: {new_stats['total']} file(s) in store. "
        f"🧠 AI trained on {len(features)} feature area(s)."
    )

    if features:
        st.markdown("### ⚡ Detected Feature Areas")
        cols = st.columns(3)
        for i, (feat_name, feat_data) in enumerate(features.items()):
            with cols[i % 3]:
                desc = feat_data.get("description", "")[:80]
                subs = feat_data.get("sub_features", [])
                st.markdown(
                    f"""<div class='flow-card'>
                    <span class='feature-tag'>⚡ {feat_name}</span><br>
                    <p style='color:#8b949e;font-size:0.8rem;margin:0.5rem 0'>{desc}</p>
                    {''.join(f"<span class='feature-tag sub-tag'>{s}</span>" for s in subs[:3])}
                    </div>""",
                    unsafe_allow_html=True,
                )


def render():
    _load_stored_into_session()
    stats = get_stats()

    st.markdown("## 📤 Upload Your Project")
    st.markdown(
        "<p style='color:#8b949e'>Upload individual files <b>or</b> enter a local folder path. "
        "Folders are scanned recursively — all sub-folders and files are stored with their "
        "full relative path. Files survive restarts and train the AI for conflict-safe suggestions.</p>",
        unsafe_allow_html=True,
    )

    # ── Persistent Storage Status + Clear All ─────────────────────────────────
    if stats["available"] and stats["total"] > 0:

        # Status bar + Clear All button
        col_status, col_clear = st.columns([4, 1])
        with col_status:
            st.markdown(f"""
            <div style='background:#0d1117;border:1px solid #10b981;border-radius:8px;
                        padding:12px 16px;'>
                <span style='color:#10b981;font-weight:700;font-size:13px;'>
                    💾 Persistent Store Active
                </span>
                <span style='color:#8b949e;font-size:12px;margin-left:12px;'>
                    {stats['total']} file(s) stored permanently — survives restarts
                </span>
            </div>
            """, unsafe_allow_html=True)
        with col_clear:
            if st.button("🗑️ Clear ALL", use_container_width=True, type="primary", key="clear_all_top"):
                st.session_state["confirm_clear_store"] = True

        # Confirm dialog
        if st.session_state.get("confirm_clear_store"):
            st.markdown("""
            <div style='background:#1a0a0a;border:2px solid #f85149;border-radius:8px;
                        padding:14px 18px;margin:10px 0;'>
                <span style='color:#f85149;font-weight:700;font-size:14px;'>
                    ⚠️ This will permanently delete ALL stored files and cannot be undone!
                </span>
            </div>
            """, unsafe_allow_html=True)
            col_yes, col_no, _ = st.columns([1, 1, 4])
            with col_yes:
                if st.button("✅ Yes, Delete All", use_container_width=True, key="confirm_yes_del"):
                    clear_store()
                    st.session_state.uploaded_files = []
                    st.session_state.project_context = ""
                    st.session_state.raw_files = {}
                    st.session_state.features_index = {}
                    st.session_state.flow_history = []
                    st.session_state.confirm_clear_store = False
                    st.success("✅ All stored files cleared.")
                    st.rerun()
            with col_no:
                if st.button("❌ Cancel", use_container_width=True, key="confirm_no_del"):
                    st.session_state.confirm_clear_store = False
                    st.rerun()

        # File list with individual delete + search
        with st.expander(f"📁 View & Manage {stats['total']} stored file(s)"):
            search_file = st.text_input("🔍 Filter files", placeholder="Type to filter...", key="file_filter")
            all_fnames = stats["filenames"]
            filtered = [f for f in all_fnames if search_file.lower() in f.lower()] if search_file else all_fnames

            st.markdown(
                f"<p style='color:#8b949e;font-size:12px;margin-bottom:8px;'>"
                f"Showing <b style='color:#00e5ff'>{len(filtered)}</b> of "
                f"<b style='color:#00e5ff'>{len(all_fnames)}</b> files</p>",
                unsafe_allow_html=True
            )

            for i, fname in enumerate(filtered):
                col_name, col_del = st.columns([6, 1])
                with col_name:
                    depth = fname.count("/")
                    indent = "\u00a0\u00a0" * depth
                    border_color = "#7c3aed" if depth > 0 else "#00e5ff"
                    st.markdown(
                        f"<div style='padding:5px 10px;background:#161b22;"
                        f"border-left:2px solid {border_color};"
                        f"border-radius:4px;margin:2px 0;'>"
                        f"<span style='color:#8b949e;font-size:11px;'>{indent}📄 {fname}</span></div>",
                        unsafe_allow_html=True,
                    )
                with col_del:
                    if st.button("🗑️", key=f"del_{i}", help=f"Delete {fname}"):
                        _delete_single_file(fname)
                        st.success(f"Deleted: {fname}")
                        st.rerun()

    # ── Two input modes ────────────────────────────────────────────────────────
    tab_upload, tab_local = st.tabs(["📤 Upload Files", "📂 Load from Local Path"])

    # ── Tab 1: File Uploader ───────────────────────────────────────────────────
    with tab_upload:
        col1, col2 = st.columns([2, 1])
        with col1:
            uploaded = st.file_uploader(
                "Drop files here",
                accept_multiple_files=True,
                type=[
                    "py", "js", "ts", "jsx", "tsx",
                    "md", "txt", "pdf", "docx",
                    "json", "yaml", "yml", "toml",
                    "env", "html", "css", "sql",
                    "csv", "xml", "htm",
                ],
                help="Upload individual files. All stored permanently.",
                label_visibility="collapsed",
            )
        with col2:
            st.markdown("""
            <div class='flow-card'>
            <h3>📋 Supported Types</h3>
            <div>
            <span class='feature-tag'>Python</span>
            <span class='feature-tag'>JavaScript</span>
            <span class='feature-tag'>TypeScript</span>
            <span class='feature-tag'>Markdown</span>
            <span class='feature-tag'>JSON/YAML</span>
            <span class='feature-tag'>ENV Files</span>
            <span class='feature-tag'>SQL</span>
            <span class='feature-tag'>HTML/CSS</span>
            <span class='feature-tag'>PDF</span>
            <span class='feature-tag'>DOCX</span>
            </div>
            </div>
            """, unsafe_allow_html=True)

        if uploaded:
            st.markdown("---")
            st.markdown(f"### 📦 {len(uploaded)} file(s) ready")
            cols = st.columns(3)
            for i, f in enumerate(uploaded):
                with cols[i % 3]:
                    st.markdown(
                        f"<div class='flow-card' style='padding:0.8rem'>"
                        f"<span style='color:#00e5ff;font-size:0.8rem'>📄 {f.name}</span><br>"
                        f"<span style='color:#8b949e;font-size:0.72rem'>{f.size/1024:.1f} KB</span>"
                        f"</div>",
                        unsafe_allow_html=True,
                    )

            project_desc = st.text_area(
                "Project Description (optional)",
                placeholder="e.g. 'E-commerce platform with React frontend, FastAPI backend, PostgreSQL DB.'",
                height=80,
            )

            if st.button("🚀 Store & Index Uploaded Files", use_container_width=True):
                try:
                    file_contents = process_uploaded_files(uploaded)
                    _store_and_index(file_contents, project_desc)
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
                    st.info("💡 Make sure your API key is set in Settings.")

    # ── Tab 2: Local Path ──────────────────────────────────────────────────────
    with tab_local:
        st.markdown(
            "<p style='color:#8b949e'>Enter a full local path to a <b>file</b> or <b>folder</b>. "
            "Folders are walked recursively. Files are stored with full relative paths and "
            "<b style='color:#10b981'>the AI is trained on all content</b> — no duplicates stored.</p>",
            unsafe_allow_html=True,
        )

        local_path = st.text_input(
            "Local path",
            placeholder=r"e.g. P:\MyProject  or  C:\myproject\src\auth.py",
            label_visibility="collapsed",
        )

        if local_path:
            p = Path(local_path.strip())
            if not p.exists():
                st.error(f"❌ Path not found: `{local_path}`")
            else:
                is_dir = p.is_dir()
                kind = "Folder" if is_dir else "File"
                st.markdown(
                    f"<div style='background:#0d1117;border:1px solid #00e5ff;border-radius:8px;"
                    f"padding:10px 14px;margin:8px 0;color:#00e5ff;font-size:13px;'>"
                    f"✅ Found — {kind}: <code>{p}</code></div>",
                    unsafe_allow_html=True,
                )

                if is_dir:
                    preview_files = []
                    for fp in p.rglob("*"):
                        if not fp.is_file():
                            continue
                        rel_parts = fp.relative_to(p).parts
                        if set(rel_parts[:-1]) & SKIP_DIRS:
                            continue
                        ext = fp.suffix.lstrip(".").lower()
                        if ext not in SUPPORTED_EXTENSIONS:
                            continue
                        preview_files.append(fp.relative_to(p).as_posix())

                    st.markdown(
                        f"<div style='color:#8b949e;font-size:13px;margin:8px 0;'>"
                        f"📊 <b>{len(preview_files)}</b> supported file(s) found across all sub-folders</div>",
                        unsafe_allow_html=True,
                    )

                    with st.expander("🔍 Preview folder structure"):
                        cols = st.columns(2)
                        for i, pf in enumerate(preview_files[:80]):
                            with cols[i % 2]:
                                depth = pf.count("/")
                                indent = "\u00a0\u00a0\u00a0" * depth
                                border = "#7c3aed" if depth > 0 else "#00e5ff"
                                st.markdown(
                                    f"<div style='padding:3px 8px;background:#161b22;"
                                    f"border-left:2px solid {border};"
                                    f"border-radius:3px;margin:2px 0;'>"
                                    f"<span style='color:#8b949e;font-size:11px;'>"
                                    f"{indent}📄 {pf}</span></div>",
                                    unsafe_allow_html=True,
                                )
                        if len(preview_files) > 80:
                            st.caption(f"... and {len(preview_files) - 80} more files")

                project_desc_local = st.text_area(
                    "Project Description (optional)",
                    placeholder="e.g. 'Real estate platform with Next.js frontend and Django backend.'",
                    height=80,
                    key="local_desc",
                )

                if st.button("🚀 Load, Store & Train AI from Path", use_container_width=True):
                    with st.spinner(f"📂 Scanning and training AI on `{local_path}`..."):
                        try:
                            file_contents = scan_local_folder(local_path.strip())
                            _store_and_index(file_contents, project_desc_local)
                        except Exception as e:
                            st.error(f"❌ {str(e)}")
        else:
            st.markdown("""
            <div class='flow-card'>
            <h3>💡 How folder loading works</h3>
            <ul style='color:#8b949e;line-height:2;'>
            <li>Paste any local path — a single file <b>or</b> an entire project folder</li>
            <li>Sub-folders are scanned recursively, preserving full path structure</li>
            <li>Files stored as <code>subfolder/nested/file.py</code> — exact structure kept</li>
            <li>Skips automatically: <code>node_modules</code>, <code>.git</code>, <code>__pycache__</code>, <code>venv</code>, <code>dist</code>, <code>build</code></li>
            <li>Works with any stack — React, Django, FastAPI, Next.js, Spring, etc.</li>
            </ul>
            </div>
            """, unsafe_allow_html=True)

    # ── Empty state ────────────────────────────────────────────────────────────
    if stats["total"] == 0:
        st.markdown("---")
        st.markdown("""
        <div class='flow-card'>
        <h3>🚀 Get Started</h3>
        <ol style='color:#8b949e;line-height:2'>
        <li>Use <b>Upload Files</b> tab to drag &amp; drop individual files</li>
        <li>Use <b>Load from Local Path</b> to paste a folder path like <code>P:\\MyProject</code></li>
        <li>Sub-folders scanned recursively — full path structure preserved</li>
        <li>AI indexes everything and builds a feature map</li>
        <li>Go to <b>Analyze Feature</b> to generate conflict-safe workflows</li>
        </ol>
        </div>
        """, unsafe_allow_html=True)
    elif stats["total"] > 0 and not st.session_state.get("uploaded_files"):
        st.info(f"✅ {stats['total']} file(s) already stored. Add more files above.")
