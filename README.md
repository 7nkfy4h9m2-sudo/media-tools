# Media Tools

브라우저 안에서만 처리하는 개인용 미디어 도구 모음입니다. GitHub Pages: https://7nkfy4h9m2-sudo.github.io/media-tools/

| 페이지 | 기능 |
|---|---|
| `index.html` | 도구 목록 |
| `webp-converter.html` | 이미지(WebP·JPEG·PNG/APNG·GIF·BMP) → PNG/GIF |
| `image-vertical-merger.html` | 이미지 세로 병합(PNG) |
| `mp4.html` | 동영상·애니메이션 WebP → MP4, 자막 합성(libass) |
| `image-numbering.html` | 폴더·ZIP별 이미지 일련번호 ZIP(최대 9999장, 1000장 이상이면 4자리 번호, ZIP은 하위 폴더 포함, 목록 이름 오름차순·내림차순 정렬, 여러 항목 추가 시 자동 이름순 정렬, ZIP 파일명 편집 및 가나다순 첫 첨부 이름 기본값) |
| `m3u8-mp4.html` | m3u8(HLS) → MP4(재인코딩 없음) |
| `zip-pdf.html` | 이미지 ZIP → PDF(ZIP마다 1개, 원본 크기, 화질 그대로 용량 절약: JPEG 재압축 없이 EXIF·썸네일·덧붙은 데이터 제거, PNG 압축 데이터 그대로 사용, 그 밖의 이미지는 PNG 예측 필터로 무손실 압축, 같은 이미지는 한 번만 저장, ICC 색 프로파일 유지, 선택 시 JPEG 외 이미지를 JPEG 품질 90으로 변환, Safari는 공유 시트로 최대 5개·500 MB씩 묶어 저장) |

## 구조

- 각 도구는 **단일 HTML**(CSS·JS 인라인)이며 GitHub Pages 온라인 사용을 기준으로 합니다(오프라인 사본은 제공하지 않음).
- `libass/subtitles-octopus-worker.js`·`.wasm`: MP4 Converter의 자막 엔진(libass-wasm 4.1.0, JavascriptSubtitlesOctopus 4.1.0 빌드). 자막을 합성할 때만 불러옵니다.
- `ffmpeg/`: 변환 엔진 래퍼(@ffmpeg/core 0.12.10, 원본 그대로)와 MP4 Converter 워커. MP4 Converter·M3U8 to MP4가 함께 씁니다. wasm 본체는 jsDelivr에서 받아 **SHA-256이 원본과 같을 때만** 실행합니다.
- 사용자 파일명·주소·스트림 정보는 `textContent`·`new Option()`으로만 화면에 넣습니다(`innerHTML`은 고정 문구 템플릿에만 사용).
- 변환 엔진은 페이지를 열 때 받지 않고 처음 필요할 때 받습니다(M3U8 to MP4: 미리보기·변환, MP4 Converter: 파일 선택 후 빠른 저장 확인·변환, 자막 엔진: 자막 합성 시). M3U8 to MP4는 변환이 끝나면 엔진 워커를 종료해 WASM 메모리를 돌려주고, 두 도구 모두 결과 다운로드를 누르면 10초 뒤(iPhone·iPad는 60초 뒤) 결과 Blob URL을 해제합니다.
- M3U8 to MP4는 `http://` 주소(재생목록 안의 세그먼트·키 주소 포함)를 요청하기 전에 혼합 콘텐츠 차단 안내를 표시합니다.
- 모든 HTML은 인라인 스크립트의 SHA-256을 CSP에 등록합니다. 스타일은 인라인을 허용합니다. 영상 도구만 Worker와 WASM을 허용합니다. HLS는 외부 HTTPS, MP4는 jsDelivr 및 자체 리소스에 연결할 수 있습니다.
- HLS는 쿠키와 리퍼러를 보내지 않고 리디렉션을 따라갑니다. 상대 경로는 최종 재생목록 URL 기준으로 해석합니다. 작업 기록에서는 HTTP(S) 주소를 가립니다. 외부 서버는 요청 주소와 IP를 볼 수 있습니다.

## 처리 한도

| 대상 | 한도 |
|---|---|
| ZIP 하나 | 목록 5만 항목 및 32 MiB, 해제 크기 파일당 256 MiB 및 합계 2 GiB. 이미지 외 파일도 포함 |
| HLS | 목록당 8 MiB, 미디어 응답당 256 MiB, 변환당 누적 1 GiB(영상·음성·키·재시도 포함, 분석·미리보기 제외) |
| WebP Converter | 입력당 256 MiB, GIF 재인코딩 누적 1억 픽셀 |
| 세로 병합 | 디코딩 후 원본당 1억 픽셀, 출력 840 × 최대 32,767 픽셀 |
| MP4 녹화 | 비디오 캔버스 33,554,432 픽셀 |
| ZIP to PDF | PNG 직접 삽입 시 ICC 해제 데이터 16 MiB, 초과 시 기본 디코딩 경로 사용 |

이 값은 입력 처리 기준입니다. 실제 메모리 사용량은 브라우저와 디코더에 따라 달라집니다.

## 변경 후 검사

공통 블록을 수정한 경우 먼저 `python scripts/motion_sync.py`를 실행합니다. 스크립트 변경 내용을 검토한 후 `python scripts/csp.py`로 해시를 갱신합니다. 엔진 교체 시 공식 배포본과 대조한 뒤 `scripts/engines.sha256`을 갱신합니다.

```sh
python scripts/motion_sync.py --check
python scripts/csp.py --check
sha256sum -c scripts/engines.sha256
node scripts/regression.mjs
python scripts/browser_test.py
```

Node.js 24 및 Python Playwright와 Chrome 또는 Chromium을 사용합니다. 브라우저 검사는 로컬 서버와 모의 응답을 사용합니다.

## 공통 블록

- `<script id="mt-zip">`(ZIP 읽기: 저장·deflate, ZIP64, UTF-8/CP949 파일명)는 **`zip-pdf.html`에서만 고치고** `python scripts/motion_sync.py`로 `image-numbering.html`에 복사합니다.

## 모션 레이어(마이크로 인터랙션)

- 각 페이지의 `<style id="mt-motion">`·`<script id="mt-motion-js">` 블록은 공통 코드입니다. **`index.html`에서만 고치고** `python scripts/motion_sync.py`로 나머지 페이지에 복사합니다(`--check`로 일치 여부만 확인).
- 기능 코드는 수정하지 않고 DOM 상태 변화(`hidden`·`class`·`disabled`·`href`·상태 문구)만 관찰합니다. 애니메이션은 Web Animations API로 실행해 요소의 클래스를 바꾸지 않습니다.

| 명칭 | 적용 |
|---|---|
| 01 버튼 프레스 | 버튼·링크 버튼·파일 선택 버튼 누름 시 축소(0.97) |
| 05 체크 | 체크박스·라디오 변경 시 짧은 확대 |
| 11 로딩 완료 | 저장/다운로드 버튼이 나타나거나 활성화될 때(병합 결과 저장 링크 포함) 팝 + 강조 링 |
| 12 셰이크 | 오류 문구 표시, `.error`·`.bad` 상태 진입 시 좌우 흔들림 |
| 상태 문구 갱신 | 안내 문구 변경 시 페이드(1.5초 안에 다시 바뀌는 문구는 생략) |
| 등장 | 결과·경고 카드 표시, 메인 도구 카드 순차 등장 |
| 진행 막대 | 막대 너비 변화를 부드럽게 |

`prefers-reduced-motion: reduce`이면 모든 모션을 끕니다. 한 번의 DOM 변경에서 움직이는 요소는 최대 8개입니다.

## 브라우저 저장 설정(localStorage)

| 키 | 내용 |
|---|---|
| `media-tools.mp4.subtitle-language` | MP4 Converter 선호 자막 언어 |
| `media-tools.m3u8.audio-language` | M3U8 to MP4 선호 음성 언어 |
| `media-tools.m3u8.faststart` | M3U8 to MP4 faststart 체크 상태 |
| `media-tools.merger.gap` | Image Vertical Merger 이미지 간격 |
| `media-tools.zip-pdf.to-jpeg` | ZIP to PDF ‘JPEG 외 이미지를 JPEG로 변환’ 체크 상태 |
| `media-tools.numbering.sort-order` | Image Numbering 이름 정렬 방향(`asc`·`desc`) |
