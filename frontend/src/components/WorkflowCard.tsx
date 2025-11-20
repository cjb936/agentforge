import { Workflow as WorkflowIcon, Play, Edit, Trash2, CheckCircle } from 'lucide-react'
import { Link } from 'react-router-dom'

interface WorkflowCardProps {
  workflow: {
    id: number
    name: string
    description: string
    status: string
    is_active: boolean
    steps_count?: number
    execution_count?: number
  }
  onExecute?: (id: number) => void
  onEdit?: (id: number) => void
  onDelete?: (id: number) => void
}

export function WorkflowCard({ workflow, onExecute, onEdit, onDelete }: WorkflowCardProps) {
  return (
    <div className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow">
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center space-x-3">
          <div className="p-2 bg-purple-100 rounded-lg">
            <WorkflowIcon className="w-6 h-6 text-purple-600" />
          </div>
          <div>
            <Link
              to={`/workflows/${workflow.id}`}
              className="text-lg font-semibold text-gray-900 hover:text-purple-600"
            >
              {workflow.name}
            </Link>
            <p className="text-sm text-gray-500 mt-1 line-clamp-2">
              {workflow.description || 'No description'}
            </p>
          </div>
        </div>
        <span
          className={`px-3 py-1 rounded-full text-xs font-medium ${
            workflow.is_active
              ? 'bg-green-100 text-green-800'
              : 'bg-gray-100 text-gray-800'
          }`}
        >
          {workflow.is_active ? 'Active' : 'Inactive'}
        </span>
      </div>

      <div className="flex items-center space-x-4 mb-4 text-sm text-gray-600">
        {workflow.steps_count !== undefined && (
          <span>{workflow.steps_count} steps</span>
        )}
        {workflow.execution_count !== undefined && (
          <span className="flex items-center">
            <CheckCircle className="w-4 h-4 text-green-500 mr-1" />
            {workflow.execution_count} executions
          </span>
        )}
      </div>

      <div className="flex items-center space-x-2">
        {onExecute && (
          <button
            onClick={() => onExecute(workflow.id)}
            className="flex items-center space-x-1 px-3 py-1.5 bg-purple-600 text-white rounded-lg hover:bg-purple-700 text-sm"
          >
            <Play className="w-4 h-4" />
            <span>Execute</span>
          </button>
        )}
        {onEdit && (
          <button
            onClick={() => onEdit(workflow.id)}
            className="flex items-center space-x-1 px-3 py-1.5 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 text-sm"
          >
            <Edit className="w-4 h-4" />
            <span>Edit</span>
          </button>
        )}
        {onDelete && (
          <button
            onClick={() => onDelete(workflow.id)}
            className="flex items-center space-x-1 px-3 py-1.5 bg-red-100 text-red-700 rounded-lg hover:bg-red-200 text-sm"
          >
            <Trash2 className="w-4 h-4" />
            <span>Delete</span>
          </button>
        )}
      </div>
    </div>
  )
}
