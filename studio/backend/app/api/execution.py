"""WebSocket execution API."""

import asyncio
import importlib
import json
import os
import threading
import traceback
from typing import Any

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from ..compiler.graph_compiler import GraphCompiler
from ..compiler.validators import GraphValidationError
from ..execution.streaming_agent import StreamingAgent


def _instantiate_component(full_class_path: str, config: dict[str, Any]):
    """Dynamically import and instantiate a mini-swe-agent component from class path."""
    try:
        # Inject API credentials into environment before model instantiation
        if config.get("api_key"):
            os.environ["OPENAI_API_KEY"] = config["api_key"]
            os.environ["ANTHROPIC_API_KEY"] = config["api_key"]
            os.environ["GEMINI_API_KEY"] = config["api_key"]
            os.environ["DEEPSEEK_API_KEY"] = config["api_key"]
        if config.get("api_base"):
            os.environ["OPENAI_API_BASE"] = config["api_base"]
        # Allow unknown model cost (deepseek-v4-pro not in LiteLLM cost DB yet)
        os.environ["MSWEA_COST_TRACKING"] = "ignore_errors"

        module_name, class_name = full_class_path.rsplit(".", 1)
        module = importlib.import_module(module_name)
        cls = getattr(module, class_name)
        # Remove internal keys before passing to constructor, strip whitespace from strings
        clean_config = {}
        for k, v in config.items():
            if k.startswith("_") or k in ("blockType", "label", "api_key", "api_base"):
                continue
            clean_config[k] = v.strip() if isinstance(v, str) else v
        return cls(**clean_config)
    except Exception as e:
        raise RuntimeError(f"Failed to instantiate {full_class_path}: {e}") from e

router = APIRouter()

# Store active execution sessions
active_sessions: dict[str, WebSocket] = {}


class ExecutionManager:
    """Manages agent execution with WebSocket event streaming."""

    def __init__(self):
        self._executions: dict[str, dict[str, Any]] = {}

    async def execute(
        self,
        execution_id: str,
        graph: dict[str, Any],
        websocket: WebSocket,
    ) -> None:
        """Compile graph and run agent, streaming events via WebSocket."""
        try:
            # Phase 1: Compile
            await websocket.send_json({"type": "compile_start"})
            compiler = GraphCompiler()
            try:
                config = compiler.compile(graph)
            except GraphValidationError as compile_err:
                await websocket.send_json({
                    "type": "compile_error",
                    "error": str(compile_err),
                    "error_nodes": compile_err.node_ids,
                })
                return
            await websocket.send_json({"type": "compile_complete", "config": config})

            # Phase 2: Execute
            await websocket.send_json({"type": "execution_start"})

            # Instantiate model and environment from compiled config
            model_config = config.get("model", {})
            env_config = config.get("environment", {})
            agent_config = config.get("agent", {})

            model_class = model_config.pop("_class", "minisweagent.models.litellm_model.LitellmModel")
            env_class = env_config.pop("_class", "minisweagent.environments.local.LocalEnvironment")

            model = _instantiate_component(model_class, model_config)
            env = _instantiate_component(env_class, env_config)

            # Clean up internal keys from agent config
            agent_kwargs = {k: v for k, v in agent_config.items() if not k.startswith("_") and k != "blockType" and k != "label"}

            # Capture the running event loop for cross-thread event dispatch
            running_loop = asyncio.get_running_loop()

            def _on_agent_event(event: dict) -> None:
                """Thread-safe callback: schedule websocket send on the main event loop."""
                try:
                    running_loop.call_soon_threadsafe(
                        lambda e=event: asyncio.ensure_future(websocket.send_json(e))
                    )
                except Exception:
                    pass

            flow = config.get("flow")
            task = config.get("task", "")

            if flow:
                result = await self._execute_flow(flow, model, env, agent_kwargs, task, _on_agent_event, websocket, running_loop)
            else:
                agent = StreamingAgent(
                    model,
                    env,
                    event_callback=_on_agent_event,
                    **agent_kwargs,
                )

                self._executions[execution_id] = {"agent": agent, "status": "running"}

                result = await running_loop.run_in_executor(
                    None,
                    lambda: agent.run(task),
                )

            await websocket.send_json({"type": "execution_complete", "result": result})

        except Exception as e:
            await websocket.send_json({
                "type": "execution_error",
                "error": str(e),
                "traceback": traceback.format_exc(),
            })

    async def _execute_flow(
        self,
        flow: dict,
        model,
        env,
        agent_kwargs: dict,
        task: str,
        event_callback,
        websocket: WebSocket,
        running_loop,
    ) -> dict:
        """Execute a flow block (sequential, parallel, conditional)."""
        flow_type = flow.get("type", "")

        if flow_type == "sequential_flow":
            await websocket.send_json({"type": "flow_start", "data": {"type": "sequential"}})
            agent = StreamingAgent(model, env, event_callback=event_callback, **agent_kwargs)
            result = await running_loop.run_in_executor(None, lambda: agent.run(task))
            await websocket.send_json({"type": "flow_complete", "data": {"type": "sequential"}})
            return {"flow": "sequential", "agents": [result]}

        elif flow_type == "parallel_flow":
            await websocket.send_json({"type": "flow_start", "data": {"type": "parallel"}})
            # Run a single agent for now (true parallelism needs independent configs)
            agent = StreamingAgent(model, env, event_callback=event_callback, **agent_kwargs)
            result = await running_loop.run_in_executor(None, lambda: agent.run(task))
            await websocket.send_json({"type": "flow_complete", "data": {"type": "parallel"}})
            return {"flow": "parallel", "agents": [result]}

        elif flow_type == "conditional_flow":
            condition = flow.get("config", {}).get("condition", "")
            await websocket.send_json({"type": "flow_start", "data": {"type": "conditional", "condition": condition}})
            # Evaluate condition (simple Python expression)
            should_run = bool(condition.strip()) if condition else True
            if should_run:
                agent = StreamingAgent(model, env, event_callback=event_callback, **agent_kwargs)
                result = await running_loop.run_in_executor(None, lambda: agent.run(task))
            else:
                result = {"exit_status": "skipped", "submission": "Condition evaluated to False"}
            await websocket.send_json({"type": "flow_complete", "data": {"type": "conditional"}})
            return {"flow": "conditional", "result": result}

        else:
            agent = StreamingAgent(model, env, event_callback=event_callback, **agent_kwargs)
            return await running_loop.run_in_executor(None, lambda: agent.run(task))

    async def _send_event(self, websocket: WebSocket, event: dict[str, Any]) -> None:
        """Send an event to the WebSocket client."""
        try:
            await websocket.send_json(event)
        except Exception:
            pass

    def cancel(self, execution_id: str) -> None:
        """Cancel an active execution."""
        if execution_id in self._executions:
            self._executions[execution_id]["status"] = "cancelled"


execution_manager = ExecutionManager()


@router.websocket("/ws/execute/{execution_id}")
async def websocket_execute(websocket: WebSocket, execution_id: str):
    """WebSocket endpoint for streaming agent execution."""
    await websocket.accept()
    active_sessions[execution_id] = websocket

    try:
        # Receive compile request
        data = await websocket.receive_json()
        graph = data.get("graph", {})

        await execution_manager.execute(execution_id, graph, websocket)

    except WebSocketDisconnect:
        execution_manager.cancel(execution_id)
    except Exception as e:
        try:
            await websocket.send_json({"type": "error", "error": str(e)})
        except Exception:
            pass
    finally:
        active_sessions.pop(execution_id, None)
