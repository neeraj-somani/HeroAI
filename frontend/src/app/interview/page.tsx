'use client'

import { useState, useEffect, useRef, useCallback } from 'react'
import { useRouter } from 'next/navigation'
import { ProtectedRoute } from '@/components/ProtectedRoute'
import { QuestionSelector } from '@/components/QuestionSelector'
import { QuestionDisplay } from '@/components/QuestionDisplay'
import { AnswerInput } from '@/components/AnswerInput'
import { FeedbackDisplay } from '@/components/FeedbackDisplay'
import { SessionProgress } from '@/components/SessionProgress'
import { TranscriptionDisplay } from '@/components/TranscriptionDisplay'
import { SessionCompletionModal } from '@/components/SessionCompletionModal'
import { sessionsApi, questionsApi, answersApi, evaluationsApi } from '@/lib/api'
import { useAuth } from '@/contexts/AuthContext'

interface Question {
  id: string
  session_id: string
  question_text: string
  technology: string
  difficulty: string
  position: string
  created_at: string
}

interface Session {
  id: string
  position: string
  technology: string
  difficulty: string
  status: string
  current_question_index: number
  total_questions: number
  created_at: string
  updated_at: string
}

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

interface Answer {
  id: string
  question_id: string
  user_id: string
  answer_text: string | null
  audio_file_path: string | null
  transcription_text: string | null
  created_at: string
  updated_at: string
}

interface SessionQuestionData {
  question: Question
  answer: Answer | null
  evaluation: Evaluation | null
}

export default function InterviewPage() {
  const router = useRouter()
  const { user } = useAuth()
  const [session, setSession] = useState<Session | null>(null)
  const [sessionQuestions, setSessionQuestions] = useState<SessionQuestionData[]>([])
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState<number>(0)
  const [loading, setLoading] = useState(false)
  const [evaluating, setEvaluating] = useState(false)
  const [transcribing, setTranscribing] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [sessionStartTime, setSessionStartTime] = useState<Date | null>(null)
  const [completionSummary, setCompletionSummary] = useState<{
    session: Session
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
  } | null>(null)
  const autoSaveIntervalRef = useRef<NodeJS.Timeout | null>(null)

  // Get current question, answer, and evaluation
  const currentQuestionData = sessionQuestions[currentQuestionIndex] || null
  const currentQuestion = currentQuestionData?.question || null
  const currentAnswer = currentQuestionData?.answer || null
  const currentEvaluation = currentQuestionData?.evaluation || null

  // Load active session on mount and resume if exists
  useEffect(() => {
    if (user) {
      resumeActiveSession()
    }
    return () => {
      // Cleanup: save session state before unmount
      if (session && session.status === 'active') {
        saveSessionState()
      }
      if (autoSaveIntervalRef.current) {
        clearInterval(autoSaveIntervalRef.current)
      }
    }
  }, [user])

  // Auto-save session state every 30 seconds
  useEffect(() => {
    if (session && session.status === 'active') {
      autoSaveIntervalRef.current = setInterval(() => {
        saveSessionState()
      }, 30000) // 30 seconds

      return () => {
        if (autoSaveIntervalRef.current) {
          clearInterval(autoSaveIntervalRef.current)
        }
      }
    }
  }, [session])

  const resumeActiveSession = async () => {
    try {
      setLoading(true)
      const sessions = await sessionsApi.list('active')
      if (sessions.length > 0) {
        const activeSession = sessions[0]
        setSession(activeSession)
        
        // Load complete session state
        const sessionState = await sessionsApi.getState(activeSession.id)
        
        // Restore session questions
        const questionsData: SessionQuestionData[] = sessionState.questions.map((q: any) => ({
          question: q.question,
          answer: q.answer,
          evaluation: q.evaluation,
        }))
        setSessionQuestions(questionsData)
        
        // Set current question index (last question or first unanswered)
        if (questionsData.length > 0) {
          const lastAnsweredIndex = questionsData.findIndex(
            (q, idx) => idx === questionsData.length - 1 || !q.answer
          )
          const indexToShow = lastAnsweredIndex >= 0 ? lastAnsweredIndex : questionsData.length - 1
          setCurrentQuestionIndex(indexToShow)
        }
        
        // Set session start time
        if (activeSession.created_at) {
          setSessionStartTime(new Date(activeSession.created_at))
        }
      }
    } catch (err) {
      console.error('Error resuming session:', err)
    } finally {
      setLoading(false)
    }
  }

  const saveSessionState = useCallback(async () => {
    if (!session || session.status !== 'active') return
    
    try {
      // Update session with current question index
      await sessionsApi.update(session.id, {
        current_question_index: currentQuestionIndex,
      })
    } catch (err) {
      console.error('Error auto-saving session state:', err)
    }
  }, [session, currentQuestionIndex])

  const createSession = async (data: { technology: string; difficulty: string; position: string }) => {
    try {
      setLoading(true)
      setError(null)

      let currentSession = session

      // Create session if it doesn't exist
      if (!currentSession) {
        currentSession = await sessionsApi.create(data)
        setSession(currentSession)
        setSessionStartTime(new Date())
      }

      // Generate question
      const response = await questionsApi.generate({
        session_id: currentSession.id,
        technology: data.technology,
        difficulty: data.difficulty,
        position: data.position,
      })

      // Add new question to session questions
      const newQuestionData: SessionQuestionData = {
        question: response.question,
        answer: null,
        evaluation: null,
      }
      
      setSessionQuestions(prev => {
        const updated = [...prev, newQuestionData]
        setCurrentQuestionIndex(updated.length - 1) // Navigate to new question
        return updated
      })
      setSession(response.session)
      
      // Auto-save session state
      await saveSessionState()
    } catch (err: any) {
      setError(err.message || 'Failed to generate question')
      console.error('Error generating question:', err)
    } finally {
      setLoading(false)
    }
  }

  const navigateToQuestion = async (direction: 'prev' | 'next') => {
    if (direction === 'prev' && currentQuestionIndex > 0) {
      setCurrentQuestionIndex(currentQuestionIndex - 1)
      await saveSessionState()
    } else if (direction === 'next' && currentQuestionIndex < sessionQuestions.length - 1) {
      setCurrentQuestionIndex(currentQuestionIndex + 1)
      await saveSessionState()
    }
  }

  const handleAnswerSubmit = async (answerText: string, answerId?: string) => {
    if (!currentQuestion || !session) {
      throw new Error('No question or session selected')
    }

    try {
      let answerResponse
      
      // If answerId is provided, the answer was already submitted (e.g., audio)
      // Otherwise, submit text answer
      if (answerId) {
        // Answer already submitted, get it (may have transcription)
        const answer = await answersApi.get(answerId)
        answerResponse = {
          answer,
          file_path: answer.audio_file_path || '',
          message: 'Answer already submitted',
        }
        
        // If transcription is not yet available, wait a bit and check again
        if (answer.audio_file_path && !answer.transcription_text) {
          setTranscribing(true)
          let attempts = 0
          const maxAttempts = 30
          const pollInterval = 1000
          
          while (attempts < maxAttempts) {
            await new Promise(resolve => setTimeout(resolve, pollInterval))
            try {
              const updatedAnswer = await answersApi.get(answerId)
              if (updatedAnswer.transcription_text) {
                answerResponse.answer = updatedAnswer
                setTranscribing(false)
                break
              }
            } catch (err) {
              console.warn('Error polling for transcription:', err)
            }
            attempts++
          }
          
          if (attempts >= maxAttempts) {
            setTranscribing(false)
            if (!answerResponse.answer.transcription_text) {
              setError('Transcription is still processing. Please wait a moment and try evaluating again.')
              return answerResponse
            }
          }
        }
      } else {
        // Submit text answer
        answerResponse = await answersApi.submit({
          question_id: currentQuestion.id,
          answer_text: answerText,
        })
      }
      
      // Update session questions with answer
      setSessionQuestions(prev => {
        const updated = [...prev]
        if (updated[currentQuestionIndex]) {
          updated[currentQuestionIndex] = {
            ...updated[currentQuestionIndex],
            answer: answerResponse.answer,
          }
        }
        return updated
      })
      
      // Update session progress
      const updatedSession = await sessionsApi.update(session.id, {
        current_question_index: currentQuestionIndex + 1,
      })
      setSession(updatedSession)
      
      // Trigger evaluation (only if we have text to evaluate)
      const answerTextForEvaluation = answerResponse.answer.answer_text || answerResponse.answer.transcription_text
      if (answerTextForEvaluation) {
        setEvaluating(true)
        try {
          const evaluationResponse = await evaluationsApi.create({
            answer_id: answerResponse.answer.id,
            question_id: currentQuestion.id,
          })
          
          // Update session questions with evaluation
          setSessionQuestions(prev => {
            const updated = [...prev]
            if (updated[currentQuestionIndex]) {
              updated[currentQuestionIndex] = {
                ...updated[currentQuestionIndex],
                evaluation: evaluationResponse.evaluation,
              }
            }
            return updated
          })
        } catch (evalErr: any) {
          console.error('Error evaluating answer:', evalErr)
          if (evalErr.message?.includes('API key')) {
            setError('Evaluation failed: Please configure your OpenAI API key in settings.')
          } else if (evalErr.message?.includes('Failed to fetch')) {
            setError('Evaluation failed: Could not connect to the server. Please check if the backend is running.')
          } else if (evalErr.message?.includes('empty') || evalErr.message?.includes('Cannot evaluate')) {
            setError('Evaluation failed: Answer text or transcription is not available yet. Please wait for transcription to complete.')
          } else {
            setError(`Evaluation failed: ${evalErr.message || 'Unknown error'}`)
          }
        } finally {
          setEvaluating(false)
        }
      } else {
        setError('Waiting for transcription to complete before evaluation. Please wait a moment.')
      }
      
      // Auto-save session state
      await saveSessionState()
      
      return answerResponse
    } catch (err: any) {
      console.error('Error submitting answer:', err)
      throw err
    }
  }

  const handleCompleteSession = async () => {
    if (!session) return
    
    try {
      setLoading(true)
      const summary = await sessionsApi.complete(session.id)
      
      // Show completion modal with summary
      setCompletionSummary(summary)
    } catch (err: any) {
      setError(err.message || 'Failed to complete session')
      console.error('Error completing session:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleCloseCompletionModal = () => {
    setCompletionSummary(null)
    // Redirect to dashboard
    router.push('/dashboard')
  }

  // Calculate session duration
  const sessionDuration = sessionStartTime 
    ? Math.floor((Date.now() - sessionStartTime.getTime()) / 1000)
    : 0

  const formatDuration = (seconds: number) => {
    const hours = Math.floor(seconds / 3600)
    const minutes = Math.floor((seconds % 3600) / 60)
    const secs = seconds % 60
    if (hours > 0) {
      return `${hours}h ${minutes}m ${secs}s`
    }
    return `${minutes}m ${secs}s`
  }

  // Check if session can be completed (requires at least one question)
  const canCompleteSession = sessionQuestions.length > 0

  return (
    <ProtectedRoute>
      <div className="px-4 py-6 sm:px-0 max-w-7xl mx-auto">
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900">Interview Practice</h1>
          <p className="mt-2 text-gray-600">
            Select your preferences and generate interview questions to practice.
          </p>
        </div>

        {error && (
          <div className="mb-4 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-md">
            {error}
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left Panel - Question Selector */}
          <div className="lg:col-span-1">
            <QuestionSelector onGenerate={createSession} loading={loading} />
            
            {/* Session Progress */}
            {session && (
              <div className="mt-4">
                <SessionProgress 
                  session={{
                    ...session,
                    duration_seconds: sessionDuration,
                  }}
                />
              </div>
            )}

            {/* Question Navigation */}
            {sessionQuestions.length > 0 && (
              <div className="mt-4 bg-white rounded-lg shadow-sm border border-gray-200 p-4">
                <div className="flex items-center justify-between mb-2">
                  <h3 className="text-sm font-medium text-gray-700">Question Navigation</h3>
                  <span className="text-sm text-gray-600">
                    {currentQuestionIndex + 1} / {sessionQuestions.length}
                  </span>
                </div>
                <div className="flex gap-2">
                  <button
                    onClick={() => navigateToQuestion('prev')}
                    disabled={currentQuestionIndex === 0 || loading}
                    className="flex-1 px-3 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    Previous
                  </button>
                  <button
                    onClick={() => navigateToQuestion('next')}
                    disabled={currentQuestionIndex >= sessionQuestions.length - 1 || loading}
                    className="flex-1 px-3 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    Next
                  </button>
                </div>
                {canCompleteSession && (
                  <button
                    onClick={handleCompleteSession}
                    disabled={loading}
                    className="mt-3 w-full px-4 py-2 text-sm font-medium text-white bg-green-600 rounded-md hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    Complete Session
                  </button>
                )}
                {sessionQuestions.length > 0 && sessionQuestions.some(q => !q.answer) && (
                  <p className="mt-2 text-xs text-gray-500 text-center">
                    Note: Unanswered questions will receive 0 scores
                  </p>
                )}
              </div>
            )}
          </div>

          {/* Right Panel - Question Display & Answer Input */}
          <div className="lg:col-span-2 space-y-6">
            <QuestionDisplay question={currentQuestion} loading={loading} />
            <AnswerInput
              questionId={currentQuestion?.id || null}
              onSubmit={handleAnswerSubmit}
              loading={loading || evaluating || transcribing}
            />
            {currentAnswer && currentAnswer.audio_file_path && (
              <TranscriptionDisplay
                transcription={currentAnswer.transcription_text}
                loading={transcribing}
                error={currentAnswer.transcription_text ? null : 'Transcription not available'}
              />
            )}
            <FeedbackDisplay evaluation={currentEvaluation} loading={evaluating} />
          </div>
        </div>
      </div>

      {/* Session Completion Modal */}
      {completionSummary && (
        <SessionCompletionModal
          summary={completionSummary}
          onClose={handleCloseCompletionModal}
        />
      )}
    </ProtectedRoute>
  )
}

