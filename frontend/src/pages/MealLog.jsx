import React, { useState } from 'react'
import { logMeal } from '../services/api'
import toast from 'react-hot-toast'

const MEAL_TYPES = ['breakfast', 'lunch', 'dinner', 'snack']

export default function MealLog() {
  const [mealType,   setMealType]   = useState('breakfast')
  const [logMethod,  setLogMethod]  = useState('text')
  const [textInput,  setTextInput]  = useState('')
  const [imageB64,   setImageB64]   = useState(null)
  const [loading,    setLoading]    = useState(false)
  const [result,     setResult]     = useState(null)

  const handleImageUpload = (e) => {
    const file = e.target.files[0]
    if (!file) return
    const reader = new FileReader()
    reader.onload = () => setImageB64(reader.result.split(',')[1])
    reader.readAsDataURL(file)
  }

  const handleSubmit = async () => {
    if (logMethod === 'text' && !textInput.trim()) {
      toast.error('Please describe your meal'); return
    }
    if (logMethod === 'image' && !imageB64) {
      toast.error('Please upload a meal image'); return
    }

    setLoading(true)
    setResult(null)
    try {
      const payload = {
        meal_type: mealType,
        log_method: logMethod,
        text_input: logMethod === 'text' ? textInput : null,
        image_base64: logMethod === 'image' ? imageB64 : null,
      }
      const res = await logMeal(payload)
      setResult(res.data)
      toast.success('Meal logged successfully!')
      setTextInput('')
      setImageB64(null)
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Failed to log meal')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-xl space-y-6">
      <div>
        <h2 className="text-xl font-bold text-gray-800">Log a Meal</h2>
        <p className="text-sm text-gray-500">Text, image, or voice — AI analyzes nutrition instantly</p>
      </div>

      {/* Meal type */}
      <div className="card space-y-4">
        <div>
          <label className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-2 block">Meal Type</label>
          <div className="flex gap-2 flex-wrap">
            {MEAL_TYPES.map((t) => (
              <button key={t} onClick={() => setMealType(t)}
                className={`capitalize px-4 py-1.5 rounded-full text-sm font-medium border transition-colors ${
                  mealType === t ? 'bg-blue-600 text-white border-blue-600' : 'border-gray-300 text-gray-600 hover:bg-gray-50'
                }`}>
                {t}
              </button>
            ))}
          </div>
        </div>

        <div>
          <label className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-2 block">Input Method</label>
          <div className="flex gap-2">
            {['text', 'image'].map((m) => (
              <button key={m} onClick={() => setLogMethod(m)}
                className={`capitalize px-4 py-1.5 rounded-full text-sm font-medium border transition-colors ${
                  logMethod === m ? 'bg-blue-600 text-white border-blue-600' : 'border-gray-300 text-gray-600 hover:bg-gray-50'
                }`}>
                {m === 'text' ? '📝 Text' : '📷 Image'}
              </button>
            ))}
          </div>
        </div>

        {logMethod === 'text' && (
          <textarea
            value={textInput}
            onChange={(e) => setTextInput(e.target.value)}
            placeholder="e.g. 2 rotis with dal, 1 cup rice, sabzi"
            className="input-field h-24 resize-none"
          />
        )}

        {logMethod === 'image' && (
          <div>
            <label className="block input-field cursor-pointer text-center py-8 border-dashed text-gray-400 hover:bg-gray-50">
              {imageB64 ? '✅ Image ready — click to change' : '📷 Click to upload meal photo'}
              <input type="file" className="hidden" accept="image/*" onChange={handleImageUpload} />
            </label>
          </div>
        )}

        <button onClick={handleSubmit} disabled={loading} className="btn-primary w-full">
          {loading ? 'Analyzing with IBM Granite...' : 'Log Meal & Analyze'}
        </button>
      </div>

      {/* Result */}
      {result && (
        <div className="card">
          <h3 className="text-sm font-semibold text-gray-700 mb-3">
            Nutrition Analysis — {result.meal_type}
          </h3>
          <div className="grid grid-cols-4 gap-3 mb-4">
            {[
              { label: 'Calories', value: `${Math.round(result.total_calories)} kcal`, color: 'text-blue-600' },
              { label: 'Protein',  value: `${result.total_protein_g?.toFixed(1)}g`,   color: 'text-green-600' },
              { label: 'Carbs',    value: `${result.total_carbs_g?.toFixed(1)}g`,     color: 'text-yellow-600' },
              { label: 'Fat',      value: `${result.total_fat_g?.toFixed(1)}g`,       color: 'text-red-500' },
            ].map(({ label, value, color }) => (
              <div key={label} className="text-center">
                <p className="text-xs text-gray-500">{label}</p>
                <p className={`text-sm font-bold ${color}`}>{value}</p>
              </div>
            ))}
          </div>
          {result.items?.map((item, i) => (
            <div key={i} className="text-xs text-gray-600 border-t border-gray-100 pt-2 mt-2">
              <span className="font-semibold">{item.food_item}</span>
              {' — '}{item.quantity_g}g · {Math.round(item.calories)} kcal ·
              P:{item.protein_g?.toFixed(1)}g C:{item.carbs_g?.toFixed(1)}g F:{item.fat_g?.toFixed(1)}g
            </div>
          ))}
          {result.feedback && (
            <p className="mt-3 text-xs text-blue-700 bg-blue-50 rounded p-2">💡 {result.feedback}</p>
          )}
        </div>
      )}
    </div>
  )
}
