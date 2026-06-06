import { memo } from 'react'
import BaseNode from './BaseNode'

export const ModelNode = memo(function ModelNode(props: any) {
  return (
    <BaseNode
      {...props}
      color="#3b82f6"
      label={props.data.label || 'LiteLLM Model'}
      outputs={[
        { id: 'model_out', label: 'Model', portType: 'model_config' },
      ]}
    />
  )
})
