import { Link } from 'react-router-dom'
import { Deal } from '../api/deals'

interface DealCardProps {
  deal: Deal
}

export default function DealCard({ deal }: DealCardProps) {
  return (
    <Link
      to={`/deals/${deal.id}`}
      className="block bg-white rounded-lg shadow hover:shadow-lg transition-shadow p-6"
    >
      <h3 className="text-lg font-semibold text-gray-900 mb-2">
        {deal.title || 'Untitled Deal'}
      </h3>
      <p className="text-sm text-gray-600 mb-2">{deal.address}</p>
      <p className="text-sm text-gray-500 mb-4">
        {deal.city}, {deal.state}
      </p>
      
      <div className="flex justify-between items-center">
        {deal.asking_price && (
          <div className="text-xl font-bold text-blue-600">
            ${deal.asking_price.toLocaleString()}
          </div>
        )}
        {deal.cap_rate && (
          <div className="text-sm text-gray-600">
            Cap: {deal.cap_rate.toFixed(2)}%
          </div>
        )}
      </div>
      
      {deal.property_type && (
        <div className="mt-2">
          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
            {deal.property_type}
          </span>
        </div>
      )}
    </Link>
  )
}

