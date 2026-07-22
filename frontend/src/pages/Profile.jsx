import React, { useEffect, useState } from 'react'
import { getProfile, updateProfile } from '../services/api'
import toast from 'react-hot-toast'

const FIELD_OPTS = {
  gender:       ['male', 'female', 'other'],
  activity_lvl: ['sedentary', 'lightly_active', 'active', 'very_active'],
  diet_type:    ['veg', 'vegan', 'non-veg', 'eggetarian'],
  goal:         ['lose', 'gain', 'maintain'],
}

export default function Profile() {
  const [form,    setForm]    = useState(null)
  const [loading, setLoading] = useState(true)
  const [saving,  setSaving]  = useState(false)

  useEffect(() => {
    getProfile()
      .then((r) => setForm(r.data))
      .catch(() => setForm({
        age: '', gender: 'male', height_cm: '', weight_kg: '',
        activity_lvl: 'sedentary', diseases: [], allergies: [], diet_type: 'veg', goal: 'maintain',
      }))
      .finally(() => setLoading(false))
  }, [])

  const set = (k, v) => setForm((f) => ({ ...f, [k]: v }))

  const handleTagInput = (field, e) => {
    if (e.key === 'Enter' && e.target.value.trim()) {
      set(field, [...(form[field] || []), e.target.value.trim()])
      e.target.value = ''
      e.preventDefault()
    }
  }

  const removeTag = (field, val) =>
    set(field, form[field].filter((x) => x !== val))

  const save = async () => {
    setSaving(true)
    try {
      const payload = {
        ...form,
        age: +form.age, height_cm: +form.height_cm, weight_kg: +form.weight_kg,
      }
      const res = await updateProfile(payload)
      setForm(res.data)
      toast.success('Profile updated!')
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Failed to save')
    } finally {
      setSaving(false)
    }
  }

  if (loading) return <div className="text-gray-400 text-sm">Loading profile...</div>

  return (
    <div className="max-w-xl space-y-6">
      <div>
        <h2 className="text-xl font-bold text-gray-800">Health Profile</h2>
        <p className="text-sm text-gray-500">Used to personalize all recommendations</p>
        {form.bmi && (
          <span className="inline-block mt-1 badge bg-blue-100 text-blue-700 text-xs">BMI: {form.bmi} · TDEE: {form.tdee} kcal/day</span>
        )}
      </div>

      <div className="card space-y-4">
        {/* Basic */}
        <div className="grid grid-cols-3 gap-4">
          {[
            { key: 'age',       label: 'Age',       type: 'number' },
            { key: 'height_cm', label: 'Height (cm)',type: 'number' },
            { key: 'weight_kg', label: 'Weight (kg)',type: 'number' },
          ].map(({ key, label, type }) => (
            <div key={key}>
              <label className="text-xs text-gray-500 mb-1 block">{label}</label>
              <input type={type} value={form[key] || ''} onChange={(e) => set(key, e.target.value)}
                className="input-field" />
            </div>
          ))}
        </div>

        {/* Dropdowns */}
        {Object.entries(FIELD_OPTS).map(([key, opts]) => (
          <div key={key}>
            <label className="text-xs text-gray-500 mb-1 block capitalize">{key.replace('_', ' ')}</label>
            <select value={form[key] || ''} onChange={(e) => set(key, e.target.value)} className="input-field">
              {opts.map((o) => <option key={o} value={o}>{o.replace('_', ' ')}</option>)}
            </select>
          </div>
        ))}

        {/* Tag fields */}
        {['diseases', 'allergies'].map((field) => (
          <div key={field}>
            <label className="text-xs text-gray-500 mb-1 block capitalize">{field} (press Enter to add)</label>
            <div className="flex flex-wrap gap-1 mb-2">
              {(form[field] || []).map((v) => (
                <span key={v} className="badge bg-gray-100 text-gray-700 flex items-center gap-1">
                  {v}
                  <button onClick={() => removeTag(field, v)} className="text-gray-400 hover:text-red-500 ml-0.5">×</button>
                </span>
              ))}
            </div>
            <input onKeyDown={(e) => handleTagInput(field, e)}
              placeholder={`Add ${field}...`} className="input-field" />
          </div>
        ))}

        <button onClick={save} disabled={saving} className="btn-primary w-full">
          {saving ? 'Saving...' : 'Save Profile'}
        </button>
      </div>
    </div>
  )
}
