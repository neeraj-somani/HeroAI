'use client'

import { useState, useEffect } from 'react'
import { ProtectedRoute } from '@/components/ProtectedRoute'
import { useAuth } from '@/contexts/AuthContext'

interface UserSettings {
  openai_api_key: string | null
  tavily_api_key: string | null
}

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export default function SettingsPage() {
  const { user } = useAuth()
  const [settings, setSettings] = useState<UserSettings>({
    openai_api_key: null,
    tavily_api_key: null,
  })
  const [openaiKey, setOpenaiKey] = useState('')
  const [tavilyKey, setTavilyKey] = useState('')
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState<string | null>(null)

  useEffect(() => {
    if (user) {
      fetchSettings()
    }
  }, [user])

  const fetchSettings = async () => {
    try {
      // Get the token from Supabase
      const { getSession } = await import('@/lib/auth')
      const sessionData = await getSession()
      const token = sessionData?.access_token

      if (!token) {
        setError('Not authenticated')
        setLoading(false)
        return
      }

      const response = await fetch(`${API_URL}/api/settings`, {
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
      })

      if (!response.ok) {
        throw new Error('Failed to fetch settings')
      }

      const data = await response.json()
      setSettings(data)
      // Don't populate input fields with masked keys
      setOpenaiKey('')
      setTavilyKey('')
    } catch (err: any) {
      setError(err.message || 'Failed to load settings')
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError(null)
    setSuccess(null)
    setSaving(true)

    try {
      const { getSession } = await import('@/lib/auth')
      const sessionData = await getSession()
      const token = sessionData?.access_token

      if (!token) {
        throw new Error('Not authenticated')
      }

      const updateData: any = {}
      if (openaiKey.trim()) {
        updateData.openai_api_key = openaiKey.trim()
      }
      if (tavilyKey.trim()) {
        updateData.tavily_api_key = tavilyKey.trim()
      }

      // Check if there's anything to update
      if (Object.keys(updateData).length === 0) {
        setError('Please enter at least one API key to update')
        setSaving(false)
        return
      }

      const response = await fetch(`${API_URL}/api/settings`, {
        method: 'PUT',
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(updateData),
      })

      if (!response.ok) {
        let errorMessage = 'Failed to update settings'
        try {
          const errorData = await response.json()
          errorMessage = errorData.detail || errorData.message || errorMessage
        } catch (e) {
          // If response is not JSON, use status text
          errorMessage = response.statusText || `HTTP ${response.status}`
        }
        throw new Error(errorMessage)
      }

      const data = await response.json()
      setSettings(data)
      setOpenaiKey('')
      setTavilyKey('')
      setSuccess('Settings updated successfully!')
    } catch (err: any) {
      // Handle network errors specifically
      if (err.name === 'TypeError' && (err.message.includes('fetch') || err.message.includes('Failed to fetch'))) {
        setError(`Network error: Unable to connect to backend at ${API_URL}. Please check if the backend server is running and accessible.`)
      } else if (err.message && err.message.includes('validation failed')) {
        // Validation errors from the backend
        setError(err.message)
      } else {
        setError(err.message || 'Failed to update settings')
      }
      console.error('Error updating settings:', err)
      console.error('Error details:', {
        name: err.name,
        message: err.message,
        stack: err.stack,
      })
    } finally {
      setSaving(false)
    }
  }

  if (loading) {
    return (
      <ProtectedRoute>
        <div className="px-4 py-6 sm:px-0">
          <div className="text-center">Loading settings...</div>
        </div>
      </ProtectedRoute>
    )
  }

  return (
    <ProtectedRoute>
      <div className="px-4 py-6 sm:px-0">
        <div className="max-w-3xl mx-auto">
          {/* Page Header */}
          <div className="mb-8">
            <h1 className="text-3xl font-bold text-gray-900 mb-3">API Settings</h1>
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6">
              <h2 className="text-sm font-semibold text-blue-900 mb-2 flex items-center">
                <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
                About This Page
              </h2>
              <p className="text-sm text-blue-800 leading-relaxed">
                HeroAI uses your personal API keys to provide AI-powered interview practice features. 
                Your keys are stored securely and encrypted. We never share or use your keys for any other purpose. 
                You can update or remove your keys at any time. If you don't have API keys yet, you can get them from 
                <a href="https://platform.openai.com/api-keys" target="_blank" rel="noopener noreferrer" className="underline font-medium ml-1">OpenAI</a> and 
                <a href="https://tavily.com" target="_blank" rel="noopener noreferrer" className="underline font-medium ml-1">Tavily</a>.
              </p>
            </div>
          </div>

          <form onSubmit={handleSubmit} className="space-y-8">
            {/* Error/Success Messages */}
            {error && (
              <div className="rounded-lg bg-red-50 border border-red-200 p-4">
                <div className="flex items-start">
                  <svg className="w-5 h-5 text-red-600 mr-2 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                  <div className="text-sm text-red-800">{error}</div>
                </div>
              </div>
            )}

            {success && (
              <div className="rounded-lg bg-green-50 border border-green-200 p-4">
                <div className="flex items-start">
                  <svg className="w-5 h-5 text-green-600 mr-2 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                  <div className="text-sm text-green-800">{success}</div>
                </div>
              </div>
            )}

            {/* OpenAI API Key Section */}
            <div className="bg-white border border-gray-200 rounded-lg p-6 shadow-sm">
              <div className="flex items-center mb-4">
                <div className="flex-shrink-0">
                  <svg className="w-6 h-6 text-indigo-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
                  </svg>
                </div>
                <div className="ml-3">
                  <label htmlFor="openai-key" className="block text-base font-semibold text-gray-900">
                    OpenAI API Key
                  </label>
                  <p className="text-sm text-gray-500 mt-1">
                    Required for AI-powered question evaluation and personalized feedback
                  </p>
                </div>
              </div>

              <div className="mt-4">
                <div className="relative">
                  <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                    <svg className="h-5 w-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 7a2 2 0 012 2m4 0a6 6 0 01-7.743 5.743L11 17H9v2H7v2H4a1 1 0 01-1-1v-2.586a1 1 0 01.293-.707l5.964-5.964A6 6 0 1121 9z" />
                    </svg>
                  </div>
                  <input
                    type="password"
                    id="openai-key"
                    name="openai-key"
                    className="block w-full pl-10 pr-3 py-3 border border-gray-300 rounded-lg shadow-sm placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-sm transition-colors"
                    placeholder={settings.openai_api_key ? 'Enter new key to update (starts with sk-...)' : 'sk-...'}
                    value={openaiKey}
                    onChange={(e) => setOpenaiKey(e.target.value)}
                  />
                </div>
              </div>

              {settings.openai_api_key && (
                <div className="mt-3 p-3 bg-gray-50 rounded-md border border-gray-200">
                  <p className="text-xs font-medium text-gray-600 mb-1">Current Key (Masked):</p>
                  <p className="text-sm font-mono text-gray-700">{settings.openai_api_key}</p>
                </div>
              )}

              <div className="mt-4 p-3 bg-indigo-50 rounded-md">
                <p className="text-xs font-medium text-indigo-900 mb-1">What this key is used for:</p>
                <ul className="text-xs text-indigo-800 space-y-1 list-disc list-inside">
                  <li>Evaluating your interview answers with AI</li>
                  <li>Generating personalized feedback and suggestions</li>
                  <li>Analyzing technical depth and communication skills</li>
                </ul>
              </div>
            </div>

            {/* Tavily API Key Section */}
            <div className="bg-white border border-gray-200 rounded-lg p-6 shadow-sm">
              <div className="flex items-center mb-4">
                <div className="flex-shrink-0">
                  <svg className="w-6 h-6 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                  </svg>
                </div>
                <div className="ml-3">
                  <label htmlFor="tavily-key" className="block text-base font-semibold text-gray-900">
                    Tavily API Key
                  </label>
                  <p className="text-sm text-gray-500 mt-1">
                    Required for research-based question generation and up-to-date interview content
                  </p>
                </div>
              </div>

              <div className="mt-4">
                <div className="relative">
                  <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                    <svg className="h-5 w-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 7a2 2 0 012 2m4 0a6 6 0 01-7.743 5.743L11 17H9v2H7v2H4a1 1 0 01-1-1v-2.586a1 1 0 01.293-.707l5.964-5.964A6 6 0 1121 9z" />
                    </svg>
                  </div>
                  <input
                    type="password"
                    id="tavily-key"
                    name="tavily-key"
                    className="block w-full pl-10 pr-3 py-3 border border-gray-300 rounded-lg shadow-sm placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-purple-500 text-sm transition-colors"
                    placeholder={settings.tavily_api_key ? 'Enter new key to update' : 'Enter your Tavily API key'}
                    value={tavilyKey}
                    onChange={(e) => setTavilyKey(e.target.value)}
                  />
                </div>
              </div>

              {settings.tavily_api_key && (
                <div className="mt-3 p-3 bg-gray-50 rounded-md border border-gray-200">
                  <p className="text-xs font-medium text-gray-600 mb-1">Current Key (Masked):</p>
                  <p className="text-sm font-mono text-gray-700">{settings.tavily_api_key}</p>
                </div>
              )}

              <div className="mt-4 p-3 bg-purple-50 rounded-md">
                <p className="text-xs font-medium text-purple-900 mb-1">What this key is used for:</p>
                <ul className="text-xs text-purple-800 space-y-1 list-disc list-inside">
                  <li>Researching latest interview questions and trends</li>
                  <li>Generating context-aware questions for your role</li>
                  <li>Providing up-to-date technical content</li>
                </ul>
              </div>
            </div>

            {/* Submit Button */}
            <div className="flex items-center justify-end space-x-4 pt-4 border-t border-gray-200">
              <button
                type="button"
                onClick={() => {
                  setOpenaiKey('')
                  setTavilyKey('')
                  setError(null)
                  setSuccess(null)
                }}
                className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 transition-colors"
              >
                Clear
              </button>
              <button
                type="submit"
                disabled={saving || (!openaiKey.trim() && !tavilyKey.trim())}
                className="px-6 py-2.5 text-sm font-semibold text-white bg-indigo-600 border border-transparent rounded-lg shadow-sm hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 disabled:opacity-50 disabled:cursor-not-allowed transition-colors flex items-center"
              >
                {saving ? (
                  <>
                    <svg className="animate-spin -ml-1 mr-2 h-4 w-4 text-white" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                    </svg>
                    Saving...
                  </>
                ) : (
                  <>
                    <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                    </svg>
                    Save Settings
                  </>
                )}
              </button>
            </div>
          </form>
        </div>
      </div>
    </ProtectedRoute>
  )
}

