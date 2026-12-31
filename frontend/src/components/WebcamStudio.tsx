import React, { useEffect, useRef, useState } from 'react'
import { CopyIcon, DownloadIcon, VolumeIcon } from './Icons'
import type { MetadataPayload, Prediction, SmoothingState } from '../types/api'
import type { SpeechLang } from '../hooks/useSpeech'

interface Props {
  meta: MetadataPayload | null
  ttsEnabled: boolean
  setTtsEnabled: (v: boolean) => void
  ttsLang: SpeechLang
  setTtsLang: (v: SpeechLang) => void
  speak: (text: string, force?: boolean) => void
  speakLetter: (letter: string, force?: boolean) => void
}

const ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('')

export const WebcamStudio: React.FC<Props> = ({
  meta,
  ttsEnabled,
  setTtsEnabled,
  ttsLang,
  setTtsLang,
  speak,
  speakLetter,
}) => {
  const videoRef = useRef<HTMLVideoElement | null>(null)
  const canvasRef = useRef<HTMLCanvasElement | null>(null)
  const streamRef = useRef<MediaStream | null>(null)
  const wsRef = useRef<WebSocket | null>(null)
  const timerRef = useRef<number | null>(null)
  const inFlightRef = useRef<boolean>(false)
  const sentAtRef = useRef<number>(0)

  const [camActive, setCamActive] = useState(false)
  const [transport, setTransport] = useState<'IDLE' | 'WS LIVE' | 'HTTP FALLBACK'>('IDLE')
  const [errorMsg, setErrorMsg] = useState<string | null>(null)

  const [roiCrop, setRoiCrop] = useState(true)
  const [mirrorDisplay, setMirrorDisplay] = useState(true)
  const [confFloor, setConfFloor] = useState<number>(
    meta?.policy?.temporal_smoothing?.confidence_floor ?? 0.65,
  )
  const [cooldownMs, setCooldownMs] = useState<number>(
    meta?.policy?.temporal_smoothing?.append_letter_cooldown_ms ?? 1200,
  )

  const [pred, setPred] = useState<Prediction | null>(null)
  const [smooth, setSmooth] = useState<SmoothingState | null>(null)
  const [rttMs, setRttMs] = useState<number>(0)
  const [liveFps, setLiveFps] = useState<number>(0)
  const [transcript, setTranscript] = useState<string>('')
  const [copied, setCopied] = useState<boolean>(false)

  const confRef = useRef(confFloor)
  const coolRef = useRef(cooldownMs)
  const roiRef = useRef(roiCrop)
  const speakLetterRef = useRef(speakLetter)

  useEffect(() => { confRef.current = confFloor }, [confFloor])
  useEffect(() => { coolRef.current = cooldownMs }, [cooldownMs])
  useEffect(() => { roiRef.current = roiCrop }, [roiCrop])
  useEffect(() => { speakLetterRef.current = speakLetter }, [speakLetter])

  const stopAll = () => {
    if (timerRef.current !== null) {
      window.clearInterval(timerRef.current)
      timerRef.current = null
    }
    if (wsRef.current) {
      wsRef.current.close()
      wsRef.current = null
    }
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((t) => t.stop())
      streamRef.current = null
    }
    inFlightRef.current = false
    setCamActive(false)
    setTransport('IDLE')
    setLiveFps(0)
  }

  useEffect(() => () => stopAll(), [])

  const captureFrameB64 = (): string | null => {
    const v = videoRef.current
    const c = canvasRef.current
    if (!v || !c || v.readyState < 2) return null
    c.width = v.videoWidth || 640
    c.height = v.videoHeight || 480
    const ctx = c.getContext('2d')
    if (!ctx) return null
    ctx.drawImage(v, 0, 0, c.width, c.height)
    return c.toDataURL('image/jpeg', 0.78)
  }

  const startWebcam = async () => {
    setErrorMsg(null)
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { width: { ideal: 640 }, height: { ideal: 480 }, facingMode: 'user' },
        audio: false,
      })
      streamRef.current = stream
      if (videoRef.current) {
        videoRef.current.srcObject = stream
        await videoRef.current.play()
      }
      setCamActive(true)

      const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
      const wsUrl = proto + '//' + window.location.host + '/ws/live'
      let wsReady = false
      const ws = new WebSocket(wsUrl)
      wsRef.current = ws

      ws.onopen = () => {
        wsReady = true
        setTransport('WS LIVE')
      }
      ws.onmessage = (ev) => {
        inFlightRef.current = false
        const rtt = Math.max(1, Math.round(performance.now() - sentAtRef.current))
        setRttMs(rtt)
        setLiveFps(Math.min(30, Math.round((1000 / Math.max(rtt, 120)) * 10) / 10))
        try {
          const msg = JSON.parse(ev.data)
          if (msg.type === 'prediction') {
            setPred(msg.prediction)
            setSmooth(msg.smoothing)
            if (msg.smoothing?.locked_letter) {
              const ch = msg.smoothing.locked_letter as string
              setTranscript((prev) => prev + ch)
              speakLetterRef.current(ch)
            }
          }
        } catch {
          // ignore malformed frames
        }
      }
      ws.onerror = () => {
        wsReady = false
        setTransport('HTTP FALLBACK')
      }
      ws.onclose = () => {
        wsReady = false
      }

      timerRef.current = window.setInterval(async () => {
        if (inFlightRef.current) return
        const b64 = captureFrameB64()
        if (!b64) return
        inFlightRef.current = true
        sentAtRef.current = performance.now()

        if (wsReady && ws.readyState === WebSocket.OPEN) {
          ws.send(
            JSON.stringify({
              image_base64: b64,
              roi_crop: roiRef.current,
              conf_floor: confRef.current,
              cooldown_ms: coolRef.current,
            }),
          )
        } else {
          setTransport('HTTP FALLBACK')
          try {
            const res = await fetch('/api/predict/frame', {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ image_base64: b64, roi_crop: roiRef.current }),
            })
            if (res.ok) {
              const data: Prediction = await res.json()
              setPred(data)
              setRttMs(Math.round(performance.now() - sentAtRef.current))
            }
          } finally {
            inFlightRef.current = false
          }
        }
      }, 150)
    } catch (err) {
      setErrorMsg('Camera access failed: ' + String(err))
      stopAll()
    }
  }

  const handleCopy = async () => {
    if (!transcript) return
    await navigator.clipboard.writeText(transcript)
    setCopied(true)
    window.setTimeout(() => setCopied(false), 1500)
  }

  const handleDownload = () => {
    if (!transcript) return
    const blob = new Blob([transcript], { type: 'text/plain;charset=utf-8' })
    const a = document.createElement('a')
    a.href = URL.createObjectURL(blob)
    a.download = 'signlite_bisindo_transcript.txt'
    a.click()
  }

  return (
    <div className="workspace-grid">
      <div className="glass-card">
        <div className="card-head">
          <div>
            <h3>Live Webcam Inference Viewport</h3>
            <p className="sub">Real-time WebSocket ONNX CPU stream · Display mirrored only, raw chirality preserved</p>
          </div>
          <span className={'status-pill ' + (camActive ? 'live' : 'idle')}>
            <span className="dot" />
            {transport === 'IDLE' ? 'STANDBY' : transport + ' · ' + rttMs + ' ms · ' + liveFps + ' FPS'}
          </span>
        </div>

        <div className="viewport-frame">
          <video ref={videoRef} playsInline muted className={mirrorDisplay ? 'mirrored' : ''} />
          {!camActive && (
            <div className="viewport-placeholder">
              <div className="placeholder-title">Camera Standby</div>
              <div className="placeholder-sub">Click "Start Live Camera" and keep both hands inside the emerald ROI frame.</div>
            </div>
          )}
          {roiCrop && (
            <div className="roi-overlay">
              <span className="corner tl" />
              <span className="corner tr" />
              <span className="corner bl" />
              <span className="corner br" />
              <span className="roi-tag">BISINDO ROI GUIDE (76%)</span>
            </div>
          )}
          {camActive && pred && (
            <div className="hud-chip">
              <span className="hud-letter">{pred.predicted_label}</span>
              <div>
                <div className="hud-conf">{(pred.confidence * 100).toFixed(1)}%</div>
                <div className="hud-ms">{pred.latency_ms} ms CPU</div>
              </div>
            </div>
          )}
        </div>
        <canvas ref={canvasRef} style={{ display: 'none' }} />

        {errorMsg && <div className="error-banner">{errorMsg}</div>}

        <div className="toolbar">
          {!camActive ? (
            <button className="btn btn-primary" onClick={startWebcam}>Start Live Camera</button>
          ) : (
            <button className="btn btn-danger" onClick={stopAll}>Stop Camera</button>
          )}
          <label className="check-pill">
            <input type="checkbox" checked={roiCrop} onChange={(e) => setRoiCrop(e.target.checked)} />
            Center ROI Crop
          </label>
          <label className="check-pill">
            <input type="checkbox" checked={mirrorDisplay} onChange={(e) => setMirrorDisplay(e.target.checked)} />
            Mirror Preview
          </label>
          <label className="check-pill">
            <input type="checkbox" checked={ttsEnabled} onChange={(e) => setTtsEnabled(e.target.checked)} />
            Auto TTS
          </label>
          <select className="select-input" value={ttsLang} onChange={(e) => setTtsLang(e.target.value as SpeechLang)}>
            <option value="id-ID">TTS Bahasa Indonesia</option>
            <option value="en-US">TTS English</option>
          </select>
        </div>

        <div className="sliders-row">
          <div className="slider-box">
            <div className="slider-head">
              <span>Confidence Floor</span>
              <span className="mono">{Math.round(confFloor * 100)}%</span>
            </div>
            <input type="range" min={0.4} max={0.95} step={0.05} value={confFloor} onChange={(e) => setConfFloor(parseFloat(e.target.value))} />
          </div>
          <div className="slider-box">
            <div className="slider-head">
              <span>Letter Lock Cooldown</span>
              <span className="mono">{cooldownMs} ms</span>
            </div>
            <input type="range" min={500} max={2500} step={100} value={cooldownMs} onChange={(e) => setCooldownMs(parseInt(e.target.value, 10))} />
          </div>
        </div>

        <div className="alphabet-section">
          <div className="section-mini-title">26-Class BISINDO Live Activation Matrix</div>
          <div className="alphabet-grid">
            {ALPHABET.map((ch) => {
              const active = pred?.predicted_label === ch
              return (
                <div key={ch} className={'alpha-tile ' + (active ? 'active' : '')}>
                  {ch}
                </div>
              )
            })}
          </div>
        </div>
      </div>

      <div className="side-stack">
        <div className="glass-card">
          <div className="card-head">
            <h3>Inference Telemetry</h3>
            <span className="mono muted">{pred ? pred.latency_ms + ' ms ONNX' : 'Idle'}</span>
          </div>

          <div className="hero-pred">
            <div className="hero-char">{pred ? pred.predicted_label : '—'}</div>
            <div className="hero-meta">
              <div className="metric-pair">
                <span>Confidence</span>
                <b className="emerald">{pred ? (pred.confidence * 100).toFixed(2) + '%' : '—'}</b>
              </div>
              <div className="metric-pair">
                <span>Top-1/2 Margin</span>
                <b className="mono">{pred ? (pred.margin * 100).toFixed(1) + '%' : '—'}</b>
              </div>
              <div className="metric-pair">
                <span>Uncertainty (H)</span>
                <b className="mono">{pred ? pred.entropy.toFixed(3) : '—'}</b>
              </div>
            </div>
          </div>

          <div className="stability-wrap">
            <div className="bar-head">
              <span>Temporal Stability Lock {smooth?.stable_label ? '(' + smooth.stable_label + ')' : ''}</span>
              <span className="mono">{smooth ? smooth.votes + ' / ' + smooth.required_votes + ' votes' : '0 / 4 votes'}</span>
            </div>
            <div className="bar-track tall">
              <div className="bar-fill emerald-grad" style={{ width: ((smooth?.stability_ratio ?? 0) * 100) + '%' }} />
            </div>
          </div>

          <div className="section-mini-title" style={{ marginTop: 16 }}>Top-5 Class Probabilities</div>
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

        <div className="glass-card">
          <div className="card-head">
            <h3>Spelled Transcript & TTS</h3>
            <span className="mono muted">{transcript.length} chars</span>
          </div>
          <div className="transcript-display">{transcript || 'Hold a BISINDO letter steady to append...'}</div>
          <div className="toolbar">
            <button className="btn btn-primary" onClick={() => speak(transcript, true)}>
              <VolumeIcon size={15} /> Speak
            </button>
            <button className="btn" onClick={() => setTranscript((p) => p + ' ')}>Space</button>
            <button className="btn" onClick={() => setTranscript((p) => p.slice(0, -1))}>Backspace</button>
            <button className="btn" onClick={handleCopy}><CopyIcon size={14} /> {copied ? 'Copied' : 'Copy'}</button>
            <button className="btn" onClick={handleDownload}><DownloadIcon size={14} /> .TXT</button>
            <button className="btn btn-danger" onClick={() => setTranscript('')}>Clear</button>
          </div>
        </div>
      </div>
    </div>
  )
}
