import logging
import os
import platform
import time
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("cicd-docker-pipeline")

START_TIME = time.time()
REQUEST_COUNT = 0


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting cicd-docker-pipeline on PORT=%s", os.getenv("PORT", "8000"))
    yield
    logger.info("Shutting down cicd-docker-pipeline cleanly")


app = FastAPI(
    title="cicd-docker-pipeline",
    version="1.2.0",
    description="Render-ready FastAPI service with Docker, pytest CI, telemetry probes, tracing, and live status UI.",
    lifespan=lifespan,
)


@app.middleware("http")
async def telemetry_middleware(request: Request, call_next):
    global REQUEST_COUNT
    REQUEST_COUNT += 1
    req_id = request.headers.get("x-request-id") or str(uuid.uuid4())[:8]
    t0 = time.perf_counter()
    response = await call_next(request)
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
    response.headers["X-Request-ID"] = req_id
    response.headers["X-Service-Uptime"] = str(round(time.time() - START_TIME, 1))
    response.headers["Server-Timing"] = f"app;dur={elapsed_ms}"
    return response


@app.get("/health")
def health():
    commit = os.getenv("RENDER_GIT_COMMIT", "local-dev")[:7]
    return {
        "status": "ok",
        "service": "cicd-docker-pipeline",
        "env": os.getenv("APP_ENV", "local"),
        "commit": commit,
        "port": os.getenv("PORT", "8000"),
        "uptime_sec": round(time.time() - START_TIME, 1),
        "requests_served": REQUEST_COUNT,
    }


@app.get("/ready")
def ready():
    return {
        "ready": True,
        "pid": os.getpid(),
        "python": platform.python_version(),
        "platform": platform.system(),
    }


@app.get("/api/meta")
def meta():
    return JSONResponse(
        {
            "repo": "https://github.com/suraj29112005/cicd-docker-pipeline",
            "linkedin": "https://www.linkedin.com/in/siddhant-bhadola-4a5123392",
            "runtime": "Docker (python:3.12-slim, non-root appuser)",
            "commit": os.getenv("RENDER_GIT_COMMIT", "local-dev"),
            "healthCheckPath": "/health",
            "readinessPath": "/ready",
        }
    )


@app.get("/", response_class=HTMLResponse)
def command_center():
    return """
    <!doctype html>
    <html lang="en">
      <head>
        <meta charset="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <title>CI/CD Docker Pipeline - Command Center</title>
        <style>
          :root {
            --bg: #070b14;
            --panel: #0f172a;
            --panel-2: #162033;
            --border: #24324d;
            --text: #e2e8f0;
            --muted: #94a3b8;
            --accent: #38bdf8;
            --ok: #22c55e;
          }
          * { box-sizing: border-box; }
          body {
            margin: 0;
            min-height: 100vh;
            font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
            background: radial-gradient(circle at top right, #0f2942 0%, var(--bg) 55%);
            color: var(--text);
            padding: 28px 18px;
          }
          .wrap { max-width: 960px; margin: 0 auto; }
          .top { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 20px; }
          .pill {
            display: inline-flex; align-items: center; gap: 8px;
            padding: 6px 12px; border-radius: 999px; font-size: 12px; font-weight: 700;
            background: rgba(34, 197, 94, 0.14); color: #86efac; border: 1px solid rgba(34, 197, 94, 0.35);
          }
          .dot { width: 8px; height: 8px; border-radius: 50%; background: var(--ok); box-shadow: 0 0 10px var(--ok); }
          h1 { margin: 6px 0 4px; font-size: 28px; letter-spacing: -0.02em; }
          .sub { color: var(--muted); font-size: 14px; margin: 0; }
          .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; margin-bottom: 16px; }
          .card { background: var(--panel); border: 1px solid var(--border); border-radius: 14px; padding: 16px; margin-bottom: 14px; }
          .label { font-size: 11px; text-transform: uppercase; letter-spacing: 0.08em; color: var(--muted); }
          .val { font-size: 20px; font-weight: 700; margin-top: 6px; }
          .pipeline { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 10px; margin-top: 10px; }
          .step { background: var(--panel-2); border: 1px solid var(--border); border-radius: 12px; padding: 12px; font-size: 13px; }
          .step strong { display: block; color: var(--accent); margin-bottom: 4px; }
          .actions { display: flex; flex-wrap: wrap; gap: 10px; }
          button, a.btn {
            cursor: pointer; border: 0; border-radius: 10px; padding: 9px 13px; font-size: 13px; font-weight: 600;
            text-decoration: none; display: inline-flex; align-items: center; gap: 6px;
          }
          button { background: var(--accent); color: #04101d; }
          button.ghost, a.btn { background: var(--panel-2); color: var(--text); border: 1px solid var(--border); }
          .two-col { display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 14px; }
          svg { width: 100%; height: 72px; background: #050811; border: 1px solid var(--border); border-radius: 12px; margin-top: 8px; }
          pre {
            margin: 8px 0 0; background: #050811; border: 1px solid var(--border);
            border-radius: 12px; padding: 12px; font-size: 12px; color: #a5f3fc; overflow-x: auto;
          }
          .log { max-height: 195px; overflow-y: auto; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; }
          .log-row { padding: 5px 0; border-bottom: 1px solid rgba(148, 163, 184, 0.12); color: #cbd5e1; }
          .toast { font-size: 12px; color: #86efac; min-height: 18px; margin-top: 6px; }
        </style>
      </head>
      <body>
        <div class="wrap">
          <div class="top">
            <div>
              <span class="pill"><span class="dot"></span><span id="badgeText">LIVE TELEMETRY</span></span>
              <h1>cicd-docker-pipeline</h1>
              <p class="sub">Automated CI/CD &amp; Render-ready FastAPI container control panel</p>
            </div>
            <div class="actions">
              <button onclick="pingHealth()">Ping /health</button>
              <button class="ghost" onclick="runBurstProbe()">10x Burst Probe</button>
              <button class="ghost" id="togglePollBtn" onclick="togglePoll()">Pause Auto-Poll</button>
              <a class="btn" href="/docs">Swagger /docs</a>
            </div>
          </div>

          <div class="grid">
            <div class="card"><div class="label">HTTP Status</div><div class="val" id="httpStatus">-</div></div>
            <div class="card"><div class="label">Latency</div><div class="val" id="latency">-</div></div>
            <div class="card"><div class="label">Uptime</div><div class="val" id="uptime">-</div></div>
            <div class="card"><div class="label">Requests Served</div><div class="val" id="reqs">-</div></div>
            <div class="card"><div class="label">Commit / Port</div><div class="val" id="commitPort">-</div></div>
          </div>

          <div class="card">
            <div class="label">Delivery Pipeline</div>
            <div class="pipeline">
              <div class="step"><strong>1. Commit &amp; PR</strong>Branch push to main</div>
              <div class="step"><strong>2. Lint &amp; pytest</strong>ruff + GitHub Actions</div>
              <div class="step"><strong>3. Docker Build</strong>Non-root appuser</div>
              <div class="step"><strong>4. Render Live</strong>Dynamic $PORT + /health</div>
            </div>
            <div class="actions" style="margin-top:12px;">
              <button class="ghost" onclick="copySnippet('curl')">Copy curl Check</button>
              <button class="ghost" onclick="copySnippet('ps')">Copy PowerShell Check</button>
              <a class="btn" href="/ready" target="_blank">GET /ready</a>
              <a class="btn" href="https://github.com/suraj29112005/cicd-docker-pipeline" target="_blank">GitHub Repo</a>
            </div>
            <div class="toast" id="toast"></div>
          </div>

          <div class="two-col">
            <div class="card">
              <div class="label">Latency Sparkline (Last 20 Probes)</div>
              <svg id="sparkline" viewBox="0 0 400 72" preserveAspectRatio="none">
                <polyline id="sparkLinePath" fill="none" stroke="#38bdf8" stroke-width="2.5" points="" />
              </svg>
              <div class="sub" id="probeSummary" style="margin-top:8px;">Burst probe: not run yet</div>
              <pre id="payload">Loading...</pre>
            </div>
            <div class="card">
              <div class="label">Recent Telemetry Log (with X-Request-ID)</div>
              <div class="log" id="logBox"></div>
            </div>
          </div>
        </div>

        <script>
          let pollTimer = null;
          let polling = true;
          const samples = [];

          function renderSparkline() {
            const poly = document.getElementById('sparkLinePath');
            if (!samples.length) return;
            const maxVal = Math.max(...samples, 10);
            const pts = samples.map((ms, i) => {
              const x = samples.length === 1 ? 200 : (i / (samples.length - 1)) * 392 + 4;
              const y = 64 - Math.min(56, (ms / maxVal) * 56);
              return `${x.toFixed(1)},${y.toFixed(1)}`;
            }).join(' ');
            poly.setAttribute('points', pts);
          }

          function appendLog(msg) {
            const box = document.getElementById('logBox');
            const row = document.createElement('div');
            row.className = 'log-row';
            const ts = new Date().toLocaleTimeString();
            row.textContent = `[${ts}] ${msg}`;
            box.prepend(row);
            while (box.children.length > 15) box.removeChild(box.lastChild);
          }

          async function pingHealth(quiet = false) {
            const t0 = performance.now();
            try {
              const res = await fetch('/health', { cache: 'no-store' });
              const ms = Math.round(performance.now() - t0);
              const reqId = res.headers.get('X-Request-ID') || '-';
              const data = await res.json();
              samples.push(ms);
              if (samples.length > 20) samples.shift();
              renderSparkline();
              document.getElementById('httpStatus').textContent = res.status + ' ' + data.status.toUpperCase();
              document.getElementById('latency').textContent = ms + ' ms';
              document.getElementById('uptime').textContent = data.uptime_sec + ' s';
              document.getElementById('reqs').textContent = data.requests_served;
              document.getElementById('commitPort').textContent = `${data.commit} : ${data.port}`;
              document.getElementById('payload').textContent = JSON.stringify(data, null, 2);
              document.getElementById('badgeText').textContent = 'HEALTHY - ' + data.env.toUpperCase();
              if (!quiet) appendLog(`GET /health [${reqId}] -> ${res.status} (${ms} ms)`);
              return ms;
            } catch (err) {
              document.getElementById('httpStatus').textContent = 'ERROR';
              document.getElementById('payload').textContent = String(err);
              appendLog('GET /health -> ERROR');
              return null;
            }
          }

          async function runBurstProbe() {
            const times = [];
            let ok = 0;
            for (let i = 0; i < 10; i++) {
              const ms = await pingHealth(true);
              if (ms !== null) { times.push(ms); ok++; }
            }
            if (times.length) {
              const min = Math.min(...times);
              const max = Math.max(...times);
              const avg = Math.round(times.reduce((a, b) => a + b, 0) / times.length);
              const summary = `10x burst: ${ok}/10 OK | min ${min}ms, avg ${avg}ms, max ${max}ms`;
              document.getElementById('probeSummary').textContent = summary;
              appendLog(summary);
            }
          }

          function togglePoll() {
            polling = !polling;
            const btn = document.getElementById('togglePollBtn');
            if (polling) {
              btn.textContent = 'Pause Auto-Poll';
              startPoll();
              appendLog('Auto-poll resumed (5s)');
            } else {
              btn.textContent = 'Resume Auto-Poll';
              clearInterval(pollTimer);
              appendLog('Auto-poll paused');
            }
          }

          function startPoll() {
            clearInterval(pollTimer);
            pollTimer = setInterval(() => pingHealth(false), 5000);
          }

          async function copySnippet(kind) {
            const origin = window.location.origin;
            const text = kind === 'curl'
              ? `curl -i -fsS ${origin}/health && curl -fsS ${origin}/ready`
              : `Invoke-WebRequest ${origin}/health | Select-Object StatusCode,@{N='ReqId';E={$_.Headers['X-Request-ID']}}`;
            try {
              await navigator.clipboard.writeText(text);
              document.getElementById('toast').textContent = `Copied: ${text}`;
            } catch {
              document.getElementById('toast').textContent = text;
            }
          }

          pingHealth(false);
          startPoll();
        </script>
      </body>
    </html>
    """
