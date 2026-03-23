"""
Persistent Project Store
Uses TinyDB for permanent storage of all uploaded project files and context.
Data survives restarts. Only cleared on explicit user command.
"""

import hashlib
import json
from typing import List, Dict, Optional
from pathlib import Path
from datetime import datetime

try:
    from tinydb import TinyDB, Query
    STORE_AVAILABLE = True
except ImportError:
    STORE_AVAILABLE = False

STORE_DIR = Path("project_store")
STORE_DIR.mkdir(exist_ok=True)
DB_PATH = str(STORE_DIR / "knowledge.json")
FEATURES_PATH = str(STORE_DIR / "features_index.json")
WORKFLOWS_PATH = str(STORE_DIR / "workflows.json")


def _db() -> "TinyDB":
    return TinyDB(DB_PATH)


def save_file(filename: str, content: str, file_type: str) -> str:
    """Persist a file. Updates if filename exists with different content, skips if identical."""
    if not STORE_AVAILABLE:
        return ""
    doc_id = hashlib.md5(f"{filename}{content[:300]}".encode()).hexdigest()
    db = _db()
    Doc = Query()
    existing = db.search(Doc.filename == filename)
    if existing:
        if existing[0].get("doc_id") != doc_id:
            # Same filename, different content — update
            db.update(
                {"doc_id": doc_id, "content": content, "file_type": file_type,
                 "stored_at": datetime.now().isoformat()},
                Doc.filename == filename,
            )
        # else: identical content — skip
    else:
        db.insert({
            "doc_id": doc_id,
            "filename": filename,
            "content": content,
            "file_type": file_type,
            "stored_at": datetime.now().isoformat(),
        })
    return doc_id


def get_all_files() -> List[Dict]:
    """Return all stored files."""
    if not STORE_AVAILABLE:
        return []
    return _db().all()


def get_full_context() -> str:
    """Build full project context string from all stored files."""
    files = get_all_files()
    if not files:
        return ""
    parts = []
    for f in files:
        parts.append(f"--- FILE: {f['filename']} ---\n{f['content']}\n")
    return "\n".join(parts)


def get_filenames() -> List[str]:
    """Return list of all stored filenames."""
    return [f["filename"] for f in get_all_files()]


def clear_store():
    """Permanently delete all stored files. Only call on explicit user command."""
    if not STORE_AVAILABLE:
        return
    _db().truncate()


def delete_file(filename: str):
    """Delete a single file from the store by filename."""
    if not STORE_AVAILABLE:
        return
    Doc = Query()
    _db().remove(Doc.filename == filename)


def get_stats() -> Dict:
    """Return storage statistics."""
    if not STORE_AVAILABLE:
        return {"available": False, "total": 0}
    files = get_all_files()
    return {
        "available": True,
        "total": len(files),
        "filenames": [f["filename"] for f in files],
        "path": DB_PATH,
    }


# ── Features Index Persistence ─────────────────────────────────────────────────

def save_features_index(features: Dict) -> None:
    """Persist the AI-extracted features index to disk."""
    Path(FEATURES_PATH).write_text(json.dumps(features, indent=2), encoding="utf-8")


def get_features_index() -> Dict:
    """Load persisted features index. Returns empty dict if not found."""
    p = Path(FEATURES_PATH)
    if p.exists():
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


# ── Workflow History Persistence ───────────────────────────────────────────────

def save_workflow(feature_name: str, sub_features: List[str], result: Dict, timestamp: str) -> None:
    """Persist a workflow analysis result. Overwrites if same feature name exists."""
    p = Path(WORKFLOWS_PATH)
    data = []
    if p.exists():
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            data = []
    # Remove old entry for same feature (case-insensitive)
    data = [w for w in data if w.get("feature", "").lower() != feature_name.lower()]
    data.append({
        "feature": feature_name,
        "sub_features": sub_features,
        "result": result,
        "timestamp": timestamp,
    })
    p.write_text(json.dumps(data, indent=2), encoding="utf-8")


def get_all_workflows() -> List[Dict]:
    """Load all persisted workflow entries."""
    p = Path(WORKFLOWS_PATH)
    if p.exists():
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            pass
    return []


def get_workflow_by_name(feature_name: str) -> Optional[Dict]:
    """Find a previously analyzed workflow by feature name (case-insensitive)."""
    for w in get_all_workflows():
        if w.get("feature", "").lower() == feature_name.lower():
            return w
    return None


def delete_workflow(feature_name: str) -> None:
    """Delete a single workflow by feature name."""
    p = Path(WORKFLOWS_PATH)
    if not p.exists():
        return
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        data = [w for w in data if w.get("feature", "").lower() != feature_name.lower()]
        p.write_text(json.dumps(data, indent=2), encoding="utf-8")
    except Exception:
        pass


def clear_all_workflows() -> None:
    """Delete all saved workflow analyses."""
    p = Path(WORKFLOWS_PATH)
    if p.exists():
        p.write_text(json.dumps([], indent=2), encoding="utf-8")
