import { memo } from 'react'
import BaseNode from './BaseNode'

export const ToolNode = memo(function ToolNode(props: any) {
  return (
    <BaseNode
      {...props}
      color="#06b6d4"
      label={props.data.label || 'Bash Command'}
      outputs={[
        { id: 'tool_out', label: 'Tool', portType: 'tool_config' },
      ]}
    />
  )
})
