"""Media Tools 모션 레이어 동기화.

index.html의 <style id="mt-motion">·<script id="mt-motion-js"> 블록을 원본으로 삼아
나머지 도구 페이지에 그대로 복사한다.

  python scripts/motion_sync.py          # 동기화
  python scripts/motion_sync.py --check  # 다른 페이지가 있으면 종료 코드 1
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCE = 'index.html'
PAGES = ['webp-converter.html', 'image-vertical-merger.html', 'mp4.html',
         'image-numbering.html', 'm3u8-mp4.html', 'zip-pdf.html']
BLOCKS = [(r'<style id="mt-motion">.*?</style>', '</head>'),
          (r'<script id="mt-motion-js">.*?</script>', '</body>')]


def main(check):
    src = (ROOT / SOURCE).read_text(encoding='utf-8')
    wanted = []
    for pattern, _ in BLOCKS:
        m = re.search(pattern, src, re.S)
        if not m:
            sys.exit(f'{SOURCE}: 모션 블록을 찾지 못했습니다 ({pattern})')
        wanted.append(m.group(0))
    stale = []
    for name in PAGES:
        path = ROOT / name
        text = original = path.read_text(encoding='utf-8')
        for (pattern, anchor), block in zip(BLOCKS, wanted):
            if re.search(pattern, text, re.S):
                text = re.sub(pattern, lambda _: block, text, count=1, flags=re.S)
            else:
                text = text.replace(anchor, block + anchor, 1)
        if text != original:
            stale.append(name)
            if not check:
                path.write_text(text, encoding='utf-8')
    if stale:
        print(('다른 페이지: ' if check else '동기화함: ') + ', '.join(stale))
    else:
        print('모든 페이지가 같습니다.')
    return 1 if check and stale else 0


if __name__ == '__main__':
    sys.exit(main('--check' in sys.argv))
