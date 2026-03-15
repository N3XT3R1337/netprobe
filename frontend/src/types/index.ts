export interface Host {
  id: string
  ip: string
  hostname: string
  status: 'up' | 'down' | 'unknown'
  os: string
  mac_address: string
  vendor: string
  ports: Port[]
  services: ServiceFingerprint[]
  notes: string
  first_seen: string
  last_seen: string
  tags: string[]
}

export interface Port {
  number: number
  protocol: 'tcp' | 'udp'
  state: 'open' | 'closed' | 'filtered'
  service: string
  version: string
  banner: string
}

export interface ServiceFingerprint {
  port: number
  name: string
  product: string
  version: string
  extra_info: string
  detected_at: string
}

export interface ProbeResult {
  id: string
  host_id: string
  type: 'ping' | 'http' | 'tcp' | 'dns'
  target: string
  status: 'success' | 'failure' | 'timeout'
  latency_ms: number
  timestamp: string
  details: ProbeDetails
}

export interface ProbeDetails {
  status_code?: number
  headers?: Record<string, string>
  dns_lookup_ms?: number
  tcp_connect_ms?: number
  tls_handshake_ms?: number
  ttfb_ms?: number
  body_size?: number
  ssl_info?: SSLInfo
  dns_records?: DNSRecord[]
  error?: string
}

export interface SSLInfo {
  protocol: string
  cipher: string
  valid: boolean
  expires: string
}

export interface DNSRecord {
  type: string
  value: string
  ttl: number
}

export interface LatencyRecord {
  id: string
  host_id: string
  timestamp: string
  min_ms: number
  max_ms: number
  avg_ms: number
  jitter_ms: number
  packet_loss: number
  samples: number
}

export interface TracerouteResult {
  id: string
  target: string
  timestamp: string
  hops: TracerouteHop[]
  total_hops: number
  completed: boolean
}

export interface TracerouteHop {
  hop: number
  ip: string
  hostname: string
  rtt1_ms: number | null
  rtt2_ms: number | null
  rtt3_ms: number | null
  loss: boolean
}

export interface Alert {
  id: string
  rule_id: string
  rule_name: string
  host_id: string
  host_ip: string
  severity: 'info' | 'warning' | 'critical'
  status: 'firing' | 'acknowledged' | 'resolved'
  message: string
  metric_value: number
  threshold: number
  fired_at: string
  acknowledged_at: string | null
  resolved_at: string | null
  acknowledged_by: string | null
}

export interface AlertRule {
  id: string
  name: string
  description: string
  metric: string
  condition: 'gt' | 'lt' | 'eq' | 'gte' | 'lte'
  threshold: number
  duration_seconds: number
  severity: 'info' | 'warning' | 'critical'
  enabled: boolean
  notification_channels: string[]
  escalation_minutes: number
  created_at: string
  updated_at: string
}

export interface SSLCertificate {
  id: string
  hostname: string
  port: number
  issuer: string
  subject: string
  serial_number: string
  not_before: string
  not_after: string
  days_remaining: number
  chain_valid: boolean
  chain_errors: string[]
  fingerprint_sha256: string
  san_names: string[]
  protocol: string
  cipher: string
  key_size: number
  last_checked: string
}

export interface TopologyNode {
  id: string
  host_id: string
  label: string
  type: 'router' | 'switch' | 'server' | 'endpoint' | 'unknown'
  ip: string
  status: 'up' | 'down' | 'unknown'
  x?: number
  y?: number
}

export interface TopologyLink {
  id: string
  source: string
  target: string
  type: 'physical' | 'logical' | 'vpn'
  latency_ms: number
  bandwidth: string
}

export interface TopologyData {
  nodes: TopologyNode[]
  links: TopologyLink[]
}

export interface DashboardSummary {
  total_hosts: number
  hosts_up: number
  hosts_down: number
  active_alerts: number
  critical_alerts: number
  avg_latency_ms: number
  uptime_percent: number
  total_probes_today: number
}

export interface HealthEntry {
  host_id: string
  ip: string
  hostname: string
  status: 'up' | 'down' | 'warning'
  latency_ms: number
}

export interface RecentEvent {
  id: string
  type: 'host_up' | 'host_down' | 'alert_fired' | 'alert_resolved' | 'probe_failed' | 'ssl_expiring'
  message: string
  timestamp: string
  severity: 'info' | 'warning' | 'critical'
}

export interface TopIssue {
  id: string
  host_ip: string
  hostname: string
  issue: string
  severity: 'warning' | 'critical'
  since: string
}

export interface UptimeEntry {
  host_id: string
  hostname: string
  uptime_percent: number
}

export interface MetricPoint {
  timestamp: string
  value: number
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

export interface ProbeRequest {
  type: 'ping' | 'http' | 'tcp' | 'dns'
  target: string
  port?: number
  timeout_ms?: number
  count?: number
  method?: string
  path?: string
}

export interface AlertStats {
  total: number
  firing: number
  acknowledged: number
  resolved_today: number
  by_severity: Record<string, number>
}

export interface SSLStats {
  total: number
  valid: number
  expiring_soon: number
  expired: number
  avg_days_remaining: number
}

export interface TopologyStats {
  total_nodes: number
  total_links: number
  by_type: Record<string, number>
}

export interface LatencyPercentiles {
  p50: number
  p75: number
  p90: number
  p95: number
  p99: number
}

export interface LatencyAnomaly {
  id: string
  host_id: string
  timestamp: string
  value_ms: number
  expected_min: number
  expected_max: number
  deviation: number
}

export interface Incident {
  id: string
  title: string
  status: 'active' | 'resolved'
  alerts: Alert[]
  started_at: string
  resolved_at: string | null
}

export interface HostStats {
  total: number
  up: number
  down: number
  unknown: number
  by_os: Record<string, number>
}

export interface ProbeStats {
  total: number
  success: number
  failure: number
  timeout: number
  avg_latency_ms: number
}

export interface LatencyStats {
  host_id: string
  min_ms: number
  max_ms: number
  avg_ms: number
  jitter_ms: number
  packet_loss: number
  period: string
}
