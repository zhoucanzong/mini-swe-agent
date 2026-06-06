export { ModelNode } from './ModelNode'
export { EnvironmentNode } from './EnvironmentNode'
export { AgentNode } from './AgentNode'
export { TemplateNode } from './TemplateNode'
export { FlowNode } from './FlowNode'
export { ToolNode } from './ToolNode'
export { TaskInputNode } from './TaskInputNode'

import type { NodeTypes } from '@xyflow/react'
import { ModelNode } from './ModelNode'
import { EnvironmentNode } from './EnvironmentNode'
import { AgentNode } from './AgentNode'
import { TemplateNode } from './TemplateNode'
import { FlowNode } from './FlowNode'
import { ToolNode } from './ToolNode'
import { TaskInputNode } from './TaskInputNode'

export const nodeTypes: NodeTypes = {
  modelNode: ModelNode,
  environmentNode: EnvironmentNode,
  agentNode: AgentNode,
  templateNode: TemplateNode,
  flowNode: FlowNode,
  toolNode: ToolNode,
  taskInputNode: TaskInputNode,
}
