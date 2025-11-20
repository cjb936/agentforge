import { Bot, Play, Edit, Trash2, CheckCircle, XCircle } from 'lucide-react'
import { Link } from 'react-router-dom'

interface AgentCardProps {
  agent: {
    id: number
    name: string
    description: string
    status: string
    is_active: boolean
    execution_count?: number
    success_rate?: number
  }
  onExecute?: (id: number) => void
  onEdit?: (id: number) => void
  onDelete?: (id: number) => void
}

export function AgentCard({ agent, onExecute, onEdit, onDelete }: AgentCardProps) {
  return (
    <div className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow">
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center space-x-3">
          <div className="p-2 bg-primary-100 rounded-lg">
            <Bot className="w-6 h-6 text-primary-600" />
          </div>
          <div>
            <Link
              to={`/agents/${agent.id}`}
              className="text-lg font-semibold text-gray-900 hover:text-primary-600"
            >
              {agent.name}
            </Link>
            <p className="text-sm text-gray-500 mt-1 line-clamp-2">
              {agent.description || 'No description'}
            </p>
          </div>
        </div>
        <span
          className={`px-3 py-1 rounded-full text-xs font-medium ${
            agent.is_active
              ? 'bg-green-100 text-green-800'
              : 'bg-gray-100 text-gray-800'
          }`}
        >
          {agent.is_active ? 'Active' : 'Inactive'}
        </span>
      </div>

      {agent.execution_count !== undefined && (
        <div className="flex items-center space-x-4 mb-4 text-sm text-gray-600">
          <span>{agent.execution_count} executions</span>
          {agent.success_rate !== undefined && (
            <span className="flex items-center">
              {agent.success_rate >= 90 ? (
                <CheckCircle className="w-4 h-4 text-green-500 mr-1" />
              ) : (
                <XCircle className="w-4 h-4 text-red-500 mr-1" />
              )}
              {agent.success_rate}% success
            </span>
          )}
        </div>
      )}

      <div className="flex items-center space-x-2">
        {onExecute && (
          <button
            onClick={() => onExecute(agent.id)}
            className="flex items-center space-x-1 px-3 py-1.5 bg-primary-600 text-white rounded-lg hover:bg-primary-700 text-sm"
          >
            <Play className="w-4 h-4" />
            <span>Execute</span>
          </button>
        )}
        {onEdit && (
          <button
            onClick={() => onEdit(agent.id)}
            className="flex items-center space-x-1 px-3 py-1.5 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 text-sm"
          >
            <Edit className="w-4 h-4" />
            <span>Edit</span>
          </button>
        )}
        {onDelete && (
          <button
            onClick={() => onDelete(agent.id)}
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
