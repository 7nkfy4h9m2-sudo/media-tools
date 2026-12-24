"""Local Chromium regression checks. No requests to third-party servers."""
import base64
import io
import os
import shutil
import threading
import zipfile
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

os.chdir(Path(__file__).resolve().parents[1])


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


with ThreadingHTTPServer(('127.0.0.1', 0), Quiet) as server, sync_playwright() as pw:
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{server.server_port}/'
    browser = pw.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'))
    page = browser.new_page()
    page.set_default_timeout(5000)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('console', lambda m: errors.append(m.text) if 'Content Security Policy' in m.text else None)
    page.route('**/*', lambda route: route.continue_() if route.request.url.startswith(base) else route.abort())
    for path in sorted(Path('.').glob('*.html')):
        page.goto(base + path.name)
        print(path.name)
        if path.stem in ('zip-pdf', 'image-numbering'):
            png = base64.b64decode(page.evaluate("document.createElement('canvas').toDataURL().split(',')[1]"))
            for method in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
                data = io.BytesIO()
                with zipfile.ZipFile(data, 'w', method) as z:
                    z.writestr('a.png', png)
                raw = data.getvalue()
                assert page.evaluate("""async bytes => {
                  const file = new Blob([new Uint8Array(bytes)]);
                  const [entry] = await MtZip.readDirectory(file);
                  return (await MtZip.readEntry(file, entry)).length;
                }""", list(raw)) == len(png)
            if path.stem == 'image-numbering':
                def add_zips(*names):
                    existing = page.locator('#folders li').count()
                    page.set_input_files('#zip-picker', [
                        dict(name=name, mimeType='application/zip', buffer=raw) for name in names
                    ])
                    page.wait_for_function('n => document.querySelectorAll("#folders li").length === n && !document.querySelector("#download").disabled', arg=existing + len(names))

                add_zips('다.zip', '나.cbz')
                assert page.locator('#download-name').input_value() == '나'
                page.click('[data-sort="desc"]')
                assert page.locator('#download-name').input_value() == '나'
                add_zips('가.zip')
                assert page.locator('#download-name').input_value() == '가'
                page.click('button[aria-label="가.zip 제거"]')
                assert page.locator('#download-name').input_value() == '나'
                page.fill('#download-name', '새 파일명.zip')
                add_zips('가.zip')
                assert page.locator('#download-name').input_value() == '새 파일명.zip'
                with page.expect_download() as download:
                    page.click('#download')
                result = download.value
                assert result.suggested_filename == '새 파일명.zip'
                with zipfile.ZipFile(result.path()) as output:
                    assert sorted(output.namelist()) == ['001.png', '002.png', '003.png']
                page.wait_for_function('!document.querySelector("#download").disabled')
                page.fill('#download-name', '')
                with page.expect_download() as download:
                    page.click('#download')
                assert download.value.suggested_filename == '가.zip'
                page.wait_for_function('!document.querySelector("#download").disabled')
                page.click('#clear-folders')
                assert page.locator('#download-name').input_value() == ''
                assert page.locator('#download-name').is_disabled()
                add_zips('마.zip')
                assert page.locator('#download-name').input_value() == '마'
            if path.stem == 'zip-pdf':
                page.set_input_files('#picker', dict(name='a.zip', mimeType='application/zip', buffer=raw))
                page.click('#convert')
                page.wait_for_selector('#zips a[href^="blob:"]', state='attached')
        if path.stem == 'm3u8-mp4':
            def playlist(route):
                assert 'referer' not in route.request.headers
                route.fulfill(body='#EXTM3U\n#EXTINF:2,\na.ts\n#EXT-X-ENDLIST\n')

            page.route(base + 'list*', playlist)
            page.fill('#url', base + 'list?token=private')
            page.click('#btnParse')
            page.wait_for_selector('#info')
            assert 'private' not in page.locator('#log').text_content()
            page.route(base + 'large', lambda r: r.fulfill(status=200, headers={'Content-Length': '9000000'}, body=''))
            page.fill('#url', base + 'large')
            page.click('#btnParse')
            page.wait_for_selector('#srcErr')
            assert '한도' in page.inner_text('#srcErr'), page.inner_text('#srcErr')
    browser.close()
    server.shutdown()
    assert not errors, errors
