"""
Prompt Templates
All LLM prompts for the Feature Flow AI system.
"""

import json


INDEX_PROJECT_PROMPT = """You are a senior software architect. Analyze the project codebase below and extract ALL feature areas.

For each feature you find:
1. Name it concisely (max 4 words)
2. Describe exactly what it does based on the actual code
3. List specific sub-features/capabilities found in the code
4. List the exact file paths that implement this feature

Return ONLY valid JSON in this exact format:
{
  "features": {
    "Feature Name": {
      "description": "What this feature does based on actual code found",
      "sub_features": ["sub1", "sub2", "sub3"],
      "files": ["exact/path/to/file.py", "another/file.js"],
      "tech_stack": ["Django", "React", "PostgreSQL"]
    }
  }
}

PROJECT CONTEXT:
"""


ANALYZE_FEATURE_PROMPT = """Return ONLY valid JSON matching this exact schema. Every field must be grounded in the actual project files provided:
{
  "codebase_analysis": {
    "detected_framework": "e.g. Django + React, FastAPI + Next.js, Spring Boot + Angular",
    "detected_db": "e.g. PostgreSQL, MongoDB, MySQL, SQLite",
    "detected_auth": "e.g. JWT, Session, OAuth2, None",
    "detected_patterns": ["e.g. MVC", "Repository pattern", "REST API"],
    "existing_models": ["list of model/schema names found in codebase"],
    "existing_routes": ["list of existing API routes/endpoints found"],
    "existing_components": ["list of UI components/pages found"],
    "relevant_files": ["files most relevant to the new feature"]
  },
  "workflow_steps": [
    {
      "step_number": 1,
      "type": "start|action|decision|integration|api|db|end",
      "title": "Concise step title",
      "description": "Exactly what to do — specific, not generic",
      "file_path": "exact/file/path/to/modify/or/create.py",
      "action": "CREATE_FILE | MODIFY_FILE | ADD_FUNCTION | ADD_CLASS | ADD_ROUTE | ADD_MODEL | ADD_COMPONENT",
      "code_hint": "actual function signature, class definition, or code snippet matching the project's style",
      "depends_on": [1, 2],
      "dependency_reason": "Why this step depends on the listed steps — e.g. 'needs User model from step 1'",
      "estimated_effort": "low|medium|high",
      "layer": "database|backend|api|frontend|config|test"
    }
  ],
  "dependency_graph": {
    "nodes": [
      {"id": 1, "label": "Step title", "layer": "database|backend|api|frontend", "file": "path/to/file.py"}
    ],
    "edges": [
      {"from": 1, "to": 2, "label": "Why step 2 needs step 1"}
    ]
  },
  "where_to_implement": {
    "summary": "One-line answer: exactly where in the project this feature lives",
    "layers": [
      {
        "layer": "Database",
        "file": "exact/models/file.py",
        "action": "CREATE | MODIFY",
        "reason": "Why this file — reference existing patterns",
        "confidence": "high|medium|low"
      }
    ],
    "do_not_touch": [
      {"file": "path/to/file.py", "reason": "Why this file must not be modified"}
    ]
  },
  "sub_feature_flows": {
    "SubFeatureName": {
      "steps": [
        {
          "title": "Step title",
          "description": "Specific action",
          "file_path": "exact/file/path.py",
          "code_hint": "code snippet",
          "depends_on_sub_steps": []
        }
      ]
    }
  },
  "ui_placement": {
    "primary_location": "Exact location based on actual UI files found (e.g. 'pages/dashboard/index.jsx > UserPanel component')",
    "secondary_locations": ["Other actual locations from the codebase"],
    "reasoning": "Why this placement — reference actual existing components/pages found",
    "navigation_path": "Exact path based on actual router/nav files found",
    "components": [
      {
        "file": "exact/path/to/component.jsx",
        "action": "CREATE | MODIFY",
        "purpose": "What this component does for the feature"
      }
    ]
  },
  "api_design": {
    "base_url": "Detected base URL from existing routes (e.g. /api/v1)",
    "endpoints": [
      {
        "method": "GET|POST|PUT|DELETE|PATCH",
        "path": "/api/v1/resource",
        "file_path": "exact/routes/file.py",
        "description": "What this endpoint does",
        "request_body": "{ field: type }",
        "response": "{ field: type }",
        "auth_required": true
      }
    ],
    "middleware": ["list middleware matching existing project patterns"]
  },
  "db_design": {
    "tables": [
      {
        "name": "table_name",
        "file_path": "exact/models/file.py",
        "action": "CREATE_TABLE | ADD_COLUMN | ADD_RELATION",
        "fields": [
          {"name": "field", "type": "VARCHAR(255)", "constraints": "NOT NULL"}
        ],
        "relations": ["ForeignKey to existing_table.id"],
        "notes": "Migration notes"
      }
    ],
    "migration_command": "Exact migration command for the detected framework (e.g. python manage.py makemigrations)"
  },
  "conflict_analysis": {
    "safe_to_implement": true,
    "conflicts": [
      {
        "feature": "Conflicting Feature Name",
        "severity": "high|medium|low",
        "affected_file": "exact/file/that/conflicts.py",
        "description": "Specific conflict — what line/function/model clashes",
        "resolution": "Exact code-level resolution"
      }
    ],
    "compatible_features": ["Feature1", "Feature2"],
    "shared_dependencies": ["models/user.py", "utils/auth.py"]
  },
  "test_strategy": {
    "test_file_path": "tests/test_feature_name.py",
    "unit_tests": ["Test case with exact function to test"],
    "integration_tests": ["Integration test with exact endpoint to test"],
    "e2e_tests": ["E2E scenario with exact user flow"]
  },
  "implementation_order": [
    "1. DB model first (file: models/x.py)",
    "2. Then API routes (file: routes/x.py)",
    "3. Then frontend component (file: components/x.jsx)"
  ],
  "full_summary": "Comprehensive markdown summary referencing actual files, patterns, and decisions"
}
"""


def build_index_prompt(context: str) -> str:
    return f"""{INDEX_PROJECT_PROMPT}

{context}

Remember: Return ONLY valid JSON. No prose, no markdown fences."""


def build_analyze_prompt(
    feature_name: str,
    feature_description: str,
    sub_features: list,
    project_context: str,
    features_index: dict,
    options: dict,
) -> str:
    """Build a deep, codebase-grounded analysis prompt."""

    # Build rich existing features summary with file-level detail
    existing_features_summary = ""
    if features_index:
        summaries = []
        for fname, fdata in list(features_index.items())[:25]:
            desc = fdata.get("description", "")
            subs = ", ".join(fdata.get("sub_features", [])[:5])
            files = ", ".join(fdata.get("files", [])[:5])
            tech = ", ".join(fdata.get("tech_stack", []))
            summaries.append(
                f"  FEATURE: {fname}\n"
                f"    Description: {desc[:120]}\n"
                f"    Sub-features: [{subs}]\n"
                f"    Files: [{files}]\n"
                f"    Tech: [{tech}]"
            )
        existing_features_summary = (
            "═══ EXISTING FEATURES — DO NOT BREAK ANY OF THESE ═══\n"
            + "\n\n".join(summaries)
        )

    # Pull stored context if session is empty
    try:
        from utils.project_store import get_full_context, get_stats
        store_stats = get_stats()
        if store_stats["available"] and store_stats["total"] > 0 and not project_context:
            project_context = get_full_context()
    except Exception:
        pass

    sub_features_str = (
        "\n".join(f"  [{i+1}] {sf}" for i, sf in enumerate(sub_features))
        if sub_features else "  (none specified — analyze the feature holistically)"
    )

    depth_instructions = {
        "Quick":         "Generate 5-8 high-level steps. Focus on the critical path only.",
        "Standard":      "Generate 8-12 steps. Cover all major implementation phases with file paths.",
        "Deep":          "Generate 12-18 steps. Include every file change, migration, and integration point.",
        "Comprehensive": "Generate 18-25 steps. Cover every detail: models, routes, components, tests, migrations, config changes, and deployment notes.",
    }
    depth_instruction = depth_instructions.get(options.get("depth", "Standard"), depth_instructions["Standard"])

    return f"""You are a senior software architect with 15 years of experience.
You have been given the COMPLETE source code of a real project below.

YOUR TASK: Generate a precise, accurate implementation workflow for the feature described.
Every step MUST reference actual files, functions, and patterns found in the codebase below.
DO NOT invent file paths or patterns that don't exist in the project.

═══ FEATURE TO IMPLEMENT ═══
Name: {feature_name}
Description: {feature_description or "Not provided — infer from feature name and codebase context"}
Sub-features to implement:
{sub_features_str}

═══ ANALYSIS OPTIONS ═══
Depth: {options.get("depth", "Standard")} — {depth_instruction}
Check conflicts: {options.get("check_conflicts", True)}
Suggest UI placement: {options.get("suggest_location", True)}
Include API design: {options.get("include_api", True)}
Include DB schema: {options.get("include_db", True)}
Include test strategy: {options.get("include_tests", False)}
Target module hint: {options.get("dashboard_hint") or "Not specified — detect from codebase"}

{existing_features_summary}

═══ FULL PROJECT CODEBASE ═══
Read every file below carefully before generating the workflow.
Detect: framework, DB, auth pattern, naming conventions, folder structure, existing models/routes/components.

{project_context}

═══ STRICT REQUIREMENTS ═══
1. CODEBASE FIRST: Read all files above. Detect the exact framework, DB, auth, and patterns used.
2. REAL FILE PATHS: Every workflow step must name the exact file to create or modify (use paths from the codebase).
3. REAL CODE: code_hint must match the project's actual language, framework, and naming style.
4. ADDITIVE ONLY: New code only. Never modify existing working logic — only extend it.
5. CONFLICT CHECK: Cross-reference every step against existing features. Flag any shared model/route/component.
6. SUB-FEATURE DETAIL: For EACH sub-feature listed, provide its own step-by-step breakdown.
7. CORRECT ORDER: Steps must be in correct dependency order (DB → backend → API → frontend → tests).
8. UI PLACEMENT: Reference actual page/component files found in the codebase for placement.
9. NO HALLUCINATION: If a file doesn't exist in the codebase, mark it as "CREATE" not "MODIFY".
10. MIGRATION: Include the exact migration command for the detected framework.

{ANALYZE_FEATURE_PROMPT}

Return ONLY valid JSON. No prose, no markdown fences, no explanation outside the JSON."""
