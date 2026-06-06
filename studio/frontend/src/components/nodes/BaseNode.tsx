import { memo } from 'react'
import { Handle, Position } from '@xyflow/react'
import type { PortDefinition } from '../../blocks/types'

interface BaseNodeProps {
  id: string
  data: any
  selected: boolean
  color: string
  label: string
  inputs?: PortDefinition[]
  outputs?: PortDefinition[]
}

const BaseNode = memo(function BaseNode({
  data,
  selected,
  color,
  label,
  inputs = [],
  outputs = [],
}: BaseNodeProps) {
  return (
    <div
      className={`
        px-3 py-2 rounded-lg border-2 min-w-[160px] shadow-md
        ${selected ? 'border-white ring-2 ring-blue-400' : 'border-gray-600'}
        ${data.isHighlighted ? 'ring-2 ring-yellow-400 animate-pulse' : ''}
        ${data.hasError ? 'ring-2 ring-red-500 border-red-500' : ''}
      `}
      style={{
        backgroundColor: data.hasError ? '#7f1d1d' : color + '20',
        borderColor: data.hasError ? '#ef4444' : selected ? '#fff' : color,
      }}
    >
      {/* Error badge */}
      {data.hasError && (
        <div className="absolute -top-2 -right-2 bg-red-500 text-white text-xs rounded-full w-5 h-5 flex items-center justify-center font-bold">
          !
        </div>
      )}
      {/* Input handles */}
      {inputs.map((port, i) => (
        <Handle
          key={port.id}
          type="target"
          position={Position.Left}
          id={port.id}
          style={{
            top: `${((i + 1) / (inputs.length + 1)) * 100}%`,
            background: color,
            border: '2px solid #fff',
          }}
        />
      ))}

      {/* Label */}
      <div className="text-sm font-bold text-white" style={{ color }}>
        {label}
      </div>
      {data.task && (
        <div className="text-xs text-gray-300 mt-1 truncate max-w-[200px]">
          {data.task}
        </div>
      )}
      {data.model_name && (
        <div className="text-xs text-gray-400 mt-0.5 truncate max-w-[200px]">
          {data.model_name}
        </div>
      )}

      {/* Output handles */}
      {outputs.map((port, i) => (
        <Handle
          key={port.id}
          type="source"
          position={Position.Right}
          id={port.id}
          style={{
            top: `${((i + 1) / (outputs.length + 1)) * 100}%`,
            background: color,
            border: '2px solid #fff',
          }}
        />
      ))}
    </div>
  )
})

export default BaseNode
