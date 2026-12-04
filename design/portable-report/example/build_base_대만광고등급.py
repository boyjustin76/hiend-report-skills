"""대만 광고 연령등급 표기 보고서 — 단일 portable HTML(한국어/영어 전환) 하나를 만든다.
형태(서브4 인계, 이정찬 11/18): 첫 화면 = 큰 색상 타일 인덱스 → 누르면 세부 페이지. 해시 탐색(#/matrix 등)이라 브라우저 뒤로가기 동작.
CSS/JS 인라인, 그림 전부 data URL, 외부 글꼴·CDN·fetch 없음 → 더블클릭으로 서버·인터넷 없이 열림.
논리 구성(Copilot's Comment.txt): 질문 → 짧은 답 → 요건 표 → 법 원문 → 해석(법에 있는 것/없는 것) → 권장(우리 판단) → 출처.
'법에 써 있는 것 / 법에 없는 것 / 우리 권장'을 배지로 구분하고, 주장마다 [A]~[H] 출처를 단다.
usage: python build_tw_rating_brief.py <보고 폴더>   → <보고 폴더>/대만광고등급표기.html
근거 자료: <보고 폴더>/근거/*.jpg(영상 장면), 근거/마크크기_확대.png, 근거/공식/법정마크_5종.png, 근거/공식/선배님제공_6plus_保護級.png
"""
import base64, pathlib, sys

D = pathlib.Path(sys.argv[1]); G = D / "근거"


def img(p, cls=""):
    b = base64.b64encode((G / p).read_bytes()).decode()
    mt = "png" if p.endswith(".png") else "jpeg"
    return f"<img class='{cls}' src='data:image/{mt};base64,{b}' alt=''>"


def L(ko, en):  # 두 언어를 함께 넣고 CSS로 하나만 보인다
    return f"<span class='ko'>{ko}</span><span class='en'>{en}</span>"


def S(*ks):  # 출처 표시 [A] → 출처 페이지로
    return "".join(f"<a class='cite' href='#/sources'>[{k}]</a>" for k in ks)


LAW = L("법", "LAW"); NOT = L("법에 없음", "NOT IN LAW"); OUR = L("권장 · 우리 판단", "OUR CALL")
B_LAW, B_NOT, B_OUR = f"<b class='bd law'>{LAW}</b>", f"<b class='bd not'>{NOT}</b>", f"<b class='bd our'>{OUR}</b>"

# ---------------- 짧은 답(첫 화면) ----------------
ANSWER = f"""
<div class='q'>{L("질문 — 대만 게임 광고에 연령등급을 어떻게 넣어야 하나? 이미지는 확인됨. <b>영상은?</b>",
                  "Question — How must the age rating appear in Taiwan game ads? Images are confirmed. <b>What about video?</b>")}</div>
<div class='ans'>
 <div class='ar'><span class='ak'>{L("영상","Video")}</span><div>
  <p>{B_LAW} {L("법(§14)은 <b>“광고의 잘 보이는 곳에 등급을 밝혀라”</b>만 정합니다.", "Art. 14 requires only that the ad <b>“disclose the rating in a prominent place.”</b>")}{S("A")}</p>
  <p>{B_NOT} {L("영상에서 <b>위치 · 크기 · 몇 초 동안</b> 보여야 하는지는 법에 없습니다.", "<b>Position, size and on-screen duration</b> for video are not set by law.")}{S("A")}</p>
  <p>{L("실제로 대만에서 많이 도는 게임 영상 광고 30개 중 <b>8개</b>가 공식 마크를 붙였고, <b>6개는 영상 내내 모서리</b>에, 2개는 마지막 화면에만 넣었습니다.",
        "Of 30 game video ads running widely in Taiwan, <b>8</b> carried the official mark: <b>6 kept it in a corner for the whole video</b>, 2 only on the final screen.")}{S("E")}</p>
  <p>{B_OUR} {L("공식 <b>6+ 保護級</b> 마크를 <b>영상 처음부터 끝까지 아래 모서리에 고정</b>. 법 기준이 없으니 가장 보수적인 쪽을 기본값으로 둡니다.",
               "Keep the official <b>6+ 保護級</b> mark <b>in a bottom corner for the entire video</b>. With no legal spec, default to the most conservative option.")}</p>
 </div></div>
 <div class='ar'><span class='ak'>{L("이미지","Images")}</span><div><p>{L("확인하신 대로 그림 모서리에 공식 마크를 넣습니다(NC 天堂經典版 · AION2 대만 배너 = 왼쪽 아래).",
     "As confirmed: official mark in a corner of the image (NC's Lineage Classic / AION2 Taiwan banners: bottom-left).")}</p></div></div>
 <div class='ar'><span class='ak'>{L("출시 전","Pre-launch")}</span><div><p>{B_LAW} {L("등급이 아직 없으면 「本遊戲尚未上市，分級級別評定中」(아직 출시 전, 등급 심사 중)을 중국어로 잘 보이게.",
     "If not yet rated, show 「本遊戲尚未上市，分級級別評定中」 (not yet released; rating under review) prominently, in Chinese.")}{S("A")}</p></div></div>
</div>"""

# ---------------- 1 요건 표 ----------------
ROWS = [
    (L("광고에 등급 표시", "Rating in the ad"), B_LAW + " " + L("필수", "Required"), "A", L("공식 6+ 保護級 마크", "Official 6+ 保護級 mark")),
    (L("영상 속 위치", "Position in video"), B_LAW + " " + L("“잘 보이는 곳”만", "“Prominent place” only"), "A", L("버튼 · 자막과 안 겹치는 아래 모서리", "Bottom corner clear of buttons/captions")),
    (L("최소 크기", "Minimum size"), B_NOT + " " + L("광고용 기준 없음", "No ad-specific size"), "A", L("사례 실측: 화면 짧은 변의 약 7~9%", "Observed: ~7–9% of frame's short side") + S("E")),
    (L("45×45px", "45×45 px"), B_LAW + " " + L("스토어 · 다운로드 화면 규정(광고 아님)", "Store/download-page rule (not ads)"), "B", L("영상 광고의 법정 최소치로 쓰지 않기", "Do not cite as the legal minimum for video ads")),
    (L("노출 시간", "Duration"), B_NOT + " " + L("기준 없음", "No rule"), "A", L("영상 내내(사례 8개 중 6개)", "Whole video (6 of 8 examples)") + S("E")),
    (L("마크 모양", "Mark artwork"), B_LAW + " " + L("법정 그림, 다시 그리기 금지", "Statutory artwork; do not redraw"), "G,C", L("공식 파일 원본 그대로", "Use the official file as is")),
    (L("마크를 못 넣는 곳", "Where a mark can't fit"), B_LAW + " " + L("글자로 등급", "State level in text"), "C", L("광고 설명 글에 「保護級」", "「保護級」 in the ad description text")),
    (L("출시 전 광고", "Pre-launch ad"), B_LAW + " " + L("중국어 경고 문구", "Chinese notice"), "A", "「本遊戲尚未上市，分級級別評定中」"),
    (L("광고 내용 수준", "Content level"), B_NOT + " " + L("광고 자체엔 명문 없음(스토어 · 소개 화면은 등급 초과 금지)", "Not stated for ads (store/intro pages must not exceed rating)"), "A", L("6+ 수준 넘는 장면 검수", "Check for scenes above 6+")),
    (L("어기면", "Penalty"), B_LAW + " " + L("NT$3만~15만 + 시정 명령", "NT$30k–150k + correction order"), "D", L("실제로는 시정 권고 위주", "In practice: correction requests") + S("F")),
]
MATRIX = "<table class='mx'><thead><tr><th>" + L("항목", "Item") + "</th><th>" + L("확인 결과", "Finding") + "</th><th>" + L("근거", "Source") + "</th><th>" + L("실무 적용", "In practice") + "</th></tr></thead><tbody>" + \
    "".join(f"<tr><td>{a}</td><td>{b}</td><td>{S(*c.split(','))}</td><td>{d}</td></tr>" for a, b, c, d in ROWS) + "</tbody></table>" + \
    f"<p class='note'>{B_LAW} {L('법에 써 있는 것', 'stated in law')} · {B_NOT} {L('법에 없는 것', 'not stated in law')} · {L('실무 적용 칸은 전부 우리 권장(법 아님)', 'the “In practice” column is our recommendation, not law')}</p>"

# ---------------- 2 법 원문 ----------------
def art(title, zh, ko, en, src):
    return f"<div class='art'><div class='at'>{title}{S(src)}</div><div class='zh'>{zh}</div><div class='tr'>{L(ko, en)}</div></div>"

AUTH = "".join([
    art(L("遊戲軟體分級管理辦法 제14조 (광고)", "Game Software Rating Management Regulations Art. 14 (advertising)"),
        "有分級管理義務之人為遊戲軟體廣告者，該廣告除遵守相關法律及主管機關之規定外，並應於<mark>明顯處揭露遊戲軟體之分級級別</mark>。但因廣告體積過小或性質特殊無法為標示者，不在此限。<br>遊戲軟體上市前刊播之廣告，若其分級級別尚未確定，應以中文明顯標示本遊戲尚未上市，分級級別評定中之警語。",
        "광고를 하는 경우, 다른 법 외에도 <b>광고의 잘 보이는 곳에 게임 등급을 밝혀야</b> 한다. 광고가 너무 작거나 성격상 표시할 수 없으면 예외.<br>출시 전 광고로 등급이 아직 정해지지 않았으면 “아직 출시 전, 등급 심사 중” 문구를 중국어로 잘 보이게 표시한다.",
        "An advertiser must, besides other laws, <b>clearly display the game's rating in a prominent place in the ad</b>, unless the ad is too small or its nature makes labeling impossible.<br>A pre-launch ad whose rating is not yet set must show, prominently and in Chinese, that the game is not yet released and the rating is under review.", "A"),
    art(L("같은 법 제11조 (스토어 · 다운로드 화면)", "Same regulations Art. 11 (store/download pages)"),
        "無遊戲軟體產品包裝者，應於遊戲軟體說明、下載、起始網頁或連結處旁為明顯之標示；除限級之標示不得小於五十像素乘以五十像素外，其餘級別之標示<mark>不得小於四十五像素乘以四十五像素</mark>。但因體積過小或性質特殊無法為標示者，應以文字標示分級級別。",
        "포장이 없는 게임은 소개 · 다운로드 · 시작 화면이나 링크 옆에 잘 보이게 표시한다. 18+는 50×50픽셀, <b>나머지 등급은 45×45픽셀 이상</b>. 너무 작거나 성격상 못 넣으면 글자로 등급을 적는다. <i>(광고가 아니라 스토어 · 다운로드 화면 규정)</i>",
        "Games without packaging must label next to the description, download or start page or link: 50×50 px for R, <b>at least 45×45 px for other ratings</b>; where impossible, state the rating in text. <i>(A store/download-page rule, not an advertising rule.)</i>", "B"),
    art(L("같은 법 제4조 (등급)", "Same regulations Art. 4 (ratings)"),
        "四、保護級（以下簡稱護級）：<mark>六歲以上之人始得使用</mark>。 … 第一項之分級標識如附圖。",
        "보호급(護級): 6세 이상 사용 가능. 등급 마크는 법에 붙은 그림(附圖)대로.",
        "Protected (P): ages 6 and up. The rating marks are those in the attached figure.", "A"),
    art(L("兒童及少年福利與權益保障法 제92조 (처벌)", "Child and Youth Welfare and Rights Act Art. 92 (penalty)"),
        "前項有分級管理義務之人違反依第四十四條第三項所定辦法中有關標示之規定者，<mark>處新臺幣三萬元以上十五萬元以下罰鍰</mark>，並命其限期改善，屆期未改善者，得按次處罰。",
        "표시 규정을 어기면 <b>3만~15만 대만달러 과태료</b>와 기한 내 시정 명령. 안 고치면 반복 부과.",
        "Violating the labeling rules: <b>fine of NT$30,000–150,000</b> and an order to fix by a deadline; repeatable until fixed.", "D"),
])

# ---------------- 3 해석 ----------------
ANALYSIS = f"""
<div class='col2'>
<div class='box'><h3>{B_LAW} {L("법으로 확인되는 것","Confirmed by law")}</h3><ul>
<li>{L("광고에 등급을 밝혀야 한다","Ads must disclose the rating")}{S("A")}</li>
<li>{L("장소는 “잘 보이는 곳(明顯處)”","Place: a “prominent place (明顯處)”")}{S("A")}</li>
<li>{L("광고가 너무 작거나 성격상 못 넣으면 예외","Exception if the ad is too small or by nature cannot carry it")}{S("A")}</li>
<li>{L("출시 전 · 등급 미정이면 중국어 경고 문구","Pre-launch, unrated: Chinese notice")}{S("A")}</li>
<li>{L("마크 그림은 법에 붙은 공식 그림","The mark is the statutory artwork")}{S("G")}</li>
<li>{L("마크를 못 넣는 곳은 글자로 등급 (주무 기관 안내)","Where a mark can't be shown, state the level in text (regulator guide)")}{S("C")}</li>
</ul></div>
<div class='box'><h3>{B_NOT} {L("법에 없는 것","Not stated in law")}</h3><ul>
<li>{L("영상에서 몇 초 동안 보여야 하는지","How many seconds in a video")}</li>
<li>{L("왼쪽 / 오른쪽, 위 / 아래","Left/right, top/bottom")}</li>
<li>{L("해상도별 픽셀 크기","Pixel size per resolution")}</li>
<li>{L("화면 대비 비율","Share of the frame")}</li>
</ul>{S("A")}</div>
</div>
<div class='box warn'><b>{L("주의","Caution")}</b> {L("45×45픽셀은 스토어 · 다운로드 화면 규정입니다. 영상 광고의 법정 최소치라고 말하면 안 됩니다.","45×45 px is the store/download-page rule. Do not present it as the legal minimum for video ads.")}{S("B")}</div>
<div class='box'><p>{L("법을 만든 이유: “광고는 표현이 다양해 광고만 봐서는 등급을 알기 어렵다. 소비자가 알고 고르도록 광고의 잘 보이는 곳에 등급을 밝히게 한다.”","Stated purpose: “Ads are creatively diverse, so viewers may not infer the rating from the ad itself; ads must therefore disclose it prominently so consumers can choose.”")}{S("H")}</p>
<p>{L("그래서 영상이라면 ‘보는 사람이 놓치지 않을 만큼 오래, 잘 보이게’가 법의 취지에 가장 가깝습니다.","For video, ‘visible long and clearly enough that viewers don't miss it’ is closest to that purpose.")} {B_OUR}</p></div>"""

# ---------------- 4 권장 ----------------
RECS = [
    (L("공식 마크 원본 그대로", "Official artwork, unchanged"), L("색 · 모양을 바꾸거나 다시 그리지 않기. 보호급 = 파랑 C100 / PANTONE 639C", "No recolouring or redrawing. Protected = blue C100 / PANTONE 639C"), "G,C"),
    (L("영상 처음부터 끝까지", "Entire video"), L("법 기준이 없으니 가장 보수적인 기본값. 실제 사례 8개 중 6개가 이 방식", "No legal spec, so use the most conservative default; 6 of 8 real examples do this"), "E"),
    (L("아래 모서리", "Bottom corner"), L("왼쪽 또는 오른쪽 아래. 플랫폼 버튼 · 건너뛰기 · 자막과 겹치지 않게", "Bottom-left or bottom-right, clear of platform buttons, skip and captions"), "E"),
    (L("크기", "Size"), L("화면 짧은 변의 약 7~9%(실제 사례 실측, 1080p면 약 80~95픽셀). 법정 최소치 아님", "~7–9% of the short side (measured in real ads; ~80–95 px at 1080p). Not a legal minimum"), "E"),
    (L("마지막 화면에도 유지", "Keep it on the end card"), L("로고 · 다운로드 화면에서 빠지지 않게", "Do not drop it on the logo/download screen"), "E"),
    (L("광고 설명 글에도 글자로", "Also in the ad text"), L("페이스북 등 설명 글에 「保護級」(6세 이상)", "Write 「保護級」 (ages 6+) in the ad description on Facebook etc."), "C"),
    (L("광고 내용 검수", "Content check"), L("영상 장면이 6+ 수준을 넘지 않게", "No scenes beyond the 6+ level"), "A"),
]
RECO = f"<p class='note'>{B_OUR} {L('아래는 전부 우리 판단입니다. 법이 요구하는 것은 “잘 보이는 곳에 등급”뿐입니다.', 'Everything below is our recommendation; the law only requires “rating in a prominent place.”')}</p><ol class='rec'>" + \
    "".join(f"<li><b>{a}</b><span>{b}{S(*c.split(','))}</span></li>" for a, b, c in RECS) + "</ol>"

# ---------------- 5 영상 사례 ----------------
EX = [
    ("01_b.jpg", "神來也麻將", "Gamesofa (TW)", "15+ 輔15級", "YouTube #1", ("왼쪽 아래", "bottom-left"), ("처음부터 끝까지", "whole video"), "all"),
    ("13_b.jpg", "Cookie Run: OvenBreak", "Devsisters (KR)", "0+ 普遍級", "Facebook #5", ("오른쪽 위", "top-right"), ("처음부터 끝까지", "whole video"), "all"),
    ("23_b.jpg", "Wild Water World", "IYAGAMES", "12+ 輔12級", "YouTube #11", ("왼쪽 아래", "bottom-left"), ("처음부터 끝까지", "whole video"), "all"),
    ("29_b.jpg", "Duck Survival", "Joy Net Games", "12+ 輔12級", "YouTube #16", ("오른쪽 아래 · 세로 영상", "bottom-right · vertical"), ("처음부터 끝까지", "whole video"), "all"),
    ("30_b.jpg", "Meowdoku", "Learnings", "0+ 普遍級", "YouTube #17", ("왼쪽 위", "top-left"), ("처음부터 끝까지", "whole video"), "all"),
    ("18_a.jpg", "Sword x Staff (杖劍傳說)", "Leiting Games", "12+ 輔12級", "YouTube #7", ("왼쪽 아래", "bottom-left"), ("게임 장면 내내(마지막 로고 화면만 빠짐)", "all gameplay (not on final logo)"), "all"),
    ("07_z.jpg", "一念逍遙", "Leiting Games", "12+ 輔12級", "YouTube #3", ("왼쪽 아래", "bottom-left"), ("마지막 화면에만", "final screen only"), "end"),
    ("26_z.jpg", "Stella Sora (星塔旅人)", "Yostar", "15+ 輔15級", "Facebook #13", ("오른쪽 아래", "bottom-right"), ("마지막 화면에만", "final screen only"), "end"),
]
cards = {"all": "", "end": ""}
for f, game, pub, rate, net, pos, when, g in EX:
    cards[g] += f"<figure class='ex'><div class='im'>{img(f)}</div><figcaption><b>{game}</b><span>{pub} · {net}</span><span>{rate} · {L(*pos)}</span><em>{L(*when)}</em></figcaption></figure>"
EVID = f"""
<p class='note'>{L("Sensor Tower, 2026년 10월 대만, 유튜브 · 페이스북 · 틱톡 게임 영상 광고를 노출 순위대로 게임당 1개씩 30개 받아 1초 · 가운데 · 끝 세 장면을 확인했습니다. 순위는 Sensor Tower가 매긴 노출 순서(광고비 아님). 세 장면만 봤으므로 중간에 잠깐 나온 마크는 놓쳤을 수 있습니다.",
"Sensor Tower, Taiwan, Oct 2026: top game video ads on YouTube, Facebook and TikTok, one per game, 30 ads; three frames checked per ad (1 s, middle, end). Rank = Sensor Tower exposure order, not spend. With three frames per ad, a briefly shown mark could be missed.")}{S("E")}</p>
<div class='stat'><div><b>30</b>{L("확인한 영상","ads checked")}</div><div><b>8</b>{L("대만 마크 있음","Taiwan mark")}</div><div><b>6</b>{L("영상 내내","whole video")}</div><div><b>2</b>{L("마지막 화면만","end only")}</div><div><b>22</b>{L("안 보임","none seen")}</div></div>
<h3>{L("영상 내내 (6)","Whole video (6)")}</h3><div class='grid'>{cards['all']}</div>
<h3>{L("마지막 화면에만 (2)","Final screen only (2)")}</h3><div class='grid'>{cards['end']}</div>
<h3>{L("마크 크기 (실제 영상 확대)","Mark size (zoomed from the ads)")}</h3>
<div class='box'>{img('마크크기_확대.png','wide')}<p class='note'>{L("왼쪽부터 神來也麻將(1080p, 약 90px) · Duck Survival(세로 720p, 약 50px) · Stella Sora(720p, 약 65px) — 화면 짧은 변의 약 7~9%","Left to right: 神來也麻將 (1080p, ~90 px) · Duck Survival (vertical 720p, ~50 px) · Stella Sora (720p, ~65 px) — about 7–9% of the short side")}</p></div>
<h3>{L("마크가 안 보인 22개","The 22 without a visible mark")}</h3>
<div class='box'><p>{L("Whiteout Survival · Clash of Clans · PUBG MOBILE · NIKKE · 세븐나이츠 리버스 등 해외 대형 게임이 대부분이었습니다. 1개는 유럽 등급(PEGI 18)을 붙였습니다.","Mostly large global titles (Whiteout Survival, Clash of Clans, PUBG MOBILE, NIKKE, Seven Knights Re:BIRTH, …). One used a European rating (PEGI 18).")}</p>
<p>{L("같은 기간(8~11월) 리니지W 대만 영상 광고 6개(Mintegral · Unity)에도 마크가 보이지 않았습니다.","Lineage W's 6 Taiwan video ads in the same period (Aug–Nov; Mintegral, Unity) showed no mark either.")}{S("E")}</p></div>"""

# ---------------- 6 공식 마크 ----------------
MARK = f"""
<div class='col2'>
<div class='box'><h3>{L("받은 6+ 保護級 그림","The 6+ 保護級 image provided")}</h3>{img('공식/선배님제공_6plus_保護級.png','mk')}<p>{L("법에 붙은 보호급 마크와 같은 모양입니다.","Matches the statutory Protected mark.")}{S("G")}</p></div>
<div class='box'><h3>{L("규칙","Rules")}</h3><ul>
<li>{L("공식 그림만 쓰기 — 직접 다시 그리지 않기","Use only the official artwork — never redraw")}{S("C")}</li>
<li>{L("보호급 색: 파랑 C100 / PANTONE 639C","Protected colour: blue C100 / PANTONE 639C")}{S("G")}</li>
<li>{L("마크를 못 넣는 곳(예: 페이스북 설명 글)은 글자로 등급","Where a mark can't be placed (e.g., Facebook description), state the level in text")}{S("C")}</li>
</ul></div></div>
<div class='box'><h3>{L("법정 마크 5종 (附圖：分級標識)","The five statutory marks (附圖：分級標識)")}</h3>{img('공식/법정마크_5종.png','wide')}</div>"""

# ---------------- 7 어기면 ----------------
ENF = f"""
<div class='box'><p>{B_LAW} {L("표시 규정을 어기면 <b>3만~15만 대만달러</b> 과태료와 기한 내 시정 명령. 안 고치면 반복 부과됩니다.","Labeling violations: <b>NT$30,000–150,000</b> fine plus a correction order; repeatable until fixed.")}{S("D")}</p>
<p>{L("단속은 지방 정부(사회국 등)가 하고, 누구나 등급 미표시를 신고할 수 있습니다.","Enforcement is by local governments; anyone can report missing ratings to the official rating site.")}{S("A","C")}</p></div>
<div class='box'><p>{L("실제로는 정부(디지털발전부)가 벌금 대신 자율위원회 점검 · 시정 권고로 처리해 왔고, 감찰원이 2026-07-30 이를 문제로 지적하며 개선을 요구했습니다.","In practice the Ministry of Digital Affairs has relied on self-regulation checks and correction requests instead of fines; on 2026-07-30 the Control Yuan criticised this and called for improvement.")}{S("F")}</p></div>"""

# ---------------- 8 출처 ----------------
SRC = [
    ("A", "遊戲軟體分級管理辦法 §4·§10·§14 — 全國法規資料庫 (修正 2019-05-23)", "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=J0030086"),
    ("B", "遊戲軟體分級管理辦法 §11 — 同上 · English: Ministry of Digital Affairs", "https://law.moda.gov.tw/EngLawContent.aspx?lan=E&id=34"),
    ("C", "數位娛樂軟體分級查詢網(數位發展部數位產業署) 業者 안내서 — 글자 표기 · 다시 그리기 금지", "https://www.gamerating.org.tw/Faq/FileDownLoad2?modelid=4&&itemid=2240"),
    ("D", "兒童及少年福利與權益保障法 §92", "https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=D0050001&flno=92"),
    ("E", "Sensor Tower API — /v1/unified/ad_intel/creatives/top (TW · 2026-10 · YouTube/Facebook/TikTok · 게임), /creatives (Lineage W · TW · 2026-08~11). 서브2 실측 2026-11-18", ""),
    ("F", "監察院 新聞稿 2026-07-30", "https://www.cy.gov.tw/News_Content.aspx?n=792&s=37778"),
    ("G", "附圖：分級標識 (법정 마크 · 색)", "https://law.moj.gov.tw/LawClass/LawGetFile.ashx?FileId=0000235338&lan=C"),
    ("H", "行政院公報 2012-04 — 제14조 신설 이유", "https://gazette.nat.gov.tw/EG_FileManager/eguploadpub/eg018078/ch04/type3/gov31/num4/Eg.htm"),
]
SOURCES = "<ol class='src'>" + "".join(f"<li><b>[{k}]</b> {n}" + (f"<br><a href='{u}'>{u}</a>" if u else "") + "</li>" for k, n, u in SRC) + "</ol>"

# ---------------- 타일 · 페이지 ----------------
ICON = {
    "matrix": "<svg viewBox='0 0 64 64'><rect x='8' y='12' width='48' height='40' rx='3' fill='none' stroke='currentColor' stroke-width='3'/><path d='M8 25h48M8 38h48M26 12v40' stroke='currentColor' stroke-width='3'/></svg>",
    "law": "<svg viewBox='0 0 64 64'><text x='4' y='54' font-size='64' font-family='Georgia,serif' font-weight='700' fill='currentColor'>“</text></svg>",
    "analysis": "<svg viewBox='0 0 64 64'><path d='M32 8v48M14 56h36M12 20h40M12 20l-8 18h16zM52 20l-8 18h16z' fill='none' stroke='currentColor' stroke-width='3' stroke-linejoin='round'/></svg>",
    "reco": "<svg viewBox='0 0 64 64'><path d='M12 34l14 14 26-30' fill='none' stroke='currentColor' stroke-width='6' stroke-linecap='round' stroke-linejoin='round'/></svg>",
    "evidence": "<svg viewBox='0 0 64 64'><rect x='6' y='14' width='52' height='36' rx='4' fill='none' stroke='currentColor' stroke-width='3'/><path d='M27 23l13 9-13 9z' fill='currentColor'/><rect x='46' y='38' width='9' height='9' fill='currentColor'/></svg>",
    "mark": "<svg viewBox='0 0 64 64'><rect x='10' y='8' width='44' height='48' fill='#fff'/><rect x='10' y='8' width='44' height='34' fill='#009FE3'/><text x='22' y='37' font-size='28' font-weight='800' fill='#fff' font-family='Arial'>6</text><text x='38' y='22' font-size='14' font-weight='800' fill='#fff' font-family='Arial'>+</text></svg>",
    "enf": "<svg viewBox='0 0 64 64'><circle cx='32' cy='32' r='22' fill='none' stroke='currentColor' stroke-width='4'/><path d='M32 20v16' stroke='currentColor' stroke-width='5' stroke-linecap='round'/><circle cx='32' cy='44' r='3' fill='currentColor'/></svg>",
    "sources": "<svg viewBox='0 0 64 64'><path d='M26 38l12-12M22 30l-6 6a8 8 0 0011 11l6-6M42 34l6-6a8 8 0 00-11-11l-6 6' fill='none' stroke='currentColor' stroke-width='4' stroke-linecap='round'/></svg>",
}
PAGES = [  # id, 한, 영, 타일 배경, 글자색, 내용
    ("matrix", "요건 표", "Requirements", "#26365B", "#E8EDF7", MATRIX),
    ("law", "법 원문", "Primary law", "#F6CF4E", "#4A3A00", AUTH),
    ("analysis", "해석 — 있는 것 · 없는 것", "Analysis", "#1C1C1E", "#F2F2F2", ANALYSIS),
    ("reco", "권장 제작 기준", "Recommendation", "#F25C2A", "#3B0E00", RECO),
    ("evidence", "실제 영상 사례", "Video evidence", "#F7931E", "#3D2000", EVID),
    ("mark", "공식 마크", "Official mark", "#B5DC2E", "#1F3300", MARK),
    ("enf", "어기면", "Enforcement", "#7C2056", "#FFD9EC", ENF),
    ("sources", "출처", "Sources", "#C6B3EE", "#2E1A57", SOURCES),
]
tiles = "".join(f"<a class='tile t-{pid}' href='#/{pid}' style='background:{bg};color:{fg}'><span class='tn'>{i:02d}</span><span class='tt'>{L(ko, en)}</span><span class='ti'>{ICON[pid]}</span></a>"
                for i, (pid, ko, en, bg, fg, _) in enumerate(PAGES, 1))
pages = "".join(f"<section class='page' id='p-{pid}'><div class='ph' style='background:{bg};color:{fg}'><span class='tn'>{i:02d}</span><h2>{L(ko, en)}</h2></div><div class='pb'>{body}</div></section>"
                for i, (pid, ko, en, bg, fg, body) in enumerate(PAGES, 1))

CSS = """
:root{--ink:#18181b;--sub:#5b5b63;--line:#e3e3e8;--bg:#f5f5f2;--card:#fff;--law:#1f6f43;--not:#a15c00;--our:#2f4fb3}
*{box-sizing:border-box}html,body{margin:0}body{background:var(--bg);color:var(--ink);font:16px/1.65 'Pretendard','Malgun Gothic','Apple SD Gothic Neo','Microsoft JhengHei','PingFang TC',system-ui,sans-serif}
html[data-lang=ko] .en,html[data-lang=en] .ko{display:none}
.top{position:sticky;top:0;z-index:5;display:flex;align-items:center;gap:10px;padding:10px 20px;background:rgba(245,245,242,.94);backdrop-filter:blur(6px);border-bottom:1px solid var(--line)}
.top .crumb{flex:1;font-size:14px;color:var(--sub);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.top .crumb a{color:var(--ink);text-decoration:none;font-weight:700}
.btn{white-space:nowrap;border:1px solid var(--line);background:#fff;border-radius:999px;padding:5px 14px;font:inherit;font-size:14px;cursor:pointer;color:var(--ink);text-decoration:none}
.btn.on{background:var(--ink);color:#fff;border-color:var(--ink)}
.wrap{max-width:1120px;margin:0 auto;padding:28px 20px 72px}
h1{font-size:30px;line-height:1.25;margin:0 0 4px}.sub{color:var(--sub);margin:0 0 20px;font-size:14px}
.q{font-size:18px;margin:0 0 12px}
.ans{background:#fff;border:2px solid var(--ink);border-radius:16px;padding:6px 22px;margin-bottom:26px}
.ar{display:grid;grid-template-columns:96px 1fr;gap:12px;padding:12px 0;border-top:1px solid var(--line)}.ar:first-child{border-top:0}
.ak{font-weight:800;font-size:17px}.ar p{margin:4px 0}
.bd{display:inline-block;font-size:11.5px;font-weight:800;letter-spacing:.02em;padding:1px 8px;border-radius:4px;vertical-align:1px;color:#fff;white-space:nowrap}
.bd.law{background:var(--law)}.bd.not{background:var(--not)}.bd.our{background:var(--our)}
.cite{font-size:12px;color:var(--sub);text-decoration:none;margin-left:2px;vertical-align:2px}.cite:hover{color:var(--ink)}
.tiles{display:grid;grid-template-columns:repeat(4,1fr);grid-auto-rows:170px;gap:10px}
.tile{position:relative;border-radius:6px;padding:16px 18px;text-decoration:none;overflow:hidden;transition:transform .15s}
.tile:hover{transform:translateY(-3px)}.tile .tn{font-size:12px;opacity:.7;display:block}.tile .tt{font-size:21px;font-weight:800;line-height:1.2;display:block;max-width:85%}
.tile .ti{position:absolute;right:14px;bottom:12px;width:64px;height:64px}.tile .ti svg{width:100%;height:100%}
.tiles{grid-template-areas:"m l a k" "m r r e" "n s s e"}
.t-matrix{grid-area:m}.t-law{grid-area:l}.t-analysis{grid-area:a}.t-mark{grid-area:k}.t-reco{grid-area:r}.t-evidence{grid-area:e}.t-enf{grid-area:n}.t-sources{grid-area:s}
.t-evidence .ti{width:92px;height:92px}.t-matrix .ti{width:84px;height:84px}
.page{display:none}.page.show{display:block}.home.hide{display:none}
.ph{border-radius:10px;padding:22px 24px;margin-bottom:18px}.ph .tn{font-size:13px;opacity:.75}.ph h2{margin:2px 0 0;font-size:26px}
.pb h3{font-size:18px;margin:26px 0 10px}
.box{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px 20px;margin-bottom:14px}.box p{margin:6px 0}.box ul{margin:6px 0;padding-left:20px}.box h3{margin:0 0 8px;font-size:16px}
.box.warn{border-color:var(--not);background:#fff8ee}
.col2{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.note{color:var(--sub);font-size:14px}
table.mx{width:100%;border-collapse:collapse;background:#fff;border-radius:12px;overflow:hidden;font-size:15px}
.mx th{background:var(--ink);color:#fff;text-align:left;padding:10px 12px;font-size:14px}.mx td{padding:10px 12px;border-top:1px solid var(--line);vertical-align:top}
.mx td:nth-child(3){white-space:nowrap}.mx td:last-child{color:var(--our)}
.art{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px 20px;margin-bottom:14px}.art .at{font-weight:800;margin-bottom:8px}
.zh{font-family:'Microsoft JhengHei','PingFang TC','Noto Sans TC',serif;background:#f7f7f4;border-left:4px solid var(--ink);padding:10px 14px;margin-bottom:8px}.zh mark{background:#ffe680}
.tr{color:#333}
ol.rec{counter-reset:r;list-style:none;padding:0;margin:0}ol.rec li{background:#fff;border:1px solid var(--line);border-left:5px solid var(--our);border-radius:10px;padding:12px 16px;margin-bottom:10px;display:grid;grid-template-columns:220px 1fr;gap:12px}
.stat{display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin:14px 0}.stat div{background:#fff;border:1px solid var(--line);border-radius:10px;padding:10px 12px;font-size:13px;color:var(--sub)}.stat b{display:block;font-size:28px;color:var(--ink);line-height:1.1}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px}
.ex{margin:0;background:#fff;border:1px solid var(--line);border-radius:10px;overflow:hidden}.ex .im{background:#111;display:flex;justify-content:center}.ex img{display:block;max-width:100%;max-height:300px}
.ex figcaption{padding:10px 12px;font-size:14px}.ex figcaption>span{display:block;color:var(--sub)}.ex em{font-style:normal;display:inline-block;margin-top:4px;background:var(--ink);color:#fff;border-radius:999px;padding:0 10px;font-size:13px}
img.wide{max-width:100%;border-radius:8px;display:block}img.mk{width:140px;display:block;margin:6px 0}
ol.src{padding-left:0;list-style:none}ol.src li{background:#fff;border:1px solid var(--line);border-radius:10px;padding:10px 14px;margin-bottom:8px;font-size:14px;word-break:break-all}ol.src a{color:var(--sub)}
.foot{margin-top:28px;color:var(--sub);font-size:13px}
@media (max-width:760px){.top{padding:8px 12px;gap:6px}.top .crumb{display:none}.top .btn{padding:4px 10px;font-size:13px}.top #bko{margin-left:auto}.tiles{grid-template-columns:repeat(2,1fr);grid-auto-rows:130px;grid-template-areas:"m l" "m a" "r r" "e k" "e n" "s s"}.col2{grid-template-columns:1fr}.ar{grid-template-columns:1fr}ol.rec li{grid-template-columns:1fr}.stat{grid-template-columns:repeat(3,1fr)}.mx{font-size:13px}.wrap{padding:20px 16px 56px}}
@media print{.top{display:none}.page{display:block!important;page-break-before:always}.home.hide{display:block}}
"""

JS = """
(function(){
 var root=document.documentElement;
 function setLang(l){root.setAttribute('data-lang',l);root.lang=l;document.getElementById('bko').classList.toggle('on',l==='ko');document.getElementById('ben').classList.toggle('on',l==='en');try{localStorage.setItem('twr-lang',l)}catch(e){}}
 var l0='ko';try{l0=localStorage.getItem('twr-lang')||'ko'}catch(e){}
 document.getElementById('bko').onclick=function(){setLang('ko')};document.getElementById('ben').onclick=function(){setLang('en')};setLang(l0);
 function route(){var id=(location.hash||'').replace('#/','');var p=document.getElementById('p-'+id);
  document.querySelectorAll('.page').forEach(function(x){x.classList.remove('show')});
  var home=document.querySelector('.home'),crumb=document.getElementById('crumb'),back=document.getElementById('back');
  if(p){p.classList.add('show');home.classList.add('hide');back.style.visibility='visible';
   crumb.innerHTML='<a href="#/">'+document.getElementById('hometitle').innerHTML+'</a> / '+p.querySelector('h2').innerHTML;}
  else{home.classList.remove('hide');back.style.visibility='hidden';crumb.innerHTML=document.getElementById('hometitle').innerHTML;}
  window.scrollTo(0,0);}
 document.getElementById('back').onclick=function(){if(history.length>1)history.back();else location.hash='#/'};
 window.addEventListener('hashchange',route);route();
})();
"""

TITLE = L("대만 광고 연령등급 표기", "Taiwan ad age-rating label")
html_doc = f"""<!doctype html><html lang="ko" data-lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>대만 광고 연령등급 표기 · Taiwan Ad Rating</title><style>{CSS}</style></head><body>
<div class="top"><button class="btn" id="back">← {L("뒤로","Back")}</button><a class="btn" href="#/">⌂ {L("처음","Home")}</a><div class="crumb" id="crumb"></div>
<button class="btn" id="bko">한국어</button><button class="btn" id="ben">English</button></div>
<span id="hometitle" hidden>{TITLE}</span>
<div class="wrap">
<div class="home"><h1>{TITLE}</h1><p class="sub">{L("이영희 선배님 요청 · 2026-11-18 · 서브2 조사 · 이미지와 영상","Requested by Yoon Jeongyeon · 2026-11-18 · Sub2 research · images and video")}</p>
{ANSWER}
<div class="tiles">{tiles}</div>
<p class="foot">{L("표의 배지:","Badges:")} {B_LAW} {L("법에 써 있음","stated in law")} · {B_NOT} {L("법에 없음","not in law")} · {B_OUR} {L("우리 권장(법 아님)","our recommendation (not law)")} · {L("[A]~[H]를 누르면 출처","click [A]–[H] for sources")}</p>
</div>
{pages}
</div><script>{JS}</script></body></html>"""

out = D / "대만광고등급표기.html"
out.write_text(html_doc, encoding="utf-8"); print("built", out, f"{len(html_doc)/1e6:.2f}MB")
