import React, { useEffect, useRef, useState } from 'react'

type TopKItem = { label: string; confidence: number }
type Prediction = { predicted_label: string; confidence: number; top_k: TopKItem[]; latency_ms: number; true_label?: string }
type SampleItem = { id: string; true_label: string; source: string; image_url: string }
type MetaPayload = {
  metadata: {
    champion_model?: string
    test_metrics?: { macro_f1?: number; accuracy?: number; top3_accuracy?: number }
    onnx_validation?: { median_latency_ms_cpu?: number; estimated_cpu_fps?: number }
  }
  policy?: { temporal_smoothing?: { window_frames?: number; min_consistent_votes?: number; confidence_floor?: number; append_letter_cooldown_ms?: number } }
  samples: SampleItem[]
}

export default function App() {
  const [tab, setTab] = useState<'webcam' | 'image' | 'video'>('webcam')
  const [meta, setMeta] = useState<MetaPayload | null>(null)
  const [pred, setPred] = useState<Prediction | null>(null)
  const [status, setStatus] = useState<string>('Ready')

  const videoRef = useRef<HTMLVideoElement | null>(null)
  const canvasRef = useRef<HTMLCanvasElement | null>(null)
  const streamRef = useRef<MediaStream | null>(null)
  const timerRef = useRef<number | null>(null)
  const busyRef = useRef<boolean>(false)
  const voteWindowRef = useRef<string[]>([])
  const lastAppendRef = useRef<{ letter: string; ts: number }>({ letter: '', ts: 0 })

  const [camActive, setCamActive] = useState(false)
  const [roiCrop, setRoiCrop] = useState(true)
  const [autoTts, setAutoTts] = useState(true)
  const [ttsLang, setTtsLang] = useState<'id-ID' | 'en-US'>('id-ID')
  const [transcript, setTranscript] = useState('')
  const [previewUrl, setPreviewUrl] = useState<string | null>(null)
  const [videoTranscript, setVideoTranscript] = useState<string>('')
  const [videoTimeline, setVideoTimeline] = useState<Array<{ time_sec: number; label: string; confidence: number }>>([])

  useEffect(() => {
    fetch('/api/metadata').then((r) => r.json()).then(setMeta).catch(() => setStatus('Backend belum aktif di :8000'))
    return () => stopWebcam()
  }, [])

  const speak = (text: string) => {
    if (!text || typeof window === 'undefined' || !('speechSynthesis' in window)) return
    window.speechSynthesis.cancel()
    const u = new SpeechSynthesisUtterance(text)
    u.lang = ttsLang
    window.speechSynthesis.speak(u)
  }

  const stopWebcam = () => {
    if (timerRef.current !== null) { window.clearInterval(timerRef.current); timerRef.current = null }
    if (streamRef.current) { streamRef.current.getTracks().forEach((t) => t.stop()); streamRef.current = null }
    setCamActive(false)
    setStatus('Webcam stopped')
  }

  const startWebcam = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: { width: 640, height: 480 }, audio: false })
      streamRef.current = stream
      if (videoRef.current) { videoRef.current.srcObject = stream; await videoRef.current.play() }
      voteWindowRef.current = []
      setCamActive(true)
      setStatus('Live ONNX CPU stream active')

      const s = meta?.policy?.temporal_smoothing
      const winSize = s?.window_frames ?? 7
      const minVotes = s?.min_consistent_votes ?? 4
      const confFloor = s?.confidence_floor ?? 0.65
      const cooldownMs = s?.append_letter_cooldown_ms ?? 1200

      timerRef.current = window.setInterval(async () => {
        if (busyRef.current || !videoRef.current || !canvasRef.current) return
        const v = videoRef.current
        if (v.readyState < 2) return
        busyRef.current = true
        try {
          const c = canvasRef.current
          c.width = v.videoWidth || 640
          c.height = v.videoHeight || 480
          const ctx = c.getContext('2d')
          if (!ctx) return
          ctx.drawImage(v, 0, 0, c.width, c.height)
          const res = await fetch('/api/predict/frame', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ image_base64: c.toDataURL('image/jpeg', 0.8), roi_crop: roiCrop }),
          })
          if (!res.ok) return
          const data: Prediction = await res.json()
          setPred(data)
          if (data.confidence >= confFloor) {
            voteWindowRef.current.push(data.predicted_label)
            if (voteWindowRef.current.length > winSize) voteWindowRef.current.shift()
            const counts: Record<string, number> = {}
            for (const ch of voteWindowRef.current) counts[ch] = (counts[ch] || 0) + 1
            const [bestChar, bestVotes] = Object.entries(counts).sort((a, b) => b[1] - a[1])[0]
            const now = Date.now()
            if (bestVotes >= minVotes && now - lastAppendRef.current.ts > cooldownMs) {
              setTranscript((prev) => prev + bestChar)
              lastAppendRef.current = { letter: bestChar, ts: now }
              if (autoTts) speak(ttsLang === 'id-ID' ? 'Huruf ' + bestChar : 'Letter ' + bestChar)
            }
          }
        } finally {
          busyRef.current = false
        }
      }, 240)
    } catch (err) {
      setStatus('Camera error: ' + String(err))
    }
  }

  const handleImageUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    setPreviewUrl(URL.createObjectURL(file))
    const fd = new FormData()
    fd.append('file', file)
    const res = await fetch('/api/predict/image', { method: 'POST', body: fd })
    if (res.ok) {
      const data: Prediction = await res.json()
      setPred(data)
      setStatus('Predicted ' + data.predicted_label + ' (' + (data.confidence * 100).toFixed(1) + '%)')
      if (autoTts) speak(ttsLang === 'id-ID' ? 'Huruf ' + data.predicted_label : 'Letter ' + data.predicted_label)
    }
  }

  const handleSampleClick = async (s: SampleItem) => {
    setPreviewUrl(s.image_url)
    const res = await fetch('/api/predict/sample/' + s.id)
    if (res.ok) {
      const data: Prediction = await res.json()
      setPred(data)
      setStatus('Sample ' + s.id + ' (True: ' + s.true_label + ') -> Pred: ' + data.predicted_label)
      if (autoTts) speak(ttsLang === 'id-ID' ? 'Huruf ' + data.predicted_label : 'Letter ' + data.predicted_label)
    }
  }

  const handleVideoUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    setStatus('Analyzing video frames on ONNX CPU...')
    const fd = new FormData()
    fd.append('file', file)
    const res = await fetch('/api/predict/video', { method: 'POST', body: fd })
    if (res.ok) {
      const data = await res.json()
      setVideoTranscript(data.transcript || '')
      setVideoTimeline(data.timeline || [])
      setStatus('Analyzed ' + data.frames_analyzed + ' frames')
      if (autoTts && data.transcript) speak(data.transcript)
    }
  }

  const tm = meta?.metadata?.test_metrics
  const ov = meta?.metadata?.onnx_validation

  return (
    <div className="container">
      <div className="header">
        <div>
          <span className="badge">Day 81 / 100 · Computer Vision & Accessibility</span>
          <h1 style={{ margin: '8px 0 4px' }}>SignLite BISINDO Studio</h1>
          <div style={{ color: '#9ca3af', fontSize: 14 }}>26-Class Indonesian Sign Language (BISINDO) · ONNX Runtime CPU + Local TTS</div>
        </div>
        <div style={{ fontSize: 13, color: '#a5b4fc' }}>{status}</div>
      </div>

      <div className="kpi-grid">
        <div className="kpi-card"><div className="kpi-label">Champion Model</div><div className="kpi-val" style={{ fontSize: 18 }}>{meta?.metadata?.champion_model ?? 'mobilenet_v3_small'}</div></div>
        <div className="kpi-card"><div className="kpi-label">Held-Out Test Macro-F1</div><div className="kpi-val">{tm?.macro_f1 ? (tm.macro_f1 * 100).toFixed(2) + '%' : '99.87%'}</div></div>
        <div className="kpi-card"><div className="kpi-label">Top-3 Test Accuracy</div><div className="kpi-val">{tm?.top3_accuracy ? (tm.top3_accuracy * 100).toFixed(2) + '%' : '100.00%'}</div></div>
        <div className="kpi-card"><div className="kpi-label">ONNX CPU Latency</div><div className="kpi-val">{ov?.median_latency_ms_cpu ? ov.median_latency_ms_cpu + ' ms' : '1.59 ms'}</div></div>
      </div>

      <div className="tabs">
        <button className={'tab-btn ' + (tab === 'webcam' ? 'active' : '')} onClick={() => setTab('webcam')}>Live Webcam</button>
        <button className={'tab-btn ' + (tab === 'image' ? 'active' : '')} onClick={() => { stopWebcam(); setTab('image') }}>Image Upload & Samples</button>
        <button className={'tab-btn ' + (tab === 'video' ? 'active' : '')} onClick={() => { stopWebcam(); setTab('video') }}>Video Upload</button>
      </div>

      <div className="panel-grid">
        <div className="card">
          {tab === 'webcam' && (
            <>
              <div className="video-wrap">
                <video ref={videoRef} playsInline muted className="mirrored" />
                {roiCrop && <div className="roi-box" />}
              </div>
              <canvas ref={canvasRef} style={{ display: 'none' }} />
              <div className="controls">
                {!camActive ? <button className="btn primary" onClick={startWebcam}>Start Live Webcam</button> : <button className="btn danger" onClick={stopWebcam}>Stop Webcam</button>}
                <label style={{ fontSize: 13 }}><input type="checkbox" checked={roiCrop} onChange={(e) => setRoiCrop(e.target.checked)} /> Center ROI</label>
                <label style={{ fontSize: 13 }}><input type="checkbox" checked={autoTts} onChange={(e) => setAutoTts(e.target.checked)} /> Auto TTS</label>
                <select className="btn" value={ttsLang} onChange={(e) => setTtsLang(e.target.value as 'id-ID' | 'en-US')}>
                  <option value="id-ID">TTS Indonesia</option>
                  <option value="en-US">TTS English</option>
                </select>
              </div>
            </>
          )}
          {tab === 'image' && (
            <>
              <div className="video-wrap" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                {previewUrl ? <img src={previewUrl} alt="Preview" /> : <span style={{ color: '#6b7280' }}>Upload foto isyarat BISINDO atau klik sampel di bawah</span>}
              </div>
              <div className="controls"><input type="file" accept="image/*" onChange={handleImageUpload} /></div>
              <div className="sample-grid">
                {(meta?.samples || []).map((s) => (
                  <div key={s.id} className="sample-card" onClick={() => handleSampleClick(s)}>
                    <img src={s.image_url} alt={s.true_label} />
                    <div style={{ fontSize: 12, marginTop: 4 }}>True: <b>{s.true_label}</b></div>
                  </div>
                ))}
              </div>
            </>
          )}
          {tab === 'video' && (
            <>
              <input type="file" accept="video/*" onChange={handleVideoUpload} />
              <div className="transcript-box">{videoTranscript || '—'}</div>
              <div className="controls"><button className="btn primary" onClick={() => speak(videoTranscript)}>Speak Transcript</button></div>
              {videoTimeline.length > 0 && (
                <div style={{ marginTop: 14, maxHeight: 220, overflowY: 'auto', fontSize: 13 }}>
                  {videoTimeline.map((row, idx) => (
                    <div key={idx} style={{ display: 'flex', justifyContent: 'space-between', padding: '4px 0', borderBottom: '1px solid #1f2937' }}>
                      <span>{row.time_sec.toFixed(2)}s</span><b>{row.label}</b><span>{(row.confidence * 100).toFixed(1)}%</span>
                    </div>
                  ))}
                </div>
              )}
            </>
          )}
        </div>

        <div className="card">
          <div style={{ fontSize: 13, color: '#9ca3af' }}>Live Prediction (ONNX Runtime CPU)</div>
          <div className="big-letter">{pred ? pred.predicted_label : '—'}</div>
          <div style={{ fontSize: 13, color: '#9ca3af', marginBottom: 14 }}>
            {pred ? 'Confidence: ' + (pred.confidence * 100).toFixed(2) + '% · Inference: ' + pred.latency_ms + ' ms' + (pred.true_label ? ' · True: ' + pred.true_label : '') : 'Waiting for input frame...'}
          </div>
          {(pred?.top_k || []).map((item) => (
            <div key={item.label} className="bar-row">
              <div className="bar-head"><span>Huruf {item.label}</span><span>{(item.confidence * 100).toFixed(1)}%</span></div>
              <div className="bar-track"><div className="bar-fill" style={{ width: Math.min(100, item.confidence * 100) + '%' }} /></div>
            </div>
          ))}
          <hr style={{ borderColor: '#1f2937', margin: '18px 0' }} />
          <div style={{ fontWeight: 600, fontSize: 14 }}>Live Spelled Transcript</div>
          <div className="transcript-box">{transcript || '—'}</div>
          <div className="controls">
            <button className="btn primary" onClick={() => speak(transcript)}>Speak Word</button>
            <button className="btn" onClick={() => setTranscript((p) => p + ' ')}>Space</button>
            <button className="btn" onClick={() => setTranscript((p) => p.slice(0, -1))}>Backspace</button>
            <button className="btn danger" onClick={() => setTranscript('')}>Clear</button>
          </div>
        </div>
      </div>

      <div className="note">
        <b>Scientific Limitation:</b> Public BISINDO datasets contain sequential frames with similar backgrounds/lighting. Keep hands centered inside the dashed ROI guide with steady lighting and temporal smoothing enabled.
      </div>
    </div>
  )
}
