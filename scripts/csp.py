"""Regenerate script hashes after reviewing changes to inline JavaScript."""
import base64
import hashlib
import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
stale = []
for page in sorted(root.glob('*.html')):
    html = page.read_text(encoding='utf-8')
    hashes = []
    for body in re.findall(r'<script\b[^>]*>(.*?)</script>', html, re.S | re.I):
        digest = base64.b64encode(hashlib.sha256(body.encode()).digest()).decode()
        hashes.append(f"'sha256-{digest}'")
    video = page.stem in ('mp4', 'm3u8-mp4')
    scripts = ' '.join(hashes) or "'none'"
    connect = "'none'"
    workers = "'none'"
    if video:
        scripts += " 'wasm-unsafe-eval'"
        workers = "'self' blob:"
        connect = "'self' blob: https://cdn.jsdelivr.net"
    if page.stem == 'm3u8-mp4':
        scripts += " blob:"  # importScripts loads the verified FFmpeg wrapper.
        connect = "'self' blob: https:"
    policy = (f"default-src 'none'; script-src {scripts}; style-src 'unsafe-inline'; "
              f"img-src 'self' blob: data:; media-src 'self' blob:; font-src 'self' blob: data:; "
              f"connect-src {connect}; worker-src {workers}; "
              "object-src 'none'; base-uri 'none'; form-action 'none'")
    updated, n = re.subn(r'(<meta http-equiv="Content-Security-Policy" content=")[^"]*"',
                         lambda m: m[1] + policy + '"', html)
    if n != 1:
        sys.exit(f'{page.name}: CSP meta missing or repeated')
    if updated != html:
        stale.append(page.name)
        if '--check' not in sys.argv:
            page.write_text(updated, encoding='utf-8')
if stale:
    print('CSP:', ', '.join(stale))
    if '--check' in sys.argv:
        sys.exit(1)
