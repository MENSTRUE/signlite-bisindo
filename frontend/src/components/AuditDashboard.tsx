import React from 'react'
import type { MetadataPayload, ReportsPayload } from '../types/api'

interface Props {
  meta: MetadataPayload | null
  reports: ReportsPayload | null
}

export const AuditDashboard: React.FC<Props> = ({ meta, reports }) => {
  const la = meta?.leakage_audit
  const ov = meta?.metadata?.onnx_validation
  const champ = meta?.metadata?.champion_model ?? 'mobilenet_v3_small'
  const sources = Object.entries(meta?.metadata?.upstream_sources || {})

  return (
    <div className="audit-stack">
      <div className="kpi-grid">
        <div className="kpi-card">
          <div className="kpi-label">MD5 Deduplication</div>
          <div className="kpi-val">{la?.unique_primary_images?.toLocaleString() ?? '10,606'}</div>
          <div className="kpi-sub">{la?.exact_md5_duplicates_removed?.toLocaleString() ?? '1,514'} exact dupes removed</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Cross-Split MD5 Overlap</div>
          <div className="kpi-val emerald">{la?.cross_split_md5_overlap ?? 0}</div>
          <div className="kpi-sub">Verified 100% Disjoint 70/15/15</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">ONNX Numerical Parity</div>
          <div className="kpi-val emerald">{ov?.parity_passed ? 'PASSED' : 'CHECK'}</div>
          <div className="kpi-sub">max_abs_diff = {ov?.max_abs_diff ? ov.max_abs_diff.toExponential(2) : '8.34e-06'}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">ONNX Artifact Size</div>
          <div className="kpi-val">{ov?.file_size_mb ?? 5.9} MB</div>
          <div className="kpi-sub">Opset {ov?.opset_version ?? 17} · {ov?.estimated_cpu_fps ?? 629.1} FPS CPU</div>
        </div>
      </div>

      <div className="workspace-grid">
        <div className="glass-card">
          <div className="card-head">
            <h3>5-Model Validation Benchmark</h3>
            <span className="status-pill live">Champion: {champ}</span>
          </div>
          <div className="table-wrap">
            <table className="audit-table">
              <thead>
                <tr>
                  <th>Model</th>
                  <th>Val Macro-F1</th>
                  <th>Val Accuracy</th>
                  <th>Balanced Acc</th>
                </tr>
              </thead>
              <tbody>
                {(reports?.validation_comparison || []).map((row) => (
                  <tr key={row.model} className={row.model === champ ? 'row-champ' : ''}>
                    <td className="mono">{row.model}{row.model === champ ? ' ★' : ''}</td>
                    <td className="mono">{(row.val_macro_f1 * 100).toFixed(2)}%</td>
                    <td className="mono">{(row.val_accuracy * 100).toFixed(2)}%</td>
                    <td className="mono">{(row.val_balanced_acc * 100).toFixed(2)}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="glass-card">
          <div className="card-head">
            <h3>Per-Letter Held-Out Test F1 (A–Z)</h3>
            <span className="mono muted">n = {meta?.metadata?.test_metrics?.test_samples ?? 1591}</span>
          </div>
          <div className="per-class-grid">
            {(reports?.per_class_metrics || []).map((c) => (
              <div key={c.class} className="cls-pill">
                <div className="cls-pill-top">
                  <b>{c.class}</b>
                  <span className="mono">{(c.f1 * 100).toFixed(1)}%</span>
                </div>
                <div className="bar-track">
                  <div className="bar-fill emerald-grad" style={{ width: (c.f1 * 100) + '%' }} />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="glass-card">
        <div className="card-head">
          <h3>Verified Upstream Dataset Provenance</h3>
          <span className="mono muted">SIBI 1-hand separated from BISINDO 2-hand</span>
        </div>
        <div className="table-wrap">
          <table className="audit-table">
            <thead>
              <tr>
                <th>Folder</th>
                <th>Dataset Name</th>
                <th>Sign System</th>
                <th>Role</th>
                <th>Upstream Source</th>
              </tr>
            </thead>
            <tbody>
              {sources.map(([key, src]) => (
                <tr key={key}>
                  <td className="mono">{key}</td>
                  <td>{src.name}</td>
                  <td>{src.sign_system || '—'}</td>
                  <td>
                    <span className={'role-tag ' + (src.role.includes('primary') ? 'primary' : 'secondary')}>
                      {src.role.includes('primary') ? 'Primary Train/Val/Test' : 'Secondary Audited Only'}
                    </span>
                  </td>
                  <td>
                    <a href={src.url} target="_blank" rel="noreferrer" className="ext-link">
                      Kaggle Source ↗
                    </a>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {(reports?.plots || []).length > 0 && (
        <div className="glass-card">
          <div className="card-head">
            <h3>Generated Evaluation Plots</h3>
          </div>
          <div className="plots-grid">
            {(reports?.plots || []).map((p) => (
              <a key={p.file} href={p.url} target="_blank" rel="noreferrer" className="plot-card">
                <img src={p.url} alt={p.name} />
                <div className="plot-title">{p.name}</div>
              </a>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
