import { memo } from 'react'
import BaseNode from './BaseNode'

export const AgentNode = memo(function AgentNode(props: any) {
  return (
    <BaseNode
      {...props}
      color="#f59e0b"
      label={props.data.label || 'Default Agent'}
      inputs={[
        { id: 'model_in', label: 'Model', portType: 'model_config' },
        { id: 'env_in', label: 'Environment', portType: 'environment_config' },
      ]}
      outputs={[
        { id: 'agent_out', label: 'Agent', portType: 'agent_config' },
      ]}
    />
  )
})
