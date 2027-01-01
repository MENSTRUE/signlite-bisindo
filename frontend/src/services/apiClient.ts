import type { HealthInfo, MetadataPayload, Prediction, ReportsPayload, VideoAnalysis } from '../types/api'

export async function fetchHealth(): Promise<HealthInfo | null> {
  const res = await fetch('/api/health')
  return res.ok ? res.json() : null
}

export async function fetchMetadata(): Promise<MetadataPayload | null> {
  const res = await fetch('/api/metadata')
  return res.ok ? res.json() : null
}

export async function fetchReports(): Promise<ReportsPayload | null> {
  const res = await fetch('/api/reports')
  return res.ok ? res.json() : null
}

export async function predictImageFile(file: File, roiCrop: boolean): Promise<Prediction> {
  const fd = new FormData()
  fd.append('file', file)
  const res = await fetch('/api/predict/image?roi_crop=' + String(roiCrop), { method: 'POST', body: fd })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.detail || 'Image inference failed')
  }
  return res.json()
}

export async function predictFrameBase64(imageBase64: string, roiCrop: boolean): Promise<Prediction> {
  const res = await fetch('/api/predict/frame', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ image_base64: imageBase64, roi_crop: roiCrop }),
  })
  if (!res.ok) throw new Error('Frame inference failed')
  return res.json()
}

export async function predictSampleById(sampleId: string): Promise<Prediction> {
  const res = await fetch('/api/predict/sample/' + encodeURIComponent(sampleId))
  if (!res.ok) throw new Error('Sample inference failed')
  return res.json()
}

export async function analyzeVideoFile(file: File, sampleFps: number, confFloor: number): Promise<VideoAnalysis> {
  const fd = new FormData()
  fd.append('file', file)
  const res = await fetch('/api/predict/video?sample_fps=' + sampleFps + '&conf_floor=' + confFloor, {
    method: 'POST',
    body: fd,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.detail || 'Video decoding failed')
  }
  return res.json()
}

export function buildLiveWsUrl(): string {
  const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  return proto + '//' + window.location.host + '/ws/live'
}
