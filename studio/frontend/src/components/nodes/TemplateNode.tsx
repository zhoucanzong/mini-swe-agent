import { memo } from 'react'
import BaseNode from './BaseNode'

export const TemplateNode = memo(function TemplateNode(props: any) {
  return (
    <BaseNode
      {...props}
      color="#8b5cf6"
      label={props.data.label || 'Template'}
      outputs={[
        { id: 'template_out', label: 'Template', portType: 'template_config' },
      ]}
    />
  )
})
