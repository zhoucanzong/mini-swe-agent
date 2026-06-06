"""Tests for block registry."""

from app.blocks.registry import BlockRegistry, get_block_registry


def test_block_registry_has_builtin_blocks():
    registry = BlockRegistry()
    blocks = registry.list_blocks()
    assert len(blocks) >= 10  # At least the built-in blocks

    block_types = {b["blockType"] for b in blocks}
    assert "litellm_model" in block_types
    assert "local_env" in block_types
    assert "default_agent" in block_types
    assert "task_input" in block_types


def test_block_registry_categories():
    registry = BlockRegistry()
    categories = registry.list_categories()
    assert "model" in categories
    assert "environment" in categories
    assert "agent" in categories


def test_get_block():
    registry = BlockRegistry()
    block = registry.get_block("litellm_model")
    assert block is not None
    assert block["category"] == "model"
    assert "ports" in block
    assert "configSchema" in block


def test_get_block_not_found():
    registry = BlockRegistry()
    assert registry.get_block("nonexistent") is None


def test_singleton():
    r1 = get_block_registry()
    r2 = get_block_registry()
    assert r1 is r2


def test_register_custom_block():
    registry = BlockRegistry()
    custom = {
        "blockType": "my_custom_model",
        "category": "model",
        "label": {"zh": "自定义", "en": "Custom"},
        "configSchema": {"type": "object", "properties": {}},
        "ports": {"inputs": [], "outputs": []},
        "pythonClass": "my.package.MyClass",
    }
    registry.register(custom)
    assert registry.get_block("my_custom_model") is not None
