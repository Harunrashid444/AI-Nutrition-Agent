import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { onboard } from '../services/api'
import { useAuth } from '../context/AuthContext'
import toast from 'react-hot-toast'

const STEPS = ['Account', 'Body Stats', 'Health Info', 'Preferences']

export default function Onboard() {
  const [step,    setStep]    = useState(0)
  const [loading, setLoading] = useState(false)
  const { login } = useAuth()
  const navigate  = useNavigate()

  const [form, setForm] = useState({
    name: '', email: '', password: '',
    age: '', gender: 'male', height_cm: '', weight_kg: '',
    activity_lvl: 'lightly_active',
    diseases: [], allergies: [],
    diet_type: 'veg', goal: 'maintain',
  })

  const set = (k, v) => setForm((f) => ({ ...f, [k]: v }))

  const handleTag = (field, e) => {
    if (e.key === 'Enter' && e.target.value.trim()) {
      set(field, [...form[field], e.target.value.trim()])
      e.target.value = ''
      e.preventDefault()
    }
  }

  const submit = async () => {
    setLoading(true)
    try {
      const payload = {
        user: { name: form.name, email: form.email, password: form.password },
        profile: {
          age: +form.age, gender: form.gender,
          height_cm: +form.height_cm, weight_kg: +form.weight_kg,
          activity_lvl: form.activity_lvl,
          diseases: form.diseases, allergies: form.allergies,
          diet_type: form.diet_type, goal: form.goal,
        },
      }
      const res = await onboard(payload)
      login(res.data.access_token, res.data.user)
      toast.success('Welcome to IBM NutriAgent!')
      navigate('/')
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Onboarding failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 p-4">
      <div className="bg-white rounded-2xl shadow-sm border border-gray-200 p-8 w-full max-w-md">
        {/* Progress */}
        <div className="flex gap-1 mb-6">
          {STEPS.map((s, i) => (
            <div key={i} className="flex-1">
              <div className={`h-1.5 rounded-full ${i <= step ? 'bg-blue-600' : 'bg-gray-200'}`} />
              <p className={`text-xs mt-1 ${i === step ? 'text-blue-600 font-semibold' : 'text-gray-400'}`}>{s}</p>
            </div>
          ))}
        </div>

        {step === 0 && (
          <div className="space-y-4">
            <h2 className="text-lg font-bold">Create Your Account</h2>
            {[
              { key: 'name',     label: 'Full Name',  type: 'text'     },
              { key: 'email',    label: 'Email',      type: 'email'    },
              { key: 'password', label: 'Password',   type: 'password' },
            ].map(({ key, label, type }) => (
              <div key={key}>
                <label className="text-xs text-gray-500 block mb-1">{label}</label>
                <input type={type} value={form[key]} onChange={(e) => set(key, e.target.value)}
                  className="input-field" />
              </div>
            ))}
          </div>
        )}

        {step === 1 && (
          <div className="space-y-4">
            <h2 className="text-lg font-bold">Body Stats</h2>
            {[
              { key: 'age',       label: 'Age',        type: 'number' },
              { key: 'height_cm', label: 'Height (cm)',type: 'number' },
              { key: 'weight_kg', label: 'Weight (kg)',type: 'number' },
            ].map(({ key, label, type }) => (
              <div key={key}>
                <label className="text-xs text-gray-500 block mb-1">{label}</label>
                <input type={type} value={form[key]} onChange={(e) => set(key, e.target.value)}
                  className="input-field" />
              </div>
            ))}
            <div>
              <label className="text-xs text-gray-500 block mb-1">Gender</label>
              <select value={form.gender} onChange={(e) => set('gender', e.target.value)} className="input-field">
                {['male','female','other'].map(o => <option key={o}>{o}</option>)}
              </select>
            </div>
            <div>
              <label className="text-xs text-gray-500 block mb-1">Activity Level</label>
              <select value={form.activity_lvl} onChange={(e) => set('activity_lvl', e.target.value)} className="input-field">
                {['sedentary','lightly_active','active','very_active'].map(o => <option key={o}>{o.replace('_',' ')}</option>)}
              </select>
            </div>
          </div>
        )}

        {step === 2 && (
          <div className="space-y-4">
            <h2 className="text-lg font-bold">Health Information</h2>
            {['diseases','allergies'].map((field) => (
              <div key={field}>
                <label className="text-xs text-gray-500 block mb-1 capitalize">
                  {field} (press Enter to add)
                </label>
                <div className="flex flex-wrap gap-1 mb-2">
                  {form[field].map((v) => (
                    <span key={v} className="badge bg-gray-100 text-gray-700 flex items-center gap-1">
                      {v}
                      <button onClick={() => set(field, form[field].filter(x => x !== v))} className="ml-1 text-gray-400">×</button>
                    </span>
                  ))}
                </div>
                <input onKeyDown={(e) => handleTag(field, e)} className="input-field"
                  placeholder={`e.g. ${field === 'diseases' ? 'diabetes' : 'gluten'}`} />
              </div>
            ))}
          </div>
        )}

        {step === 3 && (
          <div className="space-y-4">
            <h2 className="text-lg font-bold">Diet Preferences</h2>
            <div>
              <label className="text-xs text-gray-500 block mb-1">Diet Type</label>
              <select value={form.diet_type} onChange={(e) => set('diet_type', e.target.value)} className="input-field">
                {['veg','vegan','non-veg','eggetarian'].map(o => <option key={o}>{o}</option>)}
              </select>
            </div>
            <div>
              <label className="text-xs text-gray-500 block mb-1">Health Goal</label>
              <div className="grid grid-cols-3 gap-3">
                {['lose','maintain','gain'].map((g) => (
                  <button key={g} onClick={() => set('goal', g)}
                    className={`py-3 rounded-lg border text-sm font-medium capitalize transition-colors ${
                      form.goal === g ? 'bg-blue-600 text-white border-blue-600' : 'border-gray-300 text-gray-600'
                    }`}>
                    {g === 'lose' ? '⬇ Lose' : g === 'gain' ? '⬆ Gain' : '⟳ Maintain'}
                  </button>
                ))}
              </div>
            </div>
          </div>
        )}

        <div className="flex gap-3 mt-6">
          {step > 0 && (
            <button onClick={() => setStep(s => s - 1)} className="btn-secondary flex-1">Back</button>
          )}
          {step < STEPS.length - 1 ? (
            <button onClick={() => setStep(s => s + 1)} className="btn-primary flex-1">Next</button>
          ) : (
            <button onClick={submit} disabled={loading} className="btn-primary flex-1">
              {loading ? 'Creating...' : 'Get Started 🚀'}
            </button>
          )}
        </div>

        <p className="text-center text-xs text-gray-400 mt-4">
          Already have an account?{' '}
          <button onClick={() => navigate('/login')} className="text-blue-600 hover:underline">Sign in</button>
        </p>
      </div>
    </div>
  )
}
