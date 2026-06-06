import { memo } from 'react'
import BaseNode from './BaseNode'

export const TaskInputNode = memo(function TaskInputNode(props: any) {
  return (
    <BaseNode
      {...props}
      color="#ec4899"
      label={props.data.label || 'Task Input'}
      outputs={[
        { id: 'task_out', label: 'Task', portType: 'task_config' },
      ]}
    />
  )
})
