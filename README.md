# Media Tools

브라우저 안에서만 처리하는 개인용 미디어 도구 모음입니다. GitHub Pages: https://7nkfy4h9m2-sudo.github.io/media-tools/

| 페이지 | 기능 |
|---|---|
| `index.html` | 도구 목록 · 오프라인 다운로드 |
| `webp-converter.html` | 이미지(WebP·JPEG·PNG/APNG·GIF·BMP) → PNG/GIF |
| `image-vertical-merger.html` | 이미지 세로 병합(PNG) |
| `mp4.html` | 동영상·애니메이션 WebP → MP4, 자막 합성(libass) |
| `image-numbering.html` | 폴더별 이미지 일련번호 ZIP |
| `m3u8-mp4.html` | m3u8(HLS) → MP4(재인코딩 없음) |

## 구조

- 각 도구는 **단일 HTML**(CSS·JS 인라인)이므로 그대로 저장해 오프라인으로 열 수 있습니다.
- `libass/*.b64.txt`: MP4 Converter의 자막 엔진(libass-wasm 4.1.0). 온라인 페이지는 필요할 때 이 파일을 불러옵니다.
- `ffmpeg/`: MP4 Converter 소프트웨어 변환용 워커·래퍼(@ffmpeg/core 0.12.10). wasm 본체는 CDN에서 받아 SHA-256으로 검증합니다.
- **MP4 Converter 오프라인 파일**(`mp4-offline.html`)은 저장소에 따로 두지 않습니다. 메인 화면의 ↓ 버튼을 누르면 `mp4.html`과 `libass/*.b64.txt`를 합쳐 브라우저에서 바로 만들어 저장합니다. 따라서 `mp4.html`만 고치면 오프라인 파일에도 자동 반영됩니다.

## 모션 레이어(마이크로 인터랙션)

- 모든 페이지의 `<style id="mt-motion">`·`<script id="mt-motion-js">` 블록은 **동일한 공통 코드**입니다. 고칠 때는 6개 파일을 같은 내용으로 맞춥니다.
- 기능 코드는 수정하지 않고 DOM 상태 변화(`hidden`·`class`·`disabled`·상태 문구)만 관찰해 피드백을 붙입니다.

| 명칭 | 적용 |
|---|---|
| 01 버튼 프레스 | 버튼·링크 버튼·파일 선택 버튼 누름 시 축소(0.97) |
| 05 체크 | 체크박스·라디오 변경 시 짧은 확대 |
| 11 로딩 완료 | 저장/다운로드 버튼이 나타나거나 활성화될 때(병합 결과 저장 링크 포함) 팝 + 강조 링 |
| 12 셰이크 | 오류 문구 표시, `.error`·`.bad` 상태 진입 시 좌우 흔들림 |
| 상태 문구 갱신 | 안내 문구 변경 시 페이드(1.5초 내 연속 갱신은 생략) |
| 등장 | 결과·경고 카드 표시, 메인 도구 카드 순차 등장 |
| 드롭 영역·진행 막대 | 드래그 오버 시 미세 확대, 진행 막대 너비 부드럽게 |

`prefers-reduced-motion: reduce`이면 모든 모션을 끕니다.

## 브라우저 저장 설정(localStorage)

| 키 | 내용 |
|---|---|
| `media-tools.mp4.subtitle-language` | MP4 Converter 선호 자막 언어 |
| `media-tools.m3u8.audio-language` | M3U8 to MP4 선호 음성 언어 |
| `media-tools.m3u8.faststart` | M3U8 to MP4 faststart 체크 상태 |
| `media-tools.merger.gap` | Image Vertical Merger 이미지 간격 |
