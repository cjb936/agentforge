import { useQuery } from '@tanstack/react-query'
import apiClient from '../api/client'
import { Plus } from 'lucide-react'

export function Workflows() {
  const { data: workflows, isLoading } = useQuery({
    queryKey: ['workflows'],
    queryFn: async () => {
      const response = await apiClient.get('/workflows')
      return response.data
    },
  })

  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Workflows</h1>
          <p className="text-gray-600 mt-2">Design and manage automation workflows</p>
        </div>
        <button className="flex items-center px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700">
          <Plus className="w-5 h-5 mr-2" />
          Create Workflow
        </button>
      </div>

      {isLoading ? (
        <div className="text-center py-12">Loading...</div>
      ) : workflows && workflows.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {workflows.map((workflow: any) => (
            <div key={workflow.id} className="bg-white rounded-lg shadow p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-2">{workflow.name}</h3>
              <p className="text-sm text-gray-500 mb-4">{workflow.description || 'No description'}</p>
              <div className="flex items-center justify-between text-sm">
                <span className="text-gray-600">Executions: {workflow.execution_count}</span>
                <span
                  className={`px-2 py-1 rounded text-xs font-medium ${
                    workflow.is_active
                      ? 'bg-green-100 text-green-800'
                      : 'bg-gray-100 text-gray-800'
                  }`}
                >
                  {workflow.is_active ? 'Active' : 'Inactive'}
                </span>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="bg-white rounded-lg shadow p-12 text-center">
          <p className="text-gray-500">No workflows yet. Create your first workflow!</p>
        </div>
      )}
    </div>
  )
}

