import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import apiClient from '../api/client'
import { Send, Bot, Sparkles } from 'lucide-react'

interface Message {
  role: 'user' | 'assistant'
  content: string
  timestamp: Date
}

export function AIAssistant() {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [conversationId, setConversationId] = useState<string | null>(null)

  const chatMutation = useMutation({
    mutationFn: async (message: string) => {
      const response = await apiClient.post('/ai-assistant/chat', {
        message,
        conversation_id: conversationId
      })
      return response.data
    },
    onSuccess: (data) => {
      setMessages(prev => [
        ...prev,
        { role: 'assistant', content: data.response, timestamp: new Date() }
      ])
      if (data.conversation_id && !conversationId) {
        setConversationId(data.conversation_id)
      }
    },
  })

  const createAgentMutation = useMutation({
    mutationFn: async (agentConfig: any) => {
      const response = await apiClient.post('/ai-assistant/create-agent', agentConfig)
      return response.data
    },
    onSuccess: (data) => {
      alert(`Agent "${data.agent.name}" created!`)
      // Navigate to agents page or show success
    },
  })

  const handleSend = () => {
    if (!input.trim()) return

    const userMessage: Message = {
      role: 'user',
      content: input,
      timestamp: new Date()
    }
    setMessages(prev => [...prev, userMessage])
    setInput('')
    chatMutation.mutate(input)
  }

  return (
    <div className="h-screen flex flex-col">
      <div className="p-6 border-b border-gray-200 bg-white">
        <div className="flex items-center space-x-3">
          <div className="p-2 bg-primary-100 rounded-lg">
            <Sparkles className="w-6 h-6 text-primary-600" />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-gray-900">AI Assistant</h1>
            <p className="text-gray-600 text-sm">Chat to create and configure agents</p>
          </div>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-6 bg-gray-50">
        {messages.length === 0 ? (
          <div className="text-center py-12">
            <Bot className="w-16 h-16 text-gray-300 mx-auto mb-4" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Start a conversation</h3>
            <p className="text-gray-500 mb-6">Ask me to help you create an AI agent</p>
            <div className="space-y-2 max-w-md mx-auto">
              <button
                onClick={() => setInput("Create an agent that summarizes emails")}
                className="w-full text-left px-4 py-3 bg-white rounded-lg border border-gray-200 hover:border-primary-300 hover:bg-primary-50"
              >
                "Create an agent that summarizes emails"
              </button>
              <button
                onClick={() => setInput("I need an agent to analyze customer feedback")}
                className="w-full text-left px-4 py-3 bg-white rounded-lg border border-gray-200 hover:border-primary-300 hover:bg-primary-50"
              >
                "I need an agent to analyze customer feedback"
              </button>
            </div>
          </div>
        ) : (
          <div className="space-y-4 max-w-3xl mx-auto">
            {messages.map((msg, idx) => (
              <div
                key={idx}
                className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div
                  className={`max-w-2xl rounded-lg p-4 ${
                    msg.role === 'user'
                      ? 'bg-primary-600 text-white'
                      : 'bg-white border border-gray-200'
                  }`}
                >
                  <p className="whitespace-pre-wrap">{msg.content}</p>
                  {msg.role === 'assistant' && chatMutation.data?.suggested_agent && idx === messages.length - 1 && (
                    <div className="mt-4 pt-4 border-t border-gray-200">
                      <p className="text-sm font-semibold mb-2">Suggested Agent:</p>
                      <div className="bg-gray-50 rounded p-3 mb-3">
                        <p className="font-medium">{chatMutation.data.suggested_agent.name}</p>
                        <p className="text-sm text-gray-600">{chatMutation.data.suggested_agent.description}</p>
                      </div>
                      <button
                        onClick={() => createAgentMutation.mutate(chatMutation.data.suggested_agent)}
                        disabled={createAgentMutation.isPending}
                        className="w-full px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50"
                      >
                        {createAgentMutation.isPending ? 'Creating...' : 'Create This Agent'}
                      </button>
                    </div>
                  )}
                </div>
              </div>
            ))}
            {chatMutation.isPending && (
              <div className="flex justify-start">
                <div className="bg-white border border-gray-200 rounded-lg p-4">
                  <div className="flex space-x-2">
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" />
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }} />
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.4s' }} />
                  </div>
                </div>
              </div>
            )}
          </div>
        )}
      </div>

      <div className="p-6 bg-white border-t border-gray-200">
        <div className="max-w-3xl mx-auto flex items-center space-x-4">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleSend()}
            placeholder="Ask me to help create an agent..."
            className="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
          />
          <button
            onClick={handleSend}
            disabled={!input.trim() || chatMutation.isPending}
            className="px-6 py-3 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 flex items-center space-x-2"
          >
            <Send className="w-5 h-5" />
            <span>Send</span>
          </button>
        </div>
      </div>
    </div>
  )
}

