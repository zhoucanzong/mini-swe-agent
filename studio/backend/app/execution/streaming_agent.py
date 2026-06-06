"""StreamingAgent — extends DefaultAgent with event callbacks for real-time WebSocket updates.

Events emitted:
- query_start / query_complete
- action_start / action_complete
- step_start
- Submitted / LimitsExceeded / FormatError (mapped from exceptions)
"""

import json
import time
import traceback
from collections.abc import Callable
from typing import Any, Optional

from minisweagent.agents.default import DefaultAgent
from minisweagent.exceptions import FormatError, InterruptAgentFlow, LimitsExceeded, Submitted, TimeExceeded


class StreamingAgent(DefaultAgent):
    """Extends DefaultAgent to emit events during execution for real-time streaming.

    Usage:
        agent = StreamingAgent(
            LitellmModel(model_name="gpt-4o"),
            LocalEnvironment(),
            event_callback=my_async_callback,
            system_template="...",
            instance_template="{{ task }}",
        )
        result = agent.run("Fix the bug in app.py")
    """

    def __init__(self, *args, event_callback: Optional[Callable[[dict], None]] = None, **kwargs):
        """Initialize with an optional event_callback for streaming events.

        Args:
            event_callback: Called with event dicts for each lifecycle event.
            *args, **kwargs: Passed through to DefaultAgent.
        """
        super().__init__(*args, **kwargs)
        self._event_callback = event_callback
        self._step_count = 0

    def _emit(self, event_type: str, data: Optional[dict[str, Any]] = None) -> None:
        """Emit an event to the callback, if configured."""
        if self._event_callback is None:
            return

        event: dict[str, Any] = {
            "type": event_type,
            "timestamp": time.time(),
            "data": data or {},
        }

        # Add step context
        event["data"]["step"] = self._step_count
        event["data"]["n_calls"] = self.n_calls
        event["data"]["cost"] = self.cost

        try:
            self._event_callback(event)
        except Exception:
            pass

    def run(self, task: str = "", **kwargs) -> dict[str, Any]:
        """Run the agent with event streaming."""
        self._emit("execution_start", {"task": task})
        try:
            result = super().run(task, **kwargs)
            self._emit("execution_complete", {"result": result})
            return result
        except Exception as e:
            self._emit("execution_error", {
                "error": str(e),
                "traceback": traceback.format_exc(),
            })
            raise

    def step(self) -> list[dict]:
        """Execute one step with event emission."""
        self._step_count += 1
        self._emit("step_start", {"step": self._step_count})
        return super().step()

    def query(self) -> dict:
        """Query the model with before/after events."""
        self._emit("query_start")
        try:
            result = super().query()
            self._emit("query_complete", {
                "message": self._serialize_message(result),
                "n_calls": self.n_calls,
                "cost": self.cost,
            })
            return result
        except LimitsExceeded as e:
            self._emit("limits_exceeded", {"messages": [m for m in e.messages]})
            raise
        except TimeExceeded as e:
            self._emit("time_exceeded", {"messages": [m for m in e.messages]})
            raise

    def execute_actions(self, message: dict) -> list[dict]:
        """Execute actions with per-action events."""
        actions = message.get("extra", {}).get("actions", [])
        results = []

        for i, action in enumerate(actions):
            self._emit("action_start", {
                "action": action,
                "index": i,
                "total": len(actions),
            })
            try:
                result = self.env.execute(action)
                self._emit("action_complete", {
                    "action": action,
                    "result": result,
                    "index": i,
                })
                results.append(result)
            except Submitted as e:
                self._emit("submitted", {
                    "exit_status": "Submitted",
                    "submission": e.messages[0].get("extra", {}).get("submission", ""),
                })
                raise
            except Exception as e:
                self._emit("action_error", {
                    "action": action,
                    "error": str(e),
                    "index": i,
                })
                results.append({"output": str(e), "returncode": -1})

        return self.add_messages(
            *self.model.format_observation_messages(message, results, self.get_template_vars())
        )

    def handle_uncaught_exception(self, e: Exception) -> list[dict]:
        """Handle exceptions with event emission."""
        if isinstance(e, FormatError):
            self._emit("format_error", {"error": str(e)})
        else:
            self._emit("uncaught_exception", {
                "error": str(e),
                "traceback": traceback.format_exc(),
            })
        return super().handle_uncaught_exception(e)

    @staticmethod
    def _serialize_message(message: dict) -> dict[str, Any]:
        """Convert a message dict to a JSON-safe dict for event emission."""
        safe = {}
        for key, value in message.items():
            if key == "extra":
                extra = {}
                for ek, ev in value.items():
                    if ek == "actions":
                        extra[ek] = ev
                    elif isinstance(ev, (str, int, float, bool, type(None))):
                        extra[ek] = ev
                    else:
                        extra[ek] = str(ev)
                safe["extra"] = extra
            elif isinstance(value, (str, int, float, bool, type(None))):
                safe[key] = value
            else:
                safe[key] = str(value)
        return safe
