"""portable 보고서 '스킨' — 기본 보고서 HTML(타일 인덱스·해시 탐색·한영 전환) 하나에 디자인 테마·폰트·Researched by 로고를 입혀
   더블클릭으로 오프라인에서 열리는 단일 HTML을 만든다. Node·Astro 불필요(Astro 판과 같은 결과를 파이썬으로).

usage (python = uv 3.12, --with fonttools --with brotli):
  python skin.py <base.html> <out_dir> [--themes neo,explore] [--hero "Regulatory<br><em>Advice Note.</em>"]
                 [--credits claude,firecrawl,exa,tavily,sensortower] [--name 보고서이름]
  → <out_dir>/01_네오브루탈리즘.html, 02_실험적탐색.html

기본 보고서(base.html) 요건 — example/build_base_대만광고등급.py 가 만드는 구조 그대로:
  .home(h1, .sub, .q, .ans, .tiles>a.tile.t-<id>, .foot) · section.page#p-<id> · #back · #bko/#ben · .ko/.en 두 언어 span
  타일 id 8개(matrix law analysis reco evidence mark enf sources)는 탐색 지도 배치(CSS)와 연결됨. 다른 id를 쓰면 design.css의 .t-* 배치를 추가할 것.
폰트(전부 SIL OFL): 영문 fontsource 라틴, 한글 산돌구름 무료폰트 중 OFL(검은고딕·원티드 산스·고운바탕·프리텐다드)을
  '문서에 쓰인 글자만' 잘라 이름을 바꿔 내장(프리텐다드 예약 글꼴명 준수). 산돌 유료 폰트는 웹폰트·임베딩 별도 계약이라 쓰지 않음.
"""
import argparse, base64, json, pathlib, re, sys, io
from fontTools import subset
from fontTools.ttLib import TTFont

K = pathlib.Path(__file__).resolve().parent; A = K / "assets"
ap = argparse.ArgumentParser()
ap.add_argument("base"); ap.add_argument("out")
ap.add_argument("--themes", default="neo,explore")
ap.add_argument("--hero", default="Regulatory<br><em>Advice Note.</em>")
ap.add_argument("--credits", default="claude,firecrawl,exa,tavily,sensortower")
ap.add_argument("--name", default="")
ap.add_argument("--pop-title-latin", default="same", help="FreshPop 영문 제목: same = 한글 제목 폰트(퍼즐체)로 영문도, archivo = Archivo Black")
ap.add_argument("--pop-h1-kr", default="BlackHanSans-Regular.ttf", help="FreshPop 첫 화면 보고서 제목(h1) 한글 폰트 — 원래 검은고딕 유지(이정찬 11/18)")
ap.add_argument("--pop-title-kr", default="PuzzleSans.ttf", help="FreshPop 한글 제목 폰트(kr_src 파일명). 이전 기본 = BlackHanSans-Regular.ttf(검은고딕)")
a = ap.parse_args()
src = pathlib.Path(a.base).read_text(encoding="utf-8"); out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
css = (A / "design.css").read_text(encoding="utf-8"); js0 = (A / "design.js").read_text(encoding="utf-8")

# ---- Researched by (실제로 쓴 도구만 넣을 것) ----
LOGO = {"claude": ("claude.svg", "Claude Opus 5.5", "#D97757"), "firecrawl": ("firecrawl.png", "Firecrawl", None), "exa": ("exa.png", "Exa", None),
        "tavily": ("tavily.svg", "Tavily", None), "sensortower": ("sensortower.svg", "Sensor Tower", None), "vercel": ("vercel.svg", "agent-browser", "#111")}
def logo(fn, color):
    p = A / "logos" / fn
    if fn.endswith(".svg"):
        s = p.read_text(encoding="utf-8")
        if color: s = s.replace("<svg ", f'<svg fill="{color}" ', 1)
        return "data:image/svg+xml;base64," + base64.b64encode(s.encode()).decode()
    return "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode()
chips = "<span class='cr-x'>×</span>".join(f"<span class='cr-i'><img src='{logo(LOGO[k][0], LOGO[k][2])}' alt=''>{LOGO[k][1]}</span>" for k in a.credits.split(",") if k)
credits = f"<div class='credits'><span class='cr-by'>Researched by</span><div class='cr-row'>{chips}</div></div>"

# ---- 한글 폰트: 문서 글자만 잘라 woff2로 ----
text = re.sub(r"data:[^'\")]+", "", src) + js0
HANGUL = "".join(sorted({c for c in text if '가' <= c <= '힣' or 'ㄱ' <= c <= 'ㆎ' or '　' <= c <= '〿' or c == '·'}))
LATIN = "".join(sorted({chr(i) for i in range(0x20, 0x7f)} | {c for c in text + a.hero if 0xa0 <= ord(c) < 0x3000}))
def kr(fn, fam, extra=""):
    f = TTFont(A / "fonts" / "kr_src" / fn)
    o = subset.Options(); o.flavor = "woff2"; o.layout_features = ["*"]; o.name_IDs = ["*"]
    s = subset.Subsetter(o); s.populate(text=HANGUL + extra); s.subset(f)
    st = "Bold" if "Bold" in fn else "Regular"
    for r in f["name"].names:
        if r.nameID in (1, 16): r.string = fam
        elif r.nameID == 4: r.string = f"{fam} {st}"
        elif r.nameID == 6: r.string = fam.replace(" ", "") + "-" + st
    b = io.BytesIO(); f.save(b); return b.getvalue()
LAT = "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+2074,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD"
HAN = "U+1100-11FF,U+3000-303F,U+3130-318F,U+AC00-D7A3,U+00B7"
def face(fam, data, w, s="normal", rng=LAT):
    return f"@font-face{{font-family:'{fam}';src:url(data:font/woff2;base64,{base64.b64encode(data).decode()}) format('woff2');font-weight:{w};font-style:{s};font-display:swap;unicode-range:{rng}}}\n"
lat = lambda n: (A / "fonts" / "latin" / f"{n}.woff2").read_bytes()
THEME = {
    "neo": dict(pre="NB", file="FreshPop.html", idx=("INDEX / 항목을 선택해 들어가기", "INDEX / CHOOSE A TOPIC"),
                lat=[("NB Head", "archivo-black-latin-400-normal", "100 900", "normal"), ("NB Body", "space-grotesk-latin-400-normal", 400, "normal"),
                     ("NB Body", "space-grotesk-latin-700-normal", 700, "normal"), ("NB Mono", "space-mono-latin-400-normal", 400, "normal"), ("NB Mono", "space-mono-latin-700-normal", 700, "normal")],
                kr=[(a.pop_title_kr, "NB Title KR", "100 900"), ("WantedSans-Regular.otf", "NB Body KR", 400), ("WantedSans-Bold.otf", "NB Body KR", 700)]),
    "explore": dict(pre="EX", file="DandyClassic.html", idx=("탐색 지도", "EXPLORATION MAP"),
                    lat=[("EX Head", "instrument-serif-latin-400-normal", "100 900", "normal"), ("EX Head", "instrument-serif-latin-400-italic", "100 900", "italic"),
                         ("EX Body", "instrument-sans-latin-400-normal", 400, "normal"), ("EX Body", "instrument-sans-latin-700-normal", 700, "normal"), ("EX Mono", "ibm-plex-mono-latin-400-normal", 400, "normal")],
                    kr=[("GowunBatang-Bold.ttf", "EX Title KR", "100 900"), ("Pretendard-Regular.otf", "EX Body KR", 400), ("Pretendard-Bold.otf", "EX Body KR", 700)]),
}
FB = "'Malgun Gothic','Apple SD Gothic Neo',sans-serif"
for t in a.themes.split(","):
    T = THEME[t]; p = f"html[data-design={'neo' if t == 'neo' else 'explore'}]"; pre = T["pre"]
    allin = t == "neo" and a.pop_title_latin == "same"  # 제목 폰트 하나(퍼즐체)로 한글·영문 모두
    fc = "/* 폰트 전부 SIL OFL 1.1 */\n" + "".join(face(f, lat(n), w, s) for f, n, w, s in T["lat"]) + "".join(
        face(fam, kr(fn, fam, LATIN if (allin and "Title" in fam) else ""), w, rng=(HAN + "," + LAT) if (allin and "Title" in fam) else HAN) for fn, fam, w in T["kr"])
    hd = f"'{pre} Title KR','{pre} Head'" if allin else f"'{pre} Head','{pre} Title KR'"
    H = ",".join(f"{p} {x}" for x in ["h1", "h2", "h3", ".tile .tt", ".ak", ".art .at", ".design-note b", ".stat b", "ol.rec li>b"])
    fc += f"{p} body{{font-family:'{pre} Body','{pre} Body KR',{FB}}}\n{H}{{font-family:{hd},{FB};font-synthesis:none}}\n"
    fc += f"{p} .design-word{{font-family:'{pre} Head','{pre} Title KR',{FB}!important;font-weight:400}}\n"  # 큰 영문 제목(Regulatory Advice Note.)은 원래 폰트 유지(이정찬 11/18)
    if t == "neo" and a.pop_h1_kr != a.pop_title_kr:  # 그 아래 보고서 제목(h1)도 원래(Archivo Black + 검은고딕)
        fc += face("NB H1 KR", kr(a.pop_h1_kr, "NB H1 KR"), "100 900", rng=HAN)
        fc += f"{p} .home h1{{font-family:'{pre} Head','NB H1 KR',{FB}!important}}\n"
    fc += f"{p} .design-label,{p} .section-label,{p} .tile .tn,{p} .ph .tn,{p} .cite{{font-family:'{pre} Mono',Consolas,monospace!important}}\n"
    fc += "html[data-design=explore] .design-word{font-style:italic}html[data-design=explore] .design-word em{font-style:normal}.zh{font-family:'Microsoft JhengHei','PingFang TC','Noto Sans TC',serif!important}\n"
    # ---- 화면 구성은 빌드 때 HTML에 직접(스크립트 없이도 보이게 — 폰 파일 미리보기는 스크립트를 안 돌림, 이정찬 11/18) ----
    html = src.replace('<html lang="ko"', f'<html data-design="{"neo" if t == "neo" else "explore"}" lang="ko"', 1)
    html = re.sub(r'<p class="sub">.*?</p>', "", html, count=1, flags=re.S)  # 요청자·날짜 줄 삭제
    hero = f'<div class="design-hero"><div class="design-word">{a.hero}</div><div class="design-note">{credits}</div></div>'
    html = html.replace('<div class="home">', '<div class="home">' + hero, 1)
    label = f'<div class="section-label"><span class="ko">{T["idx"][0]}</span><span class="en">{T["idx"][1]}</span></div>'
    MAP = ('<svg class="map-lines" viewBox="0 0 1200 650" preserveAspectRatio="none" aria-hidden="true"><g fill="none" stroke="#537562" stroke-width="2" stroke-dasharray="5 8">'
           '<path d="M150 120Q300 200 470 100T980 140Q1130 230 1110 390T860 560L600 340L400 560L160 390L150 120M470 100L600 340L980 140M160 390L600 340L1110 390"/></g>'
           '<g fill="#c04a25"><circle cx="270" cy="150" r="5"/><circle cx="790" cy="218" r="5"/><circle cx="700" cy="445" r="5"/></g></svg>') if t == "explore" else ""
    html = html.replace('<div class="tiles">', label + '<div class="tiles">' + MAP, 1)
    # 스크립트 없이 이동: 각 세부 페이지에 '#/<id>' 과녁을 두고 CSS :target으로 보이기
    html = re.sub(r"<section class='page' id='p-([a-z0-9_-]+)'>", lambda m: f"<section class='page' id='p-{m[1]}'><i class='tgt' id='/{m[1]}'></i>", html)
    # 스크립트 없이 한영 전환: 라디오 + label
    html = html.replace("<body>", "<body><input type='radio' name='lang' id='lang-ko' class='lr' checked><input type='radio' name='lang' id='lang-en' class='lr'>", 1)
    html = html.replace('<button class="btn" id="bko">한국어</button><button class="btn" id="ben">English</button>',
                        '<label class="btn" id="bko" for="lang-ko">한국어</label><label class="btn" id="ben" for="lang-en">English</label>', 1)
    NOJS = (".lr{position:absolute;opacity:0;pointer-events:none;width:0;height:0}.tgt{display:block;position:relative;top:-80px;height:0}"
            ".page:has(> .tgt:target){display:block}.wrap:has(.tgt:target) .home{display:none}#back{visibility:hidden}"
            "body:has(#lang-en:checked) .ko{display:none!important}body:has(#lang-en:checked) .en{display:revert!important}"
            "body:has(#lang-ko:checked) .en{display:none}body:has(#lang-ko:checked) .ko{display:revert}"
            "label.btn{cursor:pointer;user-select:none}body:has(#lang-ko:checked) #bko,body:has(#lang-en:checked) #ben{background:var(--ink)!important;color:#fff!important;border-color:var(--ink)!important}")
    html = html.replace("</head>", f"<style>{css}</style><style>{fc}</style><style>{NOJS}</style></head>", 1).replace("</body>", f"<script>{(A / 'nav.js').read_text(encoding='utf-8')}</script></body>", 1)
    fn = (a.name + "_" if a.name else "") + T["file"]
    (out / fn).write_text(html, encoding="utf-8"); print("built", out / fn, f"{len(html)/1e6:.2f}MB", f"한글 {len(HANGUL)}자")
