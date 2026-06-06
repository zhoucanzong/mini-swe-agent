"""Graph compiler — converts visual graph (nodes + edges) into executable mini-swe-agent config.

Flow:
  Nodes + Edges (JSON)
    → topological sort (Kahn's algorithm)
    → port type validation (model_config ↔ model_config)
    → component resolution (collect configs + connections)
    → config assembly (produce dict matching mini.py structure)
    → code generation (Jinja2 template → runner.py, referencing hello_world.py)
"""

from typing import Any, Optional

from .codegen import generate_runner_script
from .validators import GraphValidationError, topological_sort, validate_connections

# Port type routing: which port type goes into which config section
PORT_TYPE_ROUTES = {
    "model_config": "model",
    "environment_config": "environment",
    "agent_config": "agent",
    "template_config": "templates",
    "tool_config": "tools",
    "task_config": "task",
}

# Map target port IDs on the agent to agent config keys
TEMPLATE_PORT_MAP = {
    "system_template_in": "system_template",
    "instance_template_in": "instance_template",
}


class GraphCompiler:
    """Compiles a visual graph (nodes + edges) into a runnable mini-swe-agent config."""

    def __init__(self):
        from ..blocks.registry import get_block_registry

        self.registry = get_block_registry()

    def compile(self, graph: dict[str, Any]) -> dict[str, Any]:
        """Compile a graph into an executable config dict.

        Args:
            graph: {"nodes": [...], "edges": [...]}

        Returns:
            Compiled config dict ready for execution.

        Raises:
            GraphValidationError: if the graph has invalid structure.
        """
        nodes = graph.get("nodes", [])
        edges = graph.get("edges", [])

        # Build block type lookup
        blocks = {bt["blockType"]: bt for bt in self.registry.list_blocks()}

        # Step 1: Validate connections
        errors = validate_connections(nodes, edges, blocks)
        if errors:
            raise GraphValidationError(
                f"Connection validation failed with {len(errors)} error(s):\n" +
                "\n".join(f"  - {e}" for e in errors),
                self._find_error_nodes(nodes, errors),
            )

        # Step 2: Topological sort
        try:
            sorted_ids = topological_sort(nodes, edges)
        except GraphValidationError:
            raise

        # Step 3: Resolve components
        config = self._resolve_components(nodes, edges, sorted_ids, blocks)

        # Step 4: Assemble final config
        return self._assemble_config(config)

    def _resolve_components(
        self,
        nodes: list[dict[str, Any]],
        edges: list[dict[str, Any]],
        sorted_ids: list[str],
        blocks: dict[str, dict],
    ) -> dict[str, Any]:
        """Walk the graph in topological order and collect component configs."""
        node_map = {n["id"]: n for n in nodes}

        # Collect outputs by following edges
        resolved: dict[str, Any] = {
            "model": {},
            "environment": {},
            "agent": {},
            "templates": {},
            "tools": {},
            "task": "",
        }

        # Map to track what each node output connects to
        # edge: source → target means source output fills target input
        for edge in edges:
            source_id = edge.get("source", "")
            target_id = edge.get("target", "")
            source_handle = edge.get("sourceHandle", "default")
            target_handle = edge.get("targetHandle", "default")

            source_node = node_map.get(source_id)
            target_node = node_map.get(target_id)
            if not source_node or not target_node:
                continue

            source_block = blocks.get(self._get_block_type(source_node), {})
            target_block = blocks.get(self._get_block_type(target_node), {})

            # Determine port types
            source_port = self._find_port(source_block, "outputs", source_handle)
            target_port = self._find_port(target_block, "inputs", target_handle)

            if source_port and target_port:
                port_type = target_port.get("portType", "")
                route = PORT_TYPE_ROUTES.get(port_type, port_type)

                if route == "task":
                    resolved["task"] = source_node.get("data", {}).get("task", "")
                elif route == "templates":
                    # Map template port to agent config key (system_template / instance_template)
                    agent_key = TEMPLATE_PORT_MAP.get(target_handle, "system_template")
                    template_content = source_node.get("data", {}).get("content", "")
                    if template_content:
                        resolved["agent"][agent_key] = template_content
                elif route in ("model", "environment", "agent"):
                    # Merge source node data into target's config
                    resolved[route] = {
                        **resolved[route],
                        **source_node.get("data", {}),
                        "_class": source_block.get("pythonClass", ""),
                    }

        # Also collect data from nodes that have outputs but no outgoing edges
        # (they might be terminal nodes with useful config)
        for node_id in sorted_ids:
            node = node_map[node_id]
            block = blocks.get(self._get_block_type(node), {})
            block_type = node.get("data", {}).get("blockType", "")

            # Check if this node has no outgoing edges → terminal
            has_outgoing = any(e.get("source") == node_id for e in edges)
            if has_outgoing:
                continue

            python_class = block.get("pythonClass", "")
            category = block.get("category", "")
            config = node.get("data", {})

            if block_type in ("sequential_flow", "parallel_flow", "conditional_flow"):
                resolved["flow"] = {"type": block_type, "config": config}
            elif block_type == "task_input":
                resolved["task"] = config.get("task", "")
            elif python_class:
                if category == "model":
                    resolved["model"] = {**config, "_class": python_class}
                elif category == "environment":
                    resolved["environment"] = {**config, "_class": python_class}
                elif category == "agent":
                    resolved["agent"] = {**config, "_class": python_class}

        # Detect flow blocks and resolve their sub-agent chains
        resolved["flow"] = resolved.get("flow") or self._detect_flows(nodes, edges, node_map, blocks)

        return resolved

    def _detect_flows(
        self,
        nodes: list[dict[str, Any]],
        edges: list[dict[str, Any]],
        node_map: dict[str, dict],
        blocks: dict[str, dict],
    ) -> Optional[dict[str, Any]]:
        """Detect flow control blocks (sequential, parallel, conditional) in the graph."""
        for node in nodes:
            block_type = node.get("data", {}).get("blockType", "")
            if block_type in ("sequential_flow", "parallel_flow", "conditional_flow"):
                return {
                    "type": block_type,
                    "node_id": node["id"],
                    "config": node.get("data", {}),
                }
        return None

    @staticmethod
    def _get_block_type(node: dict) -> str:
        """Extract blockType from node data, falling back to node type."""
        return node.get("data", {}).get("blockType", "") or node.get("type", "")

    def _find_port(self, block: dict, direction: str, handle: str) -> Optional[dict]:
        """Find a port definition by direction ('inputs'/'outputs') and handle."""
        ports = block.get("ports", {}).get(direction, [])
        for port in ports:
            if port.get("id") == handle:
                return port
        # Fall back to first port if handle is "default"
        if handle == "default" and ports:
            return ports[0]
        return None

    def _assemble_config(self, resolved: dict[str, Any]) -> dict[str, Any]:
        """Assemble the final config dict, filling in defaults for missing components."""
        config = {
            "model": resolved.get("model") or {
                "model_name": "gpt-4o",
                "_class": "minisweagent.models.litellm_model.LitellmModel",
            },
            "environment": resolved.get("environment") or {
                "_class": "minisweagent.environments.local.LocalEnvironment",
            },
            "agent": resolved.get("agent") or {
                "system_template": "You are a helpful software engineering assistant.",
                "instance_template": "{{ task }}",
                "_class": "minisweagent.agents.default.DefaultAgent",
            },
            "task": resolved.get("task", ""),
        }
        if resolved.get("flow"):
            config["flow"] = resolved["flow"]
        return config

    def _find_error_nodes(
        self, nodes: list[dict[str, Any]], errors: list[str]
    ) -> list[str]:
        """Extract node IDs referenced in error messages."""
        error_nodes = set()
        for error in errors:
            for node in nodes:
                if node["id"] in error:
                    error_nodes.add(node["id"])
        return list(error_nodes)

    def compile_to_script(self, graph: dict[str, Any]) -> str:
        """Compile graph and generate a standalone runner.py script."""
        config = self.compile(graph)
        return generate_runner_script(config)
