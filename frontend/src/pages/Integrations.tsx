import { useQuery } from '@tanstack/react-query'
import apiClient from '../api/client'
import { Plus } from 'lucide-react'

export function Integrations() {
  const { data: integrations, isLoading } = useQuery({
    queryKey: ['integrations'],
    queryFn: async () => {
      const response = await apiClient.get('/integrations')
      return response.data
    },
  })

  const { data: types } = useQuery({
    queryKey: ['integration-types'],
    queryFn: async () => {
      const response = await apiClient.get('/integrations/types')
      return response.data
    },
  })

  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Integrations</h1>
          <p className="text-gray-600 mt-2">Connect your tools and services</p>
        </div>
        <button className="flex items-center px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700">
          <Plus className="w-5 h-5 mr-2" />
          Add Integration
        </button>
      </div>

      {/* Available Integration Types */}
      {types && (
        <div className="mb-8">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">Available Integrations</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {types.types?.map((type: any) => (
              <div
                key={type.id}
                className="bg-white rounded-lg shadow p-6 border border-gray-200 hover:border-primary-300 cursor-pointer"
              >
                <div className="text-3xl mb-3">{type.icon}</div>
                <h3 className="font-semibold text-gray-900 mb-1">{type.name}</h3>
                <p className="text-sm text-gray-500">{type.description}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Connected Integrations */}
      <div>
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Connected Integrations</h2>
        {isLoading ? (
          <div className="text-center py-12">Loading...</div>
        ) : integrations && integrations.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {integrations.map((integration: any) => (
              <div key={integration.id} className="bg-white rounded-lg shadow p-6">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-lg font-semibold text-gray-900">{integration.name}</h3>
                  <span
                    className={`px-2 py-1 rounded text-xs font-medium ${
                      integration.is_active
                        ? 'bg-green-100 text-green-800'
                        : 'bg-gray-100 text-gray-800'
                    }`}
                  >
                    {integration.is_active ? 'Active' : 'Inactive'}
                  </span>
                </div>
                <p className="text-sm text-gray-500 mb-4">Type: {integration.type}</p>
                <div className="text-sm text-gray-600">
                  Used {integration.usage_count} times
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="bg-white rounded-lg shadow p-12 text-center">
            <p className="text-gray-500">No integrations connected yet.</p>
          </div>
        )}
      </div>
    </div>
  )
}

