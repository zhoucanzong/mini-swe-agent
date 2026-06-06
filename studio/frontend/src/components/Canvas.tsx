import { useCallback, useEffect, useRef } from 'react'
import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
  type Connection,
  type Node,
  type OnNodesChange,
  type OnEdgesChange,
} from '@xyflow/react'
import '@xyflow/react/dist/style.css'
import { useStore } from '../store'
import { nodeTypes } from './nodes'

const NODE_TYPE_MAP: Record<string, string> = {
  litellm_model: 'modelNode',
  openrouter_model: 'modelNode',
  portkey_model: 'modelNode',
  textbased_model: 'modelNode',
  local_env: 'environmentNode',
  docker_env: 'environmentNode',
  singularity_env: 'environmentNode',
  default_agent: 'agentNode',
  system_template: 'templateNode',
  instance_template: 'templateNode',
  sequential_flow: 'flowNode',
  conditional_flow: 'flowNode',
  parallel_flow: 'flowNode',
  bash_tool: 'toolNode',
  task_input: 'taskInputNode',
}

export function Canvas() {
  const {
    nodes,
    edges,
    onNodesChange,
    onEdgesChange,
    onConnect,
    addNode,
    selectNode,
    addLog,
    clearLogs,
    setIsRunning,
    highlightNode,
    markErrorNodes,
  } = useStore()

  const reactFlowWrapper = useRef<HTMLDivElement>(null)
  const wsRef = useRef<WebSocket | null>(null)

  // Handle drag & drop from palette
  const onDragOver = useCallback((event: React.DragEvent) => {
    event.preventDefault()
    event.dataTransfer.dropEffect = 'move'
  }, [])

  const onDrop = useCallback(
    (event: React.DragEvent) => {
      event.preventDefault()
      const raw = event.dataTransfer.getData('application/json')
      if (!raw) return
      const block = JSON.parse(raw)
      const wrapper = reactFlowWrapper.current
      if (!wrapper) return

      const bounds = wrapper.getBoundingClientRect()
      const position = {
        x: event.clientX - bounds.left - 80,
        y: event.clientY - bounds.top - 20,
      }

      const nodeType = NODE_TYPE_MAP[block.blockType] || 'agentNode'

      const newNode: Node = {
        id: `node_${Date.now()}`,
        type: nodeType,
        position,
        data: {
          label: block.label.zh,
          blockType: block.blockType,
          ...Object.fromEntries(
            Object.entries(block.configSchema?.properties || {}).map(([key, prop]: [string, any]) => [
              key,
              prop.default ?? '',
            ])
          ),
        },
      }

      addNode(newNode)
    },
    [addNode]
  )

  // Wire up run/stop events from toolbar
  useEffect(() => {
    const handleRun = () => executeGraph()
    const handleStop = () => stopExecution()

    window.addEventListener('studio:run', handleRun)
    window.addEventListener('studio:stop', handleStop)
    return () => {
      window.removeEventListener('studio:run', handleRun)
      window.removeEventListener('studio:stop', handleStop)
    }
  }, [nodes, edges])

  const executeGraph = () => {
    if (nodes.length === 0) {
      alert('画布为空，请先添加节点')
      return
    }

    clearLogs()
    setIsRunning(true)

    const executionId = `exec_${Date.now()}`
    const ws = new WebSocket(`ws://localhost:8000/api/ws/execute/${executionId}`)
    wsRef.current = ws

    ws.onopen = () => {
      addLog({ id: `log_ws_open`, timestamp: Date.now() / 1000, type: 'execution_start', message: 'WebSocket 已连接' })
      ws.send(
        JSON.stringify({
          graph: {
            nodes: nodes.map((n) => ({ id: n.id, type: n.data?.blockType || n.type, data: n.data })),
            edges: edges.map((e) => ({ source: e.source, target: e.target, sourceHandle: e.sourceHandle, targetHandle: e.targetHandle })),
          },
        })
      )
    }

    ws.onmessage = (event) => {
      try {
        const msg = JSON.parse(event.data)
        addLog({
          id: `log_${Date.now()}`,
          timestamp: Date.now() / 1000,
          type: msg.type,
          message: msg.message || '',
          nodeId: msg.nodeId,
          data: msg.data || msg,
        } as any)

        // Highlight nodes during execution
        if (msg.nodeId) {
          highlightNode(msg.nodeId)
        }

        // Handle compile errors — mark error nodes on canvas
        if (msg.type === 'compile_error' && msg.error_nodes?.length > 0) {
          markErrorNodes(msg.error_nodes)
          setIsRunning(false)
        }

        // Handle completion
        if (msg.type === 'execution_complete' || msg.type === 'execution_error') {
          setIsRunning(false)
          highlightNode(null)
          setTimeout(() => {
            if (wsRef.current?.readyState === WebSocket.OPEN) {
              wsRef.current?.close()
            }
          }, 500)
        }
      } catch {
        addLog({ id: `log_${Date.now()}`, timestamp: Date.now() / 1000, type: 'error', message: event.data })
      }
    }

    ws.onerror = () => {
      addLog({ id: `log_err`, timestamp: Date.now() / 1000, type: 'error', message: 'WebSocket 连接错误' })
      setIsRunning(false)
    }

    ws.onclose = () => {
      setIsRunning(false)
    }
  }

  const stopExecution = () => {
    if (wsRef.current) {
      wsRef.current.close()
      wsRef.current = null
    }
    setIsRunning(false)
    highlightNode(null)
    addLog({ id: `log_stop`, timestamp: Date.now() / 1000, type: 'execution_complete', message: '用户已停止执行' })
  }

  const onNodeClick = useCallback(
    (_: React.MouseEvent, node: Node) => {
      selectNode(node.id)
    },
    [selectNode]
  )

  const onPaneClick = useCallback(() => {
    selectNode(null)
  }, [selectNode])

  const isValidConnection = useCallback(
    (connection: Connection) => {
      // Get source and target nodes
      const sourceNode = nodes.find((n) => n.id === connection.source)
      const targetNode = nodes.find((n) => n.id === connection.target)
      if (!sourceNode || !targetNode) return false

      // Don't connect to self
      if (connection.source === connection.target) return false

      // Don't connect input→input or output→output
      if (connection.sourceHandle === connection.targetHandle) return false

      return true
    },
    [nodes]
  )

  return (
    <div ref={reactFlowWrapper} className="flex-1 h-full" onDragOver={onDragOver} onDrop={onDrop}>
      <ReactFlow
        nodes={nodes}
        edges={edges}
        onNodesChange={onNodesChange as OnNodesChange}
        onEdgesChange={onEdgesChange as OnEdgesChange}
        onConnect={onConnect}
        onNodeClick={onNodeClick}
        onPaneClick={onPaneClick}
        isValidConnection={isValidConnection as any}
        nodeTypes={nodeTypes}
        fitView
        deleteKeyCode={['Backspace', 'Delete']}
        className="bg-gray-900"
      >
        <Background color="#333" gap={16} />
        <Controls className="bg-gray-800 border-gray-700 fill-gray-400" />
        <MiniMap
          className="bg-gray-800 border-gray-700"
          nodeColor={(n) => {
            const colors: Record<string, string> = {
              modelNode: '#3b82f6',
              environmentNode: '#10b981',
              agentNode: '#f59e0b',
              templateNode: '#8b5cf6',
              flowNode: '#ef4444',
              toolNode: '#06b6d4',
              taskInputNode: '#ec4899',
            }
            return colors[n.type || ''] || '#666'
          }}
        />
      </ReactFlow>
    </div>
  )
}
