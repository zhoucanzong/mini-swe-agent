import { useCallback } from 'react'
import { useTranslation } from 'react-i18next'
import { useStore } from '../store'

export function PropertiesPanel() {
  const { t } = useTranslation()
  const { nodes, selectedNodeId, updateNodeData, removeNode, blocks } = useStore()

  const selectedNode = nodes.find((n) => n.id === selectedNodeId)
  const block = blocks.find((b) => b.blockType === selectedNode?.data?.blockType)

  const handleChange = useCallback(
    (key: string, value: any) => {
      if (!selectedNodeId) return
      // Auto-trim string values
      updateNodeData(selectedNodeId, { [key]: typeof value === 'string' ? value.trim() : value })
    },
    [selectedNodeId, updateNodeData]
  )

  if (!selectedNode || !block) {
    return (
      <div className="w-72 bg-gray-800 border-l border-gray-700 flex flex-col h-full">
        <div className="p-3 border-b border-gray-700">
          <h3 className="text-sm font-semibold text-gray-300">{t('properties.title')}</h3>
        </div>
        <div className="flex-1 flex items-center justify-center">
          <p className="text-sm text-gray-500 text-center px-4">{t('properties.no_selection')}</p>
        </div>
      </div>
    )
  }

  const schema = block.configSchema
  const properties = schema?.properties || {}
  const data = selectedNode.data || {}

  return (
    <div className="w-72 bg-gray-800 border-l border-gray-700 flex flex-col h-full">
      <div className="p-3 border-b border-gray-700">
        <h3 className="text-sm font-semibold text-gray-300">{t('properties.title')}</h3>
        <p className="text-xs text-gray-500 mt-1">{block.label.zh}</p>
      </div>

      <div className="flex-1 overflow-y-auto p-3 space-y-3">
        {Object.entries(properties).map(([key, prop]: [string, any]) => (
          <div key={key}>
            <label className="block text-xs font-medium text-gray-400 mb-1">
              {prop.title || key}
            </label>
            {prop.enum ? (
              <select
                value={data[key] ?? prop.default ?? ''}
                onChange={(e) => handleChange(key, e.target.value)}
                className="w-full px-2 py-1 text-sm bg-gray-700 border border-gray-600 rounded text-gray-200"
              >
                {prop.enum.map((val: string) => (
                  <option key={val} value={val}>
                    {val}
                  </option>
                ))}
              </select>
            ) : prop.type === 'number' || prop.type === 'integer' ? (
              <input
                type="number"
                value={data[key] ?? prop.default ?? ''}
                onChange={(e) => handleChange(key, prop.type === 'integer' ? parseInt(e.target.value) : parseFloat(e.target.value))}
                className="w-full px-2 py-1 text-sm bg-gray-700 border border-gray-600 rounded text-gray-200"
                min={prop.minimum}
                max={prop.maximum}
              />
            ) : prop.type === 'string' && (key.includes('template') || key.includes('content') || (typeof data[key] === 'string' && (data[key] as string).length > 50)) ? (
              <textarea
                value={data[key] ?? prop.default ?? ''}
                onChange={(e) => handleChange(key, e.target.value)}
                rows={4}
                className="w-full px-2 py-1 text-sm bg-gray-700 border border-gray-600 rounded text-gray-200 font-mono resize-y"
              />
            ) : key === 'api_key' ? (
              <input
                type="password"
                value={data[key] ?? prop.default ?? ''}
                onChange={(e) => handleChange(key, e.target.value)}
                placeholder="sk-..."
                className="w-full px-2 py-1 text-sm bg-gray-700 border border-gray-600 rounded text-gray-200"
              />
            ) : (
              <input
                type="text"
                value={data[key] ?? prop.default ?? ''}
                onChange={(e) => handleChange(key, e.target.value)}
                className="w-full px-2 py-1 text-sm bg-gray-700 border border-gray-600 rounded text-gray-200"
              />
            )}
            {prop.description && (
              <p className="text-xs text-gray-500 mt-0.5">{prop.description}</p>
            )}
          </div>
        ))}

        {/* Node ID display */}
        <div className="pt-3 border-t border-gray-700">
          <label className="block text-xs font-medium text-gray-500 mb-1">Node ID</label>
          <code className="text-xs text-gray-400">{selectedNode.id}</code>
        </div>

        {/* Delete button */}
        <div className="pt-3 border-t border-gray-700">
          <button
            onClick={() => {
              if (confirm(`确定删除节点 "${block.label.zh}"？`)) {
                removeNode(selectedNode.id)
              }
            }}
            className="w-full px-3 py-2 text-sm bg-red-600 hover:bg-red-500 rounded text-white"
          >
            🗑 删除节点
          </button>
        </div>
      </div>
    </div>
  )
}
