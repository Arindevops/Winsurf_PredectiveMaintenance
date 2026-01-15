#!/usr/bin/env python3
"""
Build a static snapshot of the Jinja templates by inlining simple includes
and stripping Jinja expressions, then serve it with Python's http.server.

This is a lightweight way to preview the UI without installing heavy ML
dependencies.
"""
import os
import re
import shutil
import http.server
import socketserver
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES_DIR = ROOT / "templates"
STATIC_DIR = ROOT / "static"
BUILD_DIR = ROOT / "static_build"


def read_template(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except Exception:
        return ""


def inline_includes(html: str) -> str:
    # Replace {% include "file" %} with the file contents from templates
    include_re = re.compile(r"{%\s*include\s*\"([^\"]+)\"\s*%}")

    def _repl(m):
        inc_path = TEMPLATES_DIR / m.group(1)
        return read_template(inc_path)

    return include_re.sub(_repl, html)


def strip_jinja(html: str) -> str:
    # Remove Jinja control tags like {% if ... %}, {% endif %}, etc.
    html = re.sub(r"{%.*?%}", "", html, flags=re.S)
    # Remove Jinja variable expressions like {{ something }}
    html = re.sub(r"{{.*?}}", "", html, flags=re.S)
    return html


def build_snapshot():
    if BUILD_DIR.exists():
        shutil.rmtree(BUILD_DIR)
    BUILD_DIR.mkdir(parents=True)

    # Main dashboard
    dashboard_src = TEMPLATES_DIR / "dashboard.html"
    html = read_template(dashboard_src)
    html = inline_includes(html)
    html = strip_jinja(html)

    # Write to index.html
    out_index = BUILD_DIR / "index.html"
    out_index.write_text(html, encoding="utf-8")

    # Copy static assets if present
    if STATIC_DIR.exists():
        shutil.copytree(STATIC_DIR, BUILD_DIR / "static")

    print(f"Built static snapshot: {out_index}")
    return BUILD_DIR


def serve(build_dir: Path, host: str = "127.0.0.1", port: int = 8000):
    os.chdir(build_dir)
    Handler = http.server.SimpleHTTPRequestHandler
    with socketserver.TCPServer((host, port), Handler) as httpd:
        sa = httpd.socket.getsockname()
        print(f"Serving at http://{sa[0]}:{sa[1]}/ (Ctrl-C to stop)")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("Server stopped")


def main():
    build_dir = build_snapshot()
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    serve(build_dir, host, port)


if __name__ == "__main__":
    main()
