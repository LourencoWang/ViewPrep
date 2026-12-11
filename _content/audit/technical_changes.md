# Technical changes made during the audit (coordinator log)

- Stable ids on every card, written question, quiz question, drill step and essentials entry (Stage 1).
- cardmap.json + content version in index.html: saved progress, stars and written answers follow each question by id; remote rows encode the content version in card_index (IDX_BAND 100000). Each published layout is frozen in audit/layouts/v<N>.json and cardmap.json chains one step per version (v1 original, v2 the 1,767-card release, v3 the 1,750-card release).
- Counts stamped from data by build_pages.py (sync_counts), not hand-written.
- check_topic.py relaxed to the new standard; check_records.py, check_glossary.py, index.py, aggregate.py, audit_csv.py, inventory.py added.
- Curated glossary support in build_pages.py (_content/glossary.json; old anchors kept via old_slugs).
- Essentials per career (essentials.json keyed by track, optional label); interview plan studies unseen essentials first and the cram uses them.
- Shared "Competency questions" set (_content/competency.json -> essentials.json key "competency"): the general fit cards now live once in ibfit, so every other career's interview preparation stage shows this set, and the interview plan for non-IB careers includes it. Fit intros point to it.
- stcommod level aligned to intermediate in topics.json.
- Tools: calculators.py, market_making.py, drills.py fixes (see audit/records/tools.json).
- Analytics: vplog.js on tool pages; landing/first-touch attribution; session_end on pagehide (live before the audit).
