import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import apiClient from '../api/client'
import { Plus } from 'lucide-react'
import { WorkflowCard } from '../components/WorkflowCard'

export function Workflows() {
  const queryClient = useQueryClient()
  
  const { data: workflows, isLoading } = useQuery({
    queryKey: ['workflows'],
    queryFn: async () => {
      const response = await apiClient.get('/workflows')
      return response.data
    },
  })

  const deleteMutation = useMutation({
    mutationFn: async (id: number) => {
      await apiClient.delete(`/workflows/${id}`)
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['workflows'] })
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
            <WorkflowCard
              key={workflow.id}
              workflow={{
                ...workflow,
                steps_count: workflow.steps?.length || 0,
                execution_count: workflow.execution_count || 0,
              }}
              onExecute={(id) => {
                // Handle execution
                console.log('Execute workflow', id)
              }}
              onEdit={(id) => {
                // Handle edit
                console.log('Edit workflow', id)
              }}
              onDelete={(id) => deleteMutation.mutate(id)}
            />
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

