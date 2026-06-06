/** Block (node) type definitions matching the backend block registry. */

export interface PortDefinition {
  id: string
  label: string
  portType: string
  multi?: boolean
}

export interface BlockDefinition {
  blockType: string
  category: 'model' | 'environment' | 'agent' | 'template' | 'flow' | 'tool'
  label: { zh: string; en: string }
  description?: { zh: string; en: string }
  configSchema: {
    type: string
    properties: Record<string, any>
    required?: string[]
  }
  ports: {
    inputs: PortDefinition[]
    outputs: PortDefinition[]
  }
  pythonClass: string
}

export type BlockCategory = BlockDefinition['category']

export const CATEGORY_COLORS: Record<BlockCategory, string> = {
  model: '#3b82f6',
  environment: '#10b981',
  agent: '#f59e0b',
  template: '#8b5cf6',
  flow: '#ef4444',
  tool: '#06b6d4',
}

export const CATEGORY_ZH: Record<BlockCategory, string> = {
  model: '模型',
  environment: '环境',
  agent: 'Agent',
  template: '模板',
  flow: '流程控制',
  tool: '工具',
}
