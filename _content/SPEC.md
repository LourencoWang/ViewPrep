# ViewPrep card spec (v2: six finance tracks)

ViewPrep is a free UK site of flashcards for finance interviews (students applying for
spring weeks, internships and graduate roles). You are writing one or more **topics**.
Each topic is a deck of about **20 flashcards** (min 15, max 24; go under 20 only when
the topic is genuinely simple and more cards would be filler), plus **5 written test
questions**.

Read 3-4 existing cards in `/root/prepledger-repo/decks.json` first to calibrate the
voice and length. The existing content is ViewPrep's own original work: where an
existing card fits your topic well you may reuse or adapt it (the IB track mostly
should). Never copy text from websites, books or other courses. Write everything in
your own words.

## Voice

- British English (modelling, amortisation, organisation), £ by default ($ fine for US
  markets context). Plain, precise, confident, a little dry. No exclamation marks, no
  hype, no "great question", no emojis.
- Zero-background rule: a smart student who has never studied finance must be able to
  follow every answer. Define each term the first time it appears in an answer, in a
  clause, not a lecture ("EBITDA, operating profit before depreciation and amortisation, ...").
- Explain why, not only what. Interviews test understanding.

## Card fields

```json
{"q": "...", "takeaway": "...", "a": "...", "diagram": "python expression or omit",
 "choices": ["4 options"], "answer": 0}
```

- **q**: the question, asked directly, as an interviewer would. Max ~200 characters.
  No scene-setting or office choreography ("your MD asks you before a meeting..." is
  banned). Figures go in the question only when the answer depends on them. **Examples
  belong in the answer, never in the question.**
- **takeaway**: the one line to remember, max ~170 characters. It is shown bold above
  the answer.
- **a**: the answer, about 90-190 words (roughly 500-1,200 characters). Concrete: use a
  small worked example with round numbers where it helps. No bullet points inside; plain
  sentences. No "trap" or "follow-up" notes.
- **diagram** (optional): a Python expression calling one of the helpers below. It is
  rendered to SVG by the build. Use a diagram on roughly **40-60% of cards**, only where
  a picture genuinely helps: flows, waterfalls, bridges, structures, comparisons,
  formulas, ranges, timelines. A diagram must agree exactly with the numbers in the
  answer.
- **choices/answer** (optional, for calculation cards only): exactly 4 short options
  (max ~40 characters each) and the 0-based index of the right one. Distractors must be
  the real mistakes people make (wrong sign, forgot the debt, used the wrong base), never
  silly filler. The answer text must explain the working. Use for 2-5 cards per topic
  where there is a calculation to do; most cards are plain flip cards.

Order cards from easiest to hardest. The first card should be an inviting
"what is it and why does it matter" card.

## Topic fields

```json
{"id": "...", "tag": "short label <=18 chars", "name": "Topic name",
 "description": "one sentence, max ~110 chars",
 "intro": "80-130 word paragraph: what this topic is, why interviews test it, what the deck covers",
 "track": "...", "level": "beginner|intermediate|advanced",
 "cards": [...],
 "test": [ {"q": "...", "a": "model answer 60-140 words", "key": ["4", "key", "terms", "here"]} x5 ]}
```

- `id`, `track` and `name` are given to you in the task; keep them exactly.
- **test**: 5 written-answer questions for the Test Yourself feature. The student types
  an answer and it is marked on whether it contains the key terms. Each `key` is exactly
  4 short terms (1-3 words each) that a good answer must use, and **every key term must
  appear verbatim (case-insensitive) inside that item's `a`**, or it can never be awarded.
  Test questions should not just repeat a card's question word for word.

## Content rules

- **No named companies, people or funds**, real or invented. Use role descriptors: "the
  retailer", "a software company", "the target", "the private equity buyer", "a
  pension fund". No real bank, fund or company names, and no invented brand names.
- **No volatile facts.** Avoid figures that go stale (this year's ISA allowance, the
  current base rate, a fund's AUM, league tables). If a number is needed for teaching,
  make it clearly illustrative ("say rates are 5%"). For UK tax/regulation concepts,
  explain the mechanism; if you must state a rule's figure, say "at the time of writing"
  and be sure it is correct.
- **Accuracy is everything.** Check every calculation twice. Every number in a diagram
  must match the answer. If unsure about a fact, leave it out.
- No duplicate cards within a topic. Avoid near-copies of cards in other topics of your
  track; across tracks, shared fundamentals are fine but frame them for that job.
- UK context where it matters (CISI/IMC qualifications, FCA, ISAs, SIPPs), but most
  finance is global.

## Diagram helpers (from `/root/vp2/tools/diagrams.py`)

Colours are names: 'blue', 'amber' (brand navy), 'green', 'ink', 'faint'. The diagram
is 440 units wide. Keep labels short (they do not wrap): ~14 characters per box label
line in a 4-box flow, ~20 in tables. Use '\n' for a second line where allowed.

- `formula(items, result, title=None)`: items `[('Label\nline2','blue'), '−', ('Label','amber')]`, result `('Result\nline2','green')`. 2-3 boxes max.
- `bars(groups, title=None, unit='', h=180)`: `[('Label', 42, 'blue'), ...]` vertical bars, values must be >= 0.
- `hbars(rows, title=None, unit='', h=None, mx=None)`: `[('Label', 2.5, 'blue', 'short note or ""'), ...]`. Label max ~22 chars, note max ~24 chars.
- `flow(steps, title=None, colours=None, h=None)`: `['Step one', 'Step\ntwo', ...]` up to 8 boxes (wraps after 4).
- `waterfall(start, steps, end, title=None, h=190)`: `('Revenue', 100), [('Costs', -60, 'amber'), ...], ('Profit', 40)`. End must equal start + sum(steps).
- `table(headers, rows, title=None, widths=None, h=None)`: small grid, up to ~6 rows, 2-5 columns; `widths` must sum to 440.
- `spectrum(left, right, markers, title=None)`: `markers=[('Label', 0.3, 'blue')]`.
- `pyramid(levels)`: `[('Top', 'ink'), ('Middle', 'blue'), ('Base', 'amber')]` top to bottom.
- `line(series, xlabels, title=None, h=180, ylab=None)`: `[('Name', [1,2,3], 'blue')]`.
- `split(left_title, left_lines, right_title, right_lines)`: two panels, up to ~6 short lines each (max ~34 chars per line).
- `ranges(rows, lo, hi, title=None, unit='x')`: football field `[('Comps', 8, 11, 'blue')]`.

Titles are short uppercase labels (max ~44 chars). Example:
`"waterfall(('EBITDA', 100), [('Tax', -15, 'amber'), ('Capex', -20, 'amber'), ('Working capital', -5, 'amber')], ('Free cash flow', 60), title='From EBITDA to free cash flow, £m')"`

## The checker (mandatory)

Write each topic to `/root/vp2/out/<track>/<id>.json` (UTF-8, indent 1), then run:

    python3 /root/vp2/tools/check_topic.py /root/vp2/out/<track>/<id>.json

It validates the schema and rules, renders every diagram and measures it in a browser
(text outside the frame, overlapping labels, labels spilling out of boxes, low
contrast). **Fix every ERROR it reports and re-run until it prints `OK`.** Treat WARN
lines seriously and fix them unless clearly a false alarm.
