import { ProForma } from '../api/proforma'

interface ProFormaTableProps {
  proforma: ProForma
}

export default function ProFormaTable({ proforma }: ProFormaTableProps) {
  const formatCurrency = (value?: number) => {
    if (value === undefined || value === null) return 'N/A'
    return `$${value.toLocaleString(undefined, { maximumFractionDigits: 0 })}`
  }
  
  const formatPercent = (value?: number) => {
    if (value === undefined || value === null) return 'N/A'
    return `${value.toFixed(2)}%`
  }
  
  return (
    <div>
      <div className="grid grid-cols-2 gap-4 mb-4">
        <div>
          <div className="text-sm text-gray-500">NOI</div>
          <div className="text-lg font-semibold">{formatCurrency(proforma.noi)}</div>
        </div>
        <div>
          <div className="text-sm text-gray-500">Cap Rate</div>
          <div className="text-lg font-semibold">{formatPercent(proforma.cap_rate)}</div>
        </div>
        <div>
          <div className="text-sm text-gray-500">IRR</div>
          <div className="text-lg font-semibold">{formatPercent(proforma.irr)}</div>
        </div>
        <div>
          <div className="text-sm text-gray-500">Cash on Cash</div>
          <div className="text-lg font-semibold">{formatPercent(proforma.cash_on_cash_return)}</div>
        </div>
      </div>
      
      {proforma.cash_flow_statement && proforma.cash_flow_statement.length > 0 && (
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Year</th>
                <th className="px-4 py-2 text-right text-xs font-medium text-gray-500 uppercase">NOI</th>
                <th className="px-4 py-2 text-right text-xs font-medium text-gray-500 uppercase">Debt Service</th>
                <th className="px-4 py-2 text-right text-xs font-medium text-gray-500 uppercase">Cash Flow</th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {proforma.cash_flow_statement.slice(0, 10).map((year: any) => (
                <tr key={year.year}>
                  <td className="px-4 py-2 text-sm text-gray-900">{year.year}</td>
                  <td className="px-4 py-2 text-sm text-gray-900 text-right">
                    {formatCurrency(year.noi)}
                  </td>
                  <td className="px-4 py-2 text-sm text-gray-900 text-right">
                    {formatCurrency(year.debt_service)}
                  </td>
                  <td className="px-4 py-2 text-sm font-medium text-gray-900 text-right">
                    {formatCurrency(year.cash_flow)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}

