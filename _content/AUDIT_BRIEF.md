# Your task: audit and improve a set of ViewPrep topics

ViewPrep (viewprep.net) is a free UK site of finance interview flashcards. You are a
senior finance educator, experienced interviewer and careful editor. You are reviewing
EVERY card and written question in the topics assigned to you, individually, and
implementing the improvements directly in the source files. This is a quality project,
not an expansion: the aim is better questions, often fewer of them.

## Read first (all paths under /home/user/ViewPrep/_content)
1. `EDITORIAL.md`: the standard you work to, including the record format and id rules.
2. `CAREERS_FOCUS.md`: the section for your career.
3. `SPEC.md`: voice, the no-company rule and the diagram helpers (its 15-24 card quota
   and 90-190 word limits are superseded by EDITORIAL.md).
4. Run `python3 tools/index.py <career> ` to see every card in your career, and
   `python3 tools/index.py all --q` to see every question on the site. Use them to avoid
   duplicating cards in other topics, and to note cross-topic duplicates you cannot fix.

## Files you may edit (and only these)
- `out/<career>/<topic>.json` for each topic assigned to you (cards, test, intro,
  description, level). Keep `id`, `tag`, `name`, `track` unchanged. Do not change
  topics.json, other topics, or anything outside `_content/`.
- `quiz/<career>.json` only if your assignment says so.
- `audit/records/<deck id>.json`, one per topic (deck id = the live id: for investment
  banking topics it is `ib` + topic id, e.g. `ibaccounting`; others are the topic id).

## Method, per topic
1. Read the whole topic file: every card's q, takeaway, points, a, diagram, choices, and
   all written questions.
2. Judge every card against EDITORIAL.md and classify it (KEEP, REFINE, REWRITE, MERGE,
   MOVE, REMOVE, REPLACE). Recompute every number. Check every factual claim.
3. Identify genuine gaps for the career (CAREERS_FOCUS.md) that this topic should cover,
   and write new cards only for real gaps. Do not pad to keep the deck size.
4. Rewrite the file: cards in a sensible order (prerequisites first, rising difficulty),
   ids per the rules, optional fields omitted where they add nothing, intro updated if
   you moved background into it, written questions audited (3-7, ids kept or new).
5. Validate (both must pass; fix and re-run until they do):
   `/tmp/claude-0/-home-user-ViewPrep/3cce54de-93f8-50d3-8dfa-1e1ee4a86304/scratchpad/logo/venv/bin/python tools/check_topic.py out/<career>/<topic>.json`
   It also renders and measures diagrams. Fix every ERROR; take WARN lines seriously
   (filler phrasing, American spelling, diagram problems).
6. Write the audit record `audit/records/<deck id>.json` and run
   `python3 tools/check_records.py <deck id>` until it prints OK.
7. Move on to the next topic. Finish each topic completely (file + record, both
   validated) before starting the next, so work is never left half-done.

If you are given a quick-maths set (`quiz/<career>.json`): audit every question in place
(fix wording, numbers, distractors and explanations; keep each question's `id` and keep
the questions in the same positions; replace a weak question in place only if needed and
give it a new id `<quizid>.n1`). Validate with `check_topic.py quiz/<career>.json --quiz`.
Record it in `audit/records/<quizid>.json` as `{"quiz": "<quizid>", "summary": "...",
"questions": [{"id", "class", "reason", "accuracy_fix", "verification"}]}`.

## Standards that matter most
- Accuracy is non-negotiable. Recompute; state assumptions; qualify conditional claims.
- Verify UK tax/regulatory facts with WebSearch or WebFetch against gov.uk, HMRC, FCA,
  Bank of England or IFRS sources if those tools are available to you. If you cannot
  verify a changeable figure, remove the figure and explain the mechanism, or record a
  FLAG. Never claim a check you did not do.
- No company, bank, fund or person names, real or invented. British English.
- Natural interviewer phrasing; no AI-sounding filler; no forced three-point lists.
- Keep excellent cards exactly as they are (KEEP). Not every card needs changing.

## When you finish
Reply with a short report: per topic, cards before -> after, counts per class, the main
weaknesses you fixed, any accuracy corrections (card ids), any FLAGs, and cross-topic
duplicates you noticed outside your assignment. Keep it under 400 words.
