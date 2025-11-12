import { useQuery } from '@tanstack/react-query'
import { dealsApi } from '../api/deals'
import { Link } from 'react-router-dom'

export default function Dashboard() {
  const { data: deals, isLoading } = useQuery({
    queryKey: ['deals', { limit: 10 }],
    queryFn: () => dealsApi.getDeals({ limit: 10 }),
  })
  
  const totalDeals = deals?.length || 0
  const avgPrice = deals?.reduce((sum, deal) => sum + (deal.asking_price || 0), 0) / (totalDeals || 1)
  
  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-6">Dashboard</h1>
      
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4 mb-8">
        <div className="bg-white overflow-hidden shadow rounded-lg">
          <div className="p-5">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <div className="text-2xl font-bold text-gray-900">{totalDeals}</div>
              </div>
              <div className="ml-5 w-0 flex-1">
                <dl>
                  <dt className="text-sm font-medium text-gray-500 truncate">Total Deals</dt>
                </dl>
              </div>
            </div>
          </div>
        </div>
        
        <div className="bg-white overflow-hidden shadow rounded-lg">
          <div className="p-5">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <div className="text-2xl font-bold text-gray-900">
                  ${avgPrice ? avgPrice.toLocaleString(undefined, { maximumFractionDigits: 0 }) : '0'}
                </div>
              </div>
              <div className="ml-5 w-0 flex-1">
                <dl>
                  <dt className="text-sm font-medium text-gray-500 truncate">Avg Price</dt>
                </dl>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <div className="bg-white shadow rounded-lg">
        <div className="px-4 py-5 sm:p-6">
          <h2 className="text-lg font-medium text-gray-900 mb-4">Recent Deals</h2>
          {isLoading ? (
            <div className="text-center py-4">Loading...</div>
          ) : deals && deals.length > 0 ? (
            <div className="space-y-4">
              {deals.map((deal) => (
                <Link
                  key={deal.id}
                  to={`/deals/${deal.id}`}
                  className="block p-4 border border-gray-200 rounded-lg hover:bg-gray-50"
                >
                  <div className="flex justify-between items-start">
                    <div>
                      <h3 className="text-lg font-medium text-gray-900">{deal.title || 'Untitled Deal'}</h3>
                      <p className="text-sm text-gray-500">{deal.address}</p>
                      <p className="text-sm text-gray-500">{deal.city}, {deal.state}</p>
                    </div>
                    <div className="text-right">
                      {deal.asking_price && (
                        <p className="text-lg font-semibold text-gray-900">
                          ${deal.asking_price.toLocaleString()}
                        </p>
                      )}
                      {deal.cap_rate && (
                        <p className="text-sm text-gray-500">Cap: {deal.cap_rate.toFixed(2)}%</p>
                      )}
                    </div>
                  </div>
                </Link>
              ))}
            </div>
          ) : (
            <div className="text-center py-4 text-gray-500">No deals found</div>
          )}
        </div>
      </div>
    </div>
  )
}

