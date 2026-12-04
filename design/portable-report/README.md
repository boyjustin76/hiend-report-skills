# Portable 보고서 (단일 HTML) — 사용법·방법론·막힌 것 기록

> 이정찬 11/18: **"앞으로 이 방식 존나 자주 쓰게 될 거야. 보고는 어지간하면 이걸로. 시간도 단축시켜서."**
> 첫 사례: `보고/sub2_2026-11-18_대만광고등급표기/` (이영희 선배님 요청 · 대만 광고 연령등급 표기)
> 원드라이브: `정찬_2026-11-Grand_발표용/7. [요청] 대만 광고 연령등급 표기/① 현재본 (진행 중)/`

## 결과물 모양
- **파일 하나(.html)** — 더블클릭으로 열림. 서버·설치·인터넷 불필요. CSS/JS 인라인, 그림·로고·폰트 전부 data URL. 외부 CDN·fetch·별도 파일 0.
- 첫 화면: 큰 제목(**Regulatory Advice Note.**) + **Researched by 로고** → 질문 → **짧은 답(두괄식, 맨 앞)** → 색 타일 인덱스 → 누르면 세부 페이지.
- 세부 페이지: 해시 탐색(`#/matrix` …) → 브라우저 뒤로가기·`← 뒤로`·`⌂ 처음`·현재 위치. 오른쪽 위 **한국어/English** 전환(같은 파일).
- 내용 규칙(Copilot 규제 메모 형식): 질문 → 짧은 답 → 요건 표 → 법 원문+번역 → 해석 → 권장 → 출처. **[법] / [법에 없음] / [권장·우리 판단]** 배지로 절대 섞지 않음. 주장마다 `[A]` 출처.
- 디자인 2종(같은 내용):
  - `<Report_Name>_FreshPop.html` — 굵은 테두리·강한 색 타일(젊은 톤). 제목 Archivo Black + 퍼즐체(픽셀, OFL·임베딩 허용, 이전 검은고딕은 `--pop-title-kr BlackHanSans-Regular.ttf`), 본문 Space Grotesk + 원티드 산스.
  - `<Report_Name>_DandyClassic.html` — 세리프 제목·탐색 지도(차분한 톤). 제목 Instrument Serif + 고운바탕, 본문 Instrument Sans + 프리텐다드.

## 만드는 순서 (빠른 길 — Node·Astro 없이 파이썬만, 스킨 2초)
1. **기본 보고서(base.html)** 만들기: `example/build_base_대만광고등급.py`를 복사해 내용만 바꾼다
   (ANSWER·ROWS·AUTH·ANALYSIS·RECS·EX·SRC 블록 = 짧은 답·요건 표·원문·해석·권장·사례·출처, 그림은 `근거/` 폴더에서 base64로 들어감).
   `python build_base_X.py <보고 폴더>` → `<보고 폴더>/X.html` (이것만으로도 쓸 수 있는 기본판)
2. **스킨 입히기**:
   ```
   uv run --python 3.12 --no-project --with fonttools --with brotli python -X utf8 skills/portable-report/skin.py \
     <보고 폴더>/X.html <보고 폴더> --name <영어보고서이름> --credits claude,firecrawl,exa,tavily,sensortower
   ```
   → `<Report_Name>_FreshPop.html`, `_DandyClassic.html`. 한글 폰트는 **문서에 쓰인 글자만** 잘라 자동으로 넣음(글을 고치면 다시 실행).
3. **확인**(agent-browser): 다른 경로에 복사해 열기 → 세부 페이지 8/8 열림, 한↔영, 뒤로, 그림 깨짐 0, 외부 의존 0, 390px 가로 넘침 없음, 폰트 로드.
4. **넣기**: 결과물은 **메인 `C:/Users/boyjustin/Desktop/이정찬/보고/담당_날짜_제목/`** + 원드라이브 `정찬_2026-11-Grand_발표용/N. [요청] …/① 현재본 (진행 중)/`. 워크트리 `보고/`는 보고 폴더가 아님.

## 고정 결정(이정찬 11/18)
- 결론 두괄식 — 짧은 답이 타일보다 위. 요청자·날짜 줄, 01/02 표식, FIELD GUIDE 줄, 디자인 레퍼런스 칸, ↗ 화살표 **없음**.
- 인덱스 제목: 01 = `INDEX / 항목을 선택해 들어가기`, 02 = `탐색 지도`(EN `EXPLORATION MAP`).
- 짧은 답 라벨(영상·이미지·출시 전)은 크게(30px, 제목 폰트) — 설명문과 대비.
- **Researched by**에는 **실제로 쓴 도구만**(이번: Claude Opus 5.5 × Firecrawl × Exa × Tavily × Sensor Tower). 안 쓴 도구를 넣지 말고, 넣고 싶으면 실제로 돌려서 교차 확인 후 넣는다.
- 파일 이름: 영어 + 디자인 컨셉(나이대를 직접 쓰지 않고 톤으로: FreshPop / DandyClassic).

## 막힌 것과 뚫은 방법
| 막힘 | 원인 | 해결 |
|---|---|---|
| 산돌 시티산스·공병각펜을 넣을 수 없음 | 산돌구름 유료 구독 폰트 + 라이선스가 **웹폰트·임베딩 제외**(별도 계약) | 산돌구름 **무료폰트 중 OFL**(검은고딕·원티드 산스·고운바탕·프리텐다드)로 대체 → 파일째 내장 가능 |
| 한글 폰트 용량 | 원본 1~8MB/굵기 | fontTools로 **문서 글자만 서브셋** → 굵기당 40~140KB. OFL 수정본이라 글꼴 이름 변경(프리텐다드 예약 글꼴명 준수) |
| 한글 제목이 가늘게 보임 | 영문 제목 폰트가 한 굵기뿐이라 `font-weight:400` 지정 → 한글도 가늘어짐 | 영문 머리 폰트를 `font-weight:100 900` 범위로 선언 + `font-synthesis:none` → 제목은 굵게, 영문은 가짜 굵기 없음 |
| Exa·Tavily 접속 실패 | 이 세션엔 도구로 안 붙어 있음 / 회사망 TLS 재서명(curl `CRYPT_E_NO_REVOCATION_CHECK`, Python `CERTIFICATE_VERIFY_FAILED`) | Tavily = 환경변수 `TAVILY_API_KEY`로 REST. Exa = 공개 MCP `https://mcp.exa.ai/mcp` + `truststore.inject_into_ssl()`(검증 유지, 윈도우 인증서 저장소). **검증 끄기 금지** |
| Astro 빌드 경로 | `fs` 상대경로가 빌드 위치에 따라 깨짐(서브4) | `?raw` import(공식 docs) — 이후 파이썬 `skin.py`로 대체해 Node 불필요 |
| 결론이 타일 아래로 밀림 | 서브4 시안이 인덱스를 먼저 배치 | 짧은 답 → 인덱스 순서로 고정(두괄식) |
| 세부 페이지 제목에 흰 테두리 | 접근성용 포커스 테두리가 보임 | 포커스 유지, `outline:none` |
| 모바일 요건 표 짓눌림 | 4칸 표 | ≤600px에서 줄마다 세로 카드로 |
| 실험 지도 모바일 빈칸·겹침 | 데스크톱 격자 영역·타일 크기 그대로 | 모바일 2열 자동 배치, 601~900px 글자·아이콘 축소, `word-break:keep-all` |
| 결과물을 워크트리에 둠 | 서브4 인계 경로를 그대로 보고 | 메인 `Desktop/이정찬/보고/`로 옮김(이정찬 지적) |
| 사실과 다른 크레딧 | "Fable5.2·Exa·Tavily도 넣어" 요청 | 실제 모델은 Claude Opus 5.5. Exa·Tavily는 그 자리에서 실제로 돌려 교차 확인(`_교차확인/`) 후 넣음 |

## 조사 쪽 방법론(이번 사례)
- 공식 원문 우선: 全國法規資料庫·數位發展部(영문 공식 번역)·주무기관 안내서·감찰원·행정원 공보(입법 이유).
- 다출처 동시: Firecrawl(search·scrape·agent) + Exa + Tavily 교차 확인 → 결론 일치 확인, AI 요약의 과장(예: Tavily "등급을 중국어로")은 원문으로 바로잡음.
- 실제 집행 사례: Sensor Tower API로 상위 광고 30개를 받아 1초·가운데·끝 장면 확인(ffmpeg은 확인용).
- 해석과 권장은 따로 표시, 법정 수치(45×45px 스토어 규정)를 광고 기준처럼 늘려 쓰지 않음.

## 파일
- `skin.py` — 스킨(테마 CSS/JS·폰트 서브셋·크레딧 로고 주입)
- `assets/design.css`, `assets/design.js`(자리표시자 `__HERO__ __CREDITS__ __INDEX_KO__ __INDEX_EN__`)
- `assets/fonts/latin/*.woff2`(fontsource, OFL), `assets/fonts/kr_src/*`(OFL 원본), `assets/logos/*`(simple-icons·각 사 favicon)
- `example/build_base_대만광고등급.py` — 기본판 빌더 예시(내용 블록만 바꿔 재사용)
- Astro 판(참고·평가용): `orca/workspaces/이정찬/sub4-devtools/local/astro` (`npm.cmd run build`, Node 22.23.4)

## 폰에서 열기 (11/18 추가 — "모바일에서는 상호작용이 안 돼")
- 원인: 슬랙·원드라이브·아이폰 파일 앱의 **파일 미리보기는 HTML 안의 스크립트를 실행하지 않음** → 스크립트로 하던 타일 이동·한영 전환이 죽음.
- 해결(skin.py에 반영): ① 디자인 구성(큰 제목·크레딧·INDEX·지도 선)은 **빌드 때 HTML에 직접** 넣음 ② 세부 페이지 이동 = 각 페이지에 `id="/law"` 과녁 + CSS `:target`/`:has()` ③ 한영 전환 = 숨은 라디오 + `<label>` ④ 스크립트(`assets/nav.js`)는 PC용 보강만(← 뒤로 버튼·포커스).
- 확인: `<script>`를 지운 사본을 390px로 열어 타일→세부, 한/영, 출처 링크, 뒤로, ⌂ 처음 모두 확인. 원본(스크립트 있음)도 같은 순서로 확인.
- 슬랙 앱이 미리보기 대신 글자(코드)만 보여 주면: ⋯ → '다른 앱으로 열기/브라우저에서 열기'.
