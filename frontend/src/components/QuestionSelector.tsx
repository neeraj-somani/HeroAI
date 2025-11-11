'use client'

import React, { useState, useEffect } from 'react'
import { questionsApi } from '@/lib/api'

// Common software engineering positions
const POSITIONS = [
  'Software Engineer',
  'Senior Software Engineer',
  'Software Developer',
  'Senior Software Developer',
  'Full Stack Developer',
  'Frontend Developer',
  'Backend Developer',
  'DevOps Engineer',
  'Software Architect',
  'Tech Lead',
  'Engineering Manager',
  'Principal Engineer',
  'Staff Engineer',
  'Machine Learning Engineer',
  'Data Engineer',
  'QA Engineer',
  'Mobile Developer',
  'Game Developer',
]

interface QuestionSelectorProps {
  onGenerate: (data: { technology: string; difficulty: string; position: string }) => void
  loading?: boolean
}

export function QuestionSelector({ onGenerate, loading }: QuestionSelectorProps) {
  const [technologies, setTechnologies] = useState<string[]>([])
  const [difficulties, setDifficulties] = useState<string[]>([])
  const [selectedTechnology, setSelectedTechnology] = useState<string>('')
  const [selectedDifficulty, setSelectedDifficulty] = useState<string>('medium')
  const [position, setPosition] = useState<string>('Software Engineer')

  useEffect(() => {
    // Load available technologies and difficulties
    Promise.all([
      questionsApi.getTechnologies(),
      questionsApi.getDifficulties(),
    ]).then(([techs, diffs]) => {
      setTechnologies(techs)
      setDifficulties(diffs)
      if (techs.length > 0 && !selectedTechnology) {
        setSelectedTechnology(techs[0])
      }
    }).catch((error) => {
      console.error('Error loading question options:', error)
    })
  }, [])

  const handleGenerate = () => {
    if (!selectedTechnology) {
      alert('Please select a technology')
      return
    }
    onGenerate({
      technology: selectedTechnology,
      difficulty: selectedDifficulty,
      position: position,
    })
  }

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <h2 className="text-xl font-semibold text-gray-900 mb-4">Question Settings</h2>
      
      <div className="space-y-4">
        {/* Position Selection */}
        <div>
          <label htmlFor="position" className="block text-sm font-medium text-gray-700 mb-2">
            Position
          </label>
          <select
            id="position"
            value={position}
            onChange={(e) => setPosition(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
          >
            {POSITIONS.map((pos) => (
              <option key={pos} value={pos}>
                {pos}
              </option>
            ))}
          </select>
        </div>

        {/* Technology Selection */}
        <div>
          <label htmlFor="technology" className="block text-sm font-medium text-gray-700 mb-2">
            Technology
          </label>
          <select
            id="technology"
            value={selectedTechnology}
            onChange={(e) => setSelectedTechnology(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
          >
            <option value="">Select a technology</option>
            {technologies.map((tech) => (
              <option key={tech} value={tech}>
                {tech}
              </option>
            ))}
          </select>
        </div>

        {/* Difficulty Selection */}
        <div>
          <label htmlFor="difficulty" className="block text-sm font-medium text-gray-700 mb-2">
            Difficulty
          </label>
          <select
            id="difficulty"
            value={selectedDifficulty}
            onChange={(e) => setSelectedDifficulty(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
          >
            {difficulties.map((diff) => (
              <option key={diff} value={diff}>
                {diff.charAt(0).toUpperCase() + diff.slice(1)}
              </option>
            ))}
          </select>
        </div>

        {/* Generate Button */}
        <button
          onClick={handleGenerate}
          disabled={loading || !selectedTechnology}
          className="w-full bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
        >
          {loading ? 'Generating...' : 'Generate Question'}
        </button>
      </div>
    </div>
  )
}

