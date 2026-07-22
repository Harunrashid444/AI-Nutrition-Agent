import React from 'react'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { Toaster } from 'react-hot-toast'
import { AuthProvider, useAuth } from './context/AuthContext'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import Chat from './pages/Chat'
import MealLog from './pages/MealLog'
import MealPlan from './pages/MealPlan'
import Profile from './pages/Profile'
import History from './pages/History'
import Login from './pages/Login'
import Onboard from './pages/Onboard'

function PrivateRoute({ children }) {
  const { user, loading } = useAuth()
  if (loading) return <div className="flex items-center justify-center h-screen text-gray-500">Loading...</div>
  return user ? children : <Navigate to="/login" replace />
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Toaster position="top-right" />
        <Routes>
          <Route path="/login"   element={<Login />} />
          <Route path="/onboard" element={<Onboard />} />
          <Route path="/" element={<PrivateRoute><Layout /></PrivateRoute>}>
            <Route index              element={<Dashboard />} />
            <Route path="chat"        element={<Chat />} />
            <Route path="log"         element={<MealLog />} />
            <Route path="plan"        element={<MealPlan />} />
            <Route path="profile"     element={<Profile />} />
            <Route path="history"     element={<History />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  )
}
