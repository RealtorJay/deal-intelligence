import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { criteriaApi, InvestmentCriteriaCreate } from '../api/criteria'

export default function InvestmentCriteria() {
  const queryClient = useQueryClient()
  const [editingId, setEditingId] = useState<number | null>(null)
  const [formData, setFormData] = useState<InvestmentCriteriaCreate>({
    name: '',
    is_default: false,
  })
  
  const { data: criteriaList, isLoading } = useQuery({
    queryKey: ['criteria'],
    queryFn: () => criteriaApi.getAll(),
  })
  
  const createMutation = useMutation({
    mutationFn: (data: InvestmentCriteriaCreate) => criteriaApi.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['criteria'] })
      resetForm()
    },
  })
  
  const updateMutation = useMutation({
    mutationFn: ({ id, data }: { id: number; data: InvestmentCriteriaCreate }) =>
      criteriaApi.update(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['criteria'] })
      resetForm()
    },
  })
  
  const deleteMutation = useMutation({
    mutationFn: (id: number) => criteriaApi.delete(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['criteria'] })
    },
  })
  
  const resetForm = () => {
    setFormData({ name: '', is_default: false })
    setEditingId(null)
  }
  
  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (editingId) {
      updateMutation.mutate({ id: editingId, data: formData })
    } else {
      createMutation.mutate(formData)
    }
  }
  
  const handleEdit = (criteria: any) => {
    setFormData({
      name: criteria.name,
      is_default: criteria.is_default === 1,
      min_cap_rate: criteria.min_cap_rate,
      max_cap_rate: criteria.max_cap_rate,
      min_noi: criteria.min_noi,
      preferred_states: criteria.preferred_states,
      preferred_cities: criteria.preferred_cities,
      preferred_property_types: criteria.preferred_property_types,
    })
    setEditingId(criteria.id)
  }
  
  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-6">Investment Criteria</h1>
      
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white shadow rounded-lg p-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">
            {editingId ? 'Edit Criteria' : 'Create New Criteria'}
          </h2>
          
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700">Name</label>
              <input
                type="text"
                required
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm"
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              />
            </div>
            
            <div>
              <label className="flex items-center">
                <input
                  type="checkbox"
                  className="rounded border-gray-300"
                  checked={formData.is_default}
                  onChange={(e) => setFormData({ ...formData, is_default: e.target.checked })}
                />
                <span className="ml-2 text-sm text-gray-700">Set as default</span>
              </label>
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700">Min Cap Rate (%)</label>
              <input
                type="number"
                step="0.1"
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm"
                value={formData.min_cap_rate || ''}
                onChange={(e) => setFormData({ ...formData, min_cap_rate: parseFloat(e.target.value) || undefined })}
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700">Max Cap Rate (%)</label>
              <input
                type="number"
                step="0.1"
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm"
                value={formData.max_cap_rate || ''}
                onChange={(e) => setFormData({ ...formData, max_cap_rate: parseFloat(e.target.value) || undefined })}
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700">Min NOI ($)</label>
              <input
                type="number"
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm"
                value={formData.min_noi || ''}
                onChange={(e) => setFormData({ ...formData, min_noi: parseFloat(e.target.value) || undefined })}
              />
            </div>
            
            <div className="flex gap-2">
              <button
                type="submit"
                className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700"
              >
                {editingId ? 'Update' : 'Create'}
              </button>
              {editingId && (
                <button
                  type="button"
                  onClick={resetForm}
                  className="px-4 py-2 bg-gray-300 text-gray-700 rounded-md hover:bg-gray-400"
                >
                  Cancel
                </button>
              )}
            </div>
          </form>
        </div>
        
        <div className="bg-white shadow rounded-lg p-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">Existing Criteria</h2>
          
          {isLoading ? (
            <div className="text-center py-4">Loading...</div>
          ) : criteriaList && criteriaList.length > 0 ? (
            <div className="space-y-4">
              {criteriaList.map((criteria) => (
                <div key={criteria.id} className="border border-gray-200 rounded-lg p-4">
                  <div className="flex justify-between items-start">
                    <div>
                      <h3 className="font-semibold text-gray-900">
                        {criteria.name}
                        {criteria.is_default === 1 && (
                          <span className="ml-2 text-xs bg-blue-100 text-blue-800 px-2 py-1 rounded">
                            Default
                          </span>
                        )}
                      </h3>
                      <p className="text-sm text-gray-600 mt-1">
                        Cap Rate: {criteria.min_cap_rate || 'N/A'} - {criteria.max_cap_rate || 'N/A'}%
                      </p>
                      <p className="text-sm text-gray-600">
                        Min NOI: ${criteria.min_noi?.toLocaleString() || 'N/A'}
                      </p>
                    </div>
                    <div className="flex gap-2">
                      <button
                        onClick={() => handleEdit(criteria)}
                        className="text-blue-600 hover:text-blue-800 text-sm"
                      >
                        Edit
                      </button>
                      <button
                        onClick={() => deleteMutation.mutate(criteria.id)}
                        className="text-red-600 hover:text-red-800 text-sm"
                      >
                        Delete
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-4 text-gray-500">No criteria defined</div>
          )}
        </div>
      </div>
    </div>
  )
}

