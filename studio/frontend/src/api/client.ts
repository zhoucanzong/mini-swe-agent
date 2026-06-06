/** API client for communicating with the studio backend. */

import type { BlockDefinition } from '../blocks/types'

const BASE_URL = '/api'

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE_URL}${url}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!res.ok) {
    const err = await res.text()
    throw new Error(`API ${res.status}: ${err}`)
  }
  return res.json()
}

// --- Blocks ---

export async function fetchBlocks(category?: string): Promise<BlockDefinition[]> {
  const params = category ? `?category=${category}` : ''
  return request<BlockDefinition[]>(`/blocks${params}`)
}

export async function fetchCategories(): Promise<string[]> {
  return request<string[]>('/blocks/categories')
}

// --- Projects ---

export interface Project {
  id: string
  name: string
  nodes: any[]
  edges: any[]
  node_count?: number
  updated_at?: string
}

export async function fetchProjects(): Promise<Project[]> {
  return request<Project[]>('/projects')
}

export async function fetchProject(id: string): Promise<Project> {
  return request<Project>(`/projects/${id}`)
}

export async function saveProject(project: Partial<Project>): Promise<Project> {
  if (project.id) {
    return request<Project>(`/projects/${project.id}`, {
      method: 'PUT',
      body: JSON.stringify(project),
    })
  }
  return request<Project>('/projects', {
    method: 'POST',
    body: JSON.stringify(project),
  })
}

export async function deleteProject(id: string): Promise<void> {
  return request<void>(`/projects/${id}`, { method: 'DELETE' })
}

// --- Execution (WebSocket) ---

export function createExecutionSocket(executionId: string): WebSocket {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  const host = window.location.host
  return new WebSocket(`${protocol}//${host}/api/ws/execute/${executionId}`)
}
