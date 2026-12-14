import type { Experiment, Model, Dataset } from '@/types'

export interface ExportData {
  version: string
  exportDate: string
  experiments: Experiment[]
  models?: Model[]
  // File paths are stripped on export.
  datasets?: Array<Omit<Dataset, 'filepath'> & { filepath?: string }>
}

export function exportToJSON(data: ExportData): void {
  const jsonString = JSON.stringify(data, null, 2)
  const blob = new Blob([jsonString], { type: 'application/json' })
  const url = window.URL.createObjectURL(blob)

  const link = document.createElement('a')
  link.href = url
  link.download = `autoxgb-export-${new Date().toISOString().split('T')[0]}.json`
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  window.URL.revokeObjectURL(url)
}

export function exportToCSV(data: any[], filename: string): void {
  if (!data.length) return

  const headers = Object.keys(data[0])
  const csvRows = [
    headers.join(','),
    ...data.map((row) =>
      headers
        .map((header) => {
          const value = row[header]
          // Handle nested objects/arrays
          if (typeof value === 'object') {
            return `"${JSON.stringify(value).replace(/"/g, '""')}"`
          }
          // Escape quotes in strings
          if (typeof value === 'string' && value.includes(',')) {
            return `"${value.replace(/"/g, '""')}"`
          }
          return value
        })
        .join(',')
    ),
  ]

  const csvString = csvRows.join('\n')
  const blob = new Blob([csvString], { type: 'text/csv' })
  const url = window.URL.createObjectURL(blob)

  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  window.URL.revokeObjectURL(url)
}

export async function importFromJSON(file: File): Promise<ExportData> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()

    reader.onload = (event) => {
      try {
        const data = JSON.parse(event.target?.result as string)

        // Validate required fields
        if (!data.version || !data.exportDate || !data.experiments) {
          throw new Error('Invalid export file format')
        }

        resolve(data)
      } catch (error) {
        reject(new Error('Failed to parse JSON file'))
      }
    }

    reader.onerror = () => {
      reject(new Error('Failed to read file'))
    }

    reader.readAsText(file)
  })
}

export function generateExperimentReport(experiment: Experiment): string {
  const sections = []

  // Header
  sections.push(`# Experiment Report: ${experiment.name}`)
  sections.push(`\nGenerated: ${new Date().toLocaleString()}`)
  sections.push('\n---\n')

  // Overview
  sections.push('## Overview')
  sections.push(`- **Task**: ${experiment.task}`)
  sections.push(`- **Target Column**: ${experiment.targetColumn}`)
  sections.push(`- **Status**: ${experiment.status}`)
  sections.push(`- **Trials**: ${experiment.nTrials}`)
  sections.push(`- **Test Size**: ${(experiment.testSize * 100).toFixed(0)}%`)

  if (experiment.duration) {
    const minutes = Math.floor(experiment.duration / 60)
    const seconds = experiment.duration % 60
    sections.push(`- **Duration**: ${minutes}m ${seconds}s`)
  }

  // Metrics
  if (experiment.metrics) {
    sections.push('\n## Metrics')
    const metrics = typeof experiment.metrics === 'string'
      ? JSON.parse(experiment.metrics)
      : experiment.metrics

    Object.entries(metrics).forEach(([key, value]) => {
      sections.push(`- **${key}**: ${typeof value === 'number' ? value.toFixed(4) : value}`)
    })
  }

  // Feature Importance
  if (experiment.featureImportance) {
    sections.push('\n## Feature Importance (Top 10)')
    const features = typeof experiment.featureImportance === 'string'
      ? JSON.parse(experiment.featureImportance)
      : experiment.featureImportance

    features.slice(0, 10).forEach((f: any, idx: number) => {
      sections.push(`${idx + 1}. **${f.feature}**: ${f.importance.toFixed(4)}`)
    })
  }

  // Best Parameters
  if (experiment.bestParams) {
    sections.push('\n## Best Hyperparameters')
    const params = typeof experiment.bestParams === 'string'
      ? JSON.parse(experiment.bestParams)
      : experiment.bestParams

    Object.entries(params).forEach(([key, value]) => {
      sections.push(`- **${key}**: ${value}`)
    })
  }

  return sections.join('\n')
}

export function downloadReport(content: string, filename: string): void {
  const blob = new Blob([content], { type: 'text/markdown' })
  const url = window.URL.createObjectURL(blob)

  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  window.URL.revokeObjectURL(url)
}
