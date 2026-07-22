import React, { useEffect, useState } from 'react'
import { getMealHistory, getWeeklyReport } from '../services/api'
import toast from 'react-hot-toast'

export default function History() {
  const [meals,   setMeals]   = useState([])
  const [report,  setReport]  = useState(null)
  const [page,    setPage]    = useState(1)
  const [loading, setLoading] = useState(true)
  const [tab,     setTab]     = useState('meals')

  useEffect(() => {
    getMealHistory(page)
      .then((r) => setMeals(r.data.meals || []))
      .catch(() => toast.error('Failed to load history'))
      .finally(() => setLoading(false))
  }, [page])

  const loadReport = () => {
    getWeeklyReport()
      .then((r) => setReport(r.data))
      .catch(() => toast.error('Failed to load report'))
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold text-gray-800">History & Reports</h2>
        <div className="flex gap-4 mt-3">
          {['meals', 'weekly_report'].map((t) => (
            <button key={t} onClick={() => { setTab(t); if (t === 'weekly_report') loadReport() }}
              className={`text-sm font-medium pb-1 border-b-2 transition-colors ${
                tab === t ? 'border-blue-600 text-blue-600' : 'border-transparent text-gray-500'
              }`}>
              {t === 'meals' ? 'Meal History' : 'Weekly Report'}
            </button>
          ))}
        </div>
      </div>

      {tab === 'meals' && (
        <div className="space-y-3">
          {loading && <p className="text-gray-400 text-sm">Loading...</p>}
          {!loading && meals.length === 0 && (
            <div className="card text-center py-10 text-gray-400">
              <p className="text-3xl mb-2">🍽</p>
              <p className="text-sm">No meals logged yet. Start by logging your first meal!</p>
            </div>
          )}
          {meals.map((m) => (
            <div key={m.meal_id} className="card flex items-center justify-between">
              <div>
                <p className="text-sm font-semibold capitalize text-gray-800">{m.meal_type}</p>
                <p className="text-xs text-gray-500 mt-0.5">
                  {new Date(m.logged_at).toLocaleString('en-IN')} · via {m.log_method}
                </p>
                {m.raw_input && (
                  <p className="text-xs text-gray-400 mt-1 max-w-xs truncate">{m.raw_input}</p>
                )}
              </div>
              <span className={`badge ${
                m.log_method === 'text' ? 'bg-blue-100 text-blue-700' :
                m.log_method === 'image' ? 'bg-purple-100 text-purple-700' :
                'bg-green-100 text-green-700'
              }`}>
                {m.log_method}
              </span>
            </div>
          ))}
          <div className="flex gap-3 justify-center">
            <button disabled={page <= 1} onClick={() => setPage(p => p-1)} className="btn-secondary">Previous</button>
            <span className="text-sm text-gray-500 self-center">Page {page}</span>
            <button disabled={meals.length < 20} onClick={() => setPage(p => p+1)} className="btn-secondary">Next</button>
          </div>
        </div>
      )}

      {tab === 'weekly_report' && (
        <div className="space-y-4">
          {!report ? (
            <div className="card text-center py-10 text-gray-400">
              <p className="text-sm">Loading weekly report...</p>
            </div>
          ) : report.detail ? (
            <div className="card text-center py-10 text-gray-400">
              <p className="text-sm">{report.detail}</p>
            </div>
          ) : (
            <div className="card space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <p className="text-xs text-gray-500">Week</p>
                  <p className="text-sm font-semibold">{report.week_start} → {report.week_end}</p>
                </div>
                <div>
                  <p className="text-xs text-gray-500">Days Logged</p>
                  <p className="text-sm font-semibold">{report.days_logged} / 7</p>
                </div>
                <div>
                  <p className="text-xs text-gray-500">Avg Daily Calories</p>
                  <p className="text-sm font-bold text-blue-600">{report.avg_daily_calories} kcal</p>
                </div>
                <div>
                  <p className="text-xs text-gray-500">Avg Daily Protein</p>
                  <p className="text-sm font-bold text-green-600">{report.avg_daily_protein_g}g</p>
                </div>
                <div>
                  <p className="text-xs text-gray-500">Weight Change</p>
                  <p className={`text-sm font-bold ${report.weight_change_kg < 0 ? 'text-green-600' : 'text-red-500'}`}>
                    {report.weight_change_kg > 0 ? '+' : ''}{report.weight_change_kg} kg
                  </p>
                </div>
                <div>
                  <p className="text-xs text-gray-500">Streak</p>
                  <p className="text-sm font-bold text-purple-600">🔥 {report.streak_days} days</p>
                </div>
              </div>
              <div className="space-y-2">
                {report.records?.map((r, i) => (
                  <div key={i} className="flex items-center justify-between text-xs border-t pt-2">
                    <span className="text-gray-500">{r.date}</span>
                    <span className="font-medium">{Math.round(r.avg_calories || 0)} kcal</span>
                    <span className="text-blue-600">{r.weight_kg ? `${r.weight_kg} kg` : '—'}</span>
                    <span className="text-cyan-600">{r.water_ml || 0} mL water</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
