# -*- coding: utf-8 -*-
"""보고서 content.json(찬반·결정·조사 공용) → 단일 HTML(외부 파일·CDN 없음, 라이트/다크, 390px 모바일 대응).

usage: uv run --python 3.12 --no-project python -X utf8 build_report.py content.json out.html

글 안의 표시
  [[k1,k2]]  → 출처 번호 [n] (sources의 키. 처음 나온 순서가 아니라 sources에 적은 순서로 번호가 붙음)
  [[?]]      → '추정' 배지(근거를 우리 상황에 옮긴 판단)
  **굵게**   → <b>굵게</b>
없는 키를 쓰면 빌드가 멈춘다(출처 없는 문장을 막기 위함).

content.json 뼈대(없는 칸은 그 절을 통째로 뺌) — 예시는 references/content_example.json
{
 "title": "...", "meta": "사내 전용 · 날짜 · 담당 · 읽는 분 · 목적",
 "question": "...", "answer": "...",
 "pros": ["**머리말** — 내용[[k]]", ...], "cons": [...], "mix": [...], "blind_spot": "...",
 "org": {"title": "1. ○○ — 맞나요?", "intro": "...", "head": ["자리","본 것","여쭤볼 말"], "rows": [["..","..",".."]],
         "seen_title": "...", "seen": [["관찰[[k]]", "질문?"]], "note": "..."},
 "duel": {"title": "2. 맞붙여 보기", "intro": "...", "rows": [["행동","찬성 근거","반대 근거","합친 안"]],
          "more": [{"summary": "반대 근거 더 보기", "items": ["**..** — ..[[k]]"]}]},
 "flow": {"title": "3. 진행 안", "rows": [["5분", "**누구**: 내용[[k]]"]]},
 "mail": {"title": "4. 사전 질문", "items": ["..[[k]]"], "note": "..."},
 "asks": {"title": "5. 정해 주실 것", "items": [["소개 방식", "질문?[[k]][[?]]"]]},
 "words": {"title": "6. 쓰지 않을 말", "intro": "..", "rows": [["프롬프트", "AI에게 하는 부탁 글"]]},
 "sources": {"key": ["이름", "https://... 또는 null(사내 자료)"]},
 "footer": "합친 원본·조사 도구(실제로 쓴 것만)·보관 위치"
}
"""
import html, json, re, sys, pathlib

src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
C = json.loads(src.read_text(encoding="utf-8"))
SRC = C["sources"]; KEYS = list(SRC)
GUESS = "<b class='tg g'>추정</b>"

def fmt(s):
    if s is None: return ""
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    def cite(m):
        body = m.group(1).strip()
        if body == "?": return GUESS
        parts = []
        for k in [x.strip() for x in body.split(",") if x.strip()]:
            if k not in SRC: raise SystemExit(f"출처 키 없음: {k!r} — sources에 먼저 넣을 것")
            n = KEYS.index(k) + 1
            parts.append(f"<a class='ct' href='#s{n}' title='{html.escape(SRC[k][0], quote=True)}'>[{n}]</a>")
        return "".join(parts)
    return re.sub(r"\[\[(.+?)\]\]", cite, s)

def ul(items, cls=""): return f"<ul class='{cls}'>" + "".join(f"<li>{fmt(i)}</li>" for i in items) + "</ul>"
TOC = []
def h2(id_, title): TOC.append((id_, title)); return f"<h2 id='{id_}'>{html.escape(title)}</h2>"

parts = []
# 요약
if C.get("answer"):
    three = ""
    if C.get("pros") or C.get("cons") or C.get("mix"):
        cols = [("p", "<b class='tg p'>찬성 근거</b> 잘 됐다는 것", C.get("pros")), ("n", "<b class='tg n'>반대 근거</b> 삐끗하는 곳", C.get("cons")), ("m", "<b class='tg m'>합친 안</b> 이렇게 합칩니다", C.get("mix"))]
        three = "<div class='three'>" + "".join(f"<div class='card {k}'><h3>{t}</h3>{ul(v or [])}</div>" for k, t, v in cols if v) + "</div>"
    TOC.append(("sum", "요약"))
    parts.append(f"""<section id="sum" class="card hero" aria-labelledby="sum-h"><h2 id="sum-h" style="margin-top:0">요약</h2>
<p><b>질문</b> — {fmt(C.get('question'))}</p><p><b>짧은 답</b> — {fmt(C['answer'])}</p>{three}
{f"<p class='note'>{fmt(C['blind_spot'])}</p>" if C.get('blind_spot') else ''}</section>""")
# 조직·사람(질문 꼴)
if C.get("org"):
    o = C["org"]; hd = o.get("head", ["자리", "본 것", "여쭤볼 말"])
    rows = "".join(f"<tr><th scope='row'>{fmt(r[0])}</th>" + "".join(f"<td>{fmt(x)}</td>" for x in r[1:]) + "</tr>" for r in o.get("rows", []))
    seen = ""
    if o.get("seen"):
        seen = f"<h3>{html.escape(o.get('seen_title', '자료에서 보인 것 — 맞나요?'))}</h3><ul class='seen'>" + "".join(f"<li><b>{fmt(q)}</b> {fmt(s)}</li>" for s, q in o["seen"]) + "</ul>"
    parts.append(h2("org", o.get("title", "1. 사람·조직 — 맞나요?")) + f"<p>{fmt(o.get('intro'))}</p><table><thead><tr>" + "".join(f"<th>{html.escape(h)}</th>" for h in hd) + f"</tr></thead><tbody>{rows}</tbody></table>{seen}" + (f"<p class='note'>{fmt(o['note'])}</p>" if o.get("note") else ""))
# 맞붙여 보기
if C.get("duel"):
    d = C["duel"]
    rows = "".join(f"<tr><th scope='row'>{fmt(t)}</th><td>{fmt(p)}</td><td>{fmt(n)}</td><td class='mix'>{fmt(m)}</td></tr>" for t, p, n, m in d["rows"])
    more = "".join(f"<details><summary>{html.escape(x['summary'])}</summary>{ul(x['items'])}</details>" for x in d.get("more", []))
    parts.append(h2("duel", d.get("title", "2. 맞붙여 보기 — 찬성·반대·합친 안")) + f"<p>{fmt(d.get('intro'))}</p><table class='duel'><thead><tr><th>행동</th><th>찬성 근거</th><th>반대 근거</th><th>합친 안</th></tr></thead><tbody>{rows}</tbody></table>{more}")
if C.get("flow"):
    f_ = C["flow"]; parts.append(h2("flow", f_.get("title", "진행 안")) + "<ol class='flow'>" + "".join(f"<li><b class='t'>{html.escape(t)}</b><span>{fmt(x)}</span></li>" for t, x in f_["rows"]) + "</ol>")
if C.get("mail"):
    m = C["mail"]; parts.append(h2("mail", m.get("title", "사전 질문")) + "<ol class='card numbered'>" + "".join(f"<li>{fmt(i)}</li>" for i in m["items"]) + "</ol>" + (f"<p class='note'>{fmt(m['note'])}</p>" if m.get("note") else ""))
if C.get("asks"):
    s = C["asks"]; parts.append(h2("ask", s.get("title", "정해 주실 것")) + "<ol class='card numbered'>" + "".join(f"<li><b>{html.escape(t)}</b> — {fmt(x)}</li>" for t, x in s["items"]) + "</ol>")
if C.get("words"):
    w = C["words"]; parts.append(h2("words", w.get("title", "쓰지 않을 말")) + (f"<p>{fmt(w.get('intro'))}</p>" if w.get("intro") else "") + "<table class='words'><thead><tr><th>쓰지 않을 말</th><th>대신 쓸 말</th></tr></thead><tbody>" + "".join(f"<tr><td>{html.escape(a)}</td><td>{html.escape(b)}</td></tr>" for a, b in w["rows"]) + "</tbody></table>")
TOC.append(("src", "출처"))
srcs = "".join(f"<li id='s{i}'><b>[{i}]</b> {html.escape(n)}" + (f" — <a href='{html.escape(u, quote=True)}' target='_blank' rel='noopener'>{html.escape(n.split(',')[0])} 원문 열기</a><br><span class='url'>{html.escape(u)}</span>" if u else " <span class='note'>(사내 자료)</span>") + "</li>" for i, (n, u) in enumerate(SRC.values(), 1))
parts.append(f"<h2 id='src'>출처</h2><ol class='src'>{srcs}</ol>" + (f"<p class='note'>{fmt(C['footer'])}</p>" if C.get("footer") else ""))

toc = "<nav class='toc card' aria-label='목차'><b>목차</b><ul>" + "".join(f"<li><a href='#{a}'>{html.escape(t)}</a></li>" for a, t in TOC) + "</ul></nav>"
body = parts[0] + toc + "".join(parts[1:]) if C.get("answer") else toc + "".join(parts)

CSS = """:root{--ink:#1c1c20;--sub:#5f5f69;--line:#e3e3e8;--bg:#f6f5f1;--card:#fff;--pro:#1f7a4d;--pro-bg:#e8f5ee;--con:#b3261e;--con-bg:#fdecea;--mix:#2f5bd3;--mix-bg:#eaf0fd;--gs:#8a6d00}
@media (prefers-color-scheme:dark){:root{--ink:#ececf1;--sub:#a5a5b0;--line:#33333b;--bg:#16161a;--card:#202026;--pro:#5fd39a;--pro-bg:#173326;--con:#ff8a80;--con-bg:#3a1c1a;--mix:#8fb0ff;--mix-bg:#1c2640;--gs:#e0c24f}}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.7 'Pretendard','Malgun Gothic',system-ui,sans-serif;word-break:keep-all}
.wrap{max-width:1000px;margin:0 auto;padding:24px 16px 64px}h1{font-size:27px;margin:0;line-height:1.3}h2{font-size:20px;margin:40px 0 10px;scroll-margin-top:12px}h3{font-size:16px;margin:16px 0 6px}
.meta{color:var(--sub);font-size:13.5px;margin:6px 0 16px}.note{color:var(--sub);font-size:13px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 18px}.hero{border:2px solid var(--ink)}.hero p{margin:8px 0}.toc{margin-top:14px}.toc ul{margin:6px 0;padding-left:0;list-style:none}.toc li{margin:3px 0}.toc a{color:var(--ink)}
.three{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin-top:12px}.three .card{border-top:5px solid}.three .p{border-top-color:var(--pro)}.three .n{border-top-color:var(--con)}.three .m{border-top-color:var(--mix)}.three h3{margin:0 0 4px}.three ul{margin:4px 0;padding-left:18px;font-size:15px}.three li{margin:4px 0}
.tg{display:inline-block;font-size:11.5px;font-weight:800;padding:0 7px;border-radius:4px;vertical-align:1px;white-space:nowrap}.tg.p{background:var(--pro-bg);color:var(--pro)}.tg.n{background:var(--con-bg);color:var(--con)}.tg.m{background:var(--mix-bg);color:var(--mix)}.tg.g{background:transparent;color:var(--gs);border:1px solid var(--gs);margin-left:3px}
.ct{font-size:12px;color:var(--mix);text-decoration:none;vertical-align:2px;margin-left:1px}a:focus-visible{outline:2px solid var(--mix);outline-offset:2px}
table{width:100%;border-collapse:collapse;background:var(--card);border-radius:12px;overflow:hidden;font-size:14.5px}thead th{background:var(--ink);color:var(--bg);text-align:left;padding:9px 10px;font-size:13px}
tbody th{text-align:left;padding:10px;vertical-align:top;white-space:nowrap;border-top:1px solid var(--line)}td{padding:10px;border-top:1px solid var(--line);vertical-align:top}td.mix{background:var(--mix-bg)}
.duel thead th:nth-child(2){background:var(--pro)}.duel thead th:nth-child(3){background:var(--con)}.duel thead th:nth-child(4){background:var(--mix)}
ol.flow{list-style:none;padding:0;margin:0;display:grid;gap:6px}ol.flow li{display:grid;grid-template-columns:70px 1fr;gap:10px;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:9px 14px}ol.flow b.t{color:var(--mix)}
ol.numbered{padding-left:36px}ol.numbered li{margin:5px 0}ul.seen{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 16px 12px 34px}ul.seen li{margin:6px 0}
details{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 16px;margin-top:8px}summary{cursor:pointer;font-weight:700}details li{margin:5px 0;font-size:15px}
.words td:first-child{color:var(--con);text-decoration:line-through}
ol.src{list-style:none;padding:0}ol.src li{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:8px 12px;margin-bottom:6px;font-size:13.5px}ol.src a{color:var(--mix)}.url{color:var(--sub);font-size:12px;word-break:break-all}
@media(max-width:760px){.three{grid-template-columns:1fr}table,thead,tbody,tr,th,td{display:block}thead{display:none}tr{border-top:2px solid var(--line);padding:4px 0}td,tbody th{border:0;padding:3px 10px;white-space:normal}
.duel td:nth-of-type(1)::before{content:'찬성 근거 — ';font-weight:700;color:var(--pro)}.duel td:nth-of-type(2)::before{content:'반대 근거 — ';font-weight:700;color:var(--con)}.duel td:nth-of-type(3)::before{content:'합친 안 — ';font-weight:700;color:var(--mix)}}"""

doc = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(C['title'])}</title><style>{CSS}</style></head><body><div class="wrap">
<h1>{html.escape(C['title'])}</h1><p class="meta">{fmt(C.get('meta'))} · 대괄호 [번호]는 맨 아래 출처, {GUESS}는 근거를 우리 상황에 옮긴 판단</p>
{body}</div></body></html>"""
out.write_text(doc, encoding="utf-8")
unused = [k for k in KEYS if f"#s{KEYS.index(k)+1}'" not in doc]
print("built", out, f"{len(doc)/1e3:.0f}KB", len(KEYS), "sources", ("| 본문에서 안 쓴 출처: " + ", ".join(unused)) if unused else "")
