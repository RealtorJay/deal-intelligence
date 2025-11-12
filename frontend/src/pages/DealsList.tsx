import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { dealsApi, DealFilters } from '../api/deals'
import { Link } from 'react-router-dom'
import DealCard from '../components/DealCard'

export default function DealsList() {
  const [filters, setFilters] = useState<DealFilters>({
    skip: 0,
    limit: 50,
  })
  
  const { data: deals, isLoading } = useQuery({
    queryKey: ['deals', filters],
    queryFn: () => dealsApi.getDeals(filters),
  })
  
  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold text-gray-900">Deals</h1>
      </div>
      
      <div className="bg-white shadow rounded-lg p-6 mb-6">
        <h2 className="text-lg font-medium text-gray-900 mb-4">Filters</h2>
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
          <div>
            <label className="block text-sm font-medium text-gray-700">Source</label>
            <select
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm"
              value={filters.source || ''}
              onChange={(e) => setFilters({ ...filters, source: e.target.value || undefined })}
            >
              <option value="">All Sources</option>
              <option value="loopnet">LoopNet</option>
              <option value="costar">CoStar</option>
              <option value="off_market">Off Market</option>
            </select>
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700">State</label>
            <input
              type="text"
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm"
              value={filters.state || ''}
              onChange={(e) => setFilters({ ...filters, state: e.target.value || undefined })}
              placeholder="e.g., CA"
            />
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700">Property Type</label>
            <select
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm"
              value={filters.property_type || ''}
              onChange={(e) => setFilters({ ...filters, property_type: e.target.value || undefined })}
            >
              <option value="">All Types</option>
              <option value="office">Office</option>
              <option value="retail">Retail</option>
              <option value="industrial">Industrial</option>
              <option value="multifamily">Multifamily</option>
            </select>
          </div>
        </div>
      </div>
      
      {isLoading ? (
        <div className="text-center py-8">Loading deals...</div>
      ) : deals && deals.length > 0 ? (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {deals.map((deal) => (
            <DealCard key={deal.id} deal={deal} />
          ))}
        </div>
      ) : (
        <div className="text-center py-8 text-gray-500">No deals found</div>
      )}
    </div>
  )
}

