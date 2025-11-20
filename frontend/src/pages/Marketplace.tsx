import { useQuery, useMutation } from '@tanstack/react-query'
import apiClient from '../api/client'
import { Download, Star, Search } from 'lucide-react'
import { useState } from 'react'

export function Marketplace() {
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedCategory, setSelectedCategory] = useState<string | null>(null)

  const { data: listings, isLoading } = useQuery({
    queryKey: ['marketplace', searchQuery, selectedCategory],
    queryFn: async () => {
      const params = new URLSearchParams()
      if (searchQuery) params.append('search', searchQuery)
      if (selectedCategory) params.append('category', selectedCategory)
      const response = await apiClient.get(`/marketplace/listings?${params.toString()}`)
      return response.data
    },
  })

  const downloadMutation = useMutation({
    mutationFn: async (listingId: number) => {
      const response = await apiClient.post(`/marketplace/listings/${listingId}/download`)
      return response.data
    },
    onSuccess: (data) => {
      alert('Downloaded! You can now import this agent/workflow.')
    },
  })

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Marketplace</h1>
        <p className="text-gray-600 mt-2">Discover and download agents and workflows from the community</p>
      </div>

      {/* Search */}
      <div className="mb-6 flex items-center space-x-4">
        <div className="flex-1 relative">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
          <input
            type="text"
            placeholder="Search marketplace..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
          />
        </div>
      </div>

      {/* Listings */}
      {isLoading ? (
        <div className="text-center py-12">Loading marketplace...</div>
      ) : listings && listings.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {listings.map((listing: any) => (
            <div key={listing.id} className="bg-white rounded-lg shadow p-6 border border-gray-200">
              <div className="flex items-start justify-between mb-4">
                <div>
                  <h3 className="text-lg font-semibold text-gray-900">{listing.name}</h3>
                  <p className="text-sm text-gray-500 mt-1">{listing.category}</p>
                </div>
                {listing.is_featured && (
                  <span className="px-2 py-1 bg-yellow-100 text-yellow-800 text-xs font-medium rounded">
                    Featured
                  </span>
                )}
              </div>

              <p className="text-sm text-gray-600 mb-4 line-clamp-3">{listing.description}</p>

              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center space-x-4 text-sm text-gray-500">
                  <span className="flex items-center">
                    <Download className="w-4 h-4 mr-1" />
                    {listing.download_count}
                  </span>
                  <span className="flex items-center">
                    <Star className="w-4 h-4 mr-1" />
                    {listing.rating.toFixed(1)}
                  </span>
                </div>
                {listing.is_free ? (
                  <span className="text-green-600 font-medium">Free</span>
                ) : (
                  <span className="font-medium">${listing.price}</span>
                )}
              </div>

              <button
                onClick={() => downloadMutation.mutate(listing.id)}
                disabled={downloadMutation.isPending}
                className="w-full flex items-center justify-center px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50"
              >
                <Download className="w-4 h-4 mr-2" />
                {downloadMutation.isPending ? 'Downloading...' : 'Download'}
              </button>
            </div>
          ))}
        </div>
      ) : (
        <div className="bg-white rounded-lg shadow p-12 text-center">
          <p className="text-gray-500">No listings found. Try adjusting your search.</p>
        </div>
      )}
    </div>
  )
}

