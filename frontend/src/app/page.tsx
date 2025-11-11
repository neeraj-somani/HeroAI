'use client'

import Link from 'next/link'
import { useAuth } from '@/contexts/AuthContext'

export default function Home() {
  const { user } = useAuth()

  return (
    <div className="px-4 py-12 sm:px-6 lg:px-8">
      <div className="max-w-3xl mx-auto text-center">
        <h1 className="text-4xl font-bold text-gray-900 mb-4">
          HeroAI - AI Interview Assistant
        </h1>
        <p className="text-xl text-gray-600 mb-8">
          Practice your interview skills with AI-powered feedback and personalized questions.
        </p>

        {user ? (
          <div className="space-y-4">
            <p className="text-gray-700">
              Welcome back, {user.email}!
            </p>
            <div className="flex justify-center space-x-4">
              <Link
                href="/dashboard"
                className="inline-flex items-center px-6 py-3 border border-transparent text-base font-medium rounded-md text-white bg-indigo-600 hover:bg-indigo-700"
              >
                Go to Dashboard
              </Link>
              <Link
                href="/interview"
                className="inline-flex items-center px-6 py-3 border border-gray-300 text-base font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50"
              >
                Start Interview
              </Link>
            </div>
          </div>
        ) : (
          <div className="space-y-4">
            <p className="text-gray-700 mb-6">
              Get started by creating an account or signing in.
            </p>
            <Link
              href="/login"
              className="inline-flex items-center px-6 py-3 border border-transparent text-base font-medium rounded-md text-white bg-indigo-600 hover:bg-indigo-700"
            >
              Get Started
            </Link>
          </div>
        )}

        <div className="mt-12 grid grid-cols-1 gap-6 sm:grid-cols-3">
          <div className="p-6 bg-white rounded-lg shadow">
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              Practice Interviews
            </h3>
            <p className="text-gray-600">
              Answer questions and receive AI-powered feedback on your responses.
            </p>
          </div>
          <div className="p-6 bg-white rounded-lg shadow">
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              Personalized Questions
            </h3>
            <p className="text-gray-600">
              Get questions tailored to your role, technology stack, and difficulty level.
            </p>
          </div>
          <div className="p-6 bg-white rounded-lg shadow">
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              Track Progress
            </h3>
            <p className="text-gray-600">
              Monitor your improvement over time with detailed analytics and insights.
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}

