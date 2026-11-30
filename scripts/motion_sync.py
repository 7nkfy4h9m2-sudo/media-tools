"""Media Tools 공통 블록 동기화.

원본 페이지의 공통 블록을 다른 페이지에 그대로 복사한다.
  - 모션 레이어: index.html의 <style id="mt-motion">·<script id="mt-motion-js"> → 모든 도구 페이지
  - ZIP 읽기:   zip-pdf.html의 <script id="mt-zip"> → ZIP을 읽는 페이지

  python scripts/motion_sync.py          # 동기화
  python scripts/motion_sync.py --check  # 다른 페이지가 있으면 종료 코드 1
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOL_PAGES = ['webp-converter.html', 'image-vertical-merger.html', 'mp4.html',
              'image-numbering.html', 'm3u8-mp4.html', 'zip-pdf.html']

# (원본, 패턴, 블록이 없을 때 앞에 넣을 기준 문자열(None이면 오류), 대상 페이지)
BLOCKS = [
    ('index.html', r'<style id="mt-motion">.*?</style>', '</head>', TOOL_PAGES),
    ('index.html', r'<script id="mt-motion-js">.*?</script>', '</body>', TOOL_PAGES),
    ('zip-pdf.html', r'<script id="mt-zip">.*?</script>', None, ['image-numbering.html']),
]


def main(check):
    texts = {}

    def read(name):
        if name not in texts:
            texts[name] = (ROOT / name).read_text(encoding='utf-8')
        return texts[name]

    originals = {}
    for source, pattern, anchor, pages in BLOCKS:
        m = re.search(pattern, read(source), re.S)
        if not m:
            sys.exit(f'{source}: 공통 블록을 찾지 못했습니다 ({pattern})')
        block = m.group(0)
        for name in pages:
            text = read(name)
            originals.setdefault(name, text)
            if re.search(pattern, text, re.S):
                text = re.sub(pattern, lambda _: block, text, count=1, flags=re.S)
            elif anchor:
                text = text.replace(anchor, block + anchor, 1)
            else:
                sys.exit(f'{name}: 공통 블록이 없습니다. 먼저 직접 넣어 주세요 ({pattern})')
            texts[name] = text

    stale = [name for name, text in originals.items() if texts[name] != text]
    if not check:
        for name in stale:
            (ROOT / name).write_text(texts[name], encoding='utf-8')
    if stale:
        print(('다른 페이지: ' if check else '동기화함: ') + ', '.join(stale))
    else:
        print('모든 페이지가 같습니다.')
    return 1 if check and stale else 0


if __name__ == '__main__':
    sys.exit(main('--check' in sys.argv))
