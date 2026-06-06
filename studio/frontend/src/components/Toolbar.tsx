import { useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { useStore } from '../store'
import { fetchProjects, fetchProject, saveProject, type Project } from '../api/client'

export function Toolbar() {
  const { t, i18n } = useTranslation()
  const {
    nodes,
    edges,
    projectId,
    projectName,
    isRunning,
    darkMode,
    setProjectId,
    setProjectName,
    clearGraph,
    setNodes,
    setEdges,
    setLanguage,
    toggleDarkMode,
  } = useStore()

  const [showLoadModal, setShowLoadModal] = useState(false)
  const [projectList, setProjectList] = useState<Project[]>([])
  const [loadingProject, setLoadingProject] = useState(false)

  useEffect(() => {
    if (darkMode) {
      document.body.classList.remove('light')
    } else {
      document.body.classList.add('light')
    }
  }, [darkMode])

  const handleNew = () => {
    if (nodes.length > 0 && !confirm('确定新建？当前未保存的内容将丢失。')) return
    clearGraph()
    setProjectId(null)
    setProjectName('未命名项目')
  }

  const handleSave = async () => {
    try {
      const project = await saveProject({
        id: projectId || undefined,
        name: projectName,
        nodes: nodes.map((n) => ({ id: n.id, type: n.type, position: n.position, data: n.data })),
        edges: edges.map((e) => ({ id: e.id, source: e.source, target: e.target, sourceHandle: e.sourceHandle, targetHandle: e.targetHandle })),
      })
      setProjectId(project.id)
      alert(t('common.save_success'))
    } catch (e: any) {
      alert(`${t('common.error')}: ${e.message}`)
    }
  }

  const openLoadModal = async () => {
    try {
      const projects = await fetchProjects()
      setProjectList(projects)
      setShowLoadModal(true)
    } catch (e: any) {
      alert(`${t('common.error')}: ${e.message}`)
    }
  }

  const loadProject = async (id: string) => {
    setLoadingProject(true)
    try {
      const full = await fetchProject(id)
      setNodes(full.nodes.map((n: any) => ({ ...n, type: n.type || 'modelNode' })))
      setEdges(full.edges || [])
      setProjectId(full.id)
      setProjectName(full.name)
      setShowLoadModal(false)
    } catch (e: any) {
      alert(`${t('common.error')}: ${e.message}`)
    } finally {
      setLoadingProject(false)
    }
  }

  const handleRun = () => {
    window.dispatchEvent(new CustomEvent('studio:run'))
  }

  const handleStop = () => {
    window.dispatchEvent(new CustomEvent('studio:stop'))
  }

  const handleExport = async () => {
    try {
      const res = await fetch('/api/projects/export', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ nodes, edges }),
      })
      if (!res.ok) throw new Error('Export failed')
      const blob = await res.blob()
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `${projectName || 'agent'}_runner.py`
      a.click()
      URL.revokeObjectURL(url)
    } catch (e: any) {
      alert(`${t('common.error')}: ${e.message}`)
    }
  }

  const toggleLang = () => {
    const newLang = i18n.language === 'zh' ? 'en' : 'zh'
    i18n.changeLanguage(newLang)
    setLanguage(newLang as 'zh' | 'en')
  }

  return (
    <>
      <div className="flex items-center gap-2 px-4 py-2 bg-gray-800 border-b border-gray-700">
        <span className="text-lg font-bold text-blue-400 mr-4">🧩 mini-swe-agent Studio</span>

        <button onClick={handleNew} className="px-3 py-1 text-sm bg-gray-700 hover:bg-gray-600 rounded text-gray-200">
          {t('toolbar.new')}
        </button>
        <button onClick={handleSave} className="px-3 py-1 text-sm bg-blue-600 hover:bg-blue-500 rounded text-white">
          {t('toolbar.save')}
        </button>
        <button onClick={openLoadModal} className="px-3 py-1 text-sm bg-gray-700 hover:bg-gray-600 rounded text-gray-200">
          {t('toolbar.load')}
        </button>

        <div className="w-px h-6 bg-gray-600 mx-1" />

        <button
          onClick={handleRun}
          disabled={isRunning}
          className="px-3 py-1 text-sm bg-green-600 hover:bg-green-500 rounded text-white disabled:opacity-50"
        >
          ▶ {t('toolbar.run')}
        </button>
        <button
          onClick={handleStop}
          disabled={!isRunning}
          className="px-3 py-1 text-sm bg-red-600 hover:bg-red-500 rounded text-white disabled:opacity-50"
        >
          ■ {t('toolbar.stop')}
        </button>

        <div className="w-px h-6 bg-gray-600 mx-1" />

        <button onClick={handleExport} className="px-3 py-1 text-sm bg-gray-700 hover:bg-gray-600 rounded text-gray-200">
          {t('toolbar.export')}
        </button>

        <div className="flex-1" />

        <button onClick={toggleDarkMode} className="px-3 py-1 text-sm bg-gray-700 hover:bg-gray-600 rounded text-gray-200">
          {darkMode ? '☀️' : '🌙'}
        </button>

        <button onClick={toggleLang} className="px-3 py-1 text-sm bg-gray-700 hover:bg-gray-600 rounded text-gray-200">
          {i18n.language === 'zh' ? 'EN' : '中'}
        </button>
      </div>

      {/* Load Project Modal */}
      {showLoadModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60" onClick={() => setShowLoadModal(false)}>
          <div
            className="bg-gray-800 border border-gray-600 rounded-lg shadow-2xl w-[480px] max-h-[70vh] flex flex-col"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between px-4 py-3 border-b border-gray-700">
              <h2 className="text-sm font-semibold text-gray-200">加载项目</h2>
              <button onClick={() => setShowLoadModal(false)} className="text-gray-400 hover:text-white text-lg leading-none">&times;</button>
            </div>
            <div className="flex-1 overflow-y-auto p-2">
              {projectList.length === 0 ? (
                <p className="text-sm text-gray-500 text-center py-8">{t('common.no_data')}</p>
              ) : (
                projectList.map((p) => (
                  <button
                    key={p.id}
                    onClick={() => loadProject(p.id)}
                    disabled={loadingProject}
                    className="w-full text-left px-3 py-2 rounded hover:bg-gray-700 mb-1 border border-transparent hover:border-gray-600 disabled:opacity-50"
                  >
                    <div className="text-sm font-medium text-gray-200">{p.name}</div>
                    <div className="text-xs text-gray-500 font-mono select-all">ID: {p.id}</div>
                    <div className="text-xs text-gray-600">节点数: {p.node_count} · 更新: {p.updated_at?.slice(0, 16) || '-'}</div>
                  </button>
                ))
              )}
            </div>
          </div>
        </div>
      )}
    </>
  )
}
