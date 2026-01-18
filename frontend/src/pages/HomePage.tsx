import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useMutation } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import toast from 'react-hot-toast'
import { 
  CloudArrowUpIcon, 
  DocumentTextIcon,
  TableCellsIcon,
  ChartBarIcon 
} from '@heroicons/react/24/outline'

import { jobsApi } from '../api/client'
import type { IngestRequest } from '../types'

interface FormData {
  source_url: string
  user_prompt: string
  dataset_name: string
}

const examplePrompts = [
  {
    title: 'ONS Regional GDP',
    prompt: 'Extract regional GDP (NUTS1), 2015-2024, long format. Normalise monetary values to GBP million. Columns: region, nuts1_code, year, gdp_gbp_mn.',
    url: 'https://example.com/ons-regional-gdp.xlsx'
  },
  {
    title: 'OECD Employment Data',
    prompt: 'From this OECD API endpoint, pull employment rate by country and year; output columns country_iso3, year, employment_rate_pct. Ensure country codes map to ISO3.',
    url: 'https://stats.oecd.org/api/employment'
  },
  {
    title: 'UK CSV with Formatting',
    prompt: 'Parse this CSV where decimals use \'.\' and thousands \',\'; treat \'..\' as missing; ensure year is integer and within [1990, 2025].',
    url: 'https://example.com/uk-formatted-data.csv'
  }
]

export default function HomePage() {
  const navigate = useNavigate()
  const [selectedExample, setSelectedExample] = useState<number | null>(null)

  const { register, handleSubmit, setValue, watch, formState: { errors } } = useForm<FormData>()

  const createJobMutation = useMutation({
    mutationFn: jobsApi.create,
    onSuccess: (data) => {
      toast.success('Job created successfully!')
      navigate(`/jobs/${data.job_id}`)
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Failed to create job')
    }
  })

  const onSubmit = (data: FormData) => {
    const request: IngestRequest = {
      source_url: data.source_url,
      user_prompt: data.user_prompt,
      dataset_name: data.dataset_name || undefined,
    }
    createJobMutation.mutate(request)
  }

  const useExample = (index: number) => {
    const example = examplePrompts[index]
    setValue('source_url', example.url)
    setValue('user_prompt', example.prompt)
    setValue('dataset_name', example.title.toLowerCase().replace(/\s+/g, '_'))
    setSelectedExample(index)
  }

  return (
    <div className="space-y-8">
      {/* Hero Section */}
      <div className="text-center">
        <h1 className="text-4xl font-bold text-gov-grey-900 mb-4">
          AI Data Agent
        </h1>
        <p className="text-xl text-gov-grey-600 max-w-3xl mx-auto">
          Intelligent data ingestion and transformation. Paste a URL with natural-language 
          instructions, and we'll fetch, clean, and structure your data automatically.
        </p>
      </div>

      {/* Features */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12">
        <div className="card text-center">
          <CloudArrowUpIcon className="w-12 h-12 text-gov-blue mx-auto mb-4" />
          <h3 className="text-lg font-semibold mb-2">Smart Ingestion</h3>
          <p className="text-gov-grey-600">
            Automatically detect and parse CSV, Excel, JSON, PDF tables, and more
          </p>
        </div>
        <div className="card text-center">
          <TableCellsIcon className="w-12 h-12 text-gov-blue mx-auto mb-4" />
          <h3 className="text-lg font-semibold mb-2">Schema Mapping</h3>
          <p className="text-gov-grey-600">
            AI-powered canonical schema mapping with UK government data patterns
          </p>
        </div>
        <div className="card text-center">
          <ChartBarIcon className="w-12 h-12 text-gov-blue mx-auto mb-4" />
          <h3 className="text-lg font-semibold mb-2">Quality Assurance</h3>
          <p className="text-gov-grey-600">
            Comprehensive validation, audit trails, and reproducible pipelines
          </p>
        </div>
      </div>

      {/* Main Form */}
      <div className="card max-w-4xl mx-auto">
        <h2 className="text-2xl font-bold mb-6">Create New Ingestion Job</h2>
        
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
          {/* Source URL */}
          <div>
            <label htmlFor="source_url" className="block text-sm font-medium text-gov-grey-700 mb-2">
              Source URL *
            </label>
            <input
              type="url"
              id="source_url"
              {...register('source_url', { required: 'Source URL is required' })}
              className="form-input"
              placeholder="https://example.com/data.xlsx"
            />
            {errors.source_url && (
              <p className="mt-1 text-sm text-gov-red">{errors.source_url.message}</p>
            )}
          </div>

          {/* User Prompt */}
          <div>
            <label htmlFor="user_prompt" className="block text-sm font-medium text-gov-grey-700 mb-2">
              Instructions *
            </label>
            <textarea
              id="user_prompt"
              rows={4}
              {...register('user_prompt', { required: 'Instructions are required' })}
              className="form-textarea"
              placeholder="Extract regional GDP data in long format with columns: region, year, gdp_value. Convert monetary values to GBP millions."
            />
            {errors.user_prompt && (
              <p className="mt-1 text-sm text-gov-red">{errors.user_prompt.message}</p>
            )}
          </div>

          {/* Dataset Name */}
          <div>
            <label htmlFor="dataset_name" className="block text-sm font-medium text-gov-grey-700 mb-2">
              Dataset Name (optional)
            </label>
            <input
              type="text"
              id="dataset_name"
              {...register('dataset_name')}
              className="form-input"
              placeholder="regional_gdp_2024"
            />
          </div>

          {/* Submit Button */}
          <div className="flex justify-end">
            <button
              type="submit"
              disabled={createJobMutation.isPending}
              className="btn btn-primary"
            >
              {createJobMutation.isPending ? 'Creating...' : 'Start Ingestion'}
            </button>
          </div>
        </form>
      </div>

      {/* Example Prompts */}
      <div className="card max-w-4xl mx-auto">
        <h3 className="text-lg font-semibold mb-4">Example Use Cases</h3>
        <div className="space-y-4">
          {examplePrompts.map((example, index) => (
            <div
              key={index}
              className={`p-4 border rounded-lg cursor-pointer transition-colors ${
                selectedExample === index
                  ? 'border-gov-blue bg-blue-50'
                  : 'border-gov-grey-200 hover:border-gov-grey-300'
              }`}
              onClick={() => useExample(index)}
            >
              <h4 className="font-medium text-gov-grey-900 mb-2">{example.title}</h4>
              <p className="text-sm text-gov-grey-600 mb-2">{example.prompt}</p>
              <p className="text-xs text-gov-grey-500">{example.url}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}