"""
Knowledge Management Page
View, search, and manage stored knowledge
"""

import streamlit as st
from utils.knowledge_base import KnowledgeBase
import json


def render():
    st.markdown("## 🧠 Knowledge Base Manager")
    st.markdown(
        "<p style='color:#8b949e'>View and manage all stored project knowledge, documents, and insights.</p>",
        unsafe_allow_html=True,
    )
    
    # Initialize knowledge base
    if "kb" not in st.session_state:
        st.session_state.kb = KnowledgeBase()
    
    kb = st.session_state.kb
    stats = kb.get_statistics()
    
    # Statistics dashboard
    st.markdown("### 📊 Knowledge Base Statistics")
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("📄 Documents", stats["total_documents"])
    with col2:
        st.metric("💡 Insights", stats["total_insights"])
    with col3:
        st.metric("🔄 Workflows", stats["total_workflows"])
    with col4:
        st.metric("💬 Chats", stats["total_conversations"])
    with col5:
        status = "✅ Active" if stats["has_project_context"] else "⚠️ Empty"
        st.metric("Status", status)
    
    st.markdown("---")
    
    # Tabs for different views
    tab1, tab2, tab3, tab4 = st.tabs(["📄 Documents", "💡 Insights", "🔄 Workflows", "🎯 Project Context"])
    
    with tab1:
        _render_documents_tab(kb)
    
    with tab2:
        _render_insights_tab(kb)
    
    with tab3:
        _render_workflows_tab(kb)
    
    with tab4:
        _render_context_tab(kb)
    
    st.markdown("---")
    
    # Danger zone
    st.markdown("### ⚠️ Danger Zone")
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown(
            "<p style='color:#f85149;font-size:13px;'>Clear all stored knowledge. This action cannot be undone!</p>",
            unsafe_allow_html=True
        )
    
    with col2:
        if st.button("🗑️ Clear Knowledge Base", type="primary", use_container_width=True):
            if st.session_state.get("confirm_clear"):
                kb.clear_all()
                st.session_state.uploaded_files = []
                st.session_state.features_index = {}
                st.session_state.project_context = ""
                st.session_state.flow_history = []
                st.session_state.confirm_clear = False
                st.success("✅ Knowledge base cleared successfully!")
                st.rerun()
            else:
                st.session_state.confirm_clear = True
                st.warning("⚠️ Click again to confirm deletion")


def _render_documents_tab(kb: KnowledgeBase):
    """Render documents tab"""
    documents = kb.get_all_documents()
    
    if not documents:
        st.info("📭 No documents stored yet. Upload files to get started!")
        return
    
    st.markdown(f"**Total Documents:** {len(documents)}")
    
    # Search
    search = st.text_input("🔍 Search documents", placeholder="Search by filename or content...")
    
    # Filter documents
    filtered_docs = documents
    if search:
        filtered_docs = [
            d for d in documents
            if search.lower() in d["filename"].lower() or search.lower() in d["content"].lower()
        ]
    
    # Display documents
    for doc in filtered_docs:
        with st.expander(f"📄 {doc['filename']} ({doc['file_type']})"):
            st.markdown(f"**Added:** {doc['added_at']}")
            st.markdown(f"**Size:** {len(doc['content'])} characters")
            
            if doc.get("metadata"):
                st.markdown("**Metadata:**")
                st.json(doc["metadata"])
            
            st.markdown("**Content Preview:**")
            st.code(doc["content"][:500] + "..." if len(doc["content"]) > 500 else doc["content"])


def _render_insights_tab(kb: KnowledgeBase):
    """Render insights tab"""
    data = kb._load_json(kb.insights_path)
    insights = data["insights"]
    
    if not insights:
        st.info("💡 No insights generated yet. Analyze features to generate insights!")
        return
    
    st.markdown(f"**Total Insights:** {len(insights)}")
    
    # Group by type
    insight_types = {}
    for insight in insights:
        itype = insight["type"]
        if itype not in insight_types:
            insight_types[itype] = []
        insight_types[itype].append(insight)
    
    # Display by type
    for itype, items in insight_types.items():
        st.markdown(f"### {itype.title()} ({len(items)})")
        
        for item in items:
            st.markdown(f"""
            <div style='background:#161b22;border-left:3px solid #a78bfa;padding:12px;
                        margin:8px 0;border-radius:8px;'>
                <div style='color:#8b949e;font-size:11px;'>{item['created_at']}</div>
                <div style='color:#e6edf3;font-size:13px;margin-top:6px;'>{item['content']}</div>
            </div>
            """, unsafe_allow_html=True)


def _render_workflows_tab(kb: KnowledgeBase):
    """Render workflows tab"""
    workflows = kb.get_all_workflows()
    
    if not workflows:
        st.info("🔄 No workflows stored yet. Analyze features to generate workflows!")
        return
    
    st.markdown(f"**Total Workflows:** {len(workflows)}")
    
    for workflow in workflows:
        with st.expander(f"🔄 {workflow['name']}"):
            st.markdown(f"**Created:** {workflow['created_at']}")
            
            if workflow.get("metadata"):
                st.markdown("**Metadata:**")
                st.json(workflow["metadata"])
            
            st.markdown("**Steps:**")
            for idx, step in enumerate(workflow["steps"], 1):
                st.markdown(f"""
                <div style='display:flex;gap:10px;margin:8px 0;'>
                    <div style='background:#00e5ff;color:#000;border-radius:4px;padding:4px 8px;
                                font-size:11px;font-weight:700;min-width:30px;text-align:center;'>
                        {idx}
                    </div>
                    <div style='flex:1;background:#161b22;padding:8px;border-radius:6px;'>
                        <div style='color:#e6edf3;font-size:13px;font-weight:600;'>{step.get('title', 'Step')}</div>
                        <div style='color:#8b949e;font-size:12px;margin-top:4px;'>{step.get('description', '')}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)


def _render_context_tab(kb: KnowledgeBase):
    """Render project context tab"""
    context = kb.get_project_context()
    
    if not context:
        st.info("🎯 No project context set yet. Upload and analyze files to build context!")
        return
    
    st.markdown("### Current Project Context")
    
    # Display context in organized sections
    if "project_type" in context:
        st.markdown(f"**Project Type:** {context['project_type']}")
    
    if "description" in context:
        st.markdown(f"**Description:** {context['description']}")
    
    if "technologies" in context:
        st.markdown("**Technologies:**")
        for tech in context["technologies"]:
            st.markdown(f"- {tech}")
    
    if "features" in context:
        st.markdown(f"**Features:** {len(context['features'])} identified")
        for feature in context["features"][:10]:
            st.markdown(f"- {feature}")
    
    # Full JSON view
    with st.expander("📋 View Full Context (JSON)"):
        st.json(context)
    
    # Update context
    st.markdown("---")
    st.markdown("### Update Project Context")
    
    new_description = st.text_area("Project Description", value=context.get("description", ""))
    new_type = st.text_input("Project Type", value=context.get("project_type", ""))
    
    if st.button("💾 Update Context"):
        kb.update_project_context({
            "description": new_description,
            "project_type": new_type
        })
        st.success("✅ Context updated!")
        st.rerun()
