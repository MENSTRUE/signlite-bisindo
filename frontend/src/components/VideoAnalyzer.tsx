import React, { useState } from 'react'
import { VolumeIcon } from './Icons'
import type { VideoAnalysis } from '../types/api'

interface Props {
  speak: (text: string, force?: boolean) => void
}

export const VideoAnalyzer: React.FC<Props> = ({ speak }) => {
  const [videoUrl, setVideoUrl] = useState<string | null>(null)
  const [sampleFps, setSampleFps] = useState<number>(3.0)
  const [confFloor, setConfFloor] = useState<number>(0.65)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<VideoAnalysis | null>(null)
  const [errorMsg, setErrorMsg] = useState<string | null>(null)

  const analyzeFile = async (file: File) => {
    setVideoUrl(URL.createObjectURL(file))
    setErrorMsg(null)
    setLoading(true)
    try {
      const fd = new FormData()
      fd.append('file', file)
      const url = '/api/predict/video?sample_fps=' + sampleFps + '&conf_floor=' + confFloor
      const res = await fetch(url, { method: 'POST', body: fd })
      if (!res.ok) {
        const body = await res.json().catch(() => ({}))
        setErrorMsg(body.detail || 'Video decoding failed.')
        return
      }
      const data: VideoAnalysis = await res.json()
      setResult(data)
      if (data.transcript) speak(data.transcript)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="workspace-grid">
      <div className="glass-card">
        <div className="card-head">
          <div>
            <h3>Video Batch Sign Decoder</h3>
            <p className="sub">Extract keyframes via OpenCV, run ONNX CPU inference, and smooth into spelled letters</p>
          </div>
          {loading && <span className="status-pill live"><span className="dot" /> ANALYZING...</span>}
        </div>

        <label
          className="dropzone"
          onDragOver={(e) => e.preventDefault()}
          onDrop={(e) => {
            e.preventDefault()
            const f = e.dataTransfer.files?.[0]
            if (f) analyzeFile(f)
          }}
        >
          <input
            type="file"
            accept="video/*"
            style={{ display: 'none' }}
            onChange={(e) => {
              const f = e.target.files?.[0]
              if (f) analyzeFile(f)
            }}
          />
          {videoUrl ? (
            <video src={videoUrl} controls className="dropzone-img" onClick={(e) => e.stopPropagation()} />
          ) : (
            <div className="dropzone-prompt">
              <div className="placeholder-title">Drop Video Clip (.MP4 / .WEBM) or Click to Browse</div>
              <div className="placeholder-sub">Samples up to 150 frames automatically on ONNX Runtime CPU</div>
            </div>
          )}
        </label>

        {errorMsg && <div className="error-banner">{errorMsg}</div>}

        <div className="sliders-row">
          <div className="slider-box">
            <div className="slider-head">
              <span>Sampling Rate</span>
              <span className="mono">{sampleFps.toFixed(1)} FPS</span>
            </div>
            <input type="range" min={1} max={6} step={0.5} value={sampleFps} onChange={(e) => setSampleFps(parseFloat(e.target.value))} />
          </div>
          <div className="slider-box">
            <div className="slider-head">
              <span>Confidence Floor</span>
              <span className="mono">{Math.round(confFloor * 100)}%</span>
            </div>
            <input type="range" min={0.4} max={0.95} step={0.05} value={confFloor} onChange={(e) => setConfFloor(parseFloat(e.target.value))} />
          </div>
        </div>
      </div>

      <div className="glass-card">
        <div className="card-head">
          <h3>Smoothed Transcript & Frame Timeline</h3>
          <span className="mono muted">{result ? result.frames_analyzed + ' frames · ' + result.avg_latency_ms + ' ms avg' : 'No clip yet'}</span>
        </div>

        <div className="transcript-display">{result?.transcript || '—'}</div>
        <div className="toolbar" style={{ marginBottom: 14 }}>
          <button className="btn btn-primary" disabled={!result?.transcript} onClick={() => result?.transcript && speak(result.transcript, true)}>
            <VolumeIcon size={15} /> Speak Transcript
          </button>
        </div>

        <div className="timeline-list">
          {(result?.timeline || []).map((row, idx) => (
            <div key={idx} className="timeline-row">
              <span className="mono muted">{row.time_sec.toFixed(2)}s</span>
              <span className="timeline-badge">{row.label}</span>
              <div className="bar-track" style={{ flex: 1 }}>
                <div className="bar-fill" style={{ width: Math.min(100, row.confidence * 100) + '%' }} />
              </div>
              <span className="mono">{(row.confidence * 100).toFixed(1)}%</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
