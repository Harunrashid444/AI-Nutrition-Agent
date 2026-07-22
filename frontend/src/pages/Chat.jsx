import React, { useState, useRef, useEffect } from 'react'
import { chat } from '../services/api'
import toast from 'react-hot-toast'

export default function Chat() {
  const [messages, setMessages] = useState([
    { role: 'bot', text: "Hi! I'm NutriBot powered by IBM Granite. Ask me anything about nutrition, get a meal plan, or log your food.", sources: [] },
  ])
  const [input, setInput]       = useState('')
  const [loading, setLoading]   = useState(false)
  const [convId, setConvId]     = useState(null)
  const bottomRef               = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const sendMessage = async (msg = input) => {
    if (!msg.trim()) return
    setMessages((prev) => [...prev, { role: 'user', text: msg }])
    setInput('')
    setLoading(true)
    try {
      const res = await chat(msg, convId)
      const d = res.data
      setConvId(d.conversation_id)
      setMessages((prev) => [
        ...prev,
        { role: 'bot', text: d.response, sources: d.sources, agent: d.agent_used, suggestions: d.follow_up_suggestions },
      ])
    } catch {
      toast.error('Failed to get response')
      setMessages((prev) => [...prev, { role: 'bot', text: 'Sorry, something went wrong. Please try again.' }])
    } finally {
      setLoading(false)
    }
  }

  const handleKey = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMessage() }
  }

  return (
    <div className="flex flex-col h-[calc(100vh-6rem)] max-w-2xl mx-auto">
      <div className="mb-4">
        <h2 className="text-xl font-bold text-gray-800">AI Nutrition Chat</h2>
        <p className="text-xs text-gray-500">Powered by IBM Granite via watsonx.ai</p>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto space-y-4 pb-4">
        {messages.map((m, i) => (
          <div key={i} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div>
              <div className={m.role === 'user' ? 'msg-user' : 'msg-bot'}>
                <p className="text-sm whitespace-pre-wrap">{m.text}</p>
              </div>
              {m.role === 'bot' && m.agent && (
                <p className="text-xs text-gray-400 mt-1 ml-1">Agent: {m.agent}</p>
              )}
              {m.role === 'bot' && m.sources?.length > 0 && (
                <div className="mt-1 ml-1 flex flex-wrap gap-1">
                  {m.sources.map((s, j) => (
                    <span key={j} className="text-xs text-blue-600 bg-blue-50 px-2 py-0.5 rounded-full">{s}</span>
                  ))}
                </div>
              )}
              {m.role === 'bot' && m.suggestions?.length > 0 && (
                <div className="mt-2 ml-1 flex flex-wrap gap-2">
                  {m.suggestions.map((s, j) => (
                    <button key={j} onClick={() => sendMessage(s)}
                      className="text-xs border border-blue-300 text-blue-600 rounded-full px-3 py-0.5 hover:bg-blue-50">
                      {s}
                    </button>
                  ))}
                </div>
              )}
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex justify-start">
            <div className="msg-bot text-sm text-gray-400 animate-pulse">NutriBot is thinking...</div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <div className="border-t border-gray-200 pt-4">
        <div className="flex gap-2">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKey}
            placeholder="Ask about nutrition, get meal ideas, log food..."
            className="input-field resize-none h-12 py-3"
            rows={1}
          />
          <button onClick={() => sendMessage()} disabled={loading || !input.trim()} className="btn-primary px-5 whitespace-nowrap">
            Send
          </button>
        </div>
        <p className="text-xs text-gray-400 mt-1">Press Enter to send · All advice backed by USDA/WHO/NIH citations</p>
      </div>
    </div>
  )
}
