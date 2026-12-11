# Stage 4-5 brief: reconciliation, drills, glossary and essentials

Every card on ViewPrep has now been audited topic by topic (records in
`audit/records/`). This stage works across topics and careers. Read `EDITORIAL.md`
(the standard and the record format) and `CAREERS_FOCUS.md` first. All paths are under
`/home/user/ViewPrep/_content`. British English. No company, bank, fund or person names.
Never touch git, `assemble_v2.py`, `build_pages.py`, `index.html` or anything outside
`_content/`. Keep scratch files in your own folder under the session scratchpad
(`/tmp/claude-0/-home-user-ViewPrep/3cce54de-93f8-50d3-8dfa-1e1ee4a86304/scratchpad/<your-role>/`),
never loose in the shared scratchpad, because other agents work in parallel.

Useful tools:
- `python3 tools/index.py <career>|all [--q]`: every card (id, question, short answer).
- `/tmp/claude-0/-home-user-ViewPrep/3cce54de-93f8-50d3-8dfa-1e1ee4a86304/scratchpad/logo/venv/bin/python tools/check_topic.py out/<career>/<topic>.json`
- `python3 tools/check_records.py <deck>` or `--all`
- `python3 assemble_v2.py` rebuilds the site data and, at the end, lists every drill or
  essentials reference that points at a card that no longer exists. It is safe to run.

---

## Role R1 / R2: cross-career reconciliation

R1 owns the topic files of **ib, pe, pc, er**. R2 owns **st, hf, awm, wm** (the wm
career's topics include `awmplanning`, `awmretirement`, `awmclients`, `awmregulation`,
which live in `out/wm/`). Edit only topic files in your own group, plus the matching
`audit/records/<deck>.json`.

Inputs: `audit/stage4_notes.md` (overlaps the auditors reported) and
`audit/cross_career_all.md` (every record's `cross_career` notes). Verify each claim
yourself with `tools/index.py`: some are already fixed, some are not real duplicates.

1. **Semantic duplicates.** Two cards test the same objective.
   - Within one career, keep the better card and MERGE the other into it (move any
     worthwhile detail across), or reframe one so each tests something different.
   - Across careers, overlap is often right: a DCF question belongs in IB and in ER.
     Keep both when each is framed for its career (the IB card about a deal, the HF
     card about a position). Remove or reframe only when two cards in different
     careers are word-for-word or number-for-number the same, or when one career's copy
     is off its brief. Where the identical numbers are the problem, change the numbers
     in the card that is less central to its career.
   - For a pair that spans both groups, change only the copy in your own group, and only
     if yours is the less central one (an LBO card is central to PE, peripheral to WM).
2. **Concept consistency.** Check that these are defined and used the same way wherever
   they appear: enterprise value, equity value, net debt, EBITDA (and adjustments), free
   cash flow (unlevered/levered, before/after tax), cash conversion, WACC, CAPM, IRR,
   MOIC/TVPI/DPI, leverage and coverage ratios, duration, DV01, yield, spread, carry,
   Sharpe ratio, tracking error, alpha, beta, active share, VaR. A different definition
   is fine only if the card states which one it uses; contradictions are errors. Also
   check that UK tax and regulatory facts agree across topics (same rate, same date).
3. **Generic-opener sweep.** In your group, find any surviving card whose question is a
   bare definition or list recital ("What is X?", "What are the main types of Y?",
   "Name the ...") with no applied angle, and make it applied, fold it into another
   card, or move it to the intro. Known: `erindustry.05` (five forces), `erindustry.15`
   (sector KPIs), `ibexcel.06` (what is a financial model).
4. **Spot-verify** the time-sensitive claims listed under "VERIFY" in
   `audit/stage4_notes.md` that fall in your group. If a claim cannot be confirmed
   through WebSearch, remove the specific date or figure and keep the mechanism.

Every change to a card must be reflected in its deck's record: update the original
card's entry (class, outcome_id, revised_q, reason; MERGE/REMOVE outcome rules as in
EDITORIAL.md), or edit/remove a `new_cards` entry for a card added in Stage 3. Add a
`"stage4"` note string to each entry you change. Both checkers must pass for every deck
you touch. Report: what you merged, reframed or corrected (ids), contradictions found,
anything you left for the other group. Under 400 words.

---

## Role D: interview drills

Drills are fixed chains of 3-6 existing cards, played in order, that mimic an
interviewer's follow-ups: recall, then working, then judgement. Sources: `chains/<track>.json`
(asset and wealth management share `chains/awm.json`; a drill's career is that of its
first card). Each step is `{"id": "<card id>", "why": "<why this follow-up>"}`; any
`deck`/`card`/`q` fields in the source are filled in by the assembler and can be left
as they are or removed.

1. Review every drill against the audited cards: every step must be a current card id
   (old ids that were merged are followed automatically, but repoint them to the real
   card), the order must make sense, each `why` must fit the card as it now reads, and
   the intro must be accurate. Use the new applied and judgement cards where they make
   a better final step.
2. Six steps currently point at retired cards with no successor (run `assemble_v2.py`
   to see them). Fix every one.
3. Sales and trading has no drills. Add two or three for S&T if the cards support
   coherent chains (for example, a bond's price and risk, an options position, an FX
   trade), in a new `chains/st.json` with `{"track": "st", "chains": [...]}`. Wealth
   management drills live in `chains/awm.json` and should open on a wealth card.
4. A drill must not reuse the same card twice; a card may appear in more than one drill.

Finish when `python3 assemble_v2.py` reports no missing drill references. Record what
you changed in `audit/records/drills.json` as `{"summary": "...", "drills": [{"track",
"id", "change": "kept|revised|new|removed", "notes"}]}`. Report under 300 words.

---

## Role G: the glossary

Build the curated glossary `glossary.json`: a JSON list of
`{"term", "definition", "decks": [live deck ids], "aliases": [], "old_slugs": []}`.
It replaces the old auto-extracted glossary, whose 320 terms (with their URL anchors) are
in `audit/glossary_old.json`; many of its "definitions" are card answers that do not
stand alone (for example "Accounting: Accounting is the language every valuation ...").

Inputs: `audit/glossary_old.json`; the `glossary` suggestions in every record
(aggregated in `audit/glossary_suggestions.json`); cards moved to the glossary
(`class` MOVE with `moved_to` "glossary" in the records); and the cards themselves.

Standards:
- A definition stands alone: a reader who lands on it from search understands the term
  without the card. One or two sentences, 12-45 words, plain British English. Define,
  then add the one point that matters in an interview if there is room. No circular
  definitions, no worked examples, no filler.
- Accurate and consistent with the cards (check the card that teaches the term).
- Include terms a finance interview candidate genuinely needs. Drop vague words
  ("accounting", "strategy") and terms that are not finance vocabulary. No quota.
- `decks`: one to three live deck ids where the term is actually taught, most useful
  first (find them with `tools/index.py all`). Each must teach the term, not merely
  mention it.
- `aliases`: abbreviations and alternative names a user might search ("EV" for
  enterprise value). An abbreviation should usually be an alias of the full term, not a
  separate entry.
- `old_slugs`: anchors from the old glossary that should land on this entry. If an old
  term survives under the same name, nothing is needed (its anchor is generated from the
  term). If it was renamed or folded into another entry, list its old slug here. An old
  term dropped as worthless may lose its anchor; list such drops in your report.

Validate with `python3 tools/check_glossary.py` (no errors; read every warning).
Report: term count, how the old 320 were handled (kept, renamed, merged, dropped), notable
corrections. Under 300 words.

---

## Role E: essentials per career

`essentials.json` holds one curated set per career: the cards a candidate most needs to
be able to answer in a first-round interview. The interview plan studies them first, and
the Learn page shows them as a featured row. Only investment banking has a set today
(about 100 cards across eight core topics, titled "The {n} essential technicals").

1. Build a set for every career: ib, st, pe, pc, hf, er, awm, wm. Format per career:
   `{"id": "<track>essentials", "title": "The {n} essential ...", "label": "...",
   "intro": "...", "steps": [{"id": "<card id>"}, ...]}`. Keep `"id": "ibessentials"`
   and the IB title wording ("essential technicals"); for the other careers use "The {n}
   essential questions" and label "Essential questions" (IB label "Essential
   technicals"). The intro is one or two plain sentences on what the set covers.
2. Start from the auditors' nominations (the `essentials` list in each record;
   aggregated in `audit/essentials_nominations.json`) and `CAREERS_FOCUS.md`. Choose
   the questions that are asked most often and that every later question builds on,
   plus the key applied and judgement questions. Leave out fit and motivation decks,
   specialist and later-round material, and near-duplicates. Order the set from
   foundations to judgement, grouped by topic.
3. Size by judgement, not quota: roughly 40-80 cards for a career, up to about 100 for
   IB. Re-curate the IB set against the audited cards (it was chosen before the audit).
4. Every step must be a current card id. Run `python3 assemble_v2.py` and confirm it
   prints 8 essential sets and no missing essentials references.

Record the choices in `audit/records/essentials.json` as `{"summary": "...", "sets":
{"<track>": {"count": n, "topics": {"<deck>": n}, "notes": "..."}}}`. Report under 300
words.
