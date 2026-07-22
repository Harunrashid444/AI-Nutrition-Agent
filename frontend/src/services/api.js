import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '',
  headers: { 'Content-Type': 'application/json' },
})

// Attach JWT token to every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// Auto-redirect on 401
api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem('token')
      window.location.href = '/login'
    }
    return Promise.reject(err)
  }
)

// ── Auth ─────────────────────────────────────────────────────────────────────
export const register     = (data) => api.post('/api/v1/users/register', data)
export const login        = (data) => api.post('/api/v1/users/login', data)
export const onboard      = (data) => api.post('/api/v1/users/onboard', data)
export const getMe        = ()     => api.get('/api/v1/users/me')
export const getProfile   = ()     => api.get('/api/v1/users/profile')
export const updateProfile= (data) => api.put('/api/v1/users/profile', data)

// ── Diet ──────────────────────────────────────────────────────────────────────
export const getDietPlan  = (days=7) => api.post(`/api/v1/diet/recommend?days=${days}`)
export const getPlanByDate= (date)   => api.get(`/api/v1/diet/plan/${date}`)

// ── Food Log ─────────────────────────────────────────────────────────────────
export const logMeal      = (data)   => api.post('/api/v1/food/log', data)
export const getMealsByDate=(date)   => api.get(`/api/v1/food/log/${date}`)

// ── Nutrition ─────────────────────────────────────────────────────────────────
export const searchNutrition = (q)   => api.get(`/api/v1/nutrition/search?q=${encodeURIComponent(q)}`)
export const analyzeNutrition= (foods)=> api.post('/api/v1/nutrition/analyze', { foods })

// ── Dashboard ─────────────────────────────────────────────────────────────────
export const getDailySummary = ()    => api.get('/api/v1/dashboard/summary')
export const getWeeklyTrends = ()    => api.get('/api/v1/dashboard/trends')
export const logWater        = (ml)  => api.post(`/api/v1/dashboard/water?amount_ml=${ml}`)
export const logWeight       = (kg)  => api.post(`/api/v1/dashboard/weight?weight_kg=${kg}`)

// ── History ───────────────────────────────────────────────────────────────────
export const getMealHistory  = (page=1) => api.get(`/api/v1/history/meals?page=${page}`)
export const getWeeklyReport = ()       => api.get('/api/v1/history/reports')

// ── Agents ────────────────────────────────────────────────────────────────────
export const chat            = (msg, conv_id) => api.post('/api/v1/agents/chat', { message: msg, conversation_id: conv_id })
export const getDailyFeedback= ()             => api.get('/api/v1/agents/feedback')

export default api
