'use client'

import React from 'react'

interface SessionSummary {
  session: {
    id: string
    position: string
    technology: string
    difficulty: string
    status: string
  }
  total_questions: number
  answered_questions: number
  evaluated_questions: number
  average_scores: {
    confidence: number
    completeness: number
    technical_depth: number
    communication: number
  } | null
  duration_seconds: number | null
}

interface SessionCompletionModalProps {
  summary: SessionSummary
  onClose: () => void
}

export function SessionCompletionModal({ summary, onClose }: SessionCompletionModalProps) {
  const formatDuration = (seconds: number | null): string => {
    if (!seconds) return 'N/A'
    const hours = Math.floor(seconds / 3600)
    const minutes = Math.floor((seconds % 3600) / 60)
    const secs = Math.floor(seconds % 60)
    if (hours > 0) {
      return `${hours}h ${minutes}m ${secs}s`
    }
    return `${minutes}m ${secs}s`
  }

  const getScoreColor = (score: number): string => {
    if (score >= 8) return 'text-green-600 bg-green-50'
    if (score >= 6) return 'text-yellow-600 bg-yellow-50'
    if (score >= 4) return 'text-orange-600 bg-orange-50'
    return 'text-red-600 bg-red-50'
  }

  const getScoreLabel = (score: number): string => {
    if (score >= 8) return 'Excellent'
    if (score >= 6) return 'Good'
    if (score >= 4) return 'Fair'
    return 'Needs Improvement'
  }

  return (
    <div className="fixed inset-0 z-50 overflow-y-auto">
      {/* Backdrop */}
      <div 
        className="fixed inset-0 bg-black bg-opacity-50 transition-opacity"
        onClick={onClose}
      />
      
      {/* Modal */}
      <div className="flex min-h-full items-center justify-center p-4">
        <div className="relative bg-white rounded-lg shadow-xl max-w-2xl w-full transform transition-all">
          {/* Header */}
          <div className="bg-gradient-to-r from-green-500 to-green-600 px-6 py-4 rounded-t-lg">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="w-12 h-12 bg-white bg-opacity-20 rounded-full flex items-center justify-center">
                  <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                </div>
                <div>
                  <h2 className="text-2xl font-bold text-white">Session Completed!</h2>
                  <p className="text-green-100 text-sm">Great job completing your interview practice</p>
                </div>
              </div>
              <button
                onClick={onClose}
                className="text-white hover:text-green-100 transition-colors"
                aria-label="Close"
              >
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
          </div>

          {/* Content */}
          <div className="px-6 py-6">
            {/* Session Info */}
            <div className="mb-6 p-4 bg-gray-50 rounded-lg">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <p className="text-sm text-gray-600 mb-1">Technology</p>
                  <p className="font-semibold text-gray-900">{summary.session.technology}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600 mb-1">Difficulty</p>
                  <p className="font-semibold text-gray-900 capitalize">{summary.session.difficulty}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600 mb-1">Position</p>
                  <p className="font-semibold text-gray-900">{summary.session.position}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600 mb-1">Duration</p>
                  <p className="font-semibold text-gray-900">{formatDuration(summary.duration_seconds)}</p>
                </div>
              </div>
            </div>

            {/* Statistics */}
            <div className="mb-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Session Statistics</h3>
              <div className="grid grid-cols-3 gap-4">
                <div className="bg-blue-50 rounded-lg p-4 text-center">
                  <div className="text-3xl font-bold text-blue-600">{summary.total_questions}</div>
                  <div className="text-sm text-gray-600 mt-1">Total Questions</div>
                </div>
                <div className="bg-green-50 rounded-lg p-4 text-center">
                  <div className="text-3xl font-bold text-green-600">{summary.answered_questions}</div>
                  <div className="text-sm text-gray-600 mt-1">Answered</div>
                </div>
                <div className="bg-purple-50 rounded-lg p-4 text-center">
                  <div className="text-3xl font-bold text-purple-600">{summary.evaluated_questions}</div>
                  <div className="text-sm text-gray-600 mt-1">Evaluated</div>
                </div>
              </div>
            </div>

            {/* Average Scores */}
            {summary.average_scores && (
              <div className="mb-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Average Scores</h3>
                <div className="space-y-3">
                  {Object.entries(summary.average_scores).map(([key, value]) => (
                    <div key={key} className="bg-gray-50 rounded-lg p-4">
                      <div className="flex items-center justify-between mb-2">
                        <div className="flex items-center gap-2">
                          <span className="text-sm font-medium text-gray-700 capitalize">
                            {key.replace('_', ' ')}
                          </span>
                          <span className={`text-xs font-semibold px-2 py-1 rounded ${getScoreColor(value)}`}>
                            {getScoreLabel(value)}
                          </span>
                        </div>
                        <span className="text-xl font-bold text-gray-900">
                          {value.toFixed(1)}/10
                        </span>
                      </div>
                      {/* Progress Bar */}
                      <div className="w-full bg-gray-200 rounded-full h-2.5">
                        <div
                          className={`h-2.5 rounded-full transition-all ${
                            value >= 8 ? 'bg-green-500' :
                            value >= 6 ? 'bg-yellow-500' :
                            value >= 4 ? 'bg-orange-500' : 'bg-red-500'
                          }`}
                          style={{ width: `${(value / 10) * 100}%` }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Overall Performance */}
            {summary.average_scores && (
              <div className="bg-gradient-to-r from-blue-50 to-purple-50 rounded-lg p-4 mb-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600 mb-1">Overall Performance</p>
                    <p className="text-2xl font-bold text-gray-900">
                      {(
                        (summary.average_scores.confidence +
                         summary.average_scores.completeness +
                         summary.average_scores.technical_depth +
                         summary.average_scores.communication) /
                        4
                      ).toFixed(1)}
                      <span className="text-lg text-gray-600">/10</span>
                    </p>
                  </div>
                  <div className="text-right">
                    <p className="text-sm text-gray-600 mb-1">Completion Rate</p>
                    <p className="text-2xl font-bold text-gray-900">
                      {Math.round((summary.answered_questions / summary.total_questions) * 100)}%
                    </p>
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* Footer */}
          <div className="bg-gray-50 px-6 py-4 rounded-b-lg flex justify-end gap-3">
            <button
              onClick={onClose}
              className="px-6 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 transition-colors font-medium"
            >
              View Dashboard
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

