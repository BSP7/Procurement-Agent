class SREMetrics:
    def __init__(self):
        self.api_latency_ms = 120.5
        self.workflow_orchestration_overhead_ms = 35.2
        self.queue_depth = 12
        self.token_usage_rate = 4500  # tokens/min
        self.sse_active_connections = 145
        self.db_latency_ms = 12.4


class MonitoringService:
    def __init__(self):
        self.metrics = SREMetrics()

    def get_prometheus_metrics(self) -> str:
        return f"""
# HELP api_latency_ms Average API latency in milliseconds
# TYPE api_latency_ms gauge
api_latency_ms {self.metrics.api_latency_ms}

# HELP orchestration_overhead_ms Overhead of LangGraph edge transitions
# TYPE orchestration_overhead_ms gauge
orchestration_overhead_ms {self.metrics.workflow_orchestration_overhead_ms}

# HELP queue_depth Active workflows pending agent assignment
# TYPE queue_depth gauge
queue_depth {self.metrics.queue_depth}
"""


class AlertManager:
    @staticmethod
    def check_thresholds(metrics: SREMetrics):
        alerts = []
        if metrics.api_latency_ms > 200:
            alerts.append("CRITICAL: API Latency SLA breached (>200ms)")
        if metrics.workflow_orchestration_overhead_ms > 50:
            alerts.append("WARNING: Orchestration overhead approaching limits (>50ms)")
        return alerts
