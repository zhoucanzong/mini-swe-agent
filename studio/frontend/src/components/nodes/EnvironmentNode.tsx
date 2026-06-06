import { memo } from 'react'
import BaseNode from './BaseNode'

export const EnvironmentNode = memo(function EnvironmentNode(props: any) {
  return (
    <BaseNode
      {...props}
      color="#10b981"
      label={props.data.label || 'Local Env'}
      outputs={[
        { id: 'env_out', label: 'Environment', portType: 'environment_config' },
      ]}
    />
  )
})
