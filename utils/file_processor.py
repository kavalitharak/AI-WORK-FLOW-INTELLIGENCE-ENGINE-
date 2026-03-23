"""
File Processor Utility
Reads and extracts text content from uploaded files of various types.
Also supports reading directly from local folder paths (recursive).
"""

import io
import os
import json
from pathlib import Path
from typing import Dict
import streamlit as st


def process_uploaded_files(uploaded_files) -> Dict[str, str]:
    """
    Process a list of Streamlit uploaded file objects.
    Returns a dict: {filename: text_content}
    """
    results = {}

    for f in uploaded_files:
        fname = f.name
        ext = fname.lower().rsplit(".", 1)[-1] if "." in fname else ""

        try:
            content = _extract_content(f, ext, fname)
            if content:
                results[fname] = content
        except Exception as e:
            results[fname] = f"[Error reading file: {str(e)}]"

    return results


def _extract_content(f, ext: str, fname: str) -> str:
    """Extract text content based on file extension."""

    text_extensions = {
        "py", "js", "ts", "jsx", "tsx", "html", "css",
        "md", "txt", "env", "json", "yaml", "yml",
        "toml", "sql", "csv", "xml", "sh", "bash",
        "java", "cpp", "c", "h", "go", "rs", "rb",
        "php", "swift", "kt", "r", "ipynb",
    }

    if ext in text_extensions or ext == "":
        # Try to read as text
        try:
            raw = f.read()
            f.seek(0)
            return raw.decode("utf-8", errors="replace")
        except Exception:
            return f.read().decode("latin-1", errors="replace")

    elif ext == "pdf":
        return _extract_pdf(f)

    elif ext in ("docx", "doc"):
        return _extract_docx(f)

    else:
        # Try as text anyway
        try:
            raw = f.read()
            f.seek(0)
            return raw.decode("utf-8", errors="replace")
        except Exception:
            return f"[Binary file: {fname} - content not extractable as text]"


def _extract_pdf(f) -> str:
    """Extract text from PDF."""
    try:
        import pypdf
        reader = pypdf.PdfReader(io.BytesIO(f.read()))
        text_parts = []
        for page in reader.pages:
            text = page.extract_text()
            if text:
                text_parts.append(text)
        return "\n\n".join(text_parts) or "[PDF: no extractable text]"
    except ImportError:
        try:
            # Try pdfminer
            from pdfminer.high_level import extract_text as pdfminer_extract
            return pdfminer_extract(io.BytesIO(f.read()))
        except ImportError:
            raw = f.read()
            f.seek(0)
            return f"[PDF file - install pypdf or pdfminer.six to extract: pip install pypdf]"
    except Exception as e:
        return f"[PDF extraction error: {str(e)}]"


def _extract_docx(f) -> str:
    """Extract text from DOCX."""
    try:
        import docx
        doc = docx.Document(io.BytesIO(f.read()))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        return "\n\n".join(paragraphs) or "[DOCX: no text found]"
    except ImportError:
        return "[DOCX file - install python-docx to extract: pip install python-docx]"
    except Exception as e:
        return f"[DOCX extraction error: {str(e)}]"


SUPPORTED_EXTENSIONS = {
    "py", "js", "ts", "jsx", "tsx", "html", "css",
    "md", "txt", "env", "json", "yaml", "yml",
    "toml", "sql", "csv", "xml", "sh", "bash",
    "java", "cpp", "c", "h", "go", "rs", "rb",
    "php", "swift", "kt", "r", "ipynb", "pdf", "docx",
}

SKIP_DIRS = {
    "node_modules", ".git", "__pycache__", ".venv", "venv",
    "env", ".env", "dist", "build", ".next", ".nuxt",
    ".idea", ".vscode", "coverage", ".pytest_cache",
}


def scan_local_folder(folder_path: str) -> Dict[str, str]:
    """
    Recursively scan a local folder path.
    Returns {relative_path: text_content} preserving full folder structure.
    e.g. 'src/components/Button.jsx' -> content
    """
    root = Path(folder_path)
    if not root.exists():
        raise FileNotFoundError(f"Path does not exist: {folder_path}")
    if not root.is_dir():
        # Single file path given
        content = _read_local_file(root)
        return {root.name: content} if content else {}

    results = {}
    for filepath in root.rglob("*"):
        if not filepath.is_file():
            continue
        # Skip unwanted directories
        parts = set(filepath.relative_to(root).parts[:-1])
        if parts & SKIP_DIRS:
            continue
        ext = filepath.suffix.lstrip(".").lower()
        if ext not in SUPPORTED_EXTENSIONS:
            continue
        # Preserve relative path with forward slashes
        rel_path = filepath.relative_to(root).as_posix()
        try:
            content = _read_local_file(filepath)
            if content:
                results[rel_path] = content
        except Exception as e:
            results[rel_path] = f"[Error reading: {str(e)}]"
    return results


def _read_local_file(filepath: Path) -> str:
    """Read a local file and return its text content."""
    ext = filepath.suffix.lstrip(".").lower()
    if ext == "pdf":
        with open(filepath, "rb") as f:
            return _extract_pdf(f)
    elif ext in ("docx", "doc"):
        with open(filepath, "rb") as f:
            return _extract_docx(f)
    else:
        try:
            return filepath.read_text(encoding="utf-8", errors="replace")
        except Exception:
            return filepath.read_text(encoding="latin-1", errors="replace")


def truncate_context(context: str, max_tokens: int = 6000) -> str:
    """
    Truncate context to roughly max_tokens (approximated as chars / 4).
    Keeps beginning and end of context (most important parts).
    """
    max_chars = max_tokens * 4
    if len(context) <= max_chars:
        return context

    # Keep first 60% and last 40%
    first_part = int(max_chars * 0.6)
    last_part = max_chars - first_part

    return (
        context[:first_part]
        + f"\n\n... [CONTEXT TRUNCATED - {len(context) - max_chars} chars omitted] ...\n\n"
        + context[-last_part:]
    )
