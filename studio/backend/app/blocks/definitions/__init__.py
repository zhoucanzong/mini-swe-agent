"""Built-in block definitions for mini-swe-agent-studio.

Each block definition mirrors a mini-swe-agent component with:
- blockType: unique identifier
- category: model | environment | agent | template | flow | tool
- label: Chinese + English display name
- configSchema: JSON Schema for configuration (auto-generated from Pydantic or hand-written)
- ports: input/output port definitions
- pythonClass: fully qualified class path for runtime import
"""

BUILTIN_BLOCKS: list[dict] = [
    # ========== Model Blocks ==========
    {
        "blockType": "litellm_model",
        "category": "model",
        "label": {"zh": "LiteLLM 模型", "en": "LiteLLM Model"},
        "description": {
            "zh": "通过 LiteLLM 调用大语言模型，支持 OpenAI / Anthropic / Google 等多提供商",
            "en": "Call LLMs via LiteLLM, supports OpenAI/Anthropic/Google and more",
        },
        "configSchema": {
            "type": "object",
            "properties": {
                "model_name": {
                    "type": "string",
                    "title": "模型名称 / Model Name",
                    "default": "gpt-4o",
                    "description": "e.g., gpt-4o, claude-sonnet-4-6, gemini-2.5-pro",
                },
                "api_key": {
                    "type": "string",
                    "title": "API Key",
                    "default": "",
                    "description": "留空则从环境变量读取 (OPENAI_API_KEY / ANTHROPIC_API_KEY 等)",
                },
                "api_base": {
                    "type": "string",
                    "title": "API Base URL",
                    "default": "",
                    "description": "自定义 API 地址，留空则用官方地址",
                },
                "temperature": {"type": "number", "title": "温度", "default": 0.0, "minimum": 0, "maximum": 2},
            },
            "required": ["model_name"],
        },
        "ports": {
            "inputs": [],
            "outputs": [
                {"id": "model_out", "label": "Model", "portType": "model_config"},
            ],
        },
        "pythonClass": "minisweagent.models.litellm_model.LitellmModel",
    },
    {
        "blockType": "openrouter_model",
        "category": "model",
        "label": {"zh": "OpenRouter 模型", "en": "OpenRouter Model"},
        "description": {
            "zh": "通过 OpenRouter API 调用模型",
            "en": "Call models via OpenRouter API",
        },
        "configSchema": {
            "type": "object",
            "properties": {
                "model_name": {
                    "type": "string",
                    "title": "模型名称",
                    "default": "openai/gpt-4o",
                },
            },
            "required": ["model_name"],
        },
        "ports": {
            "inputs": [],
            "outputs": [
                {"id": "model_out", "label": "Model", "portType": "model_config"},
            ],
        },
        "pythonClass": "minisweagent.models.openrouter_model.OpenRouterModel",
    },
    {
        "blockType": "portkey_model",
        "category": "model",
        "label": {"zh": "Portkey 模型", "en": "Portkey Model"},
        "description": {
            "zh": "通过 Portkey 网关调用模型",
            "en": "Call models via Portkey gateway",
        },
        "configSchema": {
            "type": "object",
            "properties": {
                "model_name": {"type": "string", "title": "模型名称", "default": "gpt-4o"},
            },
            "required": ["model_name"],
        },
        "ports": {
            "inputs": [],
            "outputs": [
                {"id": "model_out", "label": "Model", "portType": "model_config"},
            ],
        },
        "pythonClass": "minisweagent.models.portkey_model.PortkeyModel",
    },
    {
        "blockType": "textbased_model",
        "category": "model",
        "label": {"zh": "文本模型", "en": "TextBased Model"},
        "description": {
            "zh": "纯文本补全模型，不使用工具调用",
            "en": "Pure text completion model, no tool calls",
        },
        "configSchema": {
            "type": "object",
            "properties": {
                "model_name": {"type": "string", "title": "模型名称", "default": "gpt-4o"},
            },
            "required": ["model_name"],
        },
        "ports": {
            "inputs": [],
            "outputs": [
                {"id": "model_out", "label": "Model", "portType": "model_config"},
            ],
        },
        "pythonClass": "minisweagent.models.litellm_textbased_model.LitellmTextbasedModel",
    },
    # ========== Environment Blocks ==========
    {
        "blockType": "local_env",
        "category": "environment",
        "label": {"zh": "本地环境", "en": "Local Environment"},
        "description": {
            "zh": "在本地机器上执行 bash 命令",
            "en": "Execute bash commands on the local machine",
        },
        "configSchema": {
            "type": "object",
            "properties": {
                "cwd": {"type": "string", "title": "工作目录", "default": ""},
                "timeout": {"type": "integer", "title": "超时(秒)", "default": 30},
            },
        },
        "ports": {
            "inputs": [],
            "outputs": [
                {"id": "env_out", "label": "Environment", "portType": "environment_config"},
            ],
        },
        "pythonClass": "minisweagent.environments.local.LocalEnvironment",
    },
    {
        "blockType": "docker_env",
        "category": "environment",
        "label": {"zh": "Docker 环境", "en": "Docker Environment"},
        "description": {
            "zh": "在 Docker 容器中执行命令",
            "en": "Execute commands in a Docker container",
        },
        "configSchema": {
            "type": "object",
            "properties": {
                "image": {"type": "string", "title": "镜像", "default": "ubuntu:22.04"},
            },
        },
        "ports": {
            "inputs": [],
            "outputs": [
                {"id": "env_out", "label": "Environment", "portType": "environment_config"},
            ],
        },
        "pythonClass": "minisweagent.environments.docker.DockerEnvironment",
    },
    {
        "blockType": "singularity_env",
        "category": "environment",
        "label": {"zh": "Singularity 环境", "en": "Singularity Environment"},
        "description": {"zh": "在 Singularity 容器中执行", "en": "Execute in Singularity container"},
        "configSchema": {
            "type": "object",
            "properties": {
                "image": {"type": "string", "title": "镜像", "default": ""},
            },
        },
        "ports": {
            "inputs": [],
            "outputs": [
                {"id": "env_out", "label": "Environment", "portType": "environment_config"},
            ],
        },
        "pythonClass": "minisweagent.environments.singularity.SingularityEnvironment",
    },
    # ========== Agent Block ==========
    {
        "blockType": "default_agent",
        "category": "agent",
        "label": {"zh": "默认 Agent", "en": "Default Agent"},
        "description": {
            "zh": "标准 ReAct 循环 Agent：查询模型 → 执行动作 → 观察结果",
            "en": "Standard ReAct loop agent: query model → execute actions → observe",
        },
        "configSchema": {
            "type": "object",
            "properties": {
                "system_template": {
                    "type": "string",
                    "title": "System Prompt 模板",
                    "default": (
                        "You are a helpful software engineering assistant. "
                        "You can execute bash commands to complete the task.\n\n"
                        "IMPORTANT: When you have completed the task, output exactly:\n"
                        "COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT\n"
                        "<your final answer here>\n\n"
                        "This signals that the task is done and your answer will be submitted."
                    ),
                },
                "instance_template": {
                    "type": "string",
                    "title": "任务模板",
                    "default": "{{ task }}",
                },
                "step_limit": {"type": "integer", "title": "步数上限", "default": 20},
                "cost_limit": {"type": "number", "title": "费用上限($)", "default": 3.0},
                "wall_time_limit_seconds": {"type": "integer", "title": "时间上限(秒)", "default": 0},
            },
            "required": ["system_template", "instance_template"],
        },
        "ports": {
            "inputs": [
                {"id": "model_in", "label": "Model", "portType": "model_config"},
                {"id": "env_in", "label": "Environment", "portType": "environment_config"},
                {"id": "system_template_in", "label": "System Template", "portType": "template_config"},
                {"id": "instance_template_in", "label": "Instance Template", "portType": "template_config"},
            ],
            "outputs": [
                {"id": "agent_out", "label": "Agent", "portType": "agent_config"},
            ],
        },
        "pythonClass": "minisweagent.agents.default.DefaultAgent",
    },
    # ========== Template Blocks ==========
    {
        "blockType": "system_template",
        "category": "template",
        "label": {"zh": "System Prompt", "en": "System Prompt"},
        "description": {
            "zh": "系统级提示词，定义 Agent 的角色和行为",
            "en": "System-level prompt defining the agent's role and behavior",
        },
        "configSchema": {
            "type": "object",
            "properties": {
                "content": {
                    "type": "string",
                    "title": "内容",
                    "default": "You are a helpful software engineering assistant.",
                },
            },
        },
        "ports": {
            "inputs": [],
            "outputs": [
                {"id": "template_out", "label": "System Template", "portType": "template_config"},
            ],
        },
        "pythonClass": "",
    },
    {
        "blockType": "instance_template",
        "category": "template",
        "label": {"zh": "任务模板", "en": "Instance Prompt"},
        "description": {
            "zh": "任务描述模板，使用 {% raw %}{{ task }}{% endraw %} 等 Jinja2 变量",
            "en": "Task description template with Jinja2 variables like {{ task }}",
        },
        "configSchema": {
            "type": "object",
            "properties": {
                "content": {
                    "type": "string",
                    "title": "内容",
                    "default": "{{ task }}",
                },
            },
        },
        "ports": {
            "inputs": [],
            "outputs": [
                {"id": "template_out", "label": "Instance Template", "portType": "template_config"},
            ],
        },
        "pythonClass": "",
    },
    # ========== Flow Blocks ==========
    {
        "blockType": "sequential_flow",
        "category": "flow",
        "label": {"zh": "顺序执行", "en": "Sequential"},
        "description": {
            "zh": "按顺序依次执行多个 Agent",
            "en": "Execute multiple agents sequentially",
        },
        "configSchema": {
            "type": "object",
            "properties": {},
        },
        "ports": {
            "inputs": [
                {"id": "flow_in", "label": "Input", "portType": "agent_config", "multi": True},
            ],
            "outputs": [
                {"id": "flow_out", "label": "Output", "portType": "agent_config"},
            ],
        },
        "pythonClass": "",
    },
    {
        "blockType": "conditional_flow",
        "category": "flow",
        "label": {"zh": "条件分支", "en": "Conditional"},
        "description": {
            "zh": "根据条件选择执行分支",
            "en": "Choose execution branch based on condition",
        },
        "configSchema": {
            "type": "object",
            "properties": {
                "condition": {"type": "string", "title": "条件表达式", "default": ""},
            },
        },
        "ports": {
            "inputs": [
                {"id": "cond_in", "label": "Input", "portType": "agent_config"},
            ],
            "outputs": [
                {"id": "true_out", "label": "True", "portType": "agent_config"},
                {"id": "false_out", "label": "False", "portType": "agent_config"},
            ],
        },
        "pythonClass": "",
    },
    {
        "blockType": "parallel_flow",
        "category": "flow",
        "label": {"zh": "并行执行", "en": "Parallel"},
        "description": {
            "zh": "同时并行执行多个 Agent 或操作",
            "en": "Execute multiple agents or operations in parallel",
        },
        "configSchema": {
            "type": "object",
            "properties": {},
        },
        "ports": {
            "inputs": [
                {"id": "parallel_in", "label": "Input", "portType": "agent_config", "multi": True},
            ],
            "outputs": [
                {"id": "parallel_out", "label": "Output", "portType": "agent_config"},
            ],
        },
        "pythonClass": "",
    },
    # ========== Tool Blocks ==========
    {
        "blockType": "bash_tool",
        "category": "tool",
        "label": {"zh": "Bash 命令", "en": "Bash Command"},
        "description": {
            "zh": "自定义 bash 命令模板",
            "en": "Custom bash command template",
        },
        "configSchema": {
            "type": "object",
            "properties": {
                "command_template": {
                    "type": "string",
                    "title": "命令模板",
                    "default": "",
                    "description": "Jinja2 template for the command",
                },
            },
        },
        "ports": {
            "inputs": [],
            "outputs": [
                {"id": "tool_out", "label": "Tool", "portType": "tool_config"},
            ],
        },
        "pythonClass": "",
    },
    {
        "blockType": "task_input",
        "category": "flow",
        "label": {"zh": "任务输入", "en": "Task Input"},
        "description": {
            "zh": "定义要执行的任务，连接到 Agent 或 Flow 块",
            "en": "Define the task to execute, connect to Agent or Flow blocks",
        },
        "configSchema": {
            "type": "object",
            "properties": {
                "task": {"type": "string", "title": "任务描述", "default": ""},
            },
        },
        "ports": {
            "inputs": [],
            "outputs": [
                {"id": "task_out", "label": "Task", "portType": "task_config"},
            ],
        },
        "pythonClass": "",
    },
]
