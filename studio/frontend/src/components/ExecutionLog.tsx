import { useEffect, useRef, useState, useCallback } from 'react'
import { useTranslation } from 'react-i18next'
import { useStore } from '../store'

export function ExecutionLog() {
  const { t } = useTranslation()
  const { executionLogs } = useStore()
  const scrollRef = useRef<HTMLDivElement>(null)
  const [height, setHeight] = useState(200)
  const dragging = useRef(false)
  const startY = useRef(0)
  const startHeight = useRef(0)

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight
    }
  }, [executionLogs])

  const onMouseDown = useCallback((e: React.MouseEvent) => {
    dragging.current = true
    startY.current = e.clientY
    startHeight.current = height
    document.body.style.userSelect = 'none'
    document.body.style.cursor = 'ns-resize'

    const onMouseMove = (ev: MouseEvent) => {
      if (!dragging.current) return
      const delta = startY.current - ev.clientY
      const newHeight = Math.max(80, Math.min(600, startHeight.current + delta))
      setHeight(newHeight)
    }

    const onMouseUp = () => {
      dragging.current = false
      document.body.style.userSelect = ''
      document.body.style.cursor = ''
      document.removeEventListener('mousemove', onMouseMove)
      document.removeEventListener('mouseup', onMouseUp)
    }

    document.addEventListener('mousemove', onMouseMove)
    document.addEventListener('mouseup', onMouseUp)
  }, [height])

  const getTypeColor = (type: string) => {
    switch (type) {
      case 'compile_start':
      case 'compile_complete':
        return 'text-purple-400'
      case 'execution_start':
      case 'execution_complete':
        return 'text-green-400'
      case 'query_start':
      case 'query_complete':
        return 'text-blue-400'
      case 'action_start':
      case 'action_complete':
        return 'text-yellow-400'
      case 'execution_error':
      case 'compile_error':
        return 'text-red-400'
      case 'submitted':
        return 'text-emerald-400'
      case 'limits_exceeded':
        return 'text-orange-400'
      default:
        return 'text-gray-400'
    }
  }

  const getTypeIcon = (type: string) => {
    if (type.includes('compile')) return '🔧'
    if (type.includes('query')) return '💬'
    if (type.includes('action')) return '⚡'
    if (type.includes('step')) return '👣'
    if (type.includes('error')) return '❌'
    if (type.includes('submitted')) return '✅'
    if (type.includes('execution')) return '🚀'
    return '📋'
  }

  const formatTime = (ts: number) => {
    const d = new Date(ts * 1000)
    return d.toLocaleTimeString()
  }

  const formatMessage = (log: any) => {
    if (log.type === 'query_complete') {
      return `查询完成 (调用 #${log.data?.n_calls}, 费用 $${Number(log.data?.cost || 0).toFixed(4)})`
    }
    if (log.type === 'action_start') {
      return `执行动作: ${log.data?.action?.command?.slice(0, 60) || '...'}`
    }
    if (log.type === 'action_complete') {
      return `动作完成 (returncode: ${log.data?.result?.returncode})`
    }
    if (log.type === 'step_start') {
      return `步骤 ${log.data?.step} 开始`
    }
    if (log.type === 'execution_complete') {
      return `执行完成: ${log.data?.result?.exit_status || 'unknown'}`
    }
    if (log.type === 'compile_complete') {
      return `编译完成 — 模型: ${log.data?.config?.model?.model_name || '?'}, 任务: ${(log.data?.config?.task || '').slice(0, 40)}`
    }
    return log.message || JSON.stringify(log.data || {})
  }

  return (
    <div className="bg-gray-900 border-t border-gray-700 flex flex-col" style={{ height }}>
      {/* Drag handle */}
      <div
        onMouseDown={onMouseDown}
        className="h-1.5 bg-gray-700 hover:bg-blue-500 cursor-ns-resize shrink-0 transition-colors"
        title="拖拽调整日志面板高度"
      />

      {/* Header */}
      <div className="px-3 py-2 border-b border-gray-700 flex items-center shrink-0">
        <h3 className="text-sm font-semibold text-gray-300">{t('execution.title')}</h3>
        <span className="ml-auto text-xs text-gray-500">{executionLogs.length} 条记录</span>
      </div>

      {/* Log entries */}
      <div ref={scrollRef} className="flex-1 overflow-y-auto p-2 font-mono text-xs space-y-1">
        {executionLogs.length === 0 ? (
          <p className="text-gray-500 text-center mt-4">{t('execution.no_logs')}</p>
        ) : (
          executionLogs.map((log) => (
            <div key={log.id} className="flex items-start gap-2 hover:bg-gray-800 rounded px-1 py-0.5">
              <span className="text-gray-600 shrink-0 w-16">{formatTime(log.timestamp)}</span>
              <span className="shrink-0">{getTypeIcon(log.type)}</span>
              <span className={getTypeColor(log.type)}>{formatMessage(log)}</span>
            </div>
          ))
        )}
      </div>
    </div>
  )
}
