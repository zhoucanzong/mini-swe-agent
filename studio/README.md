# mini-swe-agent Studio 🧩

可视化、节点连线式的 AI Agent 搭建工具，基于 [mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent)。

> Visual, node-based AI Agent builder inspired by Node-RED and ComfyUI.

## 快速开始 / Quick Start

### 前置条件 / Prerequisites

- Python 3.10+
- Node.js 20+
- mini-swe-agent 仓库根目录

### 安装 / Installation

```bash
# 1. 安装 mini-swe-agent（从仓库根目录）
cd mini-swe-agent
pip install -e .

# 2. 安装 studio 后端
cd studio/backend
pip install -e .

# 3. 安装 studio 前端
cd ../frontend
npm install
```

### 启动 / Launch

```bash
# 终端 1: 启动后端
cd studio/backend
uvicorn app.main:app --reload --port 8000

# 终端 2: 启动前端
cd studio/frontend
npm run dev
```

访问 http://localhost:5173 即可使用。

### Docker 部署

```bash
cd studio
docker compose up -d
```

## 使用指南 / Usage

### 基本流程

1. **拖拽积木** — 从左侧面板拖拽积木块到画布
2. **连线** — 拖拽节点端口，连接各组件
3. **配置参数** — 选中节点，在右侧属性面板编辑参数
4. **运行** — 点击顶部 ▶ 运行按钮，实时查看执行日志
5. **导出** — 导出为独立的 `runner.py` 脚本

### 积木类型 / Block Types

| 分类 | 说明 |
|------|------|
| 🟦 模型 (Model) | LiteLLM / OpenRouter / Portkey 等模型 |
| 🟩 环境 (Environment) | Local / Docker / Singularity 执行环境 |
| 🟨 Agent | DefaultAgent 等 ReAct 循环 Agent |
| 🟪 模板 (Template) | System Prompt / Instance Prompt 模板 |
| 🟥 流程控制 (Flow) | Sequential / Conditional / Parallel 编排 |
| 🟦 工具 (Tool) | 自定义 Bash 命令模板 |

### 项目文件格式

项目保存为 JSON 文件，包含 `nodes` 和 `edges` 数组，完全兼容 React Flow 格式。

## 架构 / Architecture

```
┌─────────────────────────────────────────────────────┐
│  Browser (React + React Flow)                       │
│  ┌──────────┐  ┌──────────────┐  ┌───────────────┐  │
│  │ Block    │  │  Canvas       │  │ Properties    │  │
│  │ Palette  │  │  (Node Graph) │  │ Panel         │  │
│  └──────────┘  └──────────────┘  └───────────────┘  │
│  ┌──────────────────────────────────────────────────┐│
│  │  Execution Log (WebSocket streaming)            ││
│  └──────────────────────────────────────────────────┘│
└──────────────────┬──────────────────────────────────┘
                   │ HTTP + WebSocket
┌──────────────────▼──────────────────────────────────┐
│  FastAPI Backend                                    │
│  ┌────────────┐  ┌────────────┐  ┌──────────────┐  │
│  │ Block      │  │ Graph      │  │ Streaming    │  │
│  │ Registry   │  │ Compiler   │  │ Agent        │  │
│  └────────────┘  └────────────┘  └──────────────┘  │
│                         │              │            │
│                    ┌────▼────┐   ┌─────▼────────┐  │
│                    │ runner  │   │ mini-swe-agent│  │
│                    │  .py    │   │ (untouched)   │  │
│                    └─────────┘   └──────────────┘  │
└─────────────────────────────────────────────────────┘
```

## 开发 / Development

```bash
# 后端测试
cd studio/backend
pip install -e ".[dev]"
pytest

# 前端构建
cd studio/frontend
npm run build
```

## 许可证 / License

MIT — 与 mini-swe-agent 相同。
