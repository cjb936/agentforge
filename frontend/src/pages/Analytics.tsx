import { useQuery } from '@tanstack/react-query'
import apiClient from '../api/client'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'

export function Analytics() {
  const { data: overview } = useQuery({
    queryKey: ['analytics', 'overview'],
    queryFn: async () => {
      const response = await apiClient.get('/analytics/overview')
      return response.data
    },
  })

  const { data: executions } = useQuery({
    queryKey: ['analytics', 'executions'],
    queryFn: async () => {
      const response = await apiClient.get('/analytics/executions')
      return response.data
    },
  })

  const chartData = executions?.by_status
    ? Object.entries(executions.by_status).map(([status, count]) => ({
        status,
        count,
      }))
    : []

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Analytics</h1>
        <p className="text-gray-600 mt-2">Monitor your agents' performance</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <div className="bg-white rounded-lg shadow p-6">
          <p className="text-sm font-medium text-gray-600">Total Agents</p>
          <p className="text-3xl font-bold text-gray-900 mt-2">{overview?.total_agents || 0}</p>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <p className="text-sm font-medium text-gray-600">Active Agents</p>
          <p className="text-3xl font-bold text-gray-900 mt-2">{overview?.active_agents || 0}</p>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <p className="text-sm font-medium text-gray-600">Total Executions</p>
          <p className="text-3xl font-bold text-gray-900 mt-2">
            {overview?.total_executions || 0}
          </p>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <p className="text-sm font-medium text-gray-600">Success Rate</p>
          <p className="text-3xl font-bold text-gray-900 mt-2">
            {overview?.success_rate || 0}%
          </p>
        </div>
      </div>

      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-6">Execution Status</h2>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="status" />
            <YAxis />
            <Tooltip />
            <Bar dataKey="count" fill="#0ea5e9" />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}

