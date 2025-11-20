import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import apiClient from '../api/client'
import { Plus, Search, Tag } from 'lucide-react'
import { useState } from 'react'

export function Templates() {
  const [selectedCategory, setSelectedCategory] = useState<string | null>(null)
  const [searchQuery, setSearchQuery] = useState('')
  const queryClient = useQueryClient()

  const { data: templates, isLoading } = useQuery({
    queryKey: ['templates', selectedCategory, searchQuery],
    queryFn: async () => {
      const params = new URLSearchParams()
      if (selectedCategory) params.append('category', selectedCategory)
      if (searchQuery) params.append('search', searchQuery)
      const response = await apiClient.get(`/templates?${params.toString()}`)
      return response.data
    },
  })

  const { data: categories } = useQuery({
    queryKey: ['template-categories'],
    queryFn: async () => {
      const response = await apiClient.get('/templates/categories/list')
      return response.data
    },
  })

  const createAgentMutation = useMutation({
    mutationFn: async ({ templateId, agentName }: { templateId: number; agentName: string }) => {
      const response = await apiClient.post(`/templates/${templateId}/create-agent`, null, {
        params: { agent_name: agentName },
      })
      return response.data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['agents'] })
      alert('Agent created successfully!')
    },
  })

  const handleCreateAgent = (templateId: number) => {
    const agentName = prompt('Enter a name for your new agent:')
    if (agentName) {
      createAgentMutation.mutate({ templateId, agentName })
    }
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Agent Templates</h1>
        <p className="text-gray-600 mt-2">Get started quickly with pre-built agent templates</p>
      </div>

      {/* Search and Filter */}
      <div className="mb-6 flex items-center space-x-4">
        <div className="flex-1 relative">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
          <input
            type="text"
            placeholder="Search templates..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
          />
        </div>
        <select
          value={selectedCategory || ''}
          onChange={(e) => setSelectedCategory(e.target.value || null)}
          className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
        >
          <option value="">All Categories</option>
          {categories?.categories?.map((cat: any) => (
            <option key={cat.id} value={cat.id}>
              {cat.name}
            </option>
          ))}
        </select>
      </div>

      {/* Categories */}
      {categories && (
        <div className="mb-8">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Browse by Category</h2>
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
            {categories.categories.map((cat: any) => (
              <button
                key={cat.id}
                onClick={() => setSelectedCategory(cat.id)}
                className={`p-4 border-2 rounded-lg text-center hover:bg-gray-50 transition ${
                  selectedCategory === cat.id
                    ? 'border-primary-500 bg-primary-50'
                    : 'border-gray-200'
                }`}
              >
                <div className="text-3xl mb-2">{cat.icon}</div>
                <div className="font-medium text-sm">{cat.name}</div>
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Templates Grid */}
      {isLoading ? (
        <div className="text-center py-12">Loading templates...</div>
      ) : templates && templates.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {templates.map((template: any) => (
            <div key={template.id} className="bg-white rounded-lg shadow p-6 border border-gray-200">
              <div className="mb-4">
                <h3 className="text-lg font-semibold text-gray-900 mb-2">{template.name}</h3>
                <p className="text-sm text-gray-600 mb-4">{template.description}</p>
                {template.tags && template.tags.length > 0 && (
                  <div className="flex flex-wrap gap-2 mb-4">
                    {template.tags.map((tag: string) => (
                      <span
                        key={tag}
                        className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-800"
                      >
                        <Tag className="w-3 h-3 mr-1" />
                        {tag}
                      </span>
                    ))}
                  </div>
                )}
                <div className="text-sm text-gray-500">
                  Used {template.usage_count} times
                </div>
              </div>
              <button
                onClick={() => handleCreateAgent(template.id)}
                disabled={createAgentMutation.isPending}
                className="w-full flex items-center justify-center px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50"
              >
                <Plus className="w-4 h-4 mr-2" />
                {createAgentMutation.isPending ? 'Creating...' : 'Create Agent'}
              </button>
            </div>
          ))}
        </div>
      ) : (
        <div className="bg-white rounded-lg shadow p-12 text-center">
          <p className="text-gray-500">No templates found. Try adjusting your search or filters.</p>
        </div>
      )}
    </div>
  )
}

