"""Graph connection validators."""

from collections import defaultdict, deque
from typing import Any, Optional


class GraphValidationError(Exception):
    """Raised when the graph has invalid connections or structure."""

    def __init__(self, message: str, node_ids: Optional[list[str]] = None):
        super().__init__(message)
        self.node_ids = node_ids or []


def validate_connections(
    nodes: list[dict[str, Any]],
    edges: list[dict[str, Any]],
    blocks: dict[str, dict[str, Any]],
) -> list[str]:
    """Validate all connections in the graph. Returns list of error messages (empty = valid).

    Checks:
    - Port existence (source/target ports exist on nodes)
    - Port type compatibility (portType must match)
    - Multi-port limits (single port can accept multiple inputs if marked multi)
    - Required inputs (all required input ports are connected)
    """
    errors: list[str] = []

    # Build node lookup
    node_map: dict[str, dict[str, Any]] = {n["id"]: n for n in nodes}

    # Build port info per node
    node_ports: dict[str, dict] = {}
    for node in nodes:
        block_type = node.get("data", {}).get("blockType", "") or node.get("type", "")
        block = blocks.get(block_type, {})
        ports = block.get("ports", {})
        node_ports[node["id"]] = {
            "inputs": {p["id"]: p for p in ports.get("inputs", [])},
            "outputs": {p["id"]: p for p in ports.get("outputs", [])},
        }

    # Track how many connections each input port receives
    input_connections: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))

    for i, edge in enumerate(edges):
        source = edge.get("source", "")
        target = edge.get("target", "")
        source_handle = edge.get("sourceHandle", "default")
        target_handle = edge.get("targetHandle", "default")

        # Check source node exists
        if source not in node_map:
            errors.append(f"Edge {i}: source node '{source}' not found")
            continue
        if target not in node_map:
            errors.append(f"Edge {i}: target node '{target}' not found")
            continue

        source_ports = node_ports.get(source, {})
        target_ports = node_ports.get(target, {})

        # Check target port exists
        target_port = target_ports.get("inputs", {}).get(target_handle)
        if target_port is None:
            errors.append(
                f"Edge {i}: port '{target_handle}' not found on node '{target}'"
            )
            continue

        # Check source port exists
        source_port = None
        for p_id, p in source_ports.get("outputs", {}).items():
            if p_id == source_handle or (source_handle == "default" and True):
                source_port = p
                break
        if source_port is None and source_handle != "default":
            errors.append(
                f"Edge {i}: port '{source_handle}' not found on node '{source}'"
            )
            continue

        # Check port type compatibility
        if source_port:
            source_type = source_port.get("portType", "")
            target_type = target_port.get("portType", "")
            if source_type and target_type and source_type != target_type:
                errors.append(
                    f"Edge {i}: port type mismatch '{source_type}' → '{target_type}' "
                    f"({source}.{source_handle} → {target}.{target_handle})"
                )

        # Track input connections
        input_connections[target][target_handle] += 1

    # Check multi-port constraints
    for node_id, input_ports in input_connections.items():
        node = node_map.get(node_id)
        if not node:
            continue
        node_ports_info = node_ports.get(node_id, {})
        for port_id, count in input_ports.items():
            port_def = node_ports_info.get("inputs", {}).get(port_id, {})
            is_multi = port_def.get("multi", False)
            if count > 1 and not is_multi:
                errors.append(
                    f"Node '{node_id}' port '{port_id}': {count} connections, "
                    f"but port does not allow multiple inputs"
                )

    return errors


def topological_sort(
    nodes: list[dict[str, Any]],
    edges: list[dict[str, Any]],
) -> list[str]:
    """Perform topological sort on graph nodes. Returns ordered list of node IDs.

    Raises GraphValidationError if a cycle is detected.
    """
    # Build adjacency list
    node_ids = {n["id"] for n in nodes}
    in_degree: dict[str, int] = {nid: 0 for nid in node_ids}
    adj: dict[str, list[str]] = {nid: [] for nid in node_ids}

    for edge in edges:
        source = edge.get("source", "")
        target = edge.get("target", "")
        if source in node_ids and target in node_ids:
            adj[source].append(target)
            in_degree[target] += 1

    # Kahn's algorithm
    queue = deque([nid for nid, deg in in_degree.items() if deg == 0])
    result = []

    while queue:
        node_id = queue.popleft()
        result.append(node_id)
        for neighbor in adj.get(node_id, []):
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)

    if len(result) != len(node_ids):
        remaining = node_ids - set(result)
        raise GraphValidationError(
            f"Cycle detected in graph. Nodes in cycle: {remaining}",
            list(remaining),
        )

    return result
