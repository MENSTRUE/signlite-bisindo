export interface TopKItem {
  label: string
  confidence: number
}

export interface Prediction {
  predicted_label: string
  confidence: number
  margin: number
  entropy: number
  top_k: TopKItem[]
  latency_ms: number
  true_label?: string | null
  sample_id?: string | null
}

export interface SmoothingState {
  stable_label: string | null
  votes: number
  required_votes: number
  window_size: number
  stability_ratio: number
  locked_letter: string | null
  cooldown_remaining_ms: number
}

export interface HealthInfo {
  status: string
  model: string
  num_classes: number
  provider: string
  warmup_latency_ms: number
  uptime_seconds: number
}

export interface SampleItem {
  id: string
  true_label: string
  source: string
  image_file: string
  image_url: string
}

export interface UpstreamSource {
  name: string
  role: string
  url: string
  sign_system?: string
}

export interface MetadataPayload {
  metadata: {
    project?: string
    day?: number
    champion_model?: string
    num_classes?: number
    classes?: string[]
    test_metrics?: {
      macro_f1?: number
      macro_f1_ci95_low?: number
      macro_f1_ci95_high?: number
      accuracy?: number
      balanced_accuracy?: number
      top3_accuracy?: number
      test_samples?: number
    }
    onnx_validation?: {
      file_size_mb?: number
      max_abs_diff?: number
      parity_passed?: boolean
      median_latency_ms_cpu?: number
      p95_latency_ms_cpu?: number
      estimated_cpu_fps?: number
      opset_version?: number
    }
    upstream_sources?: Record<string, UpstreamSource>
  }
  policy: {
    temporal_smoothing?: {
      window_frames?: number
      min_consistent_votes?: number
      confidence_floor?: number
      append_letter_cooldown_ms?: number
    }
  }
  samples: SampleItem[]
  leakage_audit: {
    raw_valid_primary_images?: number
    exact_md5_duplicates_removed?: number
    unique_primary_images?: number
    cross_split_md5_overlap?: number
    verified_disjoint?: boolean
    splits?: { train: number; val: number; test: number }
  }
}

export interface ReportsPayload {
  leakage_audit: Record<string, unknown>
  dataset_audit: Record<string, unknown>
  auxiliary_sources: Record<
    string,
    { name: string; url: string; bucket: string; total_image_files: number; labeled_az_images: number; num_classes_found: number }
  >
  validation_comparison: Array<{
    model: string
    val_macro_f1: number
    val_accuracy: number
    val_balanced_acc: number
  }>
  per_class_metrics: Array<{
    class: string
    precision: number
    recall: number
    f1: number
    support: number
  }>
  plots: Array<{ name: string; file: string; url: string }>
}

export interface VideoAnalysis {
  frames_analyzed: number
  duration_sec: number
  avg_latency_ms: number
  transcript: string
  timeline: Array<{
    time_sec: number
    label: string
    confidence: number
    latency_ms: number
  }>
}
