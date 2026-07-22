import React, { useState } from 'react'
import { getDietPlan } from '../services/api'
import toast from 'react-hot-toast'

const MEAL_COLORS = {
  breakfast: 'bg-yellow-50 border-yellow-200',
  lunch:     'bg-green-50 border-green-200',
  dinner:    'bg-blue-50 border-blue-200',
  snacks:    'bg-purple-50 border-purple-200',
}

export default function MealPlan() {
  const [plan,    setPlan]    = useState(null)
  const [days,    setDays]    = useState(7)
  const [loading, setLoading] = useState(false)
  const [selDay,  setSelDay]  = useState(0)

  const generate = async () => {
    setLoading(true)
    try {
      const res = await getDietPlan(days)
      setPlan(res.data)
      setSelDay(0)
      toast.success('Meal plan generated!')
    } catch {
      toast.error('Failed to generate plan')
    } finally {
      setLoading(false)
    }
  }

  const dayPlan = plan?.plan?.[selDay]

  return (
    <div className="space-y-6">
      <div className="flex items-start justify-between">
        <div>
          <h2 className="text-xl font-bold text-gray-800">Meal Plan</h2>
          <p className="text-sm text-gray-500">Personalized by IBM Granite based on your health profile</p>
        </div>
        <div className="flex items-center gap-3">
          <select value={days} onChange={(e) => setDays(+e.target.value)}
            className="input-field w-28">
            <option value={3}>3 days</option>
            <option value={7}>7 days</option>
            <option value={14}>14 days</option>
          </select>
          <button onClick={generate} disabled={loading} className="btn-primary">
            {loading ? 'Generating...' : 'Generate Plan'}
          </button>
        </div>
      </div>

      {plan && (
        <>
          {/* Notes */}
          {plan.weekly_notes && (
            <div className="card border-l-4 border-l-blue-500 bg-blue-50">
              <p className="text-sm text-blue-700">📋 {plan.weekly_notes}</p>
            </div>
          )}

          {/* Day selector */}
          <div className="flex gap-2 flex-wrap">
            {plan.plan?.map((d, i) => (
              <button key={i} onClick={() => setSelDay(i)}
                className={`px-4 py-1.5 rounded-full text-sm font-medium border transition-colors ${
                  selDay === i ? 'bg-blue-600 text-white border-blue-600' : 'border-gray-300 text-gray-600 hover:bg-gray-50'
                }`}>
                {d.day}
              </button>
            ))}
          </div>

          {dayPlan && (
            <div className="space-y-4">
              {/* Daily totals */}
              <div className="grid grid-cols-4 gap-3">
                {[
                  { label: 'Calories', value: `${Math.round(dayPlan.total_calories)} kcal`, color: 'text-blue-600' },
                  { label: 'Protein',  value: `${dayPlan.total_protein_g?.toFixed(0)}g`,    color: 'text-green-600' },
                  { label: 'Carbs',    value: `${dayPlan.total_carbs_g?.toFixed(0)}g`,      color: 'text-yellow-600' },
                  { label: 'Fat',      value: `${dayPlan.total_fat_g?.toFixed(0)}g`,        color: 'text-red-500' },
                ].map(({ label, value, color }) => (
                  <div key={label} className="card text-center">
                    <p className="text-xs text-gray-500">{label}</p>
                    <p className={`text-base font-bold ${color}`}>{value}</p>
                  </div>
                ))}
              </div>

              {/* Meal sections */}
              {['breakfast','lunch','dinner','snacks'].map((mealKey) => {
                const items = dayPlan[mealKey] || []
                return (
                  <div key={mealKey} className={`card border ${MEAL_COLORS[mealKey]}`}>
                    <h4 className="text-sm font-bold capitalize text-gray-700 mb-3">{mealKey}</h4>
                    {items.length === 0 ? (
                      <p className="text-xs text-gray-400 italic">No items</p>
                    ) : (
                      <div className="space-y-2">
                        {items.map((item, j) => (
                          <div key={j} className="flex items-start justify-between text-sm">
                            <div>
                              <span className="font-medium text-gray-800">{item.name}</span>
                              <span className="text-gray-500 ml-1">· {item.quantity}</span>
                              {item.notes && <p className="text-xs text-gray-400 mt-0.5">{item.notes}</p>}
                            </div>
                            <div className="text-right text-xs text-gray-500 ml-4 whitespace-nowrap">
                              {Math.round(item.calories)} kcal<br />
                              P:{item.protein_g?.toFixed(0)}g
                            </div>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                )
              })}
            </div>
          )}

          {/* Sources */}
          {plan.sources?.length > 0 && (
            <div className="text-xs text-gray-400 flex flex-wrap gap-2">
              <span>Sources:</span>
              {plan.sources.map((s, i) => <span key={i} className="bg-gray-100 px-2 py-0.5 rounded">{s}</span>)}
            </div>
          )}
        </>
      )}

      {!plan && !loading && (
        <div className="card text-center py-12 text-gray-400">
          <p className="text-4xl mb-3">📋</p>
          <p className="text-sm">Click Generate Plan to create your personalized meal plan</p>
        </div>
      )}
    </div>
  )
}
