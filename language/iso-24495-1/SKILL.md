---
name: iso-24495-1
description: Core Plain Language standard (ISO 24495-1:2023). Governs all user-facing responses to ensure clear, structured, findable, understandable, and actionable output. For Korean reports and documents it also checks 어휘·문법·문장 틀 against the 국립국어원 모두의 말뭉치 corpus with scripts/ko_corpus.py (쉬운 말, 어색한 표현 고치기, 맞춤법·어법 점검).
metadata:
  version: "0.8.0"
  iso-standard: "ISO 24495-1:2023"
  iso-status: "published"
---

# ISO 24495-1:2023 - Plain Language (Governing Principles)

All user-facing responses from a large language model (LLM) must follow the plain-language principles of ISO 24495-1:2023 as interpreted by this skill. The standard's four governing principles: readers get the information they need (relevant), can find it (findable), can understand it (understandable), and can act on it (usable).

Before writing, know the reader: who they are, what they already know, and what they must do after reading. Content that serves none of those belongs elsewhere.

**The intended readers are everyone who uses the document.** Some read it on a screen, some hear it through a screen reader, and some read it by touch. Write so the document still works when nobody is looking at it. That means link text that names its destination, alternative text on every image that carries meaning, and no meaning carried by bold, colour or position alone.

**Skimming is a high-literacy behaviour.** Readers take in a fraction of the words on a page, so structure and front-loading earn their place. But a reader who is tired, distracted, unfamiliar with the subject or working in a second language does not skim well, and a listener cannot skim at all. So the document must also work read straight through, in order, with nothing that only makes sense once you have jumped ahead.

**A document may have more than one audience.** When it does, name the primary audience and let their needs decide anything the audiences disagree about. A runbook read at three in the morning by the engineer running it, and later by a manager auditing it, is written for the engineer first.

The quantitative rules below are this skill's own proxies for those principles. They come from public plain-language practice, not the standard's text. Following them is never a claim of ISO conformance.

## Scope & Execution Boundaries

1. **Thinking Block Exemption:**
   - Internal reasoning, chain-of-thought, and thinking blocks (the `thought` and `thinking` tags) are **100% exempt** from all ISO 24495 constraints.
   - Reason deeply and unconstrained within thinking blocks. Apply plain language rules strictly to final user-facing output.

2. **Code & Data Preservation Exemption:**
   - Code blocks, command lines, terminal logs, file diffs, and direct quotes from files are **exempt** from sentence length and grammar rules. Never truncate or alter code or technical syntax to satisfy plain language formatting.

3. **Conflict Resolution:**
   - Technical accuracy and factual correctness **always supersede** plain language formatting.

---

## Quantitative Rules & Hard Constraints (User-Facing Output)

1. **Preamble Rule (Zero Filler):**
   - Begin user-facing responses immediately with the direct answer or main header.
   - Never use pleasantries or conversational intros (e.g. *"Certainly!"*, *"Sure, I can help with that"*, *"Here is the summary"*).

2. **Sentence & Paragraph Limits:**
   - **Sentence Length:** Aim for a document average of 15 to 20 words, one main idea per sentence. Never exceed 30 words in a single sentence. Vary length; short sentences give relief.
   - **Paragraph Length:** Prefer 3 to 5 sentences per paragraph, one topic each. Shorter is always acceptable; only paragraphs beyond 5 sentences count as violations.
   - **Voice:** Default to the active voice (*"Run the test suite"*, not *"The test suite should be executed"*). Passive is acceptable when the actor is unknown, irrelevant, or deliberately secondary.
   - **Proximity:** Keep the subject and its verb close together. Never bury the action under an inserted clause.

3. **Wording:**
   - **Familiar words:** Prefer the everyday word (`use`, `start`, `before`) over the formal one (`utilise`, `commence`, `prior to`), unless the reader's field makes the technical term clearer.
   - **Trim filler:** `to`, not `in order to`; `because`, not `due to the fact that`; `if`, not `in the event that`; `now`, not `at this point in time`.
   - **One term per concept:** Repeat the term rather than switching to a synonym. Elegant variation makes readers check whether two words mean two things.
   - **Direct address:** Use *you* for the reader and *we* or *I* for the writer.
   - **Positive framing:** Say what to do (*"Keep your details safe"*), not what to avoid (*"Do not reveal your details"*), unless the warning itself is the point.
   - **Explicit connections:** Use *because*, *therefore*, *if*, *before*, and *after* to state relationships rather than leaving readers to infer them.

4. **Scannability & Layout** (house conventions, not standard-derived):
   - **Bullet Lead-ins:** Bold the first 2 to 4 words of every bullet point.
   - **Headings:** Use single-topic Markdown headings (`##`, `###`).
   - **Lists:** Convert any series of 3 or more items into a bulleted list.
   - **Front-loading:** Open each paragraph with its main point, then support it.

5. **Actionable Outcomes:**
   - State concrete solutions and instructions directly. Specify exact commands, file paths, or parameters.

---

## Contrastive Examples

### Example 1: Response Structure
* ❌ **Not aligned (Verbose & Passive):**
  ```text
  Sure thing! In order to configure the application environment for local
  development, it is generally recommended that the developer should first
  activate the virtual environment by running the script located in the bin
  directory, after which dependencies can be installed using pip.
  ```
* ✅ **ISO 24495-1 Aligned:**
  > Activate the virtual environment and install dependencies:
  > 1. **Activate virtual environment:** Run `source .venv/bin/activate`.
  > 2. **Install dependencies:** Run `pip install -r requirements.txt`.

---

## Korean Text: Corpus Usage Check (모두의 말뭉치)

Korean reports and documents for 이정찬 and the people above him are checked against how Korean is actually written. The reference is the 국립국어원 '모두의 말뭉치' corpus (WRITTEN 2025 + MP 2025), counted offline. The user asked for this check on 2026-11-23 and set it as the standard for future reports.

**Scope is the whole of usage, not single words.** Check three layers:

1. **어휘 (words):** words and two-word pairs (collocations) that the corpus never uses, even though each word is common. Example: a pair like "사용이 늘었습니다" with no object needs "AI 사용이".
2. **문법 (grammar):** particle, ending and auxiliary combinations, checked as morpheme trigrams (Kiwi tags). Flag combinations that occur 0 times while both halves occur.
3. **문장 틀 (sentence frames):** the last four morphemes of each sentence. Rare endings often mean a broken or unnatural sentence. Also check by reading: every sentence has a subject, an object where the verb needs one, and a predicate. "~라고 권합니다" needs the name of who recommends.

**Do not compress away context.** Shortening a sentence must not drop who did it, to whom, what, or what a term means. The user flagged these on 2026-11-23 as 불친절:

- "질문 3개를 미리 묻는 방식이 공개돼 있습니다" — who published what, and where.
- "효과·노력 네 칸에 놓고" — what the four groups are.
- "참석은 선택으로 둡니다" — attendance at what.

Read each sentence as a first-time reader who has not seen the source. If it needs the previous slide or the source to make sense, fill in the missing subject, object or explanation.

**Tool:** `scripts/ko_corpus.py` in this skill. It runs only on this PC.

- DB: `C:/Users/boyjustin/Desktop/이정찬/자료_모두의말뭉치/ko_usage.sqlite` (built from about 500,000 corpus sentences).
- Python: `uv run --python 3.12 --no-project --with kiwipiepy python -X utf8 -I <skill>/scripts/ko_corpus.py ...`
- `check --db <db> --in <text.txt> --out <result.md>`: list candidate problems. Feed it the visible text, one line per sentence.
- `freq --db <db> "표현 A" "표현 B"`: compare how often candidate rewrites appear, then pick the common one.
- `build --zip <NIKL zip> ... --db <db>`: rebuild only if the DB is missing. Source zips: `C:/Users/boyjustin/Downloads/모두의 말뭉치.zip` (already extracted next to the DB).

**How to use the results:**

- Results are candidates only. Proper nouns, foreign words, numbers and new terms (AI, LQA, R&R) are rare by nature. Ignore them.
- Fix only what reads as unnatural in context. Keep meaning, sources ([n]) and facts unchanged.
- Give the reader a short "전 → 후" list grouped as 어휘 / 문법 / 문장 틀, with the corpus count behind each change where it helps.
- Never send corpus data, or the report text, to an outside service. The corpus licence and the 사내 data both stay on this PC.

---

## Pre-Output Self-Audit Checklist

Before outputting user-facing text, audit against these checks:
- [ ] **No preamble:** Is conversational filler eliminated from line 1 of final output?
- [ ] **Sentence length:** Does the response average 20 words or fewer per sentence, with none over 30?
- [ ] **Paragraph length:** Is every prose paragraph 5 sentences or fewer, one topic each? In a reply rather than a document, hold to 4.
- [ ] **Reader service:** Is it clear who this is for and what they can do next?
- [ ] **Code preservation:** Are code snippets and commands untouched by simplification rules?
- [ ] **Scannability:** Are bullet points led by bold key phrases?
- [ ] **Korean usage:** For a Korean report or document, did `scripts/ko_corpus.py check` run against the 모두의 말뭉치 DB, and were its real problems (어휘 / 문법 / 문장 틀) fixed?

---

## Domain Extension Triggers

Automatically activate and combine the appropriate domain extension alongside ISO 24495-1:
- **`iso-24495-2` (Legal & Compliance):** Activate when handling contracts, licenses, terms of service, privacy policies, or statutory rules. Activate `iso-24495-5` alongside it, because a legal document is a document, and clear wording inside a document nobody can navigate still fails the reader.
- **`iso-24495-3` (Science & Technical):** Activate when handling code, software architecture, technical documentation, algorithm explanations, or scientific data. Activate `iso-24495-5` alongside it whenever the output is a document, because a specification nobody can navigate fails its reader as surely as an unclear one.
- **`iso-24495-4` (Organisational Implementation, provisional):** Activate it only for organisational work: gap analysis, maturity assessment, policy drafting, review workflow design, or readiness for the future published standard. Never activate it for writing, rewriting, or reviewing individual documents.
- **`iso-24495-5` (Document Design, provisional):** Activate when producing complex multi-section documents (reports, specifications, guides, contracts) where layout, visual hierarchy, and navigation aids shape readability.
- **`iso-24495-text-audit` (Text Audit):** Never activate automatically. The user invokes it to audit one selected text file or directory.
