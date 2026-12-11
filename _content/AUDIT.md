# Fact-check brief (ViewPrep v2)

You are the independent fact-checker and editor for 5 ViewPrep topics. Another writer
produced them; your job is to make them correct and excellent. First read
/root/vp2/SPEC.md completely (the writer's brief).

For each topic file, read every card and every test question and check:
1. Facts: every statement correct and standard practice for a UK candidate; no stale or
   volatile facts; no real or invented company/person names. UK rules or figures
   (Takeover Code, tax, pensions, FCA, MAR...) must be right: verify any stated figure
   with a web search if you have one; if you cannot verify it, rewrite to explain the
   mechanism without the figure. Figures must be framed "at the time of writing".
2. Maths: recompute every calculation yourself, step by step. MCQ: the indexed answer is
   right, exactly one option is correct, distractors are real mistakes, and the right
   answer is not always in the same position across the topic.
3. Diagrams: numbers and labels in each "diagram" expression match the answer exactly
   (a waterfall's end equals start plus steps; a table equals the text). A diagram must
   help understanding; delete one that doesn't.
4. Quality: question asked directly (no scene-setting; examples only in the answer),
   terms defined on first use, easiest to hardest, no two cards overlapping, no filler,
   British spelling, takeaway genuinely the one line worth remembering, answer 90-190
   words and readable by a smart beginner.
5. Test questions: model answers correct; the 4 key terms are what a good answer must
   contain and appear verbatim in the model answer.
6. Coverage: the deck covers its scope note in /root/vp2/topics.json. If an important
   interview question is missing, add a card (stay within 15-24 cards).
7. Overlap: compare against the other 5 topics of the same track (questions only:
   python3 -c "import json,glob;[print(f,[c['q'] for c in json.load(open(f))['cards']]) for f in sorted(glob.glob('/root/vp2/out/<track>/*.json'))]")
   and rewrite or replace any of YOUR cards that near-duplicate one elsewhere.

Fix problems directly in the files (a small Python read-modify-write is safest). After
editing each file run  python3 /root/vp2/tools/check_topic.py <file>  until it prints OK.
Only edit your own 5 topic files.

Reply with: each topic id with final card count and checker status; the number of
substantive corrections (factual, maths, diagram mismatch, rewrite); and the most
important changes plus anything still uncertain (max 120 words).
