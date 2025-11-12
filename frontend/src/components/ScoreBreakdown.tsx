import { ScoringResult } from '../api/scoring'

interface ScoreBreakdownProps {
  score: ScoringResult
}

export default function ScoreBreakdown({ score }: ScoreBreakdownProps) {
  const getRecommendationColor = (rec?: string) => {
    switch (rec) {
      case 'strong_buy':
        return 'bg-green-100 text-green-800'
      case 'buy':
        return 'bg-blue-100 text-blue-800'
      case 'hold':
        return 'bg-yellow-100 text-yellow-800'
      case 'pass':
        return 'bg-red-100 text-red-800'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }
  
  return (
    <div>
      <div className="mb-4">
        <div className="flex items-center justify-between mb-2">
          <span className="text-sm font-medium text-gray-700">Total Score</span>
          <span className="text-2xl font-bold text-gray-900">
            {score.total_score.toFixed(1)}/100
          </span>
        </div>
        <div className="w-full bg-gray-200 rounded-full h-2">
          <div
            className="bg-blue-600 h-2 rounded-full"
            style={{ width: `${score.total_score}%` }}
          />
        </div>
      </div>
      
      {score.recommendation && (
        <div className="mb-4">
          <span className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium ${getRecommendationColor(score.recommendation)}`}>
            {score.recommendation.replace('_', ' ').toUpperCase()}
          </span>
        </div>
      )}
      
      {score.breakdown && (
        <div className="space-y-2">
          <h3 className="text-sm font-semibold text-gray-900">Factor Scores</h3>
          {Object.entries(score.breakdown).map(([factor, data]: [string, any]) => (
            <div key={factor} className="text-sm">
              <div className="flex justify-between mb-1">
                <span className="text-gray-700 capitalize">{factor.replace('_', ' ')}</span>
                <span className="text-gray-900 font-medium">{data.score?.toFixed(1) || 0}</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-1.5">
                <div
                  className="bg-blue-500 h-1.5 rounded-full"
                  style={{ width: `${data.score || 0}%` }}
                />
              </div>
            </div>
          ))}
        </div>
      )}
      
      {score.strengths && score.strengths.length > 0 && (
        <div className="mt-4">
          <h3 className="text-sm font-semibold text-gray-900 mb-2">Strengths</h3>
          <ul className="list-disc list-inside space-y-1 text-sm text-gray-700">
            {score.strengths.map((strength, idx) => (
              <li key={idx}>{strength}</li>
            ))}
          </ul>
        </div>
      )}
      
      {score.weaknesses && score.weaknesses.length > 0 && (
        <div className="mt-4">
          <h3 className="text-sm font-semibold text-gray-900 mb-2">Weaknesses</h3>
          <ul className="list-disc list-inside space-y-1 text-sm text-gray-700">
            {score.weaknesses.map((weakness, idx) => (
              <li key={idx}>{weakness}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}

