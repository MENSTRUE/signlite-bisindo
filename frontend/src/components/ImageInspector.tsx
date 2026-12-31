import React, { useState } from 'react'
import { VolumeIcon } from './Icons'
import type { Prediction, SampleItem } from '../types/api'

interface Props {
  samples: SampleItem[]
  speakLetter: (letter: string, force?: boolean) => void
}

export const ImageInspector: React.FC<Props> = ({ samples, speakLetter }) => {
  const [previewUrl, setPreviewUrl] = useState<string | null>(null)
  const [pred, setPred] = useState<Prediction | null>(null)
  const [loading, setLoading] = useState(false)
  const [roiCrop, setRoiCrop] = useState(false)
  const [activeSampleId, setActiveSampleId] = useState<string | null>(null)

  const runImageFile = async (file: File) => {
    setPreviewUrl(URL.createObjectURL(file))
    setActiveSampleId(null)
    setLoading(true)
    try {
      const fd = new FormData()
      fd.append('file', file)
      const res = await fetch('/api/predict/image?roi_crop=' + String(roiCrop), { method: 'POST', body: fd })
      if (res.ok) {
        const data: Prediction = await res.json()
        setPred(data)
        speakLetter(data.predicted_label)
      }
    } finally {
      setLoading(false)
    }
  }

  const runSample = async (s: SampleItem) => {
    setPreviewUrl(s.image_url)
    setActiveSampleId(s.id)
    setLoading(true)
    try {
      const res = await fetch('/api/predict/sample/' + s.id)
      if (res.ok) {
        const data: Prediction = await res.json()
        setPred(data)
        speakLetter(data.predicted_label)
      }
    } finally {
      setLoading(false)
    }
  }

  const isMatch = pred?.true_label ? pred.true_label === pred.predicted_label : null

  return (
    <div className="workspace-grid">
      <div className="glass-card">
        <div className="card-head">
          <div>
            <h3>Image Upload & Held-Out Test Gallery</h3>
            <p className="sub">Drop any BISINDO hand sign photo or verify zero-leakage held-out test samples</p>
          </div>
          <label className="check-pill">
            <input type="checkbox" checked={roiCrop} onChange={(e) => setRoiCrop(e.target.checked)} />
            Center ROI Crop
          </label>
        </div>

        <label
          className="dropzone"
          onDragOver={(e) => e.preventDefault()}
          onDrop={(e) => {
            e.preventDefault()
            const f = e.dataTransfer.files?.[0]
            if (f) runImageFile(f)
          }}
        >
          <input
            type="file"
            accept="image/*"
            style={{ display: 'none' }}
            onChange={(e) => {
              const f = e.target.files?.[0]
              if (f) runImageFile(f)
            }}
          />
          {previewUrl ? (
            <img src={previewUrl} alt="Uploaded sign" className="dropzone-img" />
          ) : (
            <div className="dropzone-prompt">
              <div className="placeholder-title">Drop BISINDO Image Here or Click to Browse</div>
              <div className="placeholder-sub">Supports JPG, PNG, WEBP · Instant ONNX Runtime CPU inference</div>
            </div>
          )}
        </label>

        <div className="section-mini-title" style={{ marginTop: 18 }}>
          Held-Out Test Set Samples (1-Click Verification)
        </div>
        <div className="sample-gallery">
          {samples.map((s) => (
            <button
              key={s.id}
              type="button"
              className={'sample-tile ' + (activeSampleId === s.id ? 'selected' : '')}
              onClick={() => runSample(s)}
            >
              <img src={s.image_url} alt={'Sign ' + s.true_label} />
              <div className="sample-caption">
                <span>{s.id}</span>
                <b>{s.true_label}</b>
              </div>
            </button>
          ))}
        </div>
      </div>

      <div className="glass-card">
        <div className="card-head">
          <h3>Classification Result</h3>
          {isMatch !== null && (
            <span className={'status-pill ' + (isMatch ? 'live' : 'warn')}>
              {isMatch ? 'EXACT MATCH' : 'MISMATCH'}
            </span>
          )}
        </div>

        <div className="hero-pred">
          <div className="hero-char">{loading ? '...' : pred ? pred.predicted_label : '—'}</div>
          <div className="hero-meta">
            <div className="metric-pair">
              <span>Confidence</span>
              <b className="emerald">{pred ? (pred.confidence * 100).toFixed(2) + '%' : '—'}</b>
            </div>
            <div className="metric-pair">
              <span>Ground Truth</span>
              <b className="mono">{pred?.true_label ?? 'Custom Upload'}</b>
            </div>
            <div className="metric-pair">
              <span>CPU Latency</span>
              <b className="mono">{pred ? pred.latency_ms + ' ms' : '—'}</b>
            </div>
          </div>
        </div>

        {pred && (
          <div className="toolbar" style={{ marginBottom: 14 }}>
            <button className="btn btn-primary" onClick={() => speakLetter(pred.predicted_label, true)}>
              <VolumeIcon size={15} /> Speak Letter {pred.predicted_label}
            </button>
          </div>
        )}

        <div className="section-mini-title">Top-5 Confidence Distribution</div>
        {(pred?.top_k || []).map((item, idx) => (
          <div key={item.label} className="bar-row">
            <div className="bar-head">
              <span>{idx === 0 ? '★ ' : ''}Huruf {item.label}</span>
              <span className="mono">{(item.confidence * 100).toFixed(2)}%</span>
            </div>
            <div className="bar-track">
              <div className="bar-fill" style={{ width: Math.min(100, item.confidence * 100) + '%' }} />
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
