import { useState, useMemo } from 'react'
import { useTranslation } from 'react-i18next'
import { useStore } from '../store'
import { type BlockCategory, CATEGORY_COLORS, CATEGORY_ZH } from '../blocks/types'

export function BlockPalette() {
  const { t } = useTranslation()
  const { blocks, addNode } = useStore()
  const [search, setSearch] = useState('')
  const [collapsed, setCollapsed] = useState<Record<string, boolean>>({})

  const filtered = useMemo(() => {
    if (!search.trim()) return blocks
    const q = search.toLowerCase()
    return blocks.filter(
      (b) =>
        b.blockType.toLowerCase().includes(q) ||
        b.label.zh.toLowerCase().includes(q) ||
        b.label.en.toLowerCase().includes(q) ||
        b.category.toLowerCase().includes(q)
    )
  }, [blocks, search])

  const grouped = useMemo(() => {
    const map: Record<string, typeof blocks> = {}
    for (const b of filtered) {
      const cat = b.category
      if (!map[cat]) map[cat] = []
      map[cat].push(b)
    }
    return map
  }, [filtered])

  const onDragStart = (event: React.DragEvent, block: (typeof blocks)[0]) => {
    event.dataTransfer.setData('application/json', JSON.stringify(block))
    event.dataTransfer.effectAllowed = 'move'
  }

  const toggleCat = (cat: string) => {
    setCollapsed((prev) => ({ ...prev, [cat]: !prev[cat] }))
  }

  return (
    <div className="w-64 bg-gray-800 border-r border-gray-700 flex flex-col h-full">
      <div className="p-3 border-b border-gray-700">
        <h3 className="text-sm font-semibold text-gray-300 mb-2">{t('palette.title')}</h3>
        <input
          type="text"
          placeholder={t('palette.search')}
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="w-full px-2 py-1 text-sm bg-gray-700 border border-gray-600 rounded text-gray-200 placeholder-gray-500 outline-none focus:border-blue-500"
        />
      </div>

      <div className="flex-1 overflow-y-auto">
        {Object.entries(grouped).map(([category, items]) => (
          <div key={category}>
            <button
              onClick={() => toggleCat(category)}
              className="w-full flex items-center px-3 py-2 text-xs font-semibold text-gray-400 hover:bg-gray-700"
            >
              <span className="mr-1">{collapsed[category] ? '▶' : '▼'}</span>
              <span
                className="w-2 h-2 rounded-full mr-2"
                style={{ backgroundColor: CATEGORY_COLORS[category as BlockCategory] || '#666' }}
              />
              {CATEGORY_ZH[category as BlockCategory] || category}
              <span className="ml-auto text-gray-500">{items.length}</span>
            </button>

            {!collapsed[category] &&
              items.map((block) => (
                <div
                  key={block.blockType}
                  draggable
                  onDragStart={(e) => onDragStart(e, block)}
                  className="mx-2 mb-1 px-3 py-2 rounded cursor-grab hover:bg-gray-700 active:cursor-grabbing border border-transparent hover:border-gray-600"
                  style={{ borderLeftColor: CATEGORY_COLORS[block.category as BlockCategory], borderLeftWidth: '3px' }}
                >
                  <div className="text-sm font-medium text-gray-200">
                    {block.label.zh}
                  </div>
                  <div className="text-xs text-gray-500 truncate">
                    {block.label.en}
                  </div>
                </div>
              ))}
          </div>
        ))}

        {Object.keys(grouped).length === 0 && (
          <div className="p-3 text-sm text-gray-500 text-center">{t('common.no_data')}</div>
        )}
      </div>
    </div>
  )
}
