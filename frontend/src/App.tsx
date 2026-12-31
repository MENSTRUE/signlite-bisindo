import React, { useEffect, useState } from 'react'
import { AuditDashboard } from './components/AuditDashboard'
import { CameraIcon, FilmIcon, ImageIcon, ShieldCheckIcon } from './components/Icons'
import { ImageInspector } from './components/ImageInspector'
import { VideoAnalyzer } from './components/VideoAnalyzer'
import { WebcamStudio } from './components/WebcamStudio'
import { useSpeech } from './hooks/useSpeech'
import type { HealthInfo, MetadataPayload, ReportsPayload } from './types/api'

type TabKey = 'webcam' | 'image' | 'video' | 'audit'

export default function App() {
  const [tab, setTab] = useState<TabKey>('webcam')
  const [health, setHealth] = useState<HealthInfo | null>(null)
  const [meta, setMeta] = useState<MetadataPayload | null>(null)
  const [reports, setReports] = useState<ReportsPayload | null>(null)
  const speech = useSpeech()

  useEffect(() => {
    fetch('/api/health').then((r) => (r.ok ? r.json() : null)).then(setHealth).catch(() => setHealth(null))
    fetch('/api/metadata').then((r) => (r.ok ? r.json() : null)).then(setMeta).catch(() => setMeta(null))
    fetch('/api/reports').then((r) => (r.ok ? r.json() : null)).then(setReports).catch(() => setReports(null))
  }, [])

  const tm = meta?.metadata?.test_metrics
  const ov = meta?.metadata?.onnx_validation

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="topbar-inner">
          <div className="brand">
            <div className="brand-mark">SL</div>
            <div>
              <div className="brand-title">SignLite BISINDO Studio</div>
              <div className="brand-sub">Day 81 / 100 · Indonesian Sign Language (26-Class) · ONNX Runtime CPU</div>
            </div>
          </div>

          <div className="topbar-right">
            <span className={'status-pill ' + (health?.status === 'ok' ? 'live' : 'warn')}>
              <span className="dot" />
              {health?.status === 'ok'
                ? 'API ONLINE · ' + health.model + ' · ' + health.warmup_latency_ms + ' ms'
                : 'API OFFLINE (:8000)'}
            </span>
          </div>
        </div>
      </header>

      <main className="main-container">
        <section className="kpi-grid">
          <div className="kpi-card">
            <div className="kpi-label">Champion Architecture</div>
            <div className="kpi-val" style={{ fontSize: 19 }}>{meta?.metadata?.champion_model ?? 'mobilenet_v3_small'}</div>
            <div className="kpi-sub">PyTorch &rarr; ONNX Opset {ov?.opset_version ?? 17}</div>
          </div>
          <div className="kpi-card">
            <div className="kpi-label">Held-Out Test Macro-F1</div>
            <div className="kpi-val emerald">{tm?.macro_f1 ? (tm.macro_f1 * 100).toFixed(2) + '%' : '99.87%'}</div>
            <div className="kpi-sub">95% CI {tm?.macro_f1_ci95_low ? (tm.macro_f1_ci95_low * 100).toFixed(2) + '% – 100%' : '99.66% – 100%'}</div>
          </div>
          <div className="kpi-card">
            <div className="kpi-label">Top-3 Test Accuracy</div>
            <div className="kpi-val emerald">{tm?.top3_accuracy ? (tm.top3_accuracy * 100).toFixed(2) + '%' : '100.00%'}</div>
            <div className="kpi-sub">{tm?.test_samples?.toLocaleString() ?? '1,591'} unseen images</div>
          </div>
          <div className="kpi-card">
            <div className="kpi-label">ONNX CPU Inference</div>
            <div className="kpi-val">{ov?.median_latency_ms_cpu ?? 1.59} ms</div>
            <div className="kpi-sub">~{ov?.estimated_cpu_fps ?? 629.1} FPS · {ov?.file_size_mb ?? 5.9} MB</div>
          </div>
        </section>

        <nav className="tab-nav">
          <button className={'nav-tab ' + (tab === 'webcam' ? 'active' : '')} onClick={() => setTab('webcam')}>
            <CameraIcon size={16} /> Live Webcam
          </button>
          <button className={'nav-tab ' + (tab === 'image' ? 'active' : '')} onClick={() => setTab('image')}>
            <ImageIcon size={16} /> Image & Held-Out Samples
          </button>
          <button className={'nav-tab ' + (tab === 'video' ? 'active' : '')} onClick={() => setTab('video')}>
            <FilmIcon size={16} /> Video Decoder
          </button>
          <button className={'nav-tab ' + (tab === 'audit' ? 'active' : '')} onClick={() => setTab('audit')}>
            <ShieldCheckIcon size={16} /> Model & Data Audit
          </button>
        </nav>

        {tab === 'webcam' && (
          <WebcamStudio
            meta={meta}
            ttsEnabled={speech.enabled}
            setTtsEnabled={speech.setEnabled}
            ttsLang={speech.lang}
            setTtsLang={speech.setLang}
            speak={speech.speak}
            speakLetter={speech.speakLetter}
          />
        )}
        {tab === 'image' && <ImageInspector samples={meta?.samples || []} speakLetter={speech.speakLetter} />}
        {tab === 'video' && <VideoAnalyzer speak={speech.speak} />}
        {tab === 'audit' && <AuditDashboard meta={meta} reports={reports} />}

        <footer className="disclaimer-box">
          <b>Scientific Transparency & Generalization Note:</b> Primary BISINDO datasets contain sequential frames captured under consistent lighting and backgrounds. Although 1,514 exact MD5 duplicates were removed (0 cross-split overlap) and 4,195 one-hand SIBI images were strictly excluded, live webcam performance across new rooms works best with hands centered in the ROI frame and temporal majority smoothing enabled.
        </footer>
      </main>
    </div>
  )
}
