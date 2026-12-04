# hiend-report-skills

Agent skills used to build high-end, plain-language single-file HTML reports (Korean).
Copy any folder into `~/.claude/skills/` (Claude Code) or your agent's skills dir.

| Folder | Skills | Role |
|---|---|---|
| `language/` | iso-24495-1 (plain language core, Korean corpus check), iso-24495-2~5, iso-24495-code, iso-24495-text-audit, ux-writing, minto-pyramid | 언어 — 쉬운 말·문서 배치·화면 글·결론 먼저 |
| `design/` | plain-report-ui (단일 HTML 보고서 빌더), portable-report (타일+세부 페이지 스킨, 폰트 포함), ui-ux-pro-max (디자인 검색 DB), frontend-design (Anthropic official plugin copy) | 디자인 |
| `research/` | evidence-search | 근거 모으기(보고서 앞 단계) |

Order used: evidence-search → plain-report-ui (+ iso-24495-1/5, ux-writing) → portable-report skin → frontend-design / ui-ux-pro-max polish.

Notes
- Paths like `C:/Users/boyjustin/...` inside SKILL.md point to the work PC; fix them on a new machine.
- iso-24495-1 Korean corpus DB (모두의 말뭉치) is NOT included (local data, license by 국립국어원). The skill works without it.
- Example people names were replaced with placeholders.
