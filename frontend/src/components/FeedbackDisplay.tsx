'use client'

interface Evaluation {
  id: string
  confidence_score: number
  completeness_score: number
  technical_depth_score: number
  communication_score: number
  strengths: string[]
  weaknesses: string[]
  suggestions: string[]
  created_at: string
}

interface FeedbackDisplayProps {
  evaluation: Evaluation | null
  loading?: boolean
}

export function FeedbackDisplay({ evaluation, loading }: FeedbackDisplayProps) {
  if (loading) {
    return (
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 animate-pulse">
        <div className="h-6 bg-gray-200 rounded w-1/4 mb-4"></div>
        <div className="space-y-4">
          <div className="h-4 bg-gray-200 rounded w-full"></div>
          <div className="h-4 bg-gray-200 rounded w-3/4"></div>
        </div>
      </div>
    )
  }

  if (!evaluation) {
    return (
      <div className="bg-gray-50 rounded-lg p-6 border border-gray-200">
        <p className="text-gray-500 text-center">
          No evaluation available yet. Submit an answer to receive feedback.
        </p>
      </div>
    )
  }

  const scores = [
    { name: 'Confidence', score: evaluation.confidence_score, color: 'blue' },
    { name: 'Completeness', score: evaluation.completeness_score, color: 'green' },
    { name: 'Technical Depth', score: evaluation.technical_depth_score, color: 'purple' },
    { name: 'Communication', score: evaluation.communication_score, color: 'orange' },
  ]

  const getScoreColor = (score: number) => {
    if (score >= 8) return 'text-green-600 bg-green-50 border-green-200'
    if (score >= 6) return 'text-yellow-600 bg-yellow-50 border-yellow-200'
    return 'text-red-600 bg-red-50 border-red-200'
  }

  const getBarColor = (score: number) => {
    if (score >= 8) return 'bg-green-500'
    if (score >= 6) return 'bg-yellow-500'
    return 'bg-red-500'
  }

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 space-y-6">
      <div>
        <div className="flex items-center justify-between mb-2">
          <h2 className="text-2xl font-bold text-gray-900">Evaluation Results</h2>
          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
            <svg className="w-3 h-3 mr-1" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M11.3 1.046A1 1 0 0112 2v5h4a1 1 0 01.82 1.573l-7 10A1 1 0 018 18v-5H4a1 1 0 01-.82-1.573l7-10a1 1 0 011.12-.38z" clipRule="evenodd" />
            </svg>
            Personalized
          </span>
        </div>
        <p className="text-sm text-gray-600">
          Your answer has been evaluated across 4 key metrics. Feedback is personalized based on your interview history.
        </p>
      </div>

      {/* Score Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {scores.map(({ name, score }) => (
          <div
            key={name}
            className={`border-2 rounded-lg p-4 ${getScoreColor(score)}`}
          >
            <div className="flex items-center justify-between mb-2">
              <span className="font-semibold">{name}</span>
              <span className="text-2xl font-bold">{score.toFixed(1)}/10</span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div
                className={`h-2 rounded-full ${getBarColor(score)}`}
                style={{ width: `${(score / 10) * 100}%` }}
              ></div>
            </div>
          </div>
        ))}
      </div>

      {/* Strengths */}
      {evaluation.strengths.length > 0 && (
        <div>
          <h3 className="text-lg font-semibold text-gray-900 mb-3 flex items-center">
            <span className="text-green-600 mr-2">✓</span>
            Strengths
          </h3>
          <ul className="space-y-2">
            {evaluation.strengths.map((strength, index) => (
              <li
                key={index}
                className="flex items-start text-gray-700 bg-green-50 rounded-md p-3 border border-green-200"
              >
                <span className="text-green-600 mr-2 mt-0.5">•</span>
                <span>{strength}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Weaknesses */}
      {evaluation.weaknesses.length > 0 && (
        <div>
          <h3 className="text-lg font-semibold text-gray-900 mb-3 flex items-center">
            <span className="text-yellow-600 mr-2">⚠</span>
            Areas for Improvement
          </h3>
          <ul className="space-y-2">
            {evaluation.weaknesses.map((weakness, index) => (
              <li
                key={index}
                className="flex items-start text-gray-700 bg-yellow-50 rounded-md p-3 border border-yellow-200"
              >
                <span className="text-yellow-600 mr-2 mt-0.5">•</span>
                <span>{weakness}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Suggestions */}
      {evaluation.suggestions.length > 0 && (
        <div>
          <h3 className="text-lg font-semibold text-gray-900 mb-3 flex items-center">
            <span className="text-blue-600 mr-2">💡</span>
            Suggestions
          </h3>
          <ul className="space-y-2">
            {evaluation.suggestions.map((suggestion, index) => (
              <li
                key={index}
                className="flex items-start text-gray-700 bg-blue-50 rounded-md p-3 border border-blue-200"
              >
                <span className="text-blue-600 mr-2 mt-0.5">•</span>
                <span>{suggestion}</span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}

