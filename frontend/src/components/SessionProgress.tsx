'use client'

import { useEffect, useState } from 'react'

interface Session {
  id: string
  total_questions: number
  current_question_index: number
  status: string
  duration_seconds?: number
}

interface SessionProgressProps {
  session: Session | null
}

export function SessionProgress({ session }: SessionProgressProps) {
  const [duration, setDuration] = useState<number>(session?.duration_seconds || 0)

  // Update duration every second if session is active
  useEffect(() => {
    if (!session || session.status !== 'active') {
      if (session?.duration_seconds !== undefined) {
        setDuration(session.duration_seconds)
      }
      return
    }

    // Initialize duration from session if available
    if (session.duration_seconds !== undefined) {
      setDuration(session.duration_seconds)
    }

    const interval = setInterval(() => {
      setDuration(prev => prev + 1)
    }, 1000)

    return () => clearInterval(interval)
  }, [session])

  if (!session) {
    return null
  }

  const answeredQuestions = session.current_question_index
  const totalQuestions = session.total_questions || 1
  const progressPercentage = totalQuestions > 0 ? (answeredQuestions / totalQuestions) * 100 : 0

  const formatDuration = (seconds: number) => {
    const hours = Math.floor(seconds / 3600)
    const minutes = Math.floor((seconds % 3600) / 60)
    const secs = seconds % 60
    if (hours > 0) {
      return `${hours}h ${minutes}m ${secs}s`
    }
    return `${minutes}m ${secs}s`
  }

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
      <div className="flex items-center justify-between mb-2">
        <h3 className="text-sm font-medium text-gray-700">Session Progress</h3>
        <span className="text-sm text-gray-600">
          {answeredQuestions} / {totalQuestions} questions
        </span>
      </div>
      
      <div className="w-full bg-gray-200 rounded-full h-2 mb-2">
        <div
          className="bg-blue-600 h-2 rounded-full transition-all duration-300"
          style={{ width: `${progressPercentage}%` }}
        ></div>
      </div>
      
      <div className="flex items-center justify-between text-xs text-gray-500">
        <span className="capitalize">Status: {session.status}</span>
        <span>{Math.round(progressPercentage)}% complete</span>
      </div>

      {session.status === 'active' && (
        <div className="mt-2 pt-2 border-t border-gray-200">
          <div className="flex items-center justify-between text-xs text-gray-500">
            <span>Duration:</span>
            <span className="font-medium">{formatDuration(duration)}</span>
          </div>
        </div>
      )}
    </div>
  )
}

