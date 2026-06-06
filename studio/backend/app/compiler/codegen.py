"""Code generation — produce a runnable Python script from compiled config."""

from textwrap import dedent
from typing import Any

DEFAULT_SCRIPT = '''"""Auto-generated runner script from mini-swe-agent-studio."""

import logging
import os
from pathlib import Path

import yaml

from minisweagent import package_dir
from minisweagent.agents.default import DefaultAgent

# --- Model ---
{model_import}
model = {model_class}(**{model_config})

# --- Environment ---
{env_import}
env = {env_class}(**{env_config})

# --- Agent ---
agent = DefaultAgent(model, env, **{agent_config})

# --- Run ---
result = agent.run(task={task_repr})
print("Exit status:", result.get("exit_status", "unknown"))
print("Submission:", result.get("submission", ""))
'''

SEQUENTIAL_SCRIPT = '''"""Auto-generated sequential flow runner from mini-swe-agent-studio."""

import logging
import traceback
from pathlib import Path

import yaml

from minisweagent import package_dir
from minisweagent.agents.default import DefaultAgent

# --- Model ---
{model_import}
model = {model_class}(**{model_config})

# --- Environment ---
{env_import}
env = {env_class}(**{env_config})

# --- Agents (sequential) ---
agent_configs = {agent_configs}
agents = [DefaultAgent(model, env, **cfg) for cfg in agent_configs]

# --- Run sequentially ---
results = []
for i, agent in enumerate(agents):
    print(f"\\n=== Agent {{i+1}}/{{len(agents)}} ===")
    try:
        result = agent.run(task={task_repr})
        results.append(result)
        print(f"Agent {{i+1}} exit status:", result.get("exit_status", "unknown"))
        print(f"Agent {{i+1}} submission:", result.get("submission", ""))
    except Exception as e:
        print(f"Agent {{i+1}} error:", e)
        results.append({{"exit_status": "error", "submission": str(e)}})

print("\\n=== All agents complete ===")
'''

PARALLEL_SCRIPT = '''"""Auto-generated parallel flow runner from mini-swe-agent-studio."""

import logging
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import yaml

from minisweagent import package_dir
from minisweagent.agents.default import DefaultAgent

# --- Model ---
{model_import}

# --- Environment ---
{env_import}

# --- Agents (parallel) ---
agent_configs = {agent_configs}

def run_agent(idx, cfg):
    """Run a single agent."""
    model = {model_class}(**{model_config})
    env = {env_class}(**{env_config})
    agent = DefaultAgent(model, env, **cfg)
    try:
        result = agent.run(task={task_repr})
        print(f"Agent {{idx+1}} exit:", result.get("exit_status", "unknown"))
        return result
    except Exception as e:
        print(f"Agent {{idx+1}} error:", e)
        return {{"exit_status": "error", "submission": str(e)}}

print(f"Running {{len(agent_configs)}} agents in parallel...")
with ThreadPoolExecutor(max_workers=len(agent_configs)) as executor:
    futures = {{executor.submit(run_agent, i, cfg): i for i, cfg in enumerate(agent_configs)}}
    for future in as_completed(futures):
        idx = futures[future]
        try:
            future.result()
        except Exception as e:
            print(f"Agent {{idx+1}} failed:", e)

print("\\n=== All agents complete ===")
'''

CONDITIONAL_SCRIPT = '''"""Auto-generated conditional flow runner from mini-swe-agent-studio."""

import logging
import traceback
from pathlib import Path

import yaml

from minisweagent import package_dir
from minisweagent.agents.default import DefaultAgent

# --- Model ---
{model_import}
model = {model_class}(**{model_config})

# --- Environment ---
{env_import}
env = {env_class}(**{env_config})

# --- Condition ---
condition = {condition_repr}

# --- Evaluate condition ---
if condition:
    print("Condition true, executing true-branch agent")
    agent = DefaultAgent(model, env, **{true_agent_config})
else:
    print("Condition false, executing false-branch agent")
    agent = DefaultAgent(model, env, **{false_agent_config})

# --- Run ---
result = agent.run(task={task_repr})
print("Exit status:", result.get("exit_status", "unknown"))
print("Submission:", result.get("submission", ""))
'''


def generate_runner_script(config: dict[str, Any]) -> str:
    """Generate a standalone Python runner script from compiled config.

    Args:
        config: Compiled configuration dict with model, env, agent, optional flow keys.

    Returns:
        Python source code as a string that can be saved as runner.py and executed.
    """
    model_config = config.get("model", {})
    env_config = config.get("environment", {})
    agent_config = config.get("agent", {})
    task = config.get("task", "")
    flow = config.get("flow")

    model_class = model_config.pop("_class", "minisweagent.models.litellm_model.LitellmModel")
    model_module, model_name = model_class.rsplit(".", 1)
    env_class = env_config.pop("_class", "minisweagent.environments.local.LocalEnvironment")
    env_module, env_name = env_class.rsplit(".", 1)

    kwargs = {
        "model_import": f"from {model_module} import {model_name}",
        "model_class": model_name,
        "model_config": repr(model_config),
        "env_import": f"from {env_module} import {env_name}",
        "env_class": env_name,
        "env_config": repr(env_config),
        "agent_config": repr(agent_config),
        "task_repr": repr(task),
    }

    if flow and flow.get("type") == "sequential_flow":
        template = SEQUENTIAL_SCRIPT
        kwargs["agent_configs"] = repr([agent_config])
    elif flow and flow.get("type") == "parallel_flow":
        template = PARALLEL_SCRIPT
        kwargs["agent_configs"] = repr([agent_config])
    elif flow and flow.get("type") == "conditional_flow":
        template = CONDITIONAL_SCRIPT
        cond = flow.get("config", {}).get("condition", "")
        kwargs["condition_repr"] = repr(cond)
        kwargs["true_agent_config"] = repr(agent_config)
        kwargs["false_agent_config"] = repr(agent_config)
    else:
        template = DEFAULT_SCRIPT

    return dedent(template.format(**kwargs))
