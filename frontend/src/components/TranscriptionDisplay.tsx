'use client'

interface TranscriptionDisplayProps {
  transcription: string | null
  loading?: boolean
  error?: string | null
  validationWarnings?: Array<{ type: string; message: string; details?: string }> | null
}

export function TranscriptionDisplay({ transcription, loading = false, error, validationWarnings }: TranscriptionDisplayProps) {
  if (loading) {
    return (
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
        <div className="flex items-center gap-2">
          <svg
            className="w-5 h-5 animate-spin text-blue-600"
            fill="none"
            viewBox="0 0 24 24"
          >
            <circle
              className="opacity-25"
              cx="12"
              cy="12"
              r="10"
              stroke="currentColor"
              strokeWidth="4"
            />
            <path
              className="opacity-75"
              fill="currentColor"
              d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
            />
          </svg>
          <p className="text-sm text-blue-700">Transcribing audio...</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
        <div className="flex items-start gap-2">
          <svg
            className="w-5 h-5 text-yellow-600 flex-shrink-0 mt-0.5"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
            />
          </svg>
          <div>
            <p className="text-sm font-medium text-yellow-800">Transcription unavailable</p>
            <p className="text-xs text-yellow-700 mt-1">{error}</p>
          </div>
        </div>
      </div>
    )
  }

  if (!transcription) {
    return null
  }

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
      <div className="mb-2">
        <h3 className="text-sm font-medium text-gray-900 flex items-center gap-2">
          <svg
            className="w-4 h-4 text-gray-500"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
            />
          </svg>
          Transcribed Text
          {validationWarnings && validationWarnings.length > 0 && (
            <span className="ml-2 px-2 py-0.5 text-xs bg-yellow-100 text-yellow-800 rounded-full">
              {validationWarnings.length} warning{validationWarnings.length > 1 ? 's' : ''}
            </span>
          )}
        </h3>
      </div>
      
      {validationWarnings && validationWarnings.length > 0 && (
        <div className="mb-3 bg-yellow-50 border border-yellow-200 rounded-md p-3">
          <div className="flex items-start gap-2">
            <svg
              className="w-5 h-5 text-yellow-600 flex-shrink-0 mt-0.5"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
              />
            </svg>
            <div className="flex-1">
              <p className="text-sm font-medium text-yellow-800 mb-1">Validation Warnings</p>
              <ul className="text-xs text-yellow-700 space-y-1">
                {validationWarnings.map((warning, index) => (
                  <li key={index}>
                    • {warning.message} {warning.details && `(${warning.details})`}
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      )}
      
      <div className="bg-gray-50 rounded-md p-3 border border-gray-200">
        <p className="text-sm text-gray-700 whitespace-pre-wrap">{transcription}</p>
      </div>
      <p className="mt-2 text-xs text-gray-500">
        {transcription.length} characters
      </p>
    </div>
  )
}

