import { memo } from 'react'
import BaseNode from './BaseNode'

export const FlowNode = memo(function FlowNode(props: any) {
  const blockType = props.data?.blockType || ''
  const inputs = blockType === 'conditional_flow'
    ? [{ id: 'cond_in', label: 'Input', portType: 'agent_config' }]
    : [{ id: 'flow_in', label: 'Input', portType: 'agent_config', multi: blockType !== 'conditional_flow' }]

  const outputs = blockType === 'conditional_flow'
    ? [
        { id: 'true_out', label: 'True', portType: 'agent_config' },
        { id: 'false_out', label: 'False', portType: 'agent_config' },
      ]
    : [{ id: 'flow_out', label: 'Output', portType: 'agent_config' }]

  return (
    <BaseNode
      {...props}
      color="#ef4444"
      label={props.data.label || 'Flow'}
      inputs={inputs}
      outputs={outputs}
    />
  )
})
