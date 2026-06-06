"""Project management API endpoints."""

import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException

router = APIRouter()

# Store projects as JSON files in a data directory
DATA_DIR = Path(os.getenv("STUDIO_DATA_DIR", Path(__file__).resolve().parent.parent.parent / "data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)
PROJECTS_DIR = DATA_DIR / "projects"
PROJECTS_DIR.mkdir(parents=True, exist_ok=True)


def _project_path(project_id: str) -> Path:
    return PROJECTS_DIR / f"{project_id}.json"


@router.get("/projects")
async def list_projects() -> list[dict[str, Any]]:
    """List all saved projects."""
    projects = []
    for f in sorted(PROJECTS_DIR.glob("*.json"), key=os.path.getmtime, reverse=True):
        try:
            data = json.loads(f.read_text())
            projects.append({
                "id": f.stem,
                "name": data.get("name", f.stem),
                "updated_at": data.get("updated_at", ""),
                "node_count": len(data.get("nodes", [])),
            })
        except (json.JSONDecodeError, KeyError):
            pass
    return projects


@router.get("/projects/{project_id}")
async def get_project(project_id: str) -> dict[str, Any]:
    """Get a project by ID."""
    path = _project_path(project_id)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Project not found")
    return json.loads(path.read_text())


@router.post("/projects")
async def create_project(project: dict[str, Any]) -> dict[str, Any]:
    """Create or update a project."""
    project_id = project.get("id") or str(uuid.uuid4())
    project["id"] = project_id
    project["updated_at"] = datetime.now(timezone.utc).isoformat()
    path = _project_path(project_id)
    path.write_text(json.dumps(project, indent=2))
    return project


@router.put("/projects/{project_id}")
async def update_project(project_id: str, project: dict[str, Any]) -> dict[str, Any]:
    """Update an existing project."""
    path = _project_path(project_id)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Project not found")
    project["id"] = project_id
    project["updated_at"] = datetime.now(timezone.utc).isoformat()
    path.write_text(json.dumps(project, indent=2))
    return project


@router.delete("/projects/{project_id}")
async def delete_project(project_id: str) -> dict[str, Any]:
    """Delete a project."""
    path = _project_path(project_id)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Project not found")
    path.unlink()
    return {"status": "ok"}


@router.post("/projects/export")
async def export_runner(graph: dict[str, Any]) -> dict[str, Any]:
    """Export a graph as a standalone runner.py script."""
    from ..compiler.graph_compiler import GraphCompiler

    compiler = GraphCompiler()
    script = compiler.compile_to_script(graph)
    return {"script": script}
