import logging
import os
import socket

import requests
from flask import Flask, jsonify, request


app = Flask(__name__)
APP_NAME = os.getenv("APP_NAME", "hello-app")
APP_ROLE = os.getenv("APP_ROLE", "hello")
UPSTREAM_URL = os.getenv(
    "UPSTREAM_URL",
    "http://hello-app.learning.svc.cluster.local",
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)


@app.before_request
def log_request():
    app.logger.info("%s %s", request.method, request.path)


@app.get("/")
def home():
    if APP_ROLE == "traffic-viewer":
        return traffic_view()

    return jsonify(
        {
            "message": "Hello from Kubernetes",
            "app": APP_NAME,
            "hostname": socket.gethostname(),
            "hops": read_hops() + [pod_hop()],
            "request": request_summary(),
        }
    )


@app.get("/trace")
def trace():
    return jsonify(build_trace())


@app.get("/health")
def health():
    return jsonify({"status": "UP"})


@app.get("/version")
def version():
    return jsonify({"version": "v1"})


def traffic_view():
    trace_data = build_trace()
    rows = "\n".join(
        f"<li><strong>{hop['name']}</strong><br>{hop['detail']}</li>"
        for hop in trace_data["hops"]
    )
    upstream = trace_data.get("upstream", {})
    return f"""
<!doctype html>
<html>
  <head>
    <title>Traffic Viewer</title>
    <style>
      body {{ font-family: system-ui, sans-serif; margin: 2rem; line-height: 1.5; }}
      code, pre {{ background: #f4f4f4; padding: 0.25rem 0.4rem; }}
      li {{ margin: 0.75rem 0; }}
    </style>
  </head>
  <body>
    <h1>Traffic Viewer</h1>
    <p>Calling <code>{UPSTREAM_URL}</code></p>
    <ol>{rows}</ol>
    <h2>hello-app response</h2>
    <pre>{upstream}</pre>
  </body>
</html>
"""


def build_trace():
    hops = [
        {
            "name": "client",
            "detail": f"{request.remote_addr} called {APP_NAME} {request.path}",
        },
        {
            "name": "traffic-viewer service",
            "detail": "Kubernetes Service forwards request to traffic-viewer pod",
        },
        pod_hop(),
        {
            "name": "traffic-viewer Envoy sidecar",
            "detail": "Istio outbound proxy intercepts call to hello-app",
        },
        {
            "name": "hello-app service",
            "detail": "ClusterIP service selects one hello-app endpoint",
        },
        {
            "name": "hello-app Envoy sidecar",
            "detail": "Istio inbound proxy receives request before app container",
        },
    ]

    response = requests.get(
        UPSTREAM_URL,
        headers={"X-Trace-Hops": encode_hops(hops)},
        timeout=3,
    )
    response.raise_for_status()

    return {
        "app": APP_NAME,
        "hostname": socket.gethostname(),
        "upstream_url": UPSTREAM_URL,
        "hops": hops,
        "upstream": response.json(),
    }


def pod_hop():
    return {
        "name": f"{APP_NAME} pod",
        "detail": f"hostname={socket.gethostname()} container_port=8080",
    }


def encode_hops(hops):
    return " | ".join(hop["name"] for hop in hops)


def read_hops():
    raw_hops = request.headers.get("X-Trace-Hops", "")
    if not raw_hops:
        return []
    return [
        {"name": hop.strip(), "detail": "observed from X-Trace-Hops header"}
        for hop in raw_hops.split("|")
        if hop.strip()
    ]


def request_summary():
    return {
        "path": request.path,
        "remote_addr": request.remote_addr,
        "x_request_id": request.headers.get("X-Request-Id"),
        "x_forwarded_for": request.headers.get("X-Forwarded-For"),
        "x_envoy_attempt_count": request.headers.get("X-Envoy-Attempt-Count"),
    }


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
