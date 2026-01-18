import { useState, useEffect } from 'react'
import { useParams } from 'react-router-dom'
import { useQuery, useMutation } from '@tanstack/react-query'
import { Editor } from '@monaco-editor/react'
import toast from 'react-hot-toast'
import { 
  DocumentTextIcon,
  PlayIcon,
  ArrowPathIcon 
} from '@heroicons/react/24/outline'

import { recipesApi } from '../api/client'

export default function RecipePage() {
  const { recipeId } = useParams<{ recipeId: string }>()
  const [yamlContent, setYamlContent] = useState('')
  const [hasChanges, setHasChanges] = useState(false)

  const { data: recipe, isLoading, refetch } = useQuery({
    queryKey: ['recipe', recipeId],
    queryFn: () => recipesApi.get(recipeId!),
    enabled: !!recipeId,
  })

  // Update YAML content when recipe data changes
  useEffect(() => {
    if (recipe) {
      setYamlContent(recipe.yaml_text)
      setHasChanges(false)
    }
  }, [recipe])

  const updateMutation = useMutation({
    mutationFn: (yamlText: string) => recipesApi.update(recipeId!, yamlText),
    onSuccess: () => {
      toast.success('Recipe updated and re-run started!')
      setHasChanges(false)
      refetch()
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Failed to update recipe')
    }
  })

  const handleEditorChange = (value: string | undefined) => {
    if (value !== undefined) {
      setYamlContent(value)
      setHasChanges(value !== recipe?.yaml_text)
    }
  }

  const handleSave = () => {
    updateMutation.mutate(yamlContent)
  }

  const handleReset = () => {
    if (recipe) {
      setYamlContent(recipe.yaml_text)
      setHasChanges(false)
    }
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-gov-blue"></div>
      </div>
    )
  }

  if (!recipe) {
    return (
      <div className="text-center py-12">
        <h1 className="text-2xl font-bold text-gov-grey-900 mb-4">
          Recipe not found
        </h1>
        <p className="text-gov-grey-600">
          The recipe you're looking for doesn't exist or has been removed.
        </p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="card">
        <div className="flex items-start justify-between">
          <div className="flex items-start space-x-4">
            <DocumentTextIcon className="w-8 h-8 text-gov-blue mt-1" />
            <div>
              <h1 className="text-3xl font-bold text-gov-grey-900">
                Recipe {recipe.id.slice(0, 8)}
              </h1>
              <p className="text-gov-grey-600 mt-1">
                Version {recipe.version} • Dataset {recipe.dataset_id.slice(0, 8)}
              </p>
              <div className="flex items-center space-x-4 mt-3">
                <span className="badge badge-info">YAML</span>
                <span className="text-sm text-gov-grey-500">
                  Hash: {recipe.hash.slice(0, 16)}...
                </span>
              </div>
            </div>
          </div>
          
          <div className="flex space-x-3">
            {hasChanges && (
              <button
                onClick={handleReset}
                className="btn btn-secondary"
                disabled={updateMutation.isPending}
              >
                <ArrowPathIcon className="w-4 h-4 mr-2" />
                Reset
              </button>
            )}
            <button
              onClick={handleSave}
              disabled={!hasChanges || updateMutation.isPending}
              className="btn btn-primary"
            >
              <PlayIcon className="w-4 h-4 mr-2" />
              {updateMutation.isPending ? 'Saving & Re-running...' : 'Save & Re-run'}
            </button>
          </div>
        </div>

        {hasChanges && (
          <div className="mt-4 p-3 bg-yellow-50 border border-yellow-200 rounded-md">
            <p className="text-sm text-yellow-800">
              You have unsaved changes. Click "Save & Re-run" to apply them and regenerate the dataset.
            </p>
          </div>
        )}
      </div>

      {/* Recipe Documentation */}
      <div className="card">
        <h2 className="text-xl font-semibold mb-4">Recipe Structure</h2>
        <div className="bg-gov-grey-50 p-4 rounded-lg text-sm">
          <p className="mb-3">
            This YAML recipe defines the complete data transformation pipeline. 
            You can modify any section to change how the data is processed:
          </p>
          <ul className="space-y-1 text-gov-grey-700">
            <li><strong>source:</strong> Input data location and format</li>
            <li><strong>transforms:</strong> Step-by-step data transformations</li>
            <li><strong>schema:</strong> Output column definitions and types</li>
          </ul>
        </div>
      </div>

      {/* YAML Editor */}
      <div className="card">
        <h2 className="text-xl font-semibold mb-4">Recipe Definition</h2>
        
        <div className="border border-gov-grey-200 rounded-lg overflow-hidden">
          <Editor
            height="600px"
            defaultLanguage="yaml"
            value={yamlContent}
            onChange={handleEditorChange}
            options={{
              minimap: { enabled: false },
              fontSize: 14,
              lineNumbers: 'on',
              roundedSelection: false,
              scrollBeyondLastLine: false,
              automaticLayout: true,
              tabSize: 2,
              insertSpaces: true,
              wordWrap: 'on',
              theme: 'vs-light',
            }}
          />
        </div>
      </div>

      {/* Recipe History */}
      <div className="card">
        <h2 className="text-xl font-semibold mb-4">Recipe History</h2>
        <div className="space-y-3">
          <div className="flex items-center justify-between p-3 bg-gov-grey-50 rounded-lg">
            <div>
              <p className="font-medium text-gov-grey-900">Version {recipe.version}</p>
              <p className="text-sm text-gov-grey-600">
                Created {new Date(recipe.created_at).toLocaleString()}
              </p>
            </div>
            <span className="badge badge-success">Current</span>
          </div>
        </div>
      </div>
    </div>
  )
}