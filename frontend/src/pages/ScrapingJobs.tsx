import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { scrapingApi, ScrapingJobRequest } from '../api/scraping'

export default function ScrapingJobs() {
  const queryClient = useQueryClient()
  const [source, setSource] = useState('loopnet')
  
  const { data: jobs, isLoading } = useQuery({
    queryKey: ['scraping-jobs'],
    queryFn: () => scrapingApi.getJobs(),
  })
  
  const createJobMutation = useMutation({
    mutationFn: (request: ScrapingJobRequest) => scrapingApi.createJob(request),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['scraping-jobs'] })
    },
  })
  
  const handleCreateJob = () => {
    createJobMutation.mutate({ source })
  }
  
  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'bg-green-100 text-green-800'
      case 'running':
        return 'bg-blue-100 text-blue-800'
      case 'failed':
        return 'bg-red-100 text-red-800'
      case 'pending':
        return 'bg-yellow-100 text-yellow-800'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }
  
  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-6">Scraping Jobs</h1>
      
      <div className="bg-white shadow rounded-lg p-6 mb-6">
        <h2 className="text-lg font-medium text-gray-900 mb-4">Create New Job</h2>
        <div className="flex gap-4">
          <select
            className="rounded-md border-gray-300 shadow-sm"
            value={source}
            onChange={(e) => setSource(e.target.value)}
          >
            <option value="loopnet">LoopNet</option>
            <option value="costar">CoStar</option>
            <option value="off_market">Off Market</option>
          </select>
          <button
            onClick={handleCreateJob}
            disabled={createJobMutation.isPending}
            className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50"
          >
            {createJobMutation.isPending ? 'Creating...' : 'Start Scraping'}
          </button>
        </div>
      </div>
      
      <div className="bg-white shadow rounded-lg overflow-hidden">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">ID</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Source</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Listings Found</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Scraped</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Failed</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Created</th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {isLoading ? (
              <tr>
                <td colSpan={7} className="px-6 py-4 text-center text-gray-500">Loading...</td>
              </tr>
            ) : jobs && jobs.length > 0 ? (
              jobs.map((job) => (
                <tr key={job.id}>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">{job.id}</td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900 capitalize">{job.source}</td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(job.status)}`}>
                      {job.status}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">{job.total_listings_found}</td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">{job.listings_scraped}</td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">{job.listings_failed}</td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {new Date(job.created_at).toLocaleDateString()}
                  </td>
                </tr>
              ))
            ) : (
              <tr>
                <td colSpan={7} className="px-6 py-4 text-center text-gray-500">No jobs found</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}

