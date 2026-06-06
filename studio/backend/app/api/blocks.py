"""Block registry API endpoints."""

import importlib
from typing import Any, Optional

from fastapi import APIRouter, HTTPException

from ..blocks.registry import BlockRegistry, get_block_registry

router = APIRouter()


@router.get("/blocks")
async def list_blocks(category: Optional[str] = None) -> list[dict[str, Any]]:
    """List all registered blocks, optionally filtered by category."""
    registry = get_block_registry()
    blocks = registry.list_blocks()
    if category:
        blocks = [b for b in blocks if b.get("category") == category]
    return blocks


@router.get("/blocks/categories")
async def list_categories() -> list[str]:
    """List all block categories."""
    registry = get_block_registry()
    return registry.list_categories()


@router.get("/blocks/{block_type}")
async def get_block(block_type: str) -> dict[str, Any]:
    """Get a single block definition by its type identifier."""
    registry = get_block_registry()
    block = registry.get_block(block_type)
    if not block:
        raise HTTPException(status_code=404, detail=f"Block type '{block_type}' not found")
    return block


@router.post("/blocks/refresh")
async def refresh_blocks() -> dict[str, Any]:
    """Refresh the block registry (re-discover plugins and built-in blocks)."""
    registry = get_block_registry()
    registry.refresh()
    return {"status": "ok", "count": len(registry.list_blocks())}
