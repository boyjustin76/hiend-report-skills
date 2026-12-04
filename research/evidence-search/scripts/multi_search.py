# -*- coding: utf-8 -*-
"""같은 질문을 Tavily(REST) · Exa(공개 MCP) · arXiv(API)에 동시에 던져 raw.json 하나로 저장한다.
Firecrawl·웹 검색은 Claude 도구로 따로 부른다(이 스크립트 밖).

usage:
  uv run --python 3.12 --no-project --with requests --with truststore python -X utf8 -I multi_search.py \
      --queries queries.txt [--arxiv arxiv.txt] --out <폴더>
  queries.txt: 한 줄에 질문 하나(Tavily·Exa 공통). arxiv.txt: arXiv용 짧은 영어 키워드(선택).
  --ids 2509.09309,2606.00182 : arXiv 논문 번호로 초록만 받기(키워드 검색이 엉뚱할 때)

주의
- 회사망 TLS 재서명 때문에 truststore로 윈도우 인증서 저장소를 씀. 검증을 끄지 않는다.
- TAVILY_API_KEY 환경변수가 필요. Exa는 키 없이 공개 MCP(https://mcp.exa.ai/mcp).
- arXiv 'all:' 키워드 검색은 낱말을 OR로 섞어 엉뚱한 논문이 많이 나온다(2026-11-20 실측).
  쓸 만한 arXiv 논문은 Tavily 결과에서 arxiv.org 링크로 먼저 찾고 --ids로 초록을 받는 편이 낫다.
- 사내 자료(이름·채팅·메일)는 절대 질문에 넣지 않는다 — 외부 검색 서비스로 나간다.
"""
import argparse, json, os, pathlib, urllib.parse, xml.etree.ElementTree as ET
import truststore; truststore.inject_into_ssl()
import requests

ap = argparse.ArgumentParser()
ap.add_argument("--queries"); ap.add_argument("--arxiv"); ap.add_argument("--ids", default="")
ap.add_argument("--out", required=True); ap.add_argument("-n", type=int, default=6)
a = ap.parse_args()
OUT = pathlib.Path(a.out); OUT.mkdir(parents=True, exist_ok=True)
NS = {"a": "http://www.w3.org/2005/Atom"}

def lines(p): return [l.strip() for l in pathlib.Path(p).read_text(encoding="utf-8").splitlines() if l.strip()] if p else []

def tavily(q):
    r = requests.post("https://api.tavily.com/search", json={"api_key": os.environ["TAVILY_API_KEY"], "query": q, "max_results": a.n, "search_depth": "advanced"}, timeout=60)
    return [{"title": x.get("title"), "url": x.get("url"), "snip": (x.get("content") or "")[:600]} for x in r.json().get("results", [])]

def exa(q):
    h = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    body = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "web_search_exa", "arguments": {"query": q, "numResults": a.n}}}
    t = requests.post("https://mcp.exa.ai/mcp", json=body, headers=h, timeout=90).text
    if "data:" in t: t = [l[5:] for l in t.splitlines() if l.startswith("data:")][-1]
    j = json.loads(t)
    return "".join(c.get("text", "") for c in j.get("result", {}).get("content", []))[:8000]

def arx_entries(xml):
    out = []
    for e in ET.fromstring(xml).findall("a:entry", NS):
        out.append({"title": " ".join(e.find("a:title", NS).text.split()), "url": e.find("a:id", NS).text.strip(),
                    "date": e.find("a:published", NS).text[:10], "abstract": " ".join(e.find("a:summary", NS).text.split())})
    return out

def arxiv_q(q):
    u = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"search_query": "all:" + q, "max_results": a.n})
    return arx_entries(requests.get(u, timeout=60).text)

res = {"tavily": {}, "exa": {}, "arxiv": {}, "arxiv_ids": [], "errors": []}
for q in lines(a.queries):
    for name, f in (("tavily", tavily), ("exa", exa)):
        try: res[name][q] = f(q)
        except Exception as e: res["errors"].append(f"{name}:{q}:{e!r}"[:300])
for q in lines(a.arxiv):
    try: res["arxiv"][q] = arxiv_q(q)
    except Exception as e: res["errors"].append(f"arxiv:{q}:{e!r}"[:300])
if a.ids:
    try: res["arxiv_ids"] = arx_entries(requests.get("https://export.arxiv.org/api/query?id_list=" + a.ids, timeout=60).text)
    except Exception as e: res["errors"].append(f"arxiv-ids:{e!r}"[:300])

(OUT / "raw.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("tavily", sum(len(v) for v in res["tavily"].values()), "| exa", len(res["exa"]), "| arxiv", sum(len(v) for v in res["arxiv"].values()), "+ids", len(res["arxiv_ids"]), "| errors", len(res["errors"]))
for e in res["errors"][:5]: print("  !", e)
