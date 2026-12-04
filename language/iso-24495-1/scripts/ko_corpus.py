# -*- coding: utf-8 -*-
"""국립국어원 '모두의 말뭉치'로 한국어 어법(어휘·문법·문장 틀)을 점검한다. 모든 처리는 이 PC 안에서만.

명령
  build  : 말뭉치 zip → 통계 DB(sqlite)
           uv run --python 3.12 --no-project --with kiwipiepy python -X utf8 -I ko_corpus.py build \
               --zip <NIKL_WRITTEN_*.zip> [--zip <NIKL_MP_*.zip> ...] --db <ko_usage.sqlite> [--max-sent 300000]  (zip마다)
  check  : 글(텍스트 파일, 한 줄 = 한 문장 또는 문단) → 어색한 후보 목록(마크다운)
           ... ko_corpus.py check --db <db> --in <글.txt> --out <결과.md>
  freq   : 표현 몇 개의 말뭉치 빈도를 바로 비교(고칠 말 고를 때)
           ... ko_corpus.py freq --db <db> "평가가 갈렸다" "평가가 엇갈렸다"

세 가지를 본다
  1) 어휘  : 낱말(어절) 빈도, 어절 두 개 짝(연어) 빈도 — 말뭉치에 드물거나 없는 짝
  2) 문법  : 형태소(형태/품사) 2·3개 결합 빈도 — 조사·어미·보조용언 결합이 말뭉치에 없는 것
  3) 문장 틀: 문장 끝 형태소 4개 패턴(예: 보/VV+었/EP+습니다/EF+./SF) 빈도
'후보'일 뿐이다. 고유명사·외래어·숫자·새 말(AI·LQA 등)은 드문 게 정상이라 거른다. 최종 판단은 사람이(또는 Claude가) 문맥을 보고 한다.

형태소 분석: kiwipiepy(Kiwi, 로컬). 말뭉치 문장도 같은 분석기로 나눠 기준을 맞춘다.
"""
import argparse, json, re, sqlite3, sys, zipfile, collections, pathlib

def kiwi():
    from kiwipiepy import Kiwi
    return Kiwi(num_workers=-1)

SKIP_TAGS = {"SL", "SH", "SN", "NNP", "SW", "SO", "SS", "SE", "SP", "W_URL", "W_EMAIL", "W_HASHTAG", "W_MENTION", "W_SERIAL", "UN"}
SENT_SPLIT = re.compile(r"(?<=[.!?。])\s+")

def iter_texts(zpaths, max_sent):
    """zip마다 max_sent 문장까지. 파일이 많으면 고르게 건너뛰며 읽어 장르가 한쪽으로 쏠리지 않게 한다."""
    for zp in zpaths:
        n = 0
        outer = zipfile.ZipFile(zp)
        names = [x for x in outer.namelist() if x.endswith(".json")]
        stride = max(1, len(names) // 400)  # 많아야 약 400개 파일을 고르게
        picked = names[::stride]
        per_file = max_sent // len(picked) + 1 if picked else 0  # 한 파일이 몫을 다 먹지 않게
        for name in picked:
            if n >= max_sent: break
            nf = 0
            try: d = json.loads(outer.read(name))
            except Exception: continue
            for doc in d.get("document", []):
                for para in (doc.get("paragraph") or []) + (doc.get("sentence") or []):  # 글은 paragraph, 구어는 sentence
                    t = para.get("form") or ""
                    for s in SENT_SPLIT.split(t):
                        s = s.strip()
                        if 4 <= len(s) <= 300 and n < max_sent and nf < per_file:
                            yield s; n += 1; nf += 1

def morphs(k, texts):
    for res in k.tokenize(texts, normalize_coda=True):
        yield [f"{t.form}/{t.tag}" for t in res]

def build(a):
    db = sqlite3.connect(a.db); c = db.cursor()
    for t in ("ej1", "ej2", "m1", "m2", "m3", "end4"):
        c.execute(f"CREATE TABLE IF NOT EXISTS {t}(k TEXT PRIMARY KEY, n INTEGER)")
    c.execute("CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT)")
    k = kiwi()
    cnt = {t: collections.Counter() for t in ("ej1", "ej2", "m1", "m2", "m3", "end4")}
    batch, total = [], 0
    def flush():
        nonlocal batch
        for s, ms in zip(batch, morphs(k, batch)):
            ej = s.split()
            cnt["ej1"].update(ej); cnt["ej2"].update(" ".join(p) for p in zip(ej, ej[1:]))
            cnt["m1"].update(ms); cnt["m2"].update(" ".join(p) for p in zip(ms, ms[1:])); cnt["m3"].update(" ".join(p) for p in zip(ms, ms[1:], ms[2:]))
            if len(ms) >= 4: cnt["end4"][" ".join(ms[-4:])] += 1
        batch = []
    for s in iter_texts(a.zip, a.max_sent):
        batch.append(s); total += 1
        if len(batch) >= 2000: flush()
        if total % 50000 == 0: print("  sentences", total, flush=True)
    if batch: flush()
    for t, ctr in cnt.items():
        c.executemany(f"INSERT INTO {t}(k,n) VALUES(?,?) ON CONFLICT(k) DO UPDATE SET n=n+excluded.n", ctr.items())
    c.execute("INSERT OR REPLACE INTO meta VALUES('sentences', CAST(COALESCE((SELECT v FROM meta WHERE k='sentences'),0) AS INTEGER) + ?)", (total,))
    c.execute("INSERT OR REPLACE INTO meta VALUES('eojeols', CAST(COALESCE((SELECT v FROM meta WHERE k='eojeols'),0) AS INTEGER) + ?)", (sum(cnt["ej1"].values()),))
    c.execute("INSERT OR REPLACE INTO meta VALUES('sources', ?)", (" ; ".join(pathlib.Path(z).name for z in a.zip),))
    db.commit(); print("built", a.db, total, "sentences", {t: len(v) for t, v in cnt.items()})

def q(c, t, key):
    r = c.execute(f"SELECT n FROM {t} WHERE k=?", (key,)).fetchone(); return r[0] if r else 0

def content_ok(m):  # 드문 게 정상인 것(고유명사·외래어·숫자·기호)은 판단에서 뺀다
    return m.rsplit("/", 1)[-1] not in SKIP_TAGS

def check(a):
    """0회만으로는 말뭉치 크기 탓인 경우가 많다. 그래서 '나올 법한데 안 나온 것'만 고른다.
    - 문법: 형태소 a-b, b-c가 각각 흔해서 a-b-c가 기대값(c(ab)*c(bc)/c(b)) 이상 나와야 하는데 실제가 훨씬 적은 것
    - 어휘: 어절 x, y가 각각 흔해서 'x y'가 기대값(c(x)*c(y)/전체 어절) 이상 나와야 하는데 0회인 것
    - 문장 틀: 끝이 종결어미(EF)로 끝나는 문장 중 끝 꼴(형태소 4개)이 말뭉치에 0회인 것"""
    db = sqlite3.connect(a.db); c = db.cursor(); k = kiwi()
    meta = dict(c.execute("SELECT k, v FROM meta").fetchall())
    T = int(meta.get("eojeols") or 0) or sum(r[0] for r in c.execute("SELECT n FROM ej1"))
    lines = [l.strip() for l in pathlib.Path(a.inp).read_text(encoding="utf-8").splitlines() if l.strip()]
    sents = [s for l in lines for s in SENT_SPLIT.split(l) if len(s.strip()) > 3]
    out = ["# 말뭉치 어법 점검 결과 (후보)", f"기준 DB: {a.db} · 말뭉치 문장 {meta.get('sentences')} · 어절 {T}", "",
           "숫자 읽는 법: 실제/기대. 기대값이 클수록, 실제가 0에 가까울수록 어색할 가능성이 큼.", ""]
    for s, ms in zip(sents, morphs(k, sents)):
        flags = []
        ej = [w.strip("·,.!?()[]‘’“”") for w in s.split()]
        for x, y in zip(ej, ej[1:]):  # 어휘: 짝
            if not x or not y or re.search(r"[A-Za-z0-9]", x + y): continue
            cx, cy = q(c, "ej1", x), q(c, "ej1", y)
            exp = cx * cy / T if T else 0
            if exp >= a.min_exp and q(c, "ej2", f"{x} {y}") == 0:
                flags.append((exp, "어휘·짝", f"{x} {y}", f"0/{exp:.1f}"))
        for tri in zip(ms, ms[1:], ms[2:]):  # 문법: 형태소 3개 결합
            if not all(map(content_ok, tri)): continue
            tags = [m.rsplit("/", 1)[1] for m in tri]
            if not any(t.startswith(("J", "E", "X", "VX")) for t in tags): continue
            ab, bc, b = q(c, "m2", " ".join(tri[:2])), q(c, "m2", " ".join(tri[1:])), q(c, "m1", tri[1])
            exp = ab * bc / b if b else 0
            n = q(c, "m3", " ".join(tri))
            if exp >= a.min_exp * 3 and n <= exp / 30:
                flags.append((exp, "문법·결합", " ".join(tri), f"{n}/{exp:.1f}"))
        core = [m for m in ms if not m.endswith(("/SF", "/SSC", "/SSO", "/SW"))]
        if len(core) >= 4 and core[-1].endswith("/EF") and all(map(content_ok, core[-4:])):  # 문장 틀
            e = " ".join(core[-3:]); n = q(c, "end4", e + " ./SF") + q(c, "end4", " ".join(core[-4:]))  # 말뭉치 끝 꼴은 마침표까지 4개
            if n == 0:
                flags.append((1, "문장 틀", e, "0회"))
        if flags:
            out.append(f"## {s}")
            for exp, kind, key, why in sorted(flags, key=lambda f: -f[0]): out.append(f"- **{kind}** `{key}` — {why}")
            out.append("")
    pathlib.Path(a.out).write_text(chr(10).join(out), encoding="utf-8"); print("wrote", a.out, len(sents), "sentences checked")

def freq(a):
    db = sqlite3.connect(a.db); c = db.cursor(); k = kiwi()
    for phrase in a.phrases:
        ej = phrase.split(); ms = next(morphs(k, [phrase]))
        ej_n = q(c, "ej1", ej[0]) if len(ej) == 1 else min(q(c, "ej2", f"{x} {y}") for x, y in zip(ej, ej[1:]))
        m_n = min((q(c, "m3", " ".join(t)) for t in zip(ms, ms[1:], ms[2:])), default=q(c, "m1", ms[0]) if ms else 0)
        print(f"{phrase}\t어절짝최소={ej_n}\t형태소3결합최소={m_n}\t{' '.join(ms)}")

ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
b = sp.add_parser("build"); b.add_argument("--zip", action="append", required=True); b.add_argument("--db", required=True); b.add_argument("--max-sent", type=int, default=300000)
ch = sp.add_parser("check"); ch.add_argument("--db", required=True); ch.add_argument("--in", dest="inp", required=True); ch.add_argument("--out", required=True); ch.add_argument("--min-exp", type=float, default=2.0)
f = sp.add_parser("freq"); f.add_argument("--db", required=True); f.add_argument("phrases", nargs="+")
a = ap.parse_args(); {"build": build, "check": check, "freq": freq}[a.cmd](a)
