"""
Space Census app: opens the live "Planets, Stars & Black Holes" dashboard in your
browser, plus a small local page for downloading fresh NASA data as CSV files.

Double-click the built app (or run `python space_census_app.py`). Keep its window
open while you use it; close the window or press Ctrl+C to quit.

Everything runs on your own computer. The local page is only reachable from this
computer (127.0.0.1) and needs no API key.
"""

import argparse
import contextlib
import html
import io
import json
import os
import secrets
import subprocess
import sys
import threading
import time
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, unquote, urlparse

import space_census

DASHBOARD_URL = "https://claude.ai/artifact/4RQ8We1skovDB19a98vYqR"
DATA_DIR = Path(os.environ.get("SPACE_CENSUS_DATA") or Path.home() / "Space Census Data")
TOKEN = secrets.token_urlsafe(24)   # guards the buttons against other websites


class Job:
    """One data refresh at a time, with its log."""

    def __init__(self):
        self.lock = threading.Lock()
        self.running = False
        self.lines = []
        self.finished_at = None
        self.ok = None

    def log(self, text):
        with self.lock:
            for line in text.splitlines():
                if line.strip():
                    self.lines.append(line)

    def start(self, include_wormholes):
        with self.lock:
            if self.running:
                return False
            self.running, self.lines, self.ok, self.finished_at = True, [], None, None
        threading.Thread(target=self._run, args=(include_wormholes,), daemon=True).start()
        return True

    def _run(self, include_wormholes):
        writer = _LogWriter(self)
        ok = False
        try:
            with contextlib.redirect_stdout(writer):
                print(f"Saving to {DATA_DIR}")
                space_census.run_census(str(DATA_DIR), skip_wormholes=not include_wormholes)
            ok = True
        except BaseException as e:   # includes SystemExit from a missing library
            self.log(f"Stopped: {e}")
        with self.lock:
            self.running, self.ok, self.finished_at = False, ok, datetime.now().strftime("%H:%M")

    def snapshot(self):
        with self.lock:
            return {"running": self.running, "ok": self.ok, "finished_at": self.finished_at, "lines": self.lines[-400:]}


class _LogWriter(io.TextIOBase):
    def __init__(self, job):
        self.job, self.buf = job, ""

    def write(self, s):
        self.buf += s
        while "\n" in self.buf:
            line, self.buf = self.buf.split("\n", 1)
            self.job.log(line)
        return len(s)


JOB = Job()


def data_files():
    if not DATA_DIR.is_dir():
        return []
    return sorted(p for p in DATA_DIR.iterdir() if p.suffix in (".csv", ".json") and p.is_file())


def open_folder(path):
    path.mkdir(parents=True, exist_ok=True)
    if sys.platform == "darwin":
        subprocess.Popen(["open", str(path)])
    elif os.name == "nt":
        os.startfile(str(path))   # noqa: S606  (opens the user's own folder)
    else:
        subprocess.Popen(["xdg-open", str(path)])


PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Space Census</title>
<style>
  :root { color-scheme: light dark; --fg: #1d1d1f; --muted: #5f6368; --bg: #fafaf9; --panel: #ffffff; --line: #d9d9d6; --accent: #3355cc; }
  @media (prefers-color-scheme: dark) { :root { --fg: #ececec; --muted: #a0a0a0; --bg: #161616; --panel: #202020; --line: #3a3a3a; --accent: #8aa4ff; } }
  body { font: 15px/1.5 -apple-system, "Segoe UI", system-ui, sans-serif; color: var(--fg); background: var(--bg); margin: 0; }
  main { max-width: 760px; margin: 0 auto; padding: 32px 20px 48px; }
  h1 { font-size: 26px; margin: 0 0 4px; }
  p { margin: 0 0 12px; }
  .muted { color: var(--muted); }
  .card { background: var(--panel); border: 1px solid var(--line); border-radius: 10px; padding: 18px; margin-top: 18px; }
  h2 { font-size: 17px; margin: 0 0 6px; }
  .btn { display: inline-block; font: inherit; padding: 8px 14px; border-radius: 8px; border: 1px solid var(--line); background: var(--panel); color: var(--fg); cursor: pointer; text-decoration: none; }
  .btn.primary { background: var(--accent); border-color: var(--accent); color: #fff; }
  .btn:disabled { opacity: .55; cursor: default; }
  .row { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }
  pre { background: var(--bg); border: 1px solid var(--line); border-radius: 8px; padding: 10px; max-height: 260px; overflow: auto; font-size: 12px; white-space: pre-wrap; margin: 12px 0 0; }
  ul { padding-left: 18px; margin: 8px 0 0; }
  a { color: var(--accent); }
</style>
</head>
<body>
<main>
  <h1>Space Census</h1>
  <p class="muted">Planets, stars, black holes, gravity, collisions and the edge of the observable universe, from public NASA, ESA and GWOSC catalogs.</p>

  <div class="card">
    <h2>The dashboard</h2>
    <p class="muted">Interactive maps and charts, online.</p>
    <a class="btn primary" href="__DASHBOARD__" target="_blank" rel="noopener">Open the dashboard</a>
  </div>

  <div class="card">
    <h2>Fresh data on your computer</h2>
    <p class="muted">Downloads the latest catalogs and saves them as CSV files in <b>__DATA_DIR__</b>. Takes a few minutes.</p>
    <div class="row">
      <button class="btn primary" id="refresh">Get fresh data</button>
      <label><input type="checkbox" id="worm"> Include wormhole papers (slower)</label>
      <button class="btn" id="folder">Open the data folder</button>
    </div>
    <p id="status" class="muted" style="margin-top:12px"></p>
    <pre id="log" hidden></pre>
    <ul id="files"></ul>
  </div>

  <div class="card">
    <div class="row">
      <button class="btn" id="quit">Quit Space Census</button>
      <span class="muted">Code and license: <a href="https://github.com/shymanz/NASA-1" target="_blank" rel="noopener">github.com/shymanz/NASA-1</a></span>
    </div>
  </div>
</main>
<script>
  const TOKEN = "__TOKEN__";
  const post = (path, body) => fetch(path, { method: 'POST', headers: { 'X-Space-Census': TOKEN, 'Content-Type': 'application/json' }, body: JSON.stringify(body || {}) });
  const $ = (id) => document.getElementById(id);
  let timer = null;

  async function refreshStatus() {
    const s = await (await fetch('/status')).json();
    $('refresh').disabled = s.running;
    $('status').textContent = s.running ? 'Downloading…' : s.ok === true ? 'Done at ' + s.finished_at + '.' : s.ok === false ? 'Stopped with an error; see the log.' : '';
    $('log').hidden = !s.lines.length;
    $('log').textContent = s.lines.join('\\n');
    $('log').scrollTop = $('log').scrollHeight;
    $('files').replaceChildren(...s.files.map((f) => {
      const li = document.createElement('li'), a = document.createElement('a');
      a.href = '/files/' + encodeURIComponent(f.name); a.textContent = f.name; a.download = f.name;
      li.append(a, ' ', Object.assign(document.createElement('span'), { className: 'muted', textContent: f.size }));
      return li;
    }));
    if (!s.running && timer) { clearInterval(timer); timer = null; }
  }

  $('refresh').onclick = async () => { await post('/refresh', { wormholes: $('worm').checked }); if (!timer) timer = setInterval(refreshStatus, 1000); refreshStatus(); };
  $('folder').onclick = () => post('/open-folder');
  $('quit').onclick = async () => { await post('/quit'); document.body.innerHTML = '<main><h1>Space Census has quit.</h1><p>You can close this tab.</p></main>'; };
  refreshStatus().then(() => { if ($('refresh').disabled) timer = setInterval(refreshStatus, 1000); });
</script>
</body>
</html>
"""


def human_size(n):
    for unit in ("bytes", "KB", "MB"):
        if n < 1024 or unit == "MB":
            return f"{n:,.0f} {unit}" if unit == "bytes" else f"{n:,.1f} {unit}"
        n /= 1024


class Handler(BaseHTTPRequestHandler):
    server_version = "SpaceCensus"

    def log_message(self, fmt, *args):   # keep the console quiet
        pass

    def _send(self, code, body, ctype="text/plain; charset=utf-8", extra=None):
        data = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def _local_host(self):
        host = (self.headers.get("Host") or "").split(":")[0]
        return host in ("127.0.0.1", "localhost")

    def do_GET(self):
        if not self._local_host():
            return self._send(403, "Forbidden")
        path = urlparse(self.path).path
        if path == "/":
            page = (PAGE.replace("__TOKEN__", TOKEN).replace("__DASHBOARD__", DASHBOARD_URL)
                    .replace("__DATA_DIR__", html.escape(str(DATA_DIR))))
            return self._send(200, page, "text/html; charset=utf-8")
        if path == "/status":
            snap = JOB.snapshot()
            snap["files"] = [{"name": p.name, "size": human_size(p.stat().st_size)} for p in data_files()]
            return self._send(200, json.dumps(snap), "application/json")
        if path.startswith("/files/"):
            name = Path(unquote(path[len("/files/"):])).name   # no folders, no "..": only files in the data folder
            match = next((p for p in data_files() if p.name == name), None)
            if not match:
                return self._send(404, "Not found")
            return self._send(200, match.read_bytes(), "text/csv; charset=utf-8" if match.suffix == ".csv" else "application/json",
                              {"Content-Disposition": f"attachment; filename*=UTF-8''{quote(match.name)}"})
        return self._send(404, "Not found")

    def do_POST(self):
        # Only the page served above knows the token, and the custom header blocks other websites.
        if not self._local_host() or self.headers.get("X-Space-Census") != TOKEN:
            return self._send(403, "Forbidden")
        length = min(int(self.headers.get("Content-Length") or 0), 10_000)
        try:
            body = json.loads(self.rfile.read(length) or b"{}")
        except ValueError:
            body = {}
        path = urlparse(self.path).path
        if path == "/refresh":
            started = JOB.start(bool(body.get("wormholes")))
            return self._send(200, json.dumps({"started": started}), "application/json")
        if path == "/open-folder":
            open_folder(DATA_DIR)
            return self._send(204, b"")
        if path == "/quit":
            self._send(204, b"")
            threading.Thread(target=self.server.shutdown, daemon=True).start()
            return None
        return self._send(404, "Not found")


def main():
    ap = argparse.ArgumentParser(description="Open the Space Census dashboard and download fresh NASA data.")
    ap.add_argument("--port", type=int, default=0, help="local port (default: any free port)")
    ap.add_argument("--no-browser", action="store_true", help="don't open browser tabs")
    args = ap.parse_args()

    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    print("Space Census is running.")
    print(f"  Dashboard:  {DASHBOARD_URL}")
    print(f"  Data page:  {url}")
    print("Keep this window open while you use it. Close it or press Ctrl+C to quit.")
    if not args.no_browser:
        threading.Thread(target=lambda: (time.sleep(0.5), webbrowser.open(url), time.sleep(0.8), webbrowser.open(DASHBOARD_URL)),
                         daemon=True).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    print("Space Census has quit.")


if __name__ == "__main__":
    main()
