
from flask import Flask, jsonify, Response, request, g
from prometheus_client import (
    Counter,
    Gauge,
    Histogram,
    generate_latest,
    CONTENT_TYPE_LATEST
)
import psutil
import time

app = Flask(__name__)

# Prometheus metrics
REQUEST_COUNT = Counter(
    "app_requests_total",
    "Total application requests",
    ["method", "endpoint", "status"]
)

CPU_USAGE = Gauge(
    "app_cpu_usage_percent",
    "Current CPU usage percentage"
)

MEMORY_USAGE = Gauge(
    "app_memory_usage_percent",
    "Current memory usage percentage"
)

REQUEST_LATENCY = Histogram(
    "app_request_duration_seconds",
    "Application request duration"
)


# Record request start time
@app.before_request
def before_request():
    g.start_time = time.time()


# Record request metrics
@app.after_request
def after_request(response):
    if request.endpoint != "metrics":
        duration = time.time() - g.start_time

        REQUEST_COUNT.labels(
            request.method,
            request.endpoint or "unknown",
            str(response.status_code)
        ).inc()

        REQUEST_LATENCY.observe(duration)

    return response


# Home API
@app.route("/")
def home():
    return jsonify({
        "application": "Enterprise DevOps Automation",
        "message": "Monitoring application is running",
        "status": "success"
    })


# Health check API
@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "application": "Enterprise Monitoring Platform"
    }), 200


# System monitoring API
@app.route("/system")
def system_metrics():
    cpu = psutil.cpu_percent(interval=0.1)
    memory = psutil.virtual_memory()

    CPU_USAGE.set(cpu)
    MEMORY_USAGE.set(memory.percent)

    return jsonify({
        "cpu_usage_percent": cpu,
        "memory_usage_percent": memory.percent,
        "memory_total_mb": round(memory.total / (1024 * 1024), 2),
        "memory_available_mb": round(memory.available / (1024 * 1024), 2)
    })


# Prometheus metrics API
@app.route("/metrics")
def metrics():
    cpu = psutil.cpu_percent(interval=0.1)
    memory = psutil.virtual_memory()

    CPU_USAGE.set(cpu)
    MEMORY_USAGE.set(memory.percent)

    return Response(
        generate_latest(),
        mimetype=CONTENT_TYPE_LATEST
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
