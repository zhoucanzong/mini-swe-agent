import { useEffect } from 'react'
import { useStore } from '../store'
import { fetchBlocks, fetchCategories } from '../api/client'
import { Toolbar } from './Toolbar'
import { BlockPalette } from './BlockPalette'
import { Canvas } from './Canvas'
import { PropertiesPanel } from './PropertiesPanel'
import { ExecutionLog } from './ExecutionLog'

export function Studio() {
  const { setBlocks, setCategories } = useStore()

  useEffect(() => {
    const loadBlocks = async () => {
      try {
        const [blocks, categories] = await Promise.all([fetchBlocks(), fetchCategories()])
        setBlocks(blocks)
        setCategories(categories)
      } catch (e) {
        console.error('Failed to load blocks:', e)
      }
    }
    loadBlocks()
  }, [setBlocks, setCategories])

  return (
    <div className="h-screen flex flex-col bg-gray-900 text-white">
      {/* Top toolbar */}
      <Toolbar />

      {/* Main area: left palette + center canvas + right properties */}
      <div className="flex-1 flex overflow-hidden">
        <BlockPalette />
        <Canvas />
        <PropertiesPanel />
      </div>

      {/* Bottom execution log */}
      <ExecutionLog />
    </div>
  )
}
