'use client'

import React from 'react'

interface QuestionDisplayProps {
  question: {
    id: string
    question_text: string
    technology: string
    difficulty: string
    position: string
    created_at: string
  } | null
  loading?: boolean
}

export function QuestionDisplay({ question, loading }: QuestionDisplayProps) {
  if (loading) {
    return (
      <div className="bg-white rounded-lg shadow-md p-6 animate-pulse">
        <div className="h-4 bg-gray-200 rounded w-1/4 mb-4"></div>
        <div className="h-6 bg-gray-200 rounded w-3/4 mb-2"></div>
        <div className="h-6 bg-gray-200 rounded w-full"></div>
      </div>
    )
  }

  if (!question) {
    return (
      <div className="bg-white rounded-lg shadow-md p-6 text-center">
        <p className="text-gray-500">No question selected. Please generate a question to get started.</p>
      </div>
    )
  }

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <span className="px-3 py-1 bg-blue-100 text-blue-800 text-sm font-medium rounded-full">
            {question.technology}
          </span>
          <span className={`px-3 py-1 text-sm font-medium rounded-full ${
            question.difficulty === 'easy' 
              ? 'bg-green-100 text-green-800'
              : question.difficulty === 'medium'
              ? 'bg-yellow-100 text-yellow-800'
              : 'bg-red-100 text-red-800'
          }`}>
            {question.difficulty.charAt(0).toUpperCase() + question.difficulty.slice(1)}
          </span>
        </div>
        <span className="text-sm text-gray-500">{question.position}</span>
      </div>
      
      <div className="prose max-w-none">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Question</h2>
        <p className="text-gray-700 text-lg leading-relaxed">{question.question_text}</p>
      </div>
    </div>
  )
}

