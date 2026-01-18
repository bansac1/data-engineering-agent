import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { 
  PaperAirplaneIcon,
  UserIcon,
  CpuChipIcon 
} from '@heroicons/react/24/outline'
import type { ChatMessage } from '../types'

interface ChatPanelProps {
  jobId: string
}

interface ChatForm {
  message: string
}

export default function ChatPanel({ jobId }: ChatPanelProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      role: 'assistant',
      content: 'Hi! I can help you refine the data mapping, fix quality issues, or adjust the transformation pipeline. What would you like to improve?',
      timestamp: new Date().toISOString()
    }
  ])
  const [isLoading, setIsLoading] = useState(false)

  const { register, handleSubmit, reset, formState: { errors } } = useForm<ChatForm>()

  const onSubmit = async (data: ChatForm) => {
    const userMessage: ChatMessage = {
      role: 'user',
      content: data.message,
      timestamp: new Date().toISOString()
    }

    setMessages(prev => [...prev, userMessage])
    setIsLoading(true)
    reset()

    try {
      // TODO: Implement chat API call
      // const response = await chatApi.send(jobId, data.message)
      
      // Simulate AI response for now
      setTimeout(() => {
        const aiMessage: ChatMessage = {
          role: 'assistant',
          content: `I understand you want to "${data.message}". Here are some suggestions:\n\n1. Update the column mapping to use more descriptive names\n2. Add validation rules for data quality\n3. Consider converting to long format for better analysis\n\nWould you like me to apply any of these changes?`,
          timestamp: new Date().toISOString()
        }
        setMessages(prev => [...prev, aiMessage])
        setIsLoading(false)
      }, 1000)
    } catch (error) {
      setIsLoading(false)
      // Handle error
    }
  }

  return (
    <div className="card">
      <h2 className="text-xl font-semibold mb-4">Refine Dataset</h2>
      
      {/* Chat Messages */}
      <div className="space-y-4 mb-6 max-h-96 overflow-y-auto">
        {messages.map((message, index) => (
          <div
            key={index}
            className={`flex items-start space-x-3 ${
              message.role === 'user' ? 'justify-end' : 'justify-start'
            }`}
          >
            {message.role === 'assistant' && (
              <div className="flex-shrink-0">
                <CpuChipIcon className="w-8 h-8 text-gov-blue bg-blue-100 rounded-full p-1" />
              </div>
            )}
            
            <div
              className={`max-w-xs lg:max-w-md px-4 py-2 rounded-lg ${
                message.role === 'user'
                  ? 'bg-gov-blue text-white'
                  : 'bg-gov-grey-100 text-gov-grey-900'
              }`}
            >
              <p className="text-sm whitespace-pre-wrap">{message.content}</p>
              <p className={`text-xs mt-1 ${
                message.role === 'user' ? 'text-blue-100' : 'text-gov-grey-500'
              }`}>
                {new Date(message.timestamp).toLocaleTimeString()}
              </p>
            </div>
            
            {message.role === 'user' && (
              <div className="flex-shrink-0">
                <UserIcon className="w-8 h-8 text-gov-grey-600 bg-gov-grey-200 rounded-full p-1" />
              </div>
            )}
          </div>
        ))}
        
        {isLoading && (
          <div className="flex items-start space-x-3">
            <CpuChipIcon className="w-8 h-8 text-gov-blue bg-blue-100 rounded-full p-1" />
            <div className="bg-gov-grey-100 rounded-lg px-4 py-2">
              <div className="flex space-x-1">
                <div className="w-2 h-2 bg-gov-grey-400 rounded-full animate-bounce"></div>
                <div className="w-2 h-2 bg-gov-grey-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                <div className="w-2 h-2 bg-gov-grey-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Chat Input */}
      <form onSubmit={handleSubmit(onSubmit)} className="flex space-x-3">
        <div className="flex-1">
          <input
            type="text"
            {...register('message', { required: 'Message is required' })}
            className="form-input"
            placeholder="Ask me to refine the data mapping, fix issues, or make changes..."
            disabled={isLoading}
          />
          {errors.message && (
            <p className="mt-1 text-sm text-gov-red">{errors.message.message}</p>
          )}
        </div>
        <button
          type="submit"
          disabled={isLoading}
          className="btn btn-primary"
        >
          <PaperAirplaneIcon className="w-4 h-4" />
        </button>
      </form>

      {/* Quick Actions */}
      <div className="mt-4 flex flex-wrap gap-2">
        <button
          onClick={() => handleSubmit(onSubmit)({ message: 'Convert to long format' })}
          className="btn btn-secondary text-sm"
          disabled={isLoading}
        >
          Convert to Long Format
        </button>
        <button
          onClick={() => handleSubmit(onSubmit)({ message: 'Fix column names' })}
          className="btn btn-secondary text-sm"
          disabled={isLoading}
        >
          Fix Column Names
        </button>
        <button
          onClick={() => handleSubmit(onSubmit)({ message: 'Add validation rules' })}
          className="btn btn-secondary text-sm"
          disabled={isLoading}
        >
          Add Validation Rules
        </button>
        <button
          onClick={() => handleSubmit(onSubmit)({ message: 'Handle missing values' })}
          className="btn btn-secondary text-sm"
          disabled={isLoading}
        >
          Handle Missing Values
        </button>
      </div>
    </div>
  )
}