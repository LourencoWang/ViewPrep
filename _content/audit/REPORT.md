# ViewPrep curriculum audit: final report

December 2026. Covers every flashcard, written question, quick-maths question, interview
drill, case study, calculator, glossary entry and essentials set on viewprep.net.

Supporting files, all in `_content/audit/`:

| File | What it holds |
|---|---|
| `card_audit.csv` | One row per original flashcard (2,000 rows): class, outcome, revised question, reason, accuracy fix, how it was verified |
| `written_audit.csv` | One row per original written question (485) |
| `quiz_audit.csv` | One row per original quick-maths question (111) |
| `new_items.csv` | Every card and written question added, with the reason |
| `records/<deck>.json` | The per-topic audit records the CSVs are built from, plus `tools.json`, `cases.json`, `drills.json`, `essentials.json` |
| `accuracy_fixes.md` | Every factual or numerical correction, with its verification |
| `examples.md` | Before and after examples, six per career |
| `BASELINE.md` | The inventory taken before any change |
| `technical_changes.md` | The code and pipeline changes |

## 1. What was done

1. **Baseline.** The live data was inventoried and snapshotted (`original.json`), and every card, written question, quick-maths question and drill step was given a stable id.
2. **Standard.** A written editorial standard (`_content/EDITORIAL.md`) and per-career priorities (`_content/CAREERS_FOCUS.md`) were drawn up from the brief. The content checker was changed to enforce them, including removing the old 15–24 card quota.
3. **Card audit.** Every card was reviewed individually by topic, classified, rewritten where needed and recorded. Every number was recomputed, and every UK tax or regulatory claim was checked against official sources where they could be reached.
4. **Cross-career reconciliation.** Duplicates were resolved between topics and careers, shared concepts were checked for consistent definitions, and a final sweep removed generic definition openers.
5. **Supporting content.**
   - Interview drills rebuilt.
   - Essentials sets curated for all eight careers.
   - A shared competency set added.
   - The glossary rebuilt by hand.
   - Case studies, calculators, the mental maths trainer and the market-making simulator audited.
6. **Regeneration and testing.**
   - Site data rebuilt from source.
   - Counts stamped from the data.
   - Saved progress migrated by card id.
   - Full regression run.

## 2. Inventory, before and after

| Career | Topics | Flashcards | of which multiple choice | Written questions | Quick maths | Interview drills | Essential questions | Case |
|---|---|---|---|---|---|---|---|---|
| Investment banking | 19 → 19 | 404 → 372 | 70 → 66 | 95 → 101 | 16 → 16 | 4 → 4 | 100 → 100 | 1 → 1 |
| Sales and trading | 16 → 16 | 331 → 302 | 58 → 55 | 80 → 86 | 14 → 14 | 0 → 3 | 0 → 81 | 1 → 1 |
| Private equity | 11 → 11 | 218 → 179 | 27 → 26 | 55 → 58 | 14 → 14 | 4 → 4 | 0 → 55 | 1 → 1 |
| Private credit | 11 → 11 | 225 → 188 | 34 → 32 | 55 → 59 | 13 → 13 | 4 → 4 | 0 → 53 | 1 → 1 |
| Hedge funds | 11 → 11 | 222 → 188 | 40 → 39 | 55 → 59 | 14 → 14 | 4 → 4 | 0 → 56 | 1 → 1 |
| Equity research | 11 → 11 | 221 → 193 | 33 → 34 | 55 → 60 | 14 → 14 | 4 → 4 | 0 → 54 | 1 → 1 |
| Asset management | 10 → 10 | 207 → 181 | 29 → 26 | 50 → 52 | 13 → 13 | 2 → 2 | 0 → 51 | 1 → 1 |
| Wealth management | 8 → 8 | 172 → 147 | 22 → 19 | 40 → 43 | 13 → 13 | 2 → 2 | 0 → 43 | 1 → 1 |
| **Total** | **97 → 97** | **2,000 → 1,750** | **313 → 297** | **485 → 518** | **111 → 111** | **24 → 27** | **100 → 493** | **8 → 8** |

Other counts:
- **Drill steps:** 139 → 154.
- **Cards with diagrams:** 1,062 → 1,036.
- **Glossary:** 320 auto-extracted terms → 830 hand-written terms. Of the 319 old anchors, 294 still land on a term; 25 junk fragments were dropped, for example "There", "Profit" and "Oil"..
- **Shared competency set (new):** 9 questions, shown in the seven non-IB careers.
- **Topic pages and URLs:** none removed, so no redirects were needed.
- **Archived decks:** unchanged (38).

Every count on the site (homepage, about, FAQ, careers pages) is now stamped from these files by `build_pages.py` at build time, so the numbers cannot drift from the data.

## 3. Classification of every original card

| Class | Cards | Meaning |
|---|---|---|
| KEEP | 1,126 | Unchanged |
| REFINE | 331 | Same question, tightened wording, answer or numbers |
| REWRITE | 204 | Same learning objective, new question or answer. 203 kept their id, 1 took a new id. |
| MERGE | 141 | Folded into another card that now covers both |
| MOVE | 111 | 94 to a topic introduction, 6 to the glossary, 11 to a better-fitting topic |
| REMOVE | 76 | Duplicates, off-brief or low-value, with nothing lost |
| REPLACE | 11 | Swapped for a new card on a stronger question |
| **Total** | **2,000** | One row per original card in `card_audit.csv` |

How the totals reconcile:
- **Surviving original cards:** 1,126 + 331 + 203 + 11 = 1,671. That is KEEP, REFINE, REWRITE keeping its id, and MOVE to another topic.
- **New cards:** 79. The audit wrote 84, and 5 were later removed as cross-career duplicates.
- **Live total:** 1,671 + 79 = 1,750.
- **Final trim:** after the build reached 1,767, 17 further near-duplicate pairs within a career were merged to bring the total to a round 1,750. Each survivor took over any unique point, number or example from the card it replaced. No essential question, drill or shared competency card was lost.

| Career | KEEP | REFINE | REWRITE | MERGE | MOVE | REMOVE | REPLACE | Total |
|---|---|---|---|---|---|---|---|---|
| Investment banking | 269 | 60 | 28 | 23 | 18 | 5 | 1 | 404 |
| Sales and trading | 200 | 47 | 31 | 21 | 21 | 10 | 1 | 331 |
| Private equity | 113 | 33 | 22 | 26 | 11 | 9 | 4 | 218 |
| Private credit | 126 | 29 | 26 | 19 | 13 | 11 | 1 | 225 |
| Hedge funds | 110 | 42 | 32 | 15 | 10 | 12 | 1 | 222 |
| Equity research | 132 | 32 | 20 | 10 | 14 | 12 | 1 | 221 |
| Asset management | 109 | 40 | 20 | 9 | 13 | 14 | 2 | 207 |
| Wealth management | 67 | 48 | 25 | 18 | 11 | 3 | 0 | 172 |

**Written questions (485 original):**
- KEEP 338, REFINE 95, REWRITE 15, MERGE 1, MOVE 4, REMOVE 3, REPLACE 29.
- 66 new written questions were added. Most replaced definition questions with reasoning questions.
- Generic one-word marking matches were tightened throughout, so an answer no longer scores for using a common word.

**Quick maths (111):** KEEP 87, REFINE 22, REPLACE 2. Two questions were replaced in place: the IB set's one non-maths question, and a WM question that repeated a flashcard's numbers.

## 4. By career

**Investment banking.**
- **Openers and lists:** the generic openers in accounting, valuation, LBO, FIG and the capital markets topics moved into introductions or became applied questions. Examples: same EBITDA but 15x against 6x, which terminal value method to trust at peak multiples, the founder selling without a bank, and a conditional £520m bid against a certain £500m.
- **Deal process:** five deal-process cards that duplicated ECM and DCM were folded into those topics.
- **New judgement cards:**
  - valuing a loss-making software company;
  - cyclicals that look cheapest at the peak;
  - raising IRR without a higher exit multiple;
  - whether higher rates help bank shareholders;
  - liability management exercises.
- **Fit:** the fit topic is now the single home for the competency questions every finance interview uses.

**Sales and trading.**
- **Foundations restructured:**
  - Mental maths is now pure technique, linked to the trainer.
  - Probability absorbed the probability cards that were scattered elsewhere.
  - The desk topic's lists became questions about why clients pay a bank to trade.
- **List cards turned into diagnoses:** "what moves oil" became telling supply from demand in a 10% move, and "what moves exchange rates" became the same rate rise producing opposite reactions.
- **Corrections:** the most numerous of any career (24), covering DV01, FX settlement, the cross-currency basis, the clearing-house default waterfall, SONIA, Z-spread, monthly volatility and an option delta sign.
- **Drills:** three S&T interview drills added (bond risk, an options hedge, an FX hedge). The career had none before.

**Private equity.**
- **Duplicates removed:** paired cards on model blocks, debt schedules, IRR pitfalls and exits were merged. Returns attribution and "raising IRR without a higher exit multiple" now each appear once in the career.
- **Instrument cards made applied:**
  - when to use second lien or mezzanine;
  - unitranche against syndicated loans;
  - customer concentration;
  - subscription-business diligence.
- **Consistency:** cash conversion is now defined consistently. Sourcing uses the operating, pre-tax measure; valuation calls its after-tax version free cash flow conversion.

**Private credit.**
- **Downside protection:** the career is now centred on it. New cards cover:
  - how far base rates can rise before interest cover breaks, hedged against unhedged;
  - declining a 7%-margin loan from a strong sponsor;
  - first-out/last-out recovery;
  - which terms protect the downside and which only add return.
- **Restructuring:** copies that repeated investment banking's were reframed from the senior lender's seat.

**Hedge funds.**
- **Generic openers:** the "what is a hedge fund" style openers moved into introductions.
- **Applied cards now cover:**
  - a dollar-neutral book losing money on a quiet day;
  - a borrow fee jumping to 15%;
  - being right on earnings and still losing money;
  - a high Sharpe ratio that is fragile;
  - whether every long idea needs a catalyst.
- **Duplicates:** the TERP drill was removed because it duplicated ECM, and the Kelly and sum-of-the-parts cards were given distinct numbers from their S&T and ER twins.

**Equity research.**
- **Generic openers:** each topic's generic opener moved into its introduction.
- **Applied cards:**
  - five forces is now explaining poor airline returns;
  - sector KPIs became a like-for-like comparison;
  - new cards cover recurring-revenue claims, revenue up but profit down, and revising a target after results.
- **Regulation:** unverifiable claims about UK research rules were removed rather than left standing.

**Asset management.**
- **Openers and duplicates:** openers and list cards moved into introductions, and duplicates were resolved. Active share is now calculated once and read alongside tracking error once.
- **New cards:**
  - diversification failing in a crisis;
  - unexplained underperformance;
  - the 2022 LDI crisis;
  - why traditional managers buy private markets businesses.
- **Stewardship:** the topic is updated for the 2024 listing rules and the 2026 Stewardship Code.

**Wealth management.**
- **Tax and regulation:** refreshed to the October 2026 Budget and current FCA rules, and agreed across every topic:
  - BADR limit;
  - dividend and property income rates;
  - Business Relief at £2.5m;
  - pensions in inheritance tax from April 2027;
  - targeted support;
  - client categorisation from December 2026;
  - FSCS limits.
- **List cards became client scenarios:** for example, the unmarried partner with no will, and the nervous client after a £120,000 fall.

## 5. Examples

Six before-and-after examples per career are in `examples.md`. Three of them:

- **Investment banking, ibcomps:**
  - Before: "What makes one company trade at a higher multiple than its peers?"
  - After: "Two companies in the same sector both earn £100m of EBITDA, yet one trades at 15x and the other at 6x. What could justify the gap?"
- **Sales and trading, stdesk:**
  - Before: "What does a bank's markets division do, and why does it exist?"
  - After: "Why do clients pay a bank to trade with them rather than wait to find a buyer or seller themselves?"
- **Private equity, pediligence:** four list cards (workstreams, legal, tax, ESG) became one question: "Beyond the financials, which due diligence findings most often change the price or stop a deal?"

## 6. Accuracy corrections

119 corrections in all: 113 on flashcards and 6 in the quick-maths sets, each listed with its verification in `accuracy_fixes.md`. By career, flashcards only:

| Career | Corrections |
|---|---|
| Sales and trading | 24 |
| Investment banking | 21 |
| Wealth management | 18 |
| Asset management | 14 |
| Hedge funds | 12 |
| Equity research | 10 |
| Private credit | 8 |
| Private equity | 6 |

Representative corrections:

- **Wrong numbers:**
  - Monthly volatility was given as 16% ÷ 12; it is 16% ÷ √12, about 4.6%.
  - A put's delta sign was wrong.
  - A fulcrum example had every lender repaid in full.
  - Sortino was miscalculated.
  - LBO debt balances were rounded the wrong way.
  - A gilt hedge with an implausible duration.
- **Wrong mechanics:**
  - The cross-currency basis effect was backwards.
  - The clearing-house default waterfall was out of order (checked against EMIR Art. 45).
  - The swap par rate was described as an average of zero rates rather than forward rates.
  - Z-spread was defined against par swap rates.
  - Leverage was said to always lift returns.
  - The entry-versus-exit multiple effect was explained by timing rather than proportion.
- **Out-of-date rules, now current:**
  - UK IPO research rules (FCA PS26/16).
  - The research joint-payment option (FCA PS24/9).
  - Shareholder votes after the July 2024 listing reforms.
  - FRS 102 leases from 2026.
  - Targeted support from April 2026.
  - October 2026 Budget changes to BADR and property income.
  - Business Relief at £2.5m.
- **Unsupported claims removed or qualified:**
  - Research-rule claims that could not be verified.
  - "The largest business" and "the ten most traded currencies".
  - A restructuring rule of thumb.

**Calculators and tools** (`records/tools.json`):
- **Terminal value:** the sensitivity table overflowed to values around £3×10^20m.
- **Paper LBO:** it showed negative equity and negative MOIC.
- **Accretion and dilution:** the sign was wrong for a loss-making buyer.
- **Covenant headroom:** it read "a fall of −20%" in a breach.
- **Market-making simulator:** wrong "reacting to news" verdicts, and a width shown as "200000000.00 standard deviations".

All are fixed and covered by new tests.

## 7. How saved progress is protected

- **Stable ids.** Every card, written question and quick-maths question has a permanent id (`ibdcf.09`; new cards `ibdcf.n1`), and drills and essentials refer to cards by id.
- **Card map.**
  - Every published layout is frozen in `audit/layouts/` (version 1 is the original content; version 2 was the 1,767-card release; version 3 is the 1,750-card release after the final trim).
  - `cardmap.json` holds one step per version, listing where each position of the older layout now sits. A browser or synced row from any earlier version follows the steps in turn, so it lands on the same question.
  - The first time a returning browser loads new content, its study schedule, stars and written answers are moved once; a version key stops this from repeating.
  - `assemble_v2.py` creates a new version only when the layout changes. Until that version is live it overwrites it rather than stacking unpublished versions.
- **Signed-in users.**
  - Supabase rows encode the content version in `card_index`: version 2 rows are stored as 100,000 + position and version 3 rows as 200,000 + position. Old rows are translated on read and never rewritten in bulk.
  - Testing found and fixed a race: a signed-in user's progress could be translated twice if it loaded before the local migration. The migration now always runs first.
- **Changed objectives.**
  - **Retired, merged or replaced cards:** their history is not carried to another card. A merged card tested a narrower point, so marking the surviving card as known would overstate what was learned.
  - **Rewrites:** a rewrite that kept its id tests the same objective, so its history carries over.
  - **New cards:** they start fresh.
  - **Retired cards:** dropped from reviews, drills and essentials. The assembler fails a strict build if anything still points at a retired card.

## 8. Test results (run on the final build)

| Check | Result |
|---|---|
| `check_topic.py` on all 97 topic files | 97 pass. 6 warnings remain, all deliberate: Excel `Sheet!A1` references and a literal "in today's" |
| `check_topic.py --quiz` on 8 quick-maths sets | 8 pass |
| `check_records.py --all` | 97/97 topics and 8/8 quick-maths sets have records; 0 errors |
| `check_glossary.py` | 830 terms; 0 errors, 0 warnings |
| `assemble_v2.py --strict` | No reference to a retired card from any drill, essentials set or competency set |
| `build_pages.py` | 196 files, 1,750 cards; site counts stamped from data |
| Smoke test (home, learn, practice, written test, reviews, deep links, back button) | Pass, no page errors |
| Study flow (flip, points, rating, session end, resume, essentials, drill) | Pass, no page errors |
| Written test flow and marking feedback | Pass |
| Calculators (original suite) | Pass, no errors |
| Calculators (new suite, including 3,600-input fuzz) | 121 / 121 |
| Mental maths and market-making suite | 341 / 341 |
| Mental maths and market-making (new checks) | 16 / 16 |
| Essentials in every career (row opens the right set; interview plan starts with an essential) | 8 / 8 careers |
| Shared competency set (shown in non-IB careers, opens, counted in the interview plan) | Pass |
| Migration, unit (remap, stars, answers, idempotent, fresh browser) | Pass |
| Migration against the real card map (every original card and question seeded) | 1,671 / 1,671 surviving cards and 561 / 561 answers on the right question; 0 misplaced; idempotent |
| Migration from the 1,767-card release (every card on that layout seeded, in the browser and as synced rows) | 1,750 / 1,750 cards and 629 / 629 answers on the right question; the 17 trimmed cards drop out; new writes in the version 3 band |
| Migration, signed-in user (remote rows decoded and mapped, newer row wins, writes in the new band) | Pass, 3 repeat runs |
| Migration, guest's first sign-in upload | Pass: migrated positions uploaded in the new band |
| Horizontal overflow, 14 pages at 360, 390, 768 and 1280px | 56 / 56 clean (rerun after the trim at 320, 390, 1024 and 1440px: 56 / 56) |
| Accessibility (axe), 6 pages light, 3 dark | All clean |

## 9. Verification limits and flags

- **Official sources reached only through search.** Several official sites cannot be opened directly from this build environment: gov.uk, legislation.gov.uk, fca.org.uk, the FCA Handbook and the Takeover Panel. UK tax and regulatory facts were therefore checked against those sources through search-engine summaries, and every record says which. No card relies on a figure that could not be confirmed this way: where sources disagreed (for example the cash ISA cap and savings rates from April 2027), the figure was left out and the mechanism explained.
- **Announced but not yet law.** Several items are announced but not yet law, and the cards say so:
  - the October 2026 Budget changes (BADR to £500,000, property income rates of 24/44/49%), subject to Finance Bill 2026-27;
  - the First Time Buyer ISA from April 2029;
  - the NI salary-sacrifice cap from April 2029.
- **Quoted from knowledge, not fetched:** two FCA citations (COBS 11.7 personal dealing, COBS 12.2) were not checked online. The cards word them as typical practice.
- **No unresolved FLAGs** remain in any record.

## 10. Recommendations

1. **Refresh tax and rule figures** each Budget and after major FCA policy statements. The figures are concentrated in the wealth management topics, `wmcase`, and a few IB and S&T regulation cards; searching `audit/accuracy_fixes.md` for "2026" and "2027" finds them.
2. **Re-run** `check_records.py --all` and `assemble_v2.py --strict` before any content change goes live. They catch broken drill and essentials references.
3. **Watch the analytics** for the new essentials and competency rows (`essentials_open` events now carry the set id), to see whether non-IB careers use them.
4. **Add more drills** for wealth and asset management (two each today) once usage shows drills are used.
