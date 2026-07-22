import React, { useEffect, useState } from 'react'
import { Doughnut, Line, Bar } from 'react-chartjs-2'
import {
  Chart as ChartJS, ArcElement, Tooltip, Legend,
  CategoryScale, LinearScale, PointElement, LineElement,
  BarElement, Filler,
} from 'chart.js'
import { getDailySummary, getWeeklyTrends, getDailyFeedback, logWater } from '../services/api'
import toast from 'react-hot-toast'

ChartJS.register(
  ArcElement, Tooltip, Legend,
  CategoryScale, LinearScale, PointElement, LineElement,
  BarElement, Filler,
)

export default function Dashboard() {
  const [summary, setSummary]   = useState(null)
  const [trends, setTrends]     = useState(null)
  const [feedback, setFeedback] = useState(null)
  const [loading, setLoading]   = useState(true)
  const userId = JSON.parse(atob((localStorage.getItem('token') || '.e.').split('.')[1] || 'e30=') || '{}').sub

  useEffect(() => {
    Promise.all([getDailySummary(), getWeeklyTrends(), getDailyFeedback()])
      .then(([s, t, f]) => {
        setSummary(s.data)
        setTrends(t.data)
        setFeedback(f.data)
      })
      .catch(() => toast.error('Failed to load dashboard'))
      .finally(() => setLoading(false))

    // Live WebSocket updates
    const wsUrl = `ws://${window.location.host}/api/v1/agents/ws/dashboard/${userId}`
    const ws = new WebSocket(wsUrl)
    ws.onmessage = (e) => {
      const evt = JSON.parse(e.data)
      if (evt.event === 'meal_logged') {
        getDailySummary().then((r) => setSummary(r.data))
        toast.success(`Meal logged: +${Math.round(evt.calories || 0)} kcal`)
      }
    }
    return () => ws.close()
  }, [])

  const handleWater = async (ml) => {
    await logWater(ml)
    const r = await getDailySummary()
    setSummary(r.data)
    toast.success(`+${ml}ml water logged`)
  }

  if (loading) return <div className="text-gray-400 text-sm">Loading dashboard...</div>
  if (!summary) return <div className="text-red-500 text-sm">Could not load dashboard data.</div>

  const caloriePct = Math.min(100, Math.round((summary.calories_consumed / summary.calories_target) * 100))
  const macroData = {
    labels: ['Protein', 'Carbs', 'Fat'],
    datasets: [{ data: [summary.protein_g, summary.carbs_g, summary.fat_g],
      backgroundColor: ['#3b82f6', '#f59e0b', '#ef4444'],
      borderWidth: 0 }],
  }
  const weightData = trends ? {
    labels: trends.dates,
    datasets: [{ label: 'Weight (kg)', data: trends.weights, borderColor: '#3b82f6',
      backgroundColor: 'rgba(59,130,246,0.08)', fill: true, tension: 0.4, pointRadius: 4 }],
  } : null

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold text-gray-800">Dashboard</h2>
        <p className="text-sm text-gray-500 mt-0.5">
          {new Date().toLocaleDateString('en-IN', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}
        </p>
      </div>

      {/* Calorie ring + summary cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: 'Calories',  value: `${summary.calories_consumed} / ${summary.calories_target} kcal`, color: 'text-blue-600' },
          { label: 'Protein',   value: `${summary.protein_g}g`,  color: 'text-green-600' },
          { label: 'Carbs',     value: `${summary.carbs_g}g`,    color: 'text-yellow-600' },
          { label: 'Fat',       value: `${summary.fat_g}g`,      color: 'text-red-500' },
        ].map(({ label, value, color }) => (
          <div key={label} className="card">
            <p className="text-xs text-gray-500 mb-1">{label}</p>
            <p className={`text-lg font-bold ${color}`}>{value}</p>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Macros donut */}
        <div className="card">
          <h3 className="text-sm font-semibold text-gray-700 mb-3">Macro Breakdown</h3>
          <div className="w-40 mx-auto">
            <Doughnut data={macroData} options={{ plugins: { legend: { position: 'bottom' } } }} />
          </div>
        </div>

        {/* Calorie progress */}
        <div className="card">
          <h3 className="text-sm font-semibold text-gray-700 mb-3">Daily Calorie Progress</h3>
          <div className="flex items-center gap-3 mb-2">
            <div className="flex-1 bg-gray-100 rounded-full h-4 overflow-hidden">
              <div
                className="h-4 rounded-full transition-all duration-500"
                style={{ width: `${caloriePct}%`, background: caloriePct > 100 ? '#ef4444' : '#3b82f6' }}
              />
            </div>
            <span className="text-sm font-semibold text-gray-700">{caloriePct}%</span>
          </div>
          <p className="text-xs text-gray-400">{summary.meals_logged} meals logged today</p>

          {/* Water */}
          <div className="mt-4">
            <h4 className="text-xs font-semibold text-gray-500 mb-2">Water Intake</h4>
            <p className="text-sm font-bold text-blue-500">{summary.water_ml} mL / 2000 mL</p>
            <div className="flex gap-2 mt-2">
              {[250, 500].map((ml) => (
                <button key={ml} onClick={() => handleWater(ml)} className="btn-secondary text-xs py-1">
                  +{ml}ml
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Deficiencies & AI feedback */}
        <div className="card">
          <h3 className="text-sm font-semibold text-gray-700 mb-3">Alerts & Feedback</h3>
          {summary.deficiencies?.length > 0 && (
            <div className="mb-3">
              <p className="text-xs text-red-600 font-semibold mb-1">⚠ Deficiencies</p>
              <div className="flex flex-wrap gap-1">
                {summary.deficiencies.map((d) => (
                  <span key={d} className="badge bg-red-100 text-red-700">{d}</span>
                ))}
              </div>
            </div>
          )}
          {feedback && (
            <div className="text-xs text-gray-600 leading-relaxed">
              <p className="font-semibold text-gray-700 mb-1">{feedback.message}</p>
              {feedback.wins?.slice(0,2).map((w, i) => (
                <p key={i} className="text-green-600">✓ {w}</p>
              ))}
              {feedback.tip_for_tomorrow && (
                <p className="mt-2 text-blue-600">💡 {feedback.tip_for_tomorrow}</p>
              )}
            </div>
          )}
        </div>
      </div>

      {/* Weight trend */}
      {weightData && (
        <div className="card">
          <h3 className="text-sm font-semibold text-gray-700 mb-3">
            Weight Trend (7 days)
            {trends?.goal_progress_pct > 0 && (
              <span className="ml-2 badge bg-green-100 text-green-700">
                {trends.goal_progress_pct}% toward goal
              </span>
            )}
          </h3>
          <Line data={weightData} options={{
            responsive: true, plugins: { legend: { display: false } },
            scales: { y: { beginAtZero: false } },
          }} />
        </div>
      )}
    </div>
  )
}
