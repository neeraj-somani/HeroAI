'use client'

import { useState } from 'react'
import { AudioRecorder } from './AudioRecorder'
import { AudioPlayback } from './AudioPlayback'
import { answersApi } from '@/lib/api'

interface AnswerInputProps {
  questionId: string | null
  onSubmit: (answerText: string, answerId?: string) => Promise<void>
  loading?: boolean
  disabled?: boolean
}

type InputMode = 'text' | 'audio'

export function AnswerInput({ questionId, onSubmit, loading = false, disabled = false }: AnswerInputProps) {
  const [inputMode, setInputMode] = useState<InputMode>('text')
  const [answerText, setAnswerText] = useState('')
  const [recordedAudio, setRecordedAudio] = useState<Blob | null>(null)
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!questionId) {
      setError('No question selected')
      return
    }

    if (inputMode === 'text' && !answerText.trim()) {
      setError('Please enter an answer')
      return
    }

    if (inputMode === 'audio' && !recordedAudio) {
      setError('Please record an audio answer')
      return
    }

    try {
      setIsSubmitting(true)
      setError(null)
      setSuccess(false)
      
      if (inputMode === 'text') {
        await onSubmit(answerText.trim())
        setAnswerText('')
      } else {
        // Submit audio answer
        if (!recordedAudio || !questionId) return
        
        // Convert blob to File
        const audioFile = new File([recordedAudio], 'recording.webm', {
          type: recordedAudio.type || 'audio/webm',
        })
        
        const response = await answersApi.submitAudio(questionId, audioFile)
        
        // Call onSubmit with empty string and the answer ID for audio
        // This tells the parent that the answer was already submitted
        await onSubmit('', response.answer.id)
        
        setRecordedAudio(null)
      }
      
      setSuccess(true)
      
      // Clear success message after 3 seconds
      setTimeout(() => {
        setSuccess(false)
      }, 3000)
    } catch (err: any) {
      setError(err.message || 'Failed to submit answer')
    } finally {
      setIsSubmitting(false)
    }
  }

  const handleClear = () => {
    if (inputMode === 'text') {
      setAnswerText('')
    } else {
      setRecordedAudio(null)
    }
    setError(null)
    setSuccess(false)
  }

  const handleRecordingComplete = (audioBlob: Blob) => {
    setRecordedAudio(audioBlob)
    setError(null)
  }

  const handleRecordingError = (errorMessage: string) => {
    setError(errorMessage)
  }

  if (!questionId) {
    return (
      <div className="bg-gray-50 rounded-lg p-6 border border-gray-200">
        <p className="text-gray-500 text-center">
          Please generate a question first to submit an answer.
        </p>
      </div>
    )
  }

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
      <div className="mb-4">
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Your Answer</h2>
        <p className="text-sm text-gray-600">
          {inputMode === 'text' 
            ? 'Type your answer to the question above. Your answer will be saved to both the database and local filesystem.'
            : 'Record your audio answer to the question above. Your audio will be saved to the local filesystem.'}
        </p>
      </div>

      {/* Mode Toggle */}
      <div className="mb-4">
        <div className="flex gap-2 border border-gray-200 rounded-md p-1 bg-gray-50">
          <button
            type="button"
            onClick={() => {
              setInputMode('text')
              setError(null)
            }}
            disabled={disabled || isSubmitting || loading}
            className={`flex-1 px-4 py-2 rounded-md text-sm font-medium transition-colors ${
              inputMode === 'text'
                ? 'bg-white text-blue-600 shadow-sm'
                : 'text-gray-600 hover:text-gray-900'
            } disabled:opacity-50 disabled:cursor-not-allowed`}
          >
            Text
          </button>
          <button
            type="button"
            onClick={() => {
              setInputMode('audio')
              setError(null)
            }}
            disabled={disabled || isSubmitting || loading}
            className={`flex-1 px-4 py-2 rounded-md text-sm font-medium transition-colors ${
              inputMode === 'audio'
                ? 'bg-white text-blue-600 shadow-sm'
                : 'text-gray-600 hover:text-gray-900'
            } disabled:opacity-50 disabled:cursor-not-allowed`}
          >
            Audio
          </button>
        </div>
      </div>

      {error && (
        <div className="mb-4 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-md">
          {error}
        </div>
      )}

      {success && (
        <div className="mb-4 bg-green-50 border border-green-200 text-green-700 px-4 py-3 rounded-md">
          ✓ Answer saved successfully!
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-4">
        {inputMode === 'text' ? (
          <div>
            <label htmlFor="answer" className="block text-sm font-medium text-gray-700 mb-2">
              Answer
            </label>
            <textarea
              id="answer"
              rows={8}
              value={answerText}
              onChange={(e) => setAnswerText(e.target.value)}
              disabled={disabled || isSubmitting || loading}
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 disabled:bg-gray-100 disabled:cursor-not-allowed resize-y"
              placeholder="Type your answer here..."
            />
            <p className="mt-1 text-xs text-gray-500">
              {answerText.length} characters
            </p>
          </div>
        ) : (
          <div className="space-y-4">
            <AudioRecorder
              onRecordingComplete={handleRecordingComplete}
              onError={handleRecordingError}
              disabled={disabled || isSubmitting || loading}
            />
            {recordedAudio && (
              <div>
                <p className="text-sm font-medium text-gray-700 mb-2">Recorded Audio</p>
                <AudioPlayback audioBlob={recordedAudio} />
              </div>
            )}
          </div>
        )}

        <div className="flex gap-3">
          <button
            type="submit"
            disabled={
              disabled || 
              isSubmitting || 
              loading || 
              (inputMode === 'text' && !answerText.trim()) ||
              (inputMode === 'audio' && !recordedAudio)
            }
            className="flex-1 bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
          >
            {isSubmitting ? 'Saving...' : 'Submit Answer'}
          </button>
          <button
            type="button"
            onClick={handleClear}
            disabled={
              disabled || 
              isSubmitting || 
              loading || 
              (inputMode === 'text' && !answerText) ||
              (inputMode === 'audio' && !recordedAudio)
            }
            className="px-4 py-2 border border-gray-300 rounded-md text-gray-700 hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-gray-500 focus:ring-offset-2 disabled:bg-gray-100 disabled:cursor-not-allowed transition-colors"
          >
            Clear
          </button>
        </div>
      </form>
    </div>
  )
}

