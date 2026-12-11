# ViewPrep editorial standard (curriculum audit, December 2026)

This replaces SPEC.md's quotas. Where SPEC.md and this file disagree, this file wins.
SPEC.md is still the reference for the voice, the diagram helpers and the no-company rule.

## The goal

Optimise for useful financial knowledge gained per minute of studying, not card count.
1,600 outstanding cards beat 2,500 repetitive, generic or needlessly basic ones.
If a question is easy but important, keep it. If it is difficult but pointless, remove it.
If a concept is useful to read once but not to recall repeatedly, move it into the topic
intro (or the glossary). If a card is genuinely excellent, leave it alone.

The test for every card: **would a strong candidate be glad they drilled this?**

## What a good card is

- Interview relevance: a candidate could realistically be asked it, or it teaches
  something needed to answer a realistic question.
- Active recall value: recalling it repeatedly builds something (a mechanism, a link, a
  number sense, a judgement). Pure vocabulary that is obvious once read fails this.
- One principal concept per question. Natural spoken phrasing: "Walk me through...",
  "Why does...", "What happens if...", "How would you value...", "Which would you
  choose, and why?", "What could invalidate...". Vary the forms; do not start half the
  deck with "What is".
- Important definitions stay (enterprise value, free cash flow, working capital, WACC,
  IRR, duration, DV01, delta, convexity, covenant, tracking error...). Easy is fine;
  low-value is not. "What is accounting?" is low-value. "What is enterprise value?" is not.
- Beginner-friendly is not trivial: "Can a profitable company run out of cash?" is a great
  beginner card.
- Low-value patterns to remove or rewrite: "What is X and why does it matter" openers
  whose answer is generic; "why is X important"; what-does-an-analyst-do; restating the
  topic intro as a card; near-duplicates of another card (same answer, new wording);
  arithmetic drills better served by the mental maths trainer.

## Answer layers (fields)

- `q`: max ~200 chars, asked directly, no scene-setting, does not give away the answer.
- `takeaway` (shown as the short answer): directly answers the question; accurate; max
  ~170 chars. No word limit that strips an essential qualification.
- `points` (Key interview points): OPTIONAL. 1-4 distinct things a candidate would say,
  each max ~20 words. Must add something beyond the takeaway. Omit the field entirely
  when the card does not need it (a simple definition usually does not).
- `a` (Full explanation): teaches the reasoning. 20-250 words. Use judgement: a simple
  definition may need 40 words; a three-statement walk-through may need 220. Include a
  worked example, formula, assumption, exception or common mistake only where it helps.
  Plain sentences, no bullets inside.
- `diagram`, `choices`/`answer`: as SPEC.md. Keep a diagram only if it genuinely helps
  and agrees exactly with the numbers in the text.

## Writing style (no AI-sounding prose)

Write like a knowledgeable finance professional explaining to an intelligent student.
Clear, direct British English (modelling, amortisation, organisation, £). Avoid:
"crucial", "essential" (as filler), "plays a vital role", "it is important to note",
"in summary", "ultimately", "landscape", "robust", "navigate"; symmetrical
pros-and-cons lists without the trade-off; summaries repeating the explanation; vague
"this matters because it is important"; the same fictional numbers in every card.
Read the answer aloud: it should sound like a person.

## Accuracy (non-negotiable)

- Recompute every number yourself. State assumptions, units, currency, tax rate, timing
  and sign convention in any numerical question. It must be solvable from what it says.
- Conditional relationships must be stated as conditional ("all else equal", "typically",
  "under these assumptions"): more leverage does not always cut WACC; higher rates do
  not lower every equity value; a stop-loss does not cap the loss; a high IRR does not
  mean the biggest profit; diversification does not remove every risk; profit is not cash.
- UK tax and regulation (ISA, pension, IHT, CGT, FCA rules, Consumer Duty, Takeover Code,
  MAR...): verify against an authoritative source (gov.uk, HMRC manuals, FCA Handbook,
  Bank of England, IFRS Foundation) with WebSearch/WebFetch if available. Name the tax
  year or say "at the time of writing" where a figure is given. If you cannot verify a
  changeable figure, explain the mechanism without it, or mark the record
  `"verification": "FLAG: <what needs checking>"`. Never invent a source.
- No real or invented company, bank, fund or person names. No interview questions
  attributed to real firms. Do not copy from websites, books or paid prep platforms.

## Multiple choice

Exactly one correct option; four options; distractors are real mistakes (wrong sign,
forgot debt, equity vs enterprise value, wrong base); right answer not always the
longest; vary its position across the deck; the full explanation says why each tempting
wrong option is wrong.

## Fit and motivation

No scripted answers to memorise and no fictional achievements. Give a structure, what a
strong answer contains, common mistakes, and how to personalise it. Keep only
career-specific questions that test understanding of the role; cut generic ones that
repeat across careers with the same framework.

## Deck size and order

No quota. A topic has as many cards as it deserves: 6 to 50. Do not add cards to keep a
deck at 20; do not invent cards to reach round numbers. Fewer, better cards is a success.
Order cards so prerequisites come first and difficulty rises: beginner material first,
then multi-concept reasoning and calculations, then specialist nuance. Check the deck's
`level` (beginner | intermediate | advanced) still fits.

## Ids and saved progress (important)

Every card has an `id` (e.g. `ibaccounting.07`). Learners' saved history follows the id.

- Same learning objective (KEEP, REFINE, or a REWRITE that keeps the objective): keep the
  id, even if wording changes a lot. You may reorder cards freely; the id travels.
- Different learning objective (REPLACE, or a REWRITE that changes what is tested): the
  old id is retired and the new card gets a new id `<deck>.n1`, `<deck>.n2`, ... so no one
  is shown as having mastered a question they never saw.
- MERGE: the surviving card keeps its id; the merged-away id disappears (its history is
  deliberately not carried over).
- MOVE to another deck in your own assignment: move the card object with the same id.
  MOVE to intro/glossary: delete the card; put the content in the intro or a glossary entry.
- Written questions (`test`): ids `<deck>.t1`...; new ones `<deck>.tn1`... Same rules.
  A topic has 3-7 written questions.

## Written questions (test)

Test meaningful interview responses (relationships, reasoning, calculations, decisions),
not definitions. `key`: exactly 4 terms that appear verbatim in `a`. `ideas`: 3-4 distinct
ideas, each with `match` alternatives (lists of word stems that must all appear) that
fire on the model answer, are not generic single words, and accept UK and US spellings
(e.g. "amortis" and "amortiz"). The marker is keyword-based: it cannot detect negation,
so prefer match alternatives that combine two words of the reasoning. Model answer
60-140 words, natural and interview-appropriate.

## Topic intro

The intro (70-200 words) is optional reading before the cards: what the topic is, why
interviews test it, and any useful background moved out of the cards (MOVE to intro).
Concise and approachable.

## The audit record (one per deck)

Write `_content/audit/records/<deck id>.json`:

```json
{
 "deck": "ibaccounting", "career": "ib",
 "summary": "2-4 sentences: what was weak, what you changed, how the order changed.",
 "cards": [
  {"id": "ibaccounting.01", "original_q": "What is accounting, and why does a banker need to be fluent in it?",
   "class": "MOVE", "moved_to": "intro", "outcome_id": null, "revised_q": null,
   "reason": "Background, not recall: folded into the intro.",
   "accuracy_fix": null, "verification": "checked"},
  {"id": "ibaccounting.02", "original_q": "...", "class": "REFINE", "outcome_id": "ibaccounting.02",
   "revised_q": "Why does the balance sheet always balance?", "reason": "...",
   "accuracy_fix": "Said X; correct is Y.", "verification": "recomputed"}
 ],
 "new_cards": [{"id": "ibaccounting.n1", "q": "...", "why": "gap it fills", "replaces": "ibaccounting.05"}],
 "tests": [{"id": "ibaccounting.t1", "original_q": "...", "class": "KEEP", "outcome_id": "ibaccounting.t1", "revised_q": null, "reason": "..."}],
 "new_tests": [{"id": "ibaccounting.tn1", "q": "...", "why": "..."}],
 "essentials": ["ibaccounting.02", "ibaccounting.n1"],
 "glossary": [{"term": "Accrual accounting", "definition": "Standalone one-to-two sentence definition."}],
 "cross_career": ["Possible duplicate of ibthreestatement.04 (outside my assignment)."],
 "examples": [{"before": "What is accounting?", "after": "How do the three statements link?", "why": "..."}]
}
```

Classes: KEEP (no substantive change; question text identical), REFINE (minor wording or
explanation fix, same id), REWRITE (useful concept, poorly framed; keep id if same
objective, else outcome_id = new id), MERGE (outcome_id = the card it merged into),
MOVE (moved_to = intro | glossary | deck id), REMOVE (outcome_id null, or the id of an
existing card that already covers it), REPLACE (outcome_id = the new card's id).
`verification`: "checked", "recomputed" (numbers redone), "source: <url>", or
"FLAG: <what still needs verifying>". `accuracy_fix` describes any factual or numerical
error corrected (null if none). `essentials`: the few cards from this deck a candidate
with very little time must know (typically 2-6 per deck, none for minor decks).
`examples`: 2-3 of your most instructive before/after changes. `glossary`: standalone
definitions for terms you moved out of cards or that the glossary should carry.

Do not force changes: KEEP is a perfectly good outcome for a strong card.
