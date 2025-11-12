import { useParams, Link } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { dealsApi } from '../api/deals'
import { scoringApi } from '../api/scoring'
import { proformaApi } from '../api/proforma'
import ScoreBreakdown from '../components/ScoreBreakdown'
import ProFormaTable from '../components/ProFormaTable'

export default function DealDetail() {
  const { id } = useParams<{ id: string }>()
  const dealId = parseInt(id || '0')
  const queryClient = useQueryClient()
  
  const { data: deal, isLoading } = useQuery({
    queryKey: ['deal', dealId],
    queryFn: () => dealsApi.getDeal(dealId),
    enabled: !!dealId,
  })
  
  const { data: scoringResult } = useQuery({
    queryKey: ['scoring', dealId],
    queryFn: () => scoringApi.getResults(dealId),
    enabled: !!dealId,
  })
  
  const { data: proforma } = useQuery({
    queryKey: ['proforma', dealId],
    queryFn: () => proformaApi.get(dealId),
    enabled: !!dealId,
  })
  
  const scoreMutation = useMutation({
    mutationFn: () => scoringApi.scoreDeal(dealId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['scoring', dealId] })
    },
  })
  
  const proformaMutation = useMutation({
    mutationFn: () => proformaApi.generate(dealId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['proforma', dealId] })
    },
  })
  
  if (isLoading) {
    return <div className="text-center py-8">Loading deal...</div>
  }
  
  if (!deal) {
    return <div className="text-center py-8">Deal not found</div>
  }
  
  const latestScore = scoringResult && scoringResult.length > 0 ? scoringResult[0] : null
  
  return (
    <div>
      <Link to="/deals" className="text-blue-600 hover:text-blue-800 mb-4 inline-block">
        ← Back to Deals
      </Link>
      
      <div className="bg-white shadow rounded-lg p-6 mb-6">
        <h1 className="text-3xl font-bold text-gray-900 mb-4">{deal.title || 'Untitled Deal'}</h1>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <h2 className="text-lg font-semibold text-gray-900 mb-2">Property Details</h2>
            <dl className="space-y-2">
              <div>
                <dt className="text-sm font-medium text-gray-500">Address</dt>
                <dd className="text-sm text-gray-900">{deal.address || 'N/A'}</dd>
              </div>
              <div>
                <dt className="text-sm font-medium text-gray-500">Location</dt>
                <dd className="text-sm text-gray-900">{deal.city}, {deal.state}</dd>
              </div>
              <div>
                <dt className="text-sm font-medium text-gray-500">Property Type</dt>
                <dd className="text-sm text-gray-900">{deal.property_type || 'N/A'}</dd>
              </div>
              {deal.square_feet && (
                <div>
                  <dt className="text-sm font-medium text-gray-500">Square Feet</dt>
                  <dd className="text-sm text-gray-900">{deal.square_feet.toLocaleString()}</dd>
                </div>
              )}
            </dl>
          </div>
          
          <div>
            <h2 className="text-lg font-semibold text-gray-900 mb-2">Financials</h2>
            <dl className="space-y-2">
              {deal.asking_price && (
                <div>
                  <dt className="text-sm font-medium text-gray-500">Asking Price</dt>
                  <dd className="text-lg font-semibold text-gray-900">
                    ${deal.asking_price.toLocaleString()}
                  </dd>
                </div>
              )}
              {deal.cap_rate && (
                <div>
                  <dt className="text-sm font-medium text-gray-500">Cap Rate</dt>
                  <dd className="text-sm text-gray-900">{deal.cap_rate.toFixed(2)}%</dd>
                </div>
              )}
              {deal.noi && (
                <div>
                  <dt className="text-sm font-medium text-gray-500">NOI</dt>
                  <dd className="text-sm text-gray-900">${deal.noi.toLocaleString()}</dd>
                </div>
              )}
            </dl>
          </div>
        </div>
      </div>
      
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white shadow rounded-lg p-6">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-xl font-semibold text-gray-900">Scoring</h2>
            <button
              onClick={() => scoreMutation.mutate()}
              disabled={scoreMutation.isPending}
              className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50"
            >
              {scoreMutation.isPending ? 'Scoring...' : 'Score Deal'}
            </button>
          </div>
          
          {latestScore ? (
            <ScoreBreakdown score={latestScore} />
          ) : (
            <p className="text-gray-500">No scoring results yet. Click "Score Deal" to generate.</p>
          )}
        </div>
        
        <div className="bg-white shadow rounded-lg p-6">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-xl font-semibold text-gray-900">Pro Forma</h2>
            <div className="flex gap-2">
              <button
                onClick={() => proformaMutation.mutate()}
                disabled={proformaMutation.isPending}
                className="px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 disabled:opacity-50"
              >
                {proformaMutation.isPending ? 'Generating...' : 'Generate'}
              </button>
              {proforma && (
                <div className="flex gap-1">
                  <a
                    href={proformaApi.export(dealId, 'pdf')}
                    className="px-3 py-2 bg-gray-600 text-white rounded-md hover:bg-gray-700 text-sm"
                    download
                  >
                    PDF
                  </a>
                  <a
                    href={proformaApi.export(dealId, 'excel')}
                    className="px-3 py-2 bg-gray-600 text-white rounded-md hover:bg-gray-700 text-sm"
                    download
                  >
                    Excel
                  </a>
                </div>
              )}
            </div>
          </div>
          
          {proforma ? (
            <ProFormaTable proforma={proforma} />
          ) : (
            <p className="text-gray-500">No pro forma yet. Click "Generate" to create one.</p>
          )}
        </div>
      </div>
    </div>
  )
}

