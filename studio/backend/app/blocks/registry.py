"""Block registry — plugin system for auto-discovering block definitions."""

import importlib
import importlib.metadata
from typing import Any, Optional

from .definitions import BUILTIN_BLOCKS


class BlockRegistry:
    """Central registry for all block (node) definitions.

    Blocks are auto-discovered from:
    1. Built-in definitions (definitions/__init__.py)
    2. mini-swe-agent Pydantic configs (via model_json_schema())
    3. Plugin packages via importlib.metadata.entry_points
    """

    def __init__(self):
        self._blocks: dict[str, dict[str, Any]] = {}
        self._load_builtin_blocks()
        self._discover_plugins()

    def _load_builtin_blocks(self) -> None:
        """Load built-in block definitions."""
        for block in BUILTIN_BLOCKS:
            self._blocks[block["blockType"]] = block

    def _discover_plugins(self) -> None:
        """Discover block plugins via entry_points."""
        try:
            entry_points = importlib.metadata.entry_points(group="mini_swe_agent_studio.blocks")
            for ep in entry_points:
                try:
                    block_def = ep.load()()
                    if isinstance(block_def, list):
                        for b in block_def:
                            self._blocks[b["blockType"]] = b
                    else:
                        self._blocks[block_def["blockType"]] = block_def
                except Exception:
                    pass
        except Exception:
            pass

    def list_blocks(self) -> list[dict[str, Any]]:
        """Get all registered blocks as a list."""
        return list(self._blocks.values())

    def list_categories(self) -> list[str]:
        """Get all unique categories."""
        categories = {b.get("category", "unknown") for b in self._blocks.values()}
        return sorted(categories)

    def get_block(self, block_type: str) -> Optional[dict[str, Any]]:
        """Get a specific block definition by its type."""
        return self._blocks.get(block_type)

    def register(self, block_def: dict[str, Any]) -> None:
        """Register a custom block definition."""
        self._blocks[block_def["blockType"]] = block_def

    def refresh(self) -> None:
        """Reload all blocks from scratch."""
        self._blocks.clear()
        self._load_builtin_blocks()
        self._discover_plugins()


# Singleton
_registry: Optional[BlockRegistry] = None


def get_block_registry() -> BlockRegistry:
    """Get the global block registry singleton."""
    global _registry
    if _registry is None:
        _registry = BlockRegistry()
    return _registry
