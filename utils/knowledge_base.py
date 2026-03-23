"""
Persistent Knowledge Base System
Stores and manages project knowledge across sessions
"""

import json
import os
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any
import hashlib


class KnowledgeBase:
    def __init__(self, storage_path: str = "knowledge_store"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(exist_ok=True)
        
        self.documents_path = self.storage_path / "documents.json"
        self.insights_path = self.storage_path / "insights.json"
        self.workflows_path = self.storage_path / "workflows.json"
        self.chat_history_path = self.storage_path / "chat_history.json"
        
        self._initialize_storage()
    
    def _initialize_storage(self):
        """Initialize storage files if they don't exist"""
        if not self.documents_path.exists():
            self._save_json(self.documents_path, {"documents": [], "metadata": {}})
        
        if not self.insights_path.exists():
            self._save_json(self.insights_path, {"insights": [], "project_context": {}})
        
        if not self.workflows_path.exists():
            self._save_json(self.workflows_path, {"workflows": [], "architecture": {}})
        
        if not self.chat_history_path.exists():
            self._save_json(self.chat_history_path, {"conversations": []})
    
    def _save_json(self, path: Path, data: Dict):
        """Save data to JSON file"""
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def _load_json(self, path: Path) -> Dict:
        """Load data from JSON file"""
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _generate_doc_id(self, filename: str, content: str) -> str:
        """Generate unique document ID"""
        return hashlib.md5(f"{filename}{content[:100]}".encode()).hexdigest()
    
    def add_document(self, filename: str, content: str, file_type: str, metadata: Dict = None):
        """Add document to knowledge base"""
        data = self._load_json(self.documents_path)
        
        doc_id = self._generate_doc_id(filename, content)
        
        # Check if document already exists
        existing = [d for d in data["documents"] if d["id"] == doc_id]
        if existing:
            return doc_id
        
        document = {
            "id": doc_id,
            "filename": filename,
            "content": content,
            "file_type": file_type,
            "added_at": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        
        data["documents"].append(document)
        self._save_json(self.documents_path, data)
        
        return doc_id
    
    def get_all_documents(self) -> List[Dict]:
        """Get all stored documents"""
        data = self._load_json(self.documents_path)
        return data["documents"]
    
    def add_insight(self, insight_type: str, content: str, related_docs: List[str] = None):
        """Add insight to knowledge base"""
        data = self._load_json(self.insights_path)
        
        insight = {
            "id": hashlib.md5(f"{insight_type}{content}".encode()).hexdigest(),
            "type": insight_type,
            "content": content,
            "related_documents": related_docs or [],
            "created_at": datetime.now().isoformat()
        }
        
        data["insights"].append(insight)
        self._save_json(self.insights_path, data)
    
    def update_project_context(self, context: Dict):
        """Update project context"""
        data = self._load_json(self.insights_path)
        data["project_context"].update(context)
        self._save_json(self.insights_path, data)
    
    def get_project_context(self) -> Dict:
        """Get project context"""
        data = self._load_json(self.insights_path)
        return data["project_context"]
    
    def add_workflow(self, workflow_name: str, steps: List[Dict], metadata: Dict = None):
        """Add workflow to knowledge base"""
        data = self._load_json(self.workflows_path)
        
        workflow = {
            "id": hashlib.md5(workflow_name.encode()).hexdigest(),
            "name": workflow_name,
            "steps": steps,
            "metadata": metadata or {},
            "created_at": datetime.now().isoformat()
        }
        
        data["workflows"].append(workflow)
        self._save_json(self.workflows_path, data)
    
    def get_all_workflows(self) -> List[Dict]:
        """Get all workflows"""
        data = self._load_json(self.workflows_path)
        return data["workflows"]
    
    def add_chat_message(self, role: str, message: str, context: Dict = None):
        """Add chat message to history"""
        data = self._load_json(self.chat_history_path)
        
        chat_entry = {
            "role": role,
            "message": message,
            "context": context or {},
            "timestamp": datetime.now().isoformat()
        }
        
        data["conversations"].append(chat_entry)
        self._save_json(self.chat_history_path, data)
    
    def get_chat_history(self, limit: int = 50) -> List[Dict]:
        """Get recent chat history"""
        data = self._load_json(self.chat_history_path)
        return data["conversations"][-limit:]
    
    def clear_all(self):
        """Clear entire knowledge base"""
        self._save_json(self.documents_path, {"documents": [], "metadata": {}})
        self._save_json(self.insights_path, {"insights": [], "project_context": {}})
        self._save_json(self.workflows_path, {"workflows": [], "architecture": {}})
        self._save_json(self.chat_history_path, {"conversations": []})
    
    def get_statistics(self) -> Dict:
        """Get knowledge base statistics"""
        docs = self._load_json(self.documents_path)
        insights = self._load_json(self.insights_path)
        workflows = self._load_json(self.workflows_path)
        chats = self._load_json(self.chat_history_path)
        
        return {
            "total_documents": len(docs["documents"]),
            "total_insights": len(insights["insights"]),
            "total_workflows": len(workflows["workflows"]),
            "total_conversations": len(chats["conversations"]),
            "has_project_context": bool(insights["project_context"])
        }
