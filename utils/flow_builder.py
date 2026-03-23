"""
Flow Graph Builder
Converts LLM analysis results into graph data structures
for visualization.
"""

from typing import Dict, List, Any


def build_flow_graph(result: dict, feature_name: str) -> dict:
    """
    Build a directed graph from workflow analysis result.
    Returns: {nodes: [...], edges: [...]}
    """
    nodes = []
    edges = []

    workflow_steps = result.get("workflow_steps", [])

    # Add main feature node
    nodes.append({
        "id": "root",
        "label": feature_name,
        "type": "root",
        "level": 0,
    })

    prev_id = "root"
    for i, step in enumerate(workflow_steps):
        node_id = f"step_{i}"
        nodes.append({
            "id": node_id,
            "label": step.get("title", f"Step {i+1}"),
            "description": step.get("description", ""),
            "type": step.get("type", "action"),
            "code_hint": step.get("code_hint", ""),
            "level": 1,
        })
        edges.append({
            "from": prev_id,
            "to": node_id,
            "label": "",
            "type": "flow",
        })
        prev_id = node_id

    # Sub-feature nodes
    sub_flows = result.get("sub_feature_flows", {})
    for j, (sf_name, sf_data) in enumerate(sub_flows.items()):
        sf_root_id = f"sf_{j}"
        nodes.append({
            "id": sf_root_id,
            "label": sf_name,
            "type": "sub_feature",
            "level": 2,
        })
        edges.append({
            "from": "root",
            "to": sf_root_id,
            "label": "includes",
            "type": "sub",
        })

        for k, step in enumerate(sf_data.get("steps", [])[:4]):
            step_id = f"sf_{j}_step_{k}"
            nodes.append({
                "id": step_id,
                "label": step.get("title", f"Step {k+1}"),
                "description": step.get("description", ""),
                "type": "action",
                "level": 3,
            })
            prev = sf_root_id if k == 0 else f"sf_{j}_step_{k-1}"
            edges.append({"from": prev, "to": step_id, "label": "", "type": "flow"})

    # Conflict nodes
    conflicts = result.get("conflict_analysis", {}).get("conflicts", [])
    for c in conflicts:
        c_id = f"conflict_{c.get('feature','').replace(' ','_')}"
        nodes.append({
            "id": c_id,
            "label": f"⚠️ {c.get('feature','')}",
            "type": "conflict",
            "severity": c.get("severity", "low"),
            "resolution": c.get("resolution", ""),
            "level": 1,
        })
        edges.append({
            "from": "root",
            "to": c_id,
            "label": f"{c.get('severity','?')} conflict",
            "type": "conflict",
        })

    return {"nodes": nodes, "edges": edges}


def get_node_color(node_type: str) -> str:
    """Return color for node type."""
    colors = {
        "root": "#00e5ff",
        "start": "#10b981",
        "action": "#4f46e5",
        "decision": "#f0883e",
        "integration": "#7c3aed",
        "api": "#0ea5e9",
        "db": "#06b6d4",
        "end": "#f85149",
        "sub_feature": "#a78bfa",
        "conflict": "#f85149",
    }
    return colors.get(node_type, "#8b949e")
