import React from 'react'
import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

const NAV = [
  { to: '/',       label: 'Dashboard',  icon: '▦' },
  { to: '/chat',   label: 'AI Chat',    icon: '💬' },
  { to: '/log',    label: 'Log Meal',   icon: '🍽' },
  { to: '/plan',   label: 'Meal Plan',  icon: '📋' },
  { to: '/history',label: 'History',    icon: '📊' },
  { to: '/profile',label: 'Profile',    icon: '👤' },
]

export default function Layout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <div className="flex min-h-screen bg-gray-50">
      {/* Sidebar */}
      <aside className="w-56 bg-white border-r border-gray-200 flex flex-col">
        <div className="px-5 py-4 border-b border-gray-200">
          <h1 className="text-base font-bold text-blue-700">IBM NutriAgent</h1>
          <p className="text-xs text-gray-500 mt-0.5">watsonx · Granite · RAG</p>
        </div>
        <nav className="flex-1 py-4 space-y-1 px-3">
          {NAV.map(({ to, label, icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                  isActive ? 'bg-blue-50 text-blue-700' : 'text-gray-600 hover:bg-gray-100'
                }`
              }
            >
              <span>{icon}</span>
              {label}
            </NavLink>
          ))}
        </nav>
        <div className="px-4 py-4 border-t border-gray-200">
          <p className="text-xs text-gray-500 mb-2 truncate">{user?.email}</p>
          <button onClick={handleLogout} className="text-xs text-red-500 hover:underline">
            Sign Out
          </button>
        </div>
      </aside>

      {/* Main content */}
      <main className="flex-1 overflow-y-auto p-6">
        <Outlet />
      </main>
    </div>
  )
}
