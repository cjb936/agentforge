import { useQuery } from '@tanstack/react-query'
import apiClient from '../api/client'
import { Activity as ActivityIcon, CheckCircle, XCircle, Clock } from 'lucide-react'
import { formatDistanceToNow } from 'date-fns'

export function Activity() {
  const { data: feed, isLoading } = useQuery({
    queryKey: ['activity'],
    queryFn: async () => {
      const response = await apiClient.get('/activity/feed')
      return response.data
    },
  })

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="w-5 h-5 text-green-500" />
      case 'failed':
        return <XCircle className="w-5 h-5 text-red-500" />
      default:
        return <Clock className="w-5 h-5 text-yellow-500" />
    }
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Activity Feed</h1>
        <p className="text-gray-600 mt-2">Recent activity across your agents and workflows</p>
      </div>

      {isLoading ? (
        <div className="text-center py-12">Loading activity...</div>
      ) : feed && feed.activities.length > 0 ? (
        <div className="space-y-4">
          {feed.activities.map((activity: any) => (
            <div
              key={`${activity.type}_${activity.id}`}
              className="bg-white rounded-lg shadow p-4 border border-gray-200"
            >
              <div className="flex items-start space-x-4">
                <div className="flex-shrink-0 mt-1">
                  {getStatusIcon(activity.status)}
                </div>
                <div className="flex-1">
                  <div className="flex items-center justify-between">
                    <p className="text-sm font-medium text-gray-900">{activity.message}</p>
                    <span className="text-xs text-gray-500">
                      {formatDistanceToNow(new Date(activity.timestamp), { addSuffix: true })}
                    </span>
                  </div>
                  <p className="text-xs text-gray-500 mt-1">
                    {activity.type.replace('_', ' ')} • {activity.status}
                  </p>
                </div>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="bg-white rounded-lg shadow p-12 text-center">
          <ActivityIcon className="w-12 h-12 text-gray-400 mx-auto mb-4" />
          <p className="text-gray-500">No recent activity</p>
        </div>
      )}
    </div>
  )
}

