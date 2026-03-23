"""
TinyDB Vector Storage Connector
Persistent document database for storing and searching project knowledge.
Pure Python - no dependency conflicts. Data survives restarts.
"""

import os
import hashlib
from typing import List, Dict
from pathlib import Path
from datetime import datetime

try:
    from tinydb import TinyDB, Query
    TINYDB_AVAILABLE = True
except ImportError:
    TINYDB_AVAILABLE = False

CHROMA_AVAILABLE = TINYDB_AVAILABLE  # alias used in upload_page

DB_PATH = str(Path("chroma_store") / "project_store.json")


def _get_db():
    Path("chroma_store").mkdir(exist_ok=True)
    return TinyDB(DB_PATH)


def store_document(filename: str, content: str, file_type: str, metadata: Dict = None) -> str:
    """Store a document persistently."""
    if not TINYDB_AVAILABLE:
        return ""
    
    doc_id = hashlib.md5(f"{filename}{content[:200]}".encode()).hexdigest()
    
    db = _get_db()
    Doc = Query()
    
    # Avoid duplicates
    if db.search(Doc.doc_id == doc_id):
        return doc_id
    
    db.insert({
        "doc_id": doc_id,
        "filename": filename,
        "content": content,
        "file_type": file_type,
        "added_at": datetime.now().isoformat(),
        "metadata": metadata or {}
    })
    
    return doc_id


def search_knowledge(query: str, n_results: int = 5, file_type: str = None) -> List[Dict]:
    """Simple keyword search across stored documents."""
    if not TINYDB_AVAILABLE:
        return []
    
    db = _get_db()
    Doc = Query()
    
    query_lower = query.lower()
    
    if file_type:
        results = db.search(Doc.file_type == file_type)
    else:
        results = db.all()
    
    # Score by keyword matches
    scored = []
    for doc in results:
        content_lower = doc.get("content", "").lower()
        filename_lower = doc.get("filename", "").lower()
        score = content_lower.count(query_lower) + (5 if query_lower in filename_lower else 0)
        if score > 0:
            scored.append((score, doc))
    
    scored.sort(key=lambda x: x[0], reverse=True)
    
    return [
        {
            "content": doc["content"][:500],
            "metadata": {"filename": doc["filename"], "file_type": doc["file_type"]},
            "score": score
        }
        for score, doc in scored[:n_results]
    ]


def get_all_documents() -> List[Dict]:
    """Get all stored documents."""
    if not TINYDB_AVAILABLE:
        return []
    
    db = _get_db()
    return [
        {
            "filename": d.get("filename", ""),
            "file_type": d.get("file_type", ""),
            "doc_id": d.get("doc_id", ""),
            "added_at": d.get("added_at", ""),
            "content_preview": d.get("content", "")[:200]
        }
        for d in db.all()
    ]


def get_stats() -> Dict:
    """Get storage statistics."""
    if not TINYDB_AVAILABLE:
        return {"available": False, "total_chunks": 0, "total_documents": 0}
    
    try:
        db = _get_db()
        total = len(db.all())
        return {
            "available": True,
            "total_chunks": total,
            "total_documents": total,
            "storage_path": DB_PATH
        }
    except Exception as e:
        return {"available": False, "error": str(e), "total_chunks": 0, "total_documents": 0}


def clear_all():
    """Clear all stored documents."""
    if not TINYDB_AVAILABLE:
        return
    db = _get_db()
    db.truncate()
