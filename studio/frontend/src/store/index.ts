import { create } from 'zustand'
import {
  type Connection,
  type Edge,
  type Node,
  addEdge,
  applyEdgeChanges,
  applyNodeChanges,
} from '@xyflow/react'
import type { BlockDefinition } from '../blocks/types'

interface StudioState {
  // Graph
  nodes: Node[]
  edges: Edge[]
  selectedNodeId: string | null

  // Blocks
  blocks: BlockDefinition[]
  categories: string[]

  // Project
  projectId: string | null
  projectName: string

  // Execution
  isRunning: boolean
  executionLogs: LogEntry[]

  // UI
  language: 'zh' | 'en'
  darkMode: boolean

  // Actions — Graph
  onNodesChange: (changes: any) => void
  onEdgesChange: (changes: any) => void
  onConnect: (connection: Connection) => void
  addNode: (node: Node) => void
  removeNode: (id: string) => void
  clearGraph: () => void
  selectNode: (id: string | null) => void
  updateNodeData: (id: string, data: any) => void
  setNodes: (nodes: Node[]) => void
  setEdges: (edges: Edge[]) => void

  // Actions — Blocks
  setBlocks: (blocks: BlockDefinition[]) => void
  setCategories: (categories: string[]) => void

  // Actions — Project
  setProjectId: (id: string | null) => void
  setProjectName: (name: string) => void

  // Actions — Execution
  setIsRunning: (running: boolean) => void
  addLog: (log: LogEntry) => void
  clearLogs: () => void
  highlightNode: (nodeId: string | null) => void
  markErrorNodes: (nodeIds: string[]) => void

  // Actions — UI
  setLanguage: (lang: 'zh' | 'en') => void
  toggleDarkMode: () => void
}

export interface LogEntry {
  id: string
  timestamp: number
  type: string
  message: string
  nodeId?: string
}

let _idCounter = 0
function nextId(): string {
  return `node_${++_idCounter}`
}

function nextLogId(): string {
  return `log_${Date.now()}_${Math.random().toString(36).slice(2, 7)}`
}

export const useStore = create<StudioState>((set, get) => ({
  // Graph
  nodes: [],
  edges: [],
  selectedNodeId: null,

  // Blocks
  blocks: [],
  categories: [],

  // Project
  projectId: null,
  projectName: '未命名项目',

  // Execution
  isRunning: false,
  executionLogs: [],

  // UI
  language: 'zh',
  darkMode: true,

  // Graph actions
  onNodesChange: (changes) => {
    set({ nodes: applyNodeChanges(changes, get().nodes) })
  },
  onEdgesChange: (changes) => {
    set({ edges: applyEdgeChanges(changes, get().edges) })
  },
  onConnect: (connection) => {
    set({ edges: addEdge(connection, get().edges) })
  },
  addNode: (node) => {
    set({ nodes: [...get().nodes, { ...node, id: node.id || nextId() }] })
  },
  removeNode: (id) => {
    set({
      nodes: get().nodes.filter((n) => n.id !== id),
      edges: get().edges.filter((e) => e.source !== id && e.target !== id),
    })
  },
  clearGraph: () => {
    set({ nodes: [], edges: [], selectedNodeId: null })
  },
  selectNode: (id) => {
    set({ selectedNodeId: id })
  },
  updateNodeData: (id, data) => {
    set({
      nodes: get().nodes.map((n) => (n.id === id ? { ...n, data: { ...n.data, ...data } } : n)),
    })
  },
  setNodes: (nodes) => set({ nodes }),
  setEdges: (edges) => set({ edges }),

  // Block actions
  setBlocks: (blocks) => set({ blocks }),
  setCategories: (categories) => set({ categories }),

  // Project actions
  setProjectId: (id) => set({ projectId: id }),
  setProjectName: (name) => set({ projectName: name }),

  // Execution actions
  setIsRunning: (running) => set({ isRunning: running }),
  addLog: (log) => {
    set({ executionLogs: [...get().executionLogs, { ...log, id: log.id || nextLogId() }] })
  },
  clearLogs: () => set({ executionLogs: [] }),
  highlightNode: (nodeId) => {
    // Add/remove a CSS class to highlight nodes during execution
    set({
      nodes: get().nodes.map((n) => ({
        ...n,
        data: {
          ...n.data,
          isHighlighted: n.id === nodeId,
        },
      })),
    })
  },
  markErrorNodes: (nodeIds: string[]) => {
    // Mark nodes with compile errors
    const errorSet = new Set(nodeIds)
    set({
      nodes: get().nodes.map((n) => ({
        ...n,
        data: {
          ...n.data,
          hasError: errorSet.has(n.id),
          errorCleared: !errorSet.has(n.id) && n.data?.hasError ? true : n.data?.errorCleared,
        },
      })),
    })
    // Clear error marks after 5 seconds
    setTimeout(() => {
      set({
        nodes: get().nodes.map((n) => ({
          ...n,
          data: { ...n.data, hasError: false },
        })),
      })
    }, 5000)
  },

  // UI actions
  setLanguage: (lang) => set({ language: lang }),
  toggleDarkMode: () => set({ darkMode: !get().darkMode }),
}))
