'use client'

import { useState, useEffect } from 'react'
import { ProtectedRoute } from '@/components/ProtectedRoute'
import { dashboardApi, questionsApi } from '@/lib/api'
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
} from 'recharts'

interface DashboardMetrics {
  total_interviews: number
  average_scores: {
    confidence: number
    completeness: number
    technical_depth: number
    communication: number
  }
  average_session_duration_minutes: number
  weak_areas: Array<{ metric: string; score: number }>
  most_practiced_technologies: Array<{ technology: string; count: number; average_score: number }>
}

interface Trend {
  date: string
  average_score: number
}

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899']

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

export default function DashboardPage() {
  const [metrics, setMetrics] = useState<DashboardMetrics | null>(null)
  const [trends, setTrends] = useState<Trend[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  
  // Filters
  const [startDate, setStartDate] = useState<string>('')
  const [endDate, setEndDate] = useState<string>('')
  const [technology, setTechnology] = useState<string>('')
  const [position, setPosition] = useState<string>('')
  const [days, setDays] = useState<number>(30)
  
  // Available technologies from API
  const [technologies, setTechnologies] = useState<string[]>([])
  
  // Load available technologies on mount
  useEffect(() => {
    questionsApi.getTechnologies()
      .then((techs) => {
        setTechnologies(techs)
      })
      .catch((error) => {
        console.error('Error loading technologies:', error)
      })
  }, [])

  const loadDashboardData = async () => {
    setLoading(true)
    setError(null)
    
    try {
      const [metricsData, trendsData] = await Promise.all([
        dashboardApi.getMetrics({
          start_date: startDate || undefined,
          end_date: endDate || undefined,
          technology: technology || undefined,
          position: position || undefined,
        }),
        dashboardApi.getTrends({
          days,
          technology: technology || undefined,
          position: position || undefined,
        }),
      ])
      
      setMetrics(metricsData)
      setTrends(trendsData.trends)
    } catch (err: any) {
      setError(err.message || 'Failed to load dashboard data')
      console.error('Dashboard error:', err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadDashboardData()
  }, [startDate, endDate, technology, position, days])

  const handleExportCSV = () => {
    if (!metrics) return
    
    const csvRows = [
      ['Metric', 'Value'],
      ['Total Interviews', metrics.total_interviews.toString()],
      ['Average Confidence Score', metrics.average_scores.confidence.toString()],
      ['Average Completeness Score', metrics.average_scores.completeness.toString()],
      ['Average Technical Depth Score', metrics.average_scores.technical_depth.toString()],
      ['Average Communication Score', metrics.average_scores.communication.toString()],
      ['Average Session Duration (minutes)', metrics.average_session_duration_minutes.toString()],
      [''],
      ['Weak Areas'],
      ...metrics.weak_areas.map(area => [area.metric, area.score.toString()]),
      [''],
      ['Most Practiced Technologies'],
      ...metrics.most_practiced_technologies.map(tech => [tech.technology, `${tech.count} interviews, avg score: ${tech.average_score}`]),
    ]
    
    const csvContent = csvRows.map(row => row.join(',')).join('\n')
    const blob = new Blob([csvContent], { type: 'text/csv' })
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `dashboard-export-${new Date().toISOString().split('T')[0]}.csv`
    a.click()
    window.URL.revokeObjectURL(url)
  }

  if (loading) {
    return (
      <ProtectedRoute>
        <div className="px-4 py-6 sm:px-0">
          <div className="flex items-center justify-center h-96">
            <div className="text-lg text-gray-600">Loading dashboard...</div>
          </div>
        </div>
      </ProtectedRoute>
    )
  }

  if (error) {
    return (
      <ProtectedRoute>
        <div className="px-4 py-6 sm:px-0">
          <div className="bg-red-50 border border-red-200 rounded-lg p-4">
            <p className="text-red-800">Error: {error}</p>
            <button
              onClick={loadDashboardData}
              className="mt-2 px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700"
            >
              Retry
            </button>
          </div>
        </div>
      </ProtectedRoute>
    )
  }

  if (!metrics) {
    return (
      <ProtectedRoute>
        <div className="px-4 py-6 sm:px-0">
          <div className="border-4 border-dashed border-gray-200 rounded-lg h-96 p-8 flex items-center justify-center">
            <div className="text-center">
              <h2 className="text-xl font-bold text-gray-900 mb-2">No Data Available</h2>
              <p className="text-gray-600">
                Complete some interview sessions to see your dashboard analytics.
              </p>
            </div>
          </div>
        </div>
      </ProtectedRoute>
    )
  }

  // Prepare data for charts
  const scoreData = [
    { name: 'Confidence', score: metrics.average_scores.confidence },
    { name: 'Completeness', score: metrics.average_scores.completeness },
    { name: 'Technical Depth', score: metrics.average_scores.technical_depth },
    { name: 'Communication', score: metrics.average_scores.communication },
  ]

  const radarData = scoreData.map(item => ({
    metric: item.name,
    score: item.score,
    fullMark: 10,
  }))

  const pieData = metrics.most_practiced_technologies.map(tech => ({
    name: tech.technology,
    value: tech.count,
  }))

  return (
    <ProtectedRoute>
      <div className="px-4 py-6 sm:px-0 max-w-7xl mx-auto">
        <div className="mb-6">
          <div className="flex items-center justify-between mb-4">
            <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
            <button
              onClick={handleExportCSV}
              className="px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700"
            >
              Export CSV
            </button>
          </div>

          {/* Filters */}
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4 mb-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-3">Filters</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Start Date
                </label>
                <input
                  type="date"
                  value={startDate}
                  onChange={(e) => setStartDate(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  End Date
                </label>
                <input
                  type="date"
                  value={endDate}
                  onChange={(e) => setEndDate(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Technology
                </label>
                <select
                  value={technology}
                  onChange={(e) => setTechnology(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                >
                  <option value="">All Technologies</option>
                  {technologies.map((tech) => (
                    <option key={tech} value={tech}>
                      {tech}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Position
                </label>
                <select
                  value={position}
                  onChange={(e) => setPosition(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                >
                  <option value="">All Positions</option>
                  {POSITIONS.map((pos) => (
                    <option key={pos} value={pos}>
                      {pos}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Days
                </label>
                <select
                  value={days}
                  onChange={(e) => setDays(Number(e.target.value))}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md"
                >
                  <option value={7}>Last 7 days</option>
                  <option value={30}>Last 30 days</option>
                  <option value={90}>Last 90 days</option>
                  <option value={365}>Last year</option>
                </select>
              </div>
            </div>
          </div>
        </div>

        {/* Summary Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h3 className="text-sm font-medium text-gray-500 mb-1">Total Interviews</h3>
            <p className="text-3xl font-bold text-gray-900">{metrics.total_interviews}</p>
          </div>
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h3 className="text-sm font-medium text-gray-500 mb-1">Avg Session Duration</h3>
            <p className="text-3xl font-bold text-gray-900">
              {metrics.average_session_duration_minutes.toFixed(1)} min
            </p>
          </div>
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h3 className="text-sm font-medium text-gray-500 mb-1">Overall Average Score</h3>
            <p className="text-3xl font-bold text-gray-900">
              {(
                (metrics.average_scores.confidence +
                  metrics.average_scores.completeness +
                  metrics.average_scores.technical_depth +
                  metrics.average_scores.communication) /
                4
              ).toFixed(1)}
              /10
            </p>
          </div>
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h3 className="text-sm font-medium text-gray-500 mb-1">Technologies Practiced</h3>
            <p className="text-3xl font-bold text-gray-900">
              {metrics.most_practiced_technologies.length}
            </p>
          </div>
        </div>

        {/* Charts Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
          {/* Score Trends Line Chart */}
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h2 className="text-xl font-bold text-gray-900 mb-4">Score Trends Over Time</h2>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={trends}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis domain={[0, 10]} />
                <Tooltip />
                <Legend />
                <Line
                  type="monotone"
                  dataKey="average_score"
                  stroke="#3b82f6"
                  strokeWidth={2}
                  name="Average Score"
                />
              </LineChart>
            </ResponsiveContainer>
          </div>

          {/* Score Breakdown Radar Chart */}
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h2 className="text-xl font-bold text-gray-900 mb-4">Score Breakdown by Metric</h2>
            <ResponsiveContainer width="100%" height={300}>
              <RadarChart data={radarData}>
                <PolarGrid />
                <PolarAngleAxis dataKey="metric" />
                <PolarRadiusAxis angle={90} domain={[0, 10]} />
                <Radar
                  name="Score"
                  dataKey="score"
                  stroke="#3b82f6"
                  fill="#3b82f6"
                  fillOpacity={0.6}
                />
                <Tooltip />
              </RadarChart>
            </ResponsiveContainer>
          </div>

          {/* Score Breakdown Bar Chart */}
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h2 className="text-xl font-bold text-gray-900 mb-4">Average Scores by Metric</h2>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={scoreData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis domain={[0, 10]} />
                <Tooltip />
                <Bar dataKey="score" fill="#3b82f6" />
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* Technology Breakdown Pie Chart */}
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h2 className="text-xl font-bold text-gray-900 mb-4">Interviews by Technology</h2>
            {pieData.length > 0 ? (
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={pieData}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                    outerRadius={80}
                    fill="#8884d8"
                    dataKey="value"
                  >
                    {pieData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex items-center justify-center h-300">
                <p className="text-gray-500">No technology data available</p>
              </div>
            )}
          </div>
        </div>

        {/* Weak Areas and Technology Details */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Weak Areas */}
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h2 className="text-xl font-bold text-gray-900 mb-4">Areas for Improvement</h2>
            <div className="space-y-3">
              {metrics.weak_areas.map((area, index) => (
                <div key={index} className="flex items-center justify-between p-3 bg-yellow-50 rounded-md">
                  <span className="font-medium text-gray-900">{area.metric}</span>
                  <span className="text-lg font-bold text-yellow-600">
                    {area.score.toFixed(1)}/10
                  </span>
                </div>
              ))}
            </div>
          </div>

          {/* Technology Details */}
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h2 className="text-xl font-bold text-gray-900 mb-4">Most Practiced Technologies</h2>
            <div className="space-y-3">
              {metrics.most_practiced_technologies.map((tech, index) => (
                <div
                  key={index}
                  className="flex items-center justify-between p-3 bg-blue-50 rounded-md"
                >
                  <div>
                    <span className="font-medium text-gray-900">{tech.technology}</span>
                    <p className="text-sm text-gray-600">
                      {tech.count} interview{tech.count !== 1 ? 's' : ''}
                    </p>
                  </div>
                  <span className="text-lg font-bold text-blue-600">
                    {tech.average_score.toFixed(1)}/10
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </ProtectedRoute>
  )
}
