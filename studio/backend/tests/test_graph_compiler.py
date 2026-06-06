"""Tests for graph compiler."""

import pytest
from app.compiler.graph_compiler import GraphCompiler


def test_compile_empty_graph():
    compiler = GraphCompiler()
    config = compiler.compile({"nodes": [], "edges": []})
    assert "model" in config
    assert "environment" in config
    assert "agent" in config
    assert "task" in config


def test_compile_with_defaults():
    """Compile a minimal valid graph — should fill in defaults."""
    graph = {
        "nodes": [
            {
                "id": "agent1",
                "type": "agentNode",
                "data": {
                    "blockType": "default_agent",
                    "system_template": "You are helpful.",
                    "instance_template": "{{ task }}",
                    "label": "Default Agent",
                },
            },
        ],
        "edges": [],
    }
    compiler = GraphCompiler()
    config = compiler.compile(graph)
    assert config["model"]["_class"] == "minisweagent.models.litellm_model.LitellmModel"
    assert config["environment"]["_class"] == "minisweagent.environments.local.LocalEnvironment"


def test_compile_with_task_and_model():
    """Compile a graph with a task input and model connected to an agent."""
    graph = {
        "nodes": [
            {
                "id": "task1",
                "type": "taskInputNode",
                "data": {"blockType": "task_input", "task": "Fix the bug", "label": "Task"},
            },
            {
                "id": "model1",
                "type": "modelNode",
                "data": {"blockType": "litellm_model", "model_name": "gpt-4o", "label": "Model"},
            },
            {
                "id": "env1",
                "type": "environmentNode",
                "data": {"blockType": "local_env", "cwd": "/tmp", "label": "Local"},
            },
            {
                "id": "agent1",
                "type": "agentNode",
                "data": {
                    "blockType": "default_agent",
                    "system_template": "You are helpful.",
                    "instance_template": "{{ task }}",
                    "label": "Agent",
                },
            },
        ],
        "edges": [
            {"source": "model1", "target": "agent1", "sourceHandle": "model_out", "targetHandle": "model_in"},
            {"source": "env1", "target": "agent1", "sourceHandle": "env_out", "targetHandle": "env_in"},
        ],
    }
    compiler = GraphCompiler()
    config = compiler.compile(graph)
    # Task should be resolved from task1 (terminal node)
    assert config["task"] == "Fix the bug"
    # Model should come from model1
    assert config["model"]["model_name"] == "gpt-4o"
    # Environment should come from env1
    assert config["environment"]["cwd"] == "/tmp"


def test_compile_to_script():
    """Ensure compile_to_script produces valid Python code."""
    compiler = GraphCompiler()
    graph = {"nodes": [], "edges": []}
    script = compiler.compile_to_script(graph)
    assert "import " in script
    assert "DefaultAgent" in script
    assert "agent.run" in script


def test_flow_detection_sequential():
    """Detect sequential flow block in graph."""
    graph = {
        "nodes": [
            {
                "id": "flow1",
                "type": "flowNode",
                "data": {"blockType": "sequential_flow", "label": "Sequential"},
            },
        ],
        "edges": [],
    }
    compiler = GraphCompiler()
    config = compiler.compile(graph)
    assert config.get("flow") is not None
    assert config["flow"]["type"] == "sequential_flow"
