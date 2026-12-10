# Copyright (c) Microsoft. All rights reserved.
"""Read-only onboarding tools and fictional Contoso data for the Lesson 9 sample agent.

Every person, team, learning path and checklist item below is made up. The tools only read this
in-memory data: nothing is written, sent or deleted. That matters for optimization, because the
agent optimizer can call your agent's tools with the agent's permissions while it evaluates
candidates. Never point an optimizer-ready agent at tools that change real systems.

The docstrings are the tool descriptions the model sees, and they are deliberately vague so the
optimizer has something to improve. They must match .agent_configs/baseline/tools.json; a test in
this course checks that.
"""

import json

from agent_framework import tool

EMPLOYEES = [
    {"name": "Priya Raman", "team": "Platform Engineering", "skills": ["python", "azure functions", "observability"]},
    {"name": "Marcus Oyelaran", "team": "Data Platform", "skills": ["sql", "spark", "data modeling"]},
    {"name": "Hana Kobayashi", "team": "Web Experience", "skills": ["typescript", "react", "accessibility"]},
    {"name": "Tomas Herrera", "team": "Security Engineering", "skills": ["threat modeling", "secrets management", "python"]},
    {"name": "Grace Okafor", "team": "Developer Experience", "skills": ["git", "ci/cd", "testing"]},
    {"name": "Liam Fischer", "team": "Platform Engineering", "skills": ["kubernetes", "azure", "terraform"]},
]

LEARNING_PATHS = {
    "python": {
        "title": "Python services at Contoso",
        "total_hours": 8,
        "steps": [
            "Set up Python 3.13 with the team template (1 h)",
            "Build and test a small HTTP service (3 h)",
            "Add logging and metrics with the platform library (2 h)",
            "Deploy the service to the sandbox environment (2 h)",
        ],
    },
    "azure": {
        "title": "Azure for Contoso backend developers",
        "total_hours": 10,
        "steps": [
            "Azure fundamentals and the Contoso subscription layout (2 h)",
            "Deploy an app to Azure Container Apps with azd (3 h)",
            "Keep secrets in Key Vault with a managed identity (2 h)",
            "Monitor the app with Application Insights (3 h)",
        ],
    },
    "git": {
        "title": "Git and pull requests the Contoso way",
        "total_hours": 4,
        "steps": [
            "Branching model and commit conventions (1 h)",
            "Open your first pull request (1 h)",
            "Code review etiquette and checklists (2 h)",
        ],
    },
    "testing": {
        "title": "Testing practices for services",
        "total_hours": 6,
        "steps": [
            "Unit tests with fixtures and fakes (2 h)",
            "Contract tests for service boundaries (2 h)",
            "Run the pipeline quality gates locally (2 h)",
        ],
    },
    "security": {
        "title": "Secure coding basics",
        "total_hours": 5,
        "steps": [
            "Threat modeling in 30 minutes (1 h)",
            "Secrets and configuration hygiene (2 h)",
            "Dependency and supply chain checks (2 h)",
        ],
    },
}

CHECKLISTS = {
    ("backend", 1): [
        "Request access to the contoso-platform repository",
        "Complete the Secure coding basics training",
        "Deploy the hello-service sample to the sandbox",
        "Book a 1:1 with your onboarding buddy",
    ],
    ("backend", 2): [
        "Pick up a starter ticket labelled good-first-issue",
        "Shadow one on-call handover",
        "Add a unit test to hello-service",
        "Present your first pull request at the team demo",
    ],
    ("frontend", 1): [
        "Install the design-system package and run Storybook locally",
        "Complete the Accessibility essentials training",
        "Fix one starter accessibility bug",
        "Book a 1:1 with your onboarding buddy",
    ],
    ("frontend", 2): [
        "Build one component from the design backlog",
        "Pair with a reviewer on your first pull request",
        "Add a visual regression test",
        "Present your component at the team demo",
    ],
    ("data", 1): [
        "Get read access to the sandbox warehouse",
        "Run the sample ingestion pipeline end to end",
        "Complete the Data handling and privacy training",
        "Book a 1:1 with your onboarding buddy",
    ],
    ("data", 2): [
        "Add one data quality check to the sample pipeline",
        "Review the lineage diagram with a teammate",
        "Document one dataset in the catalog",
        "Present your pipeline change at the team demo",
    ],
}


def _find_key(text, keys):
    """Return the first key that appears in text (or contains it), ignoring case."""
    needle = text.strip().lower()
    for key in keys:
        if key in needle or (needle and needle in key):
            return key
    return None


@tool(approval_mode="never_require")
def find_colleagues(skill: str) -> str:
    """Search the directory."""
    needle = skill.strip().lower()
    matches = [
        person
        for person in EMPLOYEES
        if any(needle and (needle in known or known in needle) for known in person["skills"])
    ]
    if not matches:
        return json.dumps({"matches": [], "message": f"Nobody in the directory lists '{skill}'."})
    return json.dumps({"matches": matches})


@tool(approval_mode="never_require")
def find_learning_path(topic: str) -> str:
    """Look up learning material."""
    key = _find_key(topic, LEARNING_PATHS)
    if key is None:
        return json.dumps(
            {
                "found": False,
                "message": f"No learning path covers '{topic}'.",
                "available_topics": sorted(LEARNING_PATHS),
            }
        )
    return json.dumps({"found": True, **LEARNING_PATHS[key]})


@tool(approval_mode="never_require")
def get_onboarding_checklist(role: str, week: int) -> str:
    """Get onboarding tasks."""
    roles = sorted({known_role for known_role, _ in CHECKLISTS})
    key = _find_key(role, roles)
    items = CHECKLISTS.get((key, week)) if key else None
    if items is None:
        return json.dumps(
            {
                "found": False,
                "message": f"No checklist for role '{role}' in week {week}.",
                "available_roles": roles,
                "available_weeks": [1, 2],
            }
        )
    return json.dumps({"found": True, "role": key, "week": week, "items": items})


TOOLS = [find_colleagues, find_learning_path, get_onboarding_checklist]
