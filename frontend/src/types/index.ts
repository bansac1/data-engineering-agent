export interface Job {
  id: string
  status: 'queued' | 'running' | 'needs_user_input' | 'succeeded' | 'failed'
  source_url: string
  user_prompt: string
  dataset_name?: string
  progress_percent: number
  current_step?: string
  steps: JobStep[]
  dataset_id?: string
  recipe_id?: string
  error_message?: string
  created_at: string
  started_at?: string
  completed_at?: string
}

export interface JobStep {
  tool: string
  args: Record<string, any>
  status: 'planned' | 'running' | 'completed' | 'failed'
  started_at?: string
  completed_at?: string
  error?: string
  result?: Record<string, any>
}

export interface Dataset {
  id: string
  name: string
  version: number
  format: string
  row_count: number
  column_count: number
  file_size_bytes: number
  schema_json: Record<string, any>
  created_at: string
  source_url?: string
  licence?: string
  description?: string
}

export interface DatasetPreview {
  rows: Record<string, any>[]
  schema: DatasetSchema
  total_rows: number
  issues: string[]
}

export interface DatasetSchema {
  columns: ColumnSchema[]
  primary_key?: string[]
}

export interface ColumnSchema {
  name: string
  type: string
  nullable: boolean
  description?: string
}

export interface Recipe {
  id: string
  dataset_id: string
  version: number
  yaml_text: string
  hash: string
  created_at: string
}

export interface IngestRequest {
  source_url: string
  user_prompt: string
  dataset_name?: string
  expected_schema?: DatasetSchema
  licence_hint?: string
}

export interface ChatMessage {
  role: 'user' | 'assistant' | 'system'
  content: string
  timestamp: string
}

export interface QualityReport {
  id: string
  job_id: string
  dataset_id?: string
  rules_applied: string[]
  pass_rate: number
  total_rows: number
  passed_rows: number
  failed_rows: number
  issues: Record<string, any>[]
  created_at: string
}