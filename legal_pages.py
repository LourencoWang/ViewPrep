"""Privacy, Terms and FAQ pages for ViewPrep.

Imported by build_pages.py so these share head(), footer() and STYLE with the
deck pages rather than being hand-written lookalikes that drift apart.

Every factual claim in the privacy page was checked against index.html,
assets/vplog.js and the standalone pages:
  localStorage keys   features: flashprep_progress_v2 (v1 read once to migrate),
                      flashprep_testanswers_v1, vp-starred-v1, vp-track-v1, vp-last-v1,
                      vp-interview-v1, vp-newtoday-v1, vp-content-v, vp-mm-history-v1,
                      vp-theme, vp-no-measure, Supabase session (sb-*-auth-token)
                      measurement: flashprep_visitor_id_v1, vp-first-touch-v1
  opt-out             vp-no-measure = '1' or navigator.globalPrivacyControl stops
                      measurement in index.html (measureOff) and assets/vplog.js
  Supabase auth       email + password (hashed) or Google sign-in
  progress table      user_id, deck_id, card_index, reps, ef, interval_days,
                      due_at, last_reviewed_at, updated_at
  visits table        visitor_id, timestamp
  events table        visitor_id, user_id (only when signed in), name, props
                      (including the landing source: utm tags, referring domain, path)
  feedback table      client_id, score, text, page, visitor_id, user_id, ua
  third parties       Supabase, GitHub Pages, Cloudflare, Google (sign-in),
                      Google Fonts, jsDelivr
  retention           26 months for visits, events and feedback: three pg_cron jobs
                      (viewprep-delete-visits / -events / -feedback, daily 03:23 UTC)
                      delete rows older than that by visited_at / created_at
  database access     row-level security on all four tables; progress limited to
                      auth.uid() = user_id for select/insert/update/delete; visits,
                      events and feedback are insert-only with no read policy;
                      feedback_recent view set security_invoker = true
                      (all checked in the Supabase dashboard, 12 December 2026)
"""

import json

LAST_UPDATED = "12 December 2026"
TERMS_UPDATED = "1 September 2026"
CONTACT = "support@viewprep.net"


def _p(text):
    return f"  <p>{text}</p>"


def _h(text):
    return f"  <h2>{text}</h2>"


def _ul(items):
    return "  <ul>\n" + "\n".join(f"    <li>{i}</li>" for i in items) + "\n  </ul>"


# --------------------------------------------------------------------------- privacy
MEASURE_CONTROL = """  <div class="measure-box" id="measure-box">
    <p class="measure-status" id="measure-status" role="status" aria-live="polite">Measurement is on in this browser.</p>
    <button type="button" class="btn-ghost" id="measure-toggle">Switch off measurement</button>
    <p class="measure-id" id="measure-id" hidden></p>
  </div>
  <noscript><p>Measurement only runs with JavaScript, so with JavaScript off nothing is recorded.</p></noscript>
  <style>
  .measure-box{margin:var(--s-4) 0 var(--s-6);padding:var(--s-4) var(--s-5);border:1px solid var(--line);border-radius:var(--r-2);}
  .prose .measure-box p{margin:0 0 var(--s-3);}
  .prose .measure-box p.measure-id{margin:var(--s-3) 0 0;font-size:var(--fs-sm);overflow-wrap:anywhere;}
  .measure-status{font-weight:600;}
  </style>
  <script>
  (function(){
    var OFF = 'vp-no-measure', ID = 'flashprep_visitor_id_v1', FIRST = 'vp-first-touch-v1';
    var st = document.getElementById('measure-status'), btn = document.getElementById('measure-toggle'),
        idLine = document.getElementById('measure-id');
    var gpc = navigator.globalPrivacyControl === true;
    var BLOCKED = 'Your browser is blocking storage for this site, so nothing is measured.';
    function get(k){ try { return localStorage.getItem(k); } catch (e) { return null; } }
    function render(){
      var off = gpc || get(OFF) === '1';
      if (gpc) {
        st.textContent = 'Measurement is off: your browser sends a Global Privacy Control signal.';
        btn.hidden = true;
      } else {
        st.textContent = off ? 'Measurement is off in this browser.' : 'Measurement is on in this browser.';
        btn.textContent = off ? 'Switch measurement back on' : 'Switch off measurement';
      }
      var id = off ? null : get(ID);
      idLine.hidden = !id;
      if (id) idLine.textContent = 'Measurement identifier in this browser: ' + id + '. If you want the '
        + 'records made with it deleted, quote it when you email us, before switching off, because '
        + 'switching off deletes it from this browser.';
    }
    try { localStorage.setItem('vp-probe', '1'); localStorage.removeItem('vp-probe'); }
    catch (e) { st.textContent = BLOCKED; btn.hidden = true; return; }
    if (gpc) { try { localStorage.removeItem(ID); localStorage.removeItem(FIRST); } catch (e) {} }
    btn.addEventListener('click', function(){
      try {
        if (get(OFF) === '1') { localStorage.removeItem(OFF); }
        else { localStorage.setItem(OFF, '1'); localStorage.removeItem(ID); localStorage.removeItem(FIRST); }
      } catch (e) { st.textContent = BLOCKED; btn.hidden = true; return; }
      render();
    });
    render();
  })();
  </script>"""


def privacy_body():
    o = []
    o.append('  <p class="crumb"><a href="/">ViewPrep</a> / Privacy</p>')
    o.append("  <h1>Privacy policy</h1>")
    o.append(f'  <p class="meta-line">Last updated {LAST_UPDATED}</p>')

    o.append(_p("ViewPrep is a free flashcard site run by a single independent operator, who is "
                "responsible for the data described here. This page lists exactly what the site "
                "stores, where it goes, and how to switch it off or have it deleted. It describes "
                "the site as actually built, not a generic template."))

    o.append(_h("The short version"))
    o.append(_p("You can use the entire site without an account and without giving us anything "
                "identifying. If you create an account, we store your email address so you can "
                "sign back in, and your study progress so it follows you between devices. We count "
                "visits with a random browser identifier so we can see which parts of the site "
                "work, and you can <a href=\"#measurement\">switch that off</a> in one click. We do "
                "not run ads, we do not sell data, we do not use cookies, and there are no "
                "advertising or social media trackers on the site."))

    o.append(_h("What is stored in your browser"))
    o.append(_p("Everything below is kept in your browser's local storage. It stays on your device, "
                "is not a cookie, and is removed if you clear this site's data in your browser."))
    o.append(_p("<b>Needed for the features you use.</b> These hold your own settings and work, and "
                "nothing in them is sent to us unless you sign in:"))
    o.append(_ul([
        "<b>flashprep_progress_v2</b> &ndash; which cards you have reviewed and when each is next due. "
        "If you are signed out, this is the only copy of your progress.",
        "<b>flashprep_testanswers_v1</b> &ndash; your written practice answers and the marking points "
        "you ticked.",
        "<b>vp-starred-v1</b> &ndash; cards you starred.",
        "<b>vp-track-v1</b> and <b>vp-last-v1</b> &ndash; the career you chose and the topic you last "
        "studied, so the site can take you back to it.",
        "<b>vp-interview-v1</b> and <b>vp-newtoday-v1</b> &ndash; an interview date, if you set one, "
        "and how many new cards you have started today, which together pace your reviews.",
        "<b>vp-content-v</b> &ndash; which version of the card set your progress was saved against, "
        "so that an update to the cards never scrambles it.",
        "<b>vp-mm-history-v1</b> &ndash; your recent mental maths scores.",
        "<b>vp-theme</b> &ndash; light or dark mode.",
        "<b>vp-no-measure</b> &ndash; set only if you switch measurement off below.",
        "If you sign in, the login library also keeps your session here, under a key starting "
        "<b>sb-</b>, so you stay signed in.",
    ]))
    o.append(_p("<b>Used for measurement.</b> Optional, and removed by the control below:"))
    o.append(_ul([
        "<b>flashprep_visitor_id_v1</b> &ndash; a random identifier generated in your browser. It is "
        "not linked to your name or email unless you create an account, and it lets us count how "
        "many separate people use the site rather than how many page loads there were.",
        "<b>vp-first-touch-v1</b> &ndash; how this browser first arrived at the site: the campaign tag "
        "in the link, if there was one, the domain of the website that sent you, the page you "
        "landed on and the date.",
    ]))

    o.append(_h("What is stored on our server"))
    o.append(_p("The site uses <a href=\"https://supabase.com\" rel=\"noopener\">Supabase</a> as "
                "its database and login provider. These tables hold data:"))
    o.append(_ul([
        "<b>Accounts</b> &ndash; your email address and a password. The password is hashed by "
        "Supabase before storage, which means it is kept as an irreversible scramble that nobody, "
        "including the site owner, can read. If you choose <b>Continue with Google</b> instead, there "
        "is no password: Google confirms who you are and shares your email address and basic profile "
        "details, such as your name, which are stored with the account.",
        "<b>Progress</b> &ndash; for signed-in users only: which deck and card, how many times you "
        "have reviewed it, its current interval and when it is next due. It is linked to your "
        "account so it can sync across devices.",
        "<b>Visits</b> &ndash; one row per page load: the random browser identifier above and the time.",
        "<b>Usage events</b> &ndash; a small number of records such as opening a deck, reviewing your "
        "first card of a session, finishing a session, being shown the account prompt, and the page "
        "you arrived on with the campaign tag and referring domain described above. Each carries the "
        "random browser identifier, and your account id only if you are signed in. We record what "
        "happened, not what you answered.",
        "<b>Feedback and card reports</b> &ndash; only when you send one: your score, anything you "
        "type, the page you were on, the random browser identifier, your account id if signed in, "
        "and your browser's user agent (the browser and operating system version it reports), which "
        "helps us reproduce problems.",
    ]))
    o.append(_p("We do not store your IP address in any of these tables, and we do not store your "
                "university or anything you did not type in or choose to share. Like any web "
                "service, our hosting and database providers keep short-lived technical logs of "
                "requests, which include IP addresses, to run the service and keep it secure."))

    o.append(_h("Why we collect it"))
    o.append(_ul([
        "<b>Your account and synced progress</b> exist to give you the service you signed up for, so "
        "they rest on providing that service to you.",
        "<b>The browser storage needed for features</b> is strictly necessary to provide what you "
        "asked for, such as remembering your progress and settings.",
        "<b>Measurement</b> (the browser identifier, visits, usage events and how you arrived) is used "
        "only to produce statistics that show which parts of the site people use or abandon, so we "
        "can improve it. It is never used for advertising, never sold or shared, and never used to "
        "build a profile of you. UK law allows this kind of statistical measurement without asking "
        "first, provided we tell you about it clearly, which this page does, and give you a simple, "
        "free way to object, which the control below does. Using these records rests on our "
        "legitimate interest in running and improving the site.",
        "<b>Feedback and card reports</b> rest on our legitimate interest in fixing the problems you "
        "report.",
    ]))

    o.append('  <h2 id="measurement">Switch off measurement</h2>')
    o.append(_p("This stops the visit counter, usage events and landing record on this browser from "
                "the moment you press it, and deletes the measurement identifier and landing record "
                "stored here. Your progress, settings and account are not affected, and every part "
                "of the site keeps working. The choice is saved in this browser, so set it on each "
                "browser you use. If your browser sends a Global Privacy Control signal, measurement "
                "is already off and stays off."))
    o.append(MEASURE_CONTROL)

    o.append(_h("Third parties that see something"))
    o.append(_p("Being open about this, because these are requests your browser makes when it "
                "loads or uses the site, and each one reveals your IP address to the company involved:"))
    o.append(_ul([
        "<b>GitHub Pages</b> hosts the site's files.",
        "<b>Cloudflare</b> handles the domain and routes traffic.",
        "<b>Supabase</b> stores accounts, progress, measurement records and feedback, and sends the "
        "account emails you ask for, such as a password reset.",
        "<b>Google</b> handles the sign-in, only if you choose <b>Continue with Google</b>.",
        "<b>Google Fonts</b> serves the typeface the site uses.",
        "<b>jsDelivr</b> serves the Supabase JavaScript library.",
    ]))
    o.append(_p("None of these are advertising networks, and none receive your study data apart from "
                "Supabase, which stores it for us. Some of these providers operate outside the UK; "
                "their own terms set out the safeguards they use when data leaves the UK."))

    o.append(_h("Emails and messages"))
    o.append(_p("The only emails the site sends are the ones you trigger: confirming your address "
                "when you sign up and resetting your password. There is no newsletter or mailing "
                "list, we never send marketing emails or text messages, and your email address is "
                "never shared or sold."))

    o.append(_h("How long it is kept"))
    o.append(_p("Account and progress data is kept until you delete it or ask us to. Measurement "
                "records (visits, usage events and how you arrived) and feedback, including card "
                "reports, are deleted 26 months after they are made. Browser storage stays until "
                "you clear it."))

    o.append(_h("Your rights"))
    o.append(_p("If you are in the UK or the EU you have the right to see what we hold about you, "
                "correct it, have it deleted, or object to how it is used. The control above handles "
                "objecting to measurement straight away. For anything else, the fastest route is to "
                "email us and ask."))
    o.append(_p(f'Email <a href="mailto:{CONTACT}">{CONTACT}</a> and say what you want done. '
                "Deletion requests remove your account, your synced progress, and any events and "
                "feedback tied to your account id, plus records made with a measurement identifier "
                "if you quote it."))
    o.append(_p("If you are unhappy with how we have handled your data, you can complain to the "
                "Information Commissioner's Office at <a href=\"https://ico.org.uk/make-a-complaint/\" "
                "rel=\"noopener\">ico.org.uk</a>, though we would appreciate the chance to put it "
                "right first."))

    o.append(_h("Children"))
    o.append(_p("The site is intended for university students and adults preparing for job "
                "interviews. It is not directed at children."))

    o.append(_h("Changes"))
    o.append(_p("If this policy changes materially, the date at the top of this page changes with "
                "it. There is no mailing list, so checking this page is the way to see it."))

    o.append(_h("Contact"))
    o.append(_p(f'<a href="mailto:{CONTACT}">{CONTACT}</a>'))
    return "\n".join(o)

def terms_body():
    o = []
    o.append('  <p class="crumb"><a href="/">ViewPrep</a> / Terms</p>')
    o.append("  <h1>Terms of use</h1>")
    o.append(f'  <p class="meta-line">Last updated {TERMS_UPDATED}</p>')

    o.append(_p("By using ViewPrep you agree to these terms. They are deliberately short."))

    o.append(_h("What ViewPrep is, and what it is not"))
    o.append(_p("ViewPrep is a free educational flashcard site covering finance interview "
                "fundamentals. It is an independent project. It is not "
                "affiliated with, endorsed by, or sourced from any university, employer, bank, "
                "consultancy or commercial prep provider."))
    o.append(_p("<b>The content is educational and is not professional advice.</b> Nothing on this "
                "site is financial, investment, legal, tax or career advice, and it must not be "
                "relied on as such. The cards are written to help you learn concepts that come up "
                "in interviews. They are simplified by design, practice varies between firms and "
                "between accounting standards, and material can go out of date."))
    o.append(_p("We try hard to be accurate and correct mistakes when we find them, but we do not "
                "warrant that the content is complete, current or error free, and we do not "
                "promise any outcome. Using ViewPrep will not guarantee you an interview, an "
                "offer, or a correct answer on the day. Check anything that matters against a "
                "primary source."))

    o.append(_h("Accounts"))
    o.append(_ul([
        "You are responsible for keeping your password to yourself.",
        "Use a real email address you control, so you can recover the account.",
        "One person per account.",
        "You can ask for your account to be deleted at any time by emailing us.",
    ]))

    o.append(_h("Acceptable use"))
    o.append(_p("Please do not:"))
    o.append(_ul([
        "scrape, bulk download or systematically copy the card content;",
        "republish or resell the cards, in whole or in part, including inside another app, "
        "deck or paid course;",
        "attempt to break, overload or gain unauthorised access to the site or its database;",
        "use the site to break the law.",
    ]))
    o.append(_p("Studying the cards, sharing a link, and telling other people about the site are "
                "all actively encouraged."))

    o.append(_h("Who owns what"))
    o.append(_p("All flashcard content, text and design on ViewPrep is owned by "
                "the site's author and remains theirs. You get a personal, non-transferable right "
                "to use it to study. That right does not include redistribution."))

    o.append(_h("Availability"))
    o.append(_p("The site is free and provided as is. It may be changed, interrupted or "
                "discontinued at any time without notice. Keep your own notes if something here "
                "matters to you."))

    o.append(_h("Liability"))
    o.append(_p("To the fullest extent the law allows, we are not liable for any loss arising from "
                "your use of the site, including any interview or career outcome. Nothing here "
                "excludes liability that cannot legally be excluded."))

    o.append(_h("Governing law"))
    o.append(_p("These terms are governed by the laws of Portugal."))

    o.append(_h("Contact"))
    o.append(_p(f'<a href="mailto:{CONTACT}">{CONTACT}</a>'))
    return "\n".join(o)


# ------------------------------------------------------------------------------- faq
FAQ = [
    ("Is ViewPrep free?",
     "Yes, for now. All 2,000 cards across all 97 topics are free at the moment, with no trial and no "
     "card held back behind an account. A paid tier is likely to be added in the future, and some "
     "features may move behind it."),
    ("Do I need an account?",
     "No. You can study every card signed out, and your progress is saved in your browser. An "
     "account only adds two things: your progress survives clearing your browser data, and it "
     "follows you between your phone and your laptop."),
    ("Do I need a finance background to use it?",
     "No, and that is the point. Every deck is sequenced from the most basic concept to the more "
     "demanding ones, so you can start at accounting fundamentals knowing nothing and work "
     "upward. Most interview prep material assumes you already speak the language."),
    ("How does the review scheduling work?",
     "After each card you choose Again, Good or Easy, and the gap before you see it again grows "
     "each time you know it, in the style of Anki. A new card answered Good comes back the next "
     "day, then after three days, then about a week, up to three weeks; Easy stretches the gap "
     "further. Again brings a card back the same day and makes its gaps grow more slowly from "
     "then on. Gaps stop at three weeks because you are preparing over weeks, not years. "
     "Revise, in the main menu, shows what is ready to review now and what is coming up. "
     "Add your interview date there and no card is scheduled after the day before it, your "
     "unseen cards are spread over the days you have left, and the final 48 hours switch to "
     "a short cram of the cards you are least sure of."),
    ("What does topic performance show?",
     "Revise shows a score out of 100 for each topic you have practised enough to assess. Most of it comes from your own ratings: "
     "a card you have reviewed and pushed out to a gap of a week or more counts in full, a card "
     "seen once counts a little, and an unseen card counts nothing. The rest comes from your "
     "written answers, by how many of the key ideas each one covered, and each track's quick "
     "maths adds a small share. It is a guide to where to spend your next hour. It cannot "
     "predict how an interview will go."),
    ("What is on the cards?",
     "Eight finance careers, 97 topics in all, each track ending with a Fit &amp; Motivation deck for "
     "the 'why this career' questions. Investment banking: accounting, the three statements, "
     "valuation, LBOs, M&amp;A, equity and debt capital markets, restructuring, banks and insurers, "
     "sector valuation and takeovers. Sales and trading: how a markets desk works, bond maths, "
     "rates and the yield curve, FX, equities, options and the Greeks, credit, commodities, "
     "volatility, swaps and funding, pitching a trade, institutional sales, probability and mental maths. Private equity: paper LBOs, returns, due diligence, value "
     "creation and exits. Private credit: credit analysis, covenants, loan terms and recovery. "
     "Hedge funds: strategies, stock pitches, shorting, macro and risk. Equity research: "
     "forecasting, earnings, multiples and report writing. Asset management: asset allocation, "
     "fixed income, funds, investment styles, stewardship and the business. Wealth management: "
     "clients and suitability, financial planning and tax, retirement, protection and "
     "high-net-worth clients. Each track also has interview drills, chains of follow-up questions "
     "asked in order as an interviewer would, and a timed 30-minute case study."),
    ("Is this for UK spring weeks and internships?",
     "It suits any early finance interview. It was built during a UK spring week "
     "cycle, so the coverage leans towards the technical questions asked at first-year insight "
     "programmes, summer internships and graduate interviews."),
    ("Can I use it on my phone?",
     "Yes. The site is built to work on a phone, which is where most people actually revise."),
    ("How is this different from Anki?",
     "Anki is a powerful empty container: you supply the cards. ViewPrep ships 2,000 cards already "
     "written and ordered, so there is nothing to build before you can start. If you already have "
     "a deck you like, Anki is excellent."),
    ("Will you add more cards?",
     "Yes. New decks and cards get added over time."),
    ("How do I delete my account and data?",
     'Email <a href="mailto:%s">%s</a> and ask. Your account, your synced progress and any usage '
     "events tied to it are removed." % (CONTACT, CONTACT)),
    ("Can I suggest a correction?",
     'Please do. If a card is wrong or misleading, email <a href="mailto:%s">%s</a> with the deck '
     "and the card, and it gets fixed. A confidently wrong answer in an interview is worse than "
     "no answer, so corrections are genuinely welcome." % (CONTACT, CONTACT)),
]


def faq_body():
    o = []
    o.append('  <p class="crumb"><a href="/">ViewPrep</a> / FAQ</p>')
    o.append("  <h1>Frequently asked questions</h1>")
    o.append(_p("Everything people ask before they start. If your question is not here, email "
                f'<a href="mailto:{CONTACT}">{CONTACT}</a>.'))
    for q, a in FAQ:
        o.append(f"  <h2>{q}</h2>")
        o.append(f"  <p>{a}</p>")
    o.append('  <div class="cta-block">')
    o.append("    <h2>Start with a card, not a sales page</h2>")
    o.append("    <p>Every deck is open. Pick one and see whether it fits how you think.</p>")
    o.append('    <a class="btn" href="/">Study the cards</a>')
    o.append("  </div>")
    return "\n".join(o)


def faq_jsonld():
    """FAQPage structured data. Strips the HTML we allow in answers, since the
    schema expects text and search engines show it raw."""
    import re

    def plain(html):
        return re.sub(r"<[^>]+>", "", html).replace("&amp;", "&").replace("&ccedil;", "c")

    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": plain(q),
             "acceptedAnswer": {"@type": "Answer", "text": plain(a)}}
            for q, a in FAQ
        ],
    }


# --------------------------------------------------------------------------- 404
def notfound_body():
    o = []
    o.append('  <p class="crumb"><a href="/">ViewPrep</a> / Not found</p>')
    o.append("  <h1>That page does not exist</h1>")
    o.append(_p("The link was probably mistyped, or it pointed at something that has since "
                "moved. Nothing is broken; this address just has nothing behind it."))
    o.append(_h("Try one of these instead"))
    o.append(_ul([
        '<a href="/">Start studying</a> &ndash; 2,000 free cards, no account needed',
        '<a href="/decks/">Every topic</a> &ndash; browse all 60 and read the cards as text',
        '<a href="/faq.html">FAQ</a> &ndash; what this is and how the review scheduling works',
    ]))
    o.append('  <div class="cta-block">')
    o.append("    <h2>Or just pick a card</h2>")
    o.append(_p("Finance interview fundamentals, one card at a time."))
    o.append('    <a class="btn" href="/">Study the cards</a>')
    o.append("  </div>")
    return "\n".join(o)


# ------------------------------------------------------- commercial awareness
# Deliberately a guide and not a deck. Commercial awareness is a habit and a way
# of talking, not a set of facts that can be memorised off a flashcard, and a
# card written today about a live market would be wrong within a month.
def commercial_body():
    o = []
    o.append('  <p class="crumb"><a href="/">ViewPrep</a> / Commercial awareness</p>')
    o.append("  <h1>Commercial awareness, without the panic</h1>")
    o.append('  <p class="ed-meta">A guide &middot; {READ_MIN}-minute read</p>')
    o.append(_p("Every finance interview contains a version of the same "
                "question: what is going on out there, and why do you care. It is the part most "
                "candidates prepare last and lose points on first. This is a guide rather than a "
                "deck, because commercial awareness is a habit and a way of talking. A flashcard "
                "that told you what interest rates are today would be wrong by the time you "
                "sat the interview."))
    o.append(_h("What the question is actually testing"))
    o.append(_p("Nobody expects a first-year to have a view the desk does not already have. The "
                "interviewer is checking three things: that you read something without being told "
                "to, that you can explain it to someone who has not read it, and that you "
                "understand why it matters to the person sitting opposite you. A candidate who "
                "recites a headline fails all three. A candidate who takes one story and says "
                "plainly what happened, why it happened now, and what it changes for a bank or a "
                "client passes all three, even if the story is small."))
    o.append(_p("So the goal is not coverage. It is one or two stories you can actually hold a "
                "conversation about, plus enough of the landscape that you are not surprised by a "
                "follow-up."))
    o.append(_h("The weekly habit"))
    o.append(_p("Twenty minutes a day, or an hour on a Sunday, is enough. Read a general business "
                "paper for the front section and the companies pages, and pick one story a week "
                "to go deeper on. Keep a single page of notes with three headings: what moved in "
                "markets, one deal, one company or sector story. Write two sentences under each, "
                "in your own words. The writing is the part that makes it stick, and the page is "
                "what you re-read on the train to the interview."))
    o.append(_p("By the fourth week you will notice the same forces turning up under different "
                "headlines, which is the point at which it stops being revision and starts being "
                "awareness."))
    o.append(_h("How to talk about a deal"))
    o.append(_p("Most banking interviews ask for a deal you have followed. Use the same five beats "
                "every time and you will never ramble:"))
    o.append(_ul([
        "<b>What happened.</b> Who bought whom, for how much, announced when, cash or shares.",
        "<b>Why now.</b> The commercial reason: consolidation in a shrinking market, a capability "
        "the buyer could not build in time, a founder wanting out, a sponsor at the end of its hold.",
        "<b>How it was paid for.</b> Cash off the balance sheet, new debt, issuing shares, or a "
        "mix, and what that says about how confident the buyer is.",
        "<b>What the market made of it.</b> Which share price moved and in which direction, and "
        "the honest reading of that: a buyer falling on announcement usually means the market "
        "thinks they paid too much or doubts the synergies.",
        "<b>Your view.</b> One sentence, with a reason, and one thing that would change your mind.",
    ]))
    o.append(_p("Pick a deal in a sector the bank actually covers, and pick one small enough that "
                "you can hold the detail. A mid-sized deal you can discuss properly beats the "
                "largest deal of the year discussed vaguely."))
    o.append(_h("How to talk about markets"))
    o.append(_p("Macro questions sound open-ended but almost always want the same chain: what the "
                "central bank is doing with rates, what that does to the cost of borrowing, what "
                "that does to valuations and to the volume of deals, and who it helps or hurts. "
                "Higher rates raise the discount rate, so future cash flows are worth less today, "
                "which drags on valuations and hits long-duration, high-growth companies hardest. "
                "They also make debt more expensive, which narrows what a buyout can pay and slows "
                "leveraged deal activity. Falling rates run the same chain in reverse."))
    o.append(_p("You do not need the exact rate to the decimal, though knowing roughly where it is "
                "and which way it last moved is the minimum. What you need is the chain, because "
                "the follow-up is almost always “and what does that mean for us?”"))
    o.append(_h("The investor's version"))
    o.append(_p("Private equity, hedge fund, research and asset management interviews ask the same "
                "question with money attached: what would you buy, what would you avoid, and why "
                "now. The chain is the same but it has to end in a position. Higher rates hurt a "
                "highly indebted company and a long-dated growth stock, and help a lender whose "
                "loans float. Know one idea well enough to say what the market is missing, what "
                "would prove you wrong, and what you would do if it did. A view you can defend "
                "under one follow-up question beats three you cannot."))
    o.append(_h("Before the interview"))
    o.append(_p("Read the firm’s own recent announcements and the sectors its office is known "
                "for, so that when you are asked why this firm you are not guessing. Re-read your "
                "one page. Have your deal or industry story ready in two lengths, a thirty-second "
                "version and a two-minute version, because you will not know which one the room "
                "wants until you are in it. And if you are asked about something you have not "
                "followed, say so and offer what you have followed instead. That reads as honest, "
                "which is worth more than a bluffed answer that collapses on the second question."))
    o.append('  <div class="cta-block">')
    o.append("    <h2>The technical half</h2>")
    o.append(_p("Commercial awareness carries one half of the interview. The cards carry the other."))
    o.append('    <a class="btn" href="/">Study the cards</a>')
    o.append("  </div>")
    return "\n".join(o)


# ------------------------------------------------------------------------------ about
def about_body():
    o = []
    o.append('  <p class="crumb"><a href="/">ViewPrep</a> / About</p>')
    o.append("  <h1>About ViewPrep</h1>")
    o.append('  <p class="lede">ViewPrep is a free, independent study resource for finance interviews: '
             "flashcards, written questions, follow-up drills and timed case studies across eight career paths.</p>")
    o.append(_h("Why it exists"))
    o.append(_p("Most interview preparation assumes you already speak the language. ViewPrep starts from the "
                "foundations and works upwards, one concept per card, so someone without a finance background "
                "can reach the questions asked in a first-round technical interview. Everything is free, and "
                "nothing is held back behind an account."))
    o.append(_h("How the cards are written"))
    o.append(_ul([
        "Each card asks one question, phrased the way an interviewer would ask it.",
        "The short answer comes first: the version you would give out loud. Key interview points and a "
        "full explanation follow for when you need the reasoning.",
        "Topics run from the basics to the specialist material, and each career path is ordered in four "
        "stages: foundations, essential technicals, interview preparation, and advanced and specialist topics.",
        "Worked examples show every step, so each figure can be followed and checked.",
    ]))
    o.append(_h("Editorial standards"))
    o.append(_ul([
        "<b>Accuracy first.</b> A confidently wrong answer in an interview is worse than no answer, so "
        "corrections take priority over new material.",
        "<b>UK conventions.</b> British English, pounds sterling, and UK tax and regulation where a topic "
        "depends on them. Where UK and US practice differ, the card says so.",
        "<b>No real companies.</b> Examples use invented companies and illustrative figures, so nothing "
        "on the site is a view on a real business or a real security.",
        "<b>Plain language.</b> Jargon is defined the first time it is used, and the glossary collects the "
        "definitions in one place.",
        "<b>Honest marking.</b> Written answers are compared with hand-written marking points. The site "
        "says which ideas it found in your answer; it does not claim to judge whether you expressed them correctly.",
    ]))
    o.append(_h("Corrections"))
    o.append(_p("Every card has a report option on the study screen, and reports go straight to the person "
                f'who writes the cards. You can also email <a href="mailto:{CONTACT}">{CONTACT}</a> with the '
                "topic and the card. Errors are fixed in the next update."))
    o.append(_h("Independence"))
    o.append(_p("ViewPrep is not affiliated with, endorsed by, or sourced from any university, employer or "
                "prep platform. There is no sponsored content and no advertising."))
    o.append(_h("What ViewPrep is not"))
    o.append(_p("It is an educational resource, not financial, tax or investment advice. Rules and thresholds "
                "change, particularly in tax and pensions, so check current figures before relying on them. "
                "No study resource can promise an interview outcome."))
    o.append('  <p><a class="btn" href="/#learn">Start learning</a></p>')
    return "\n".join(o)


PAGES = [
    # slug, title, description, body fn, jsonld fn or None, sitemap priority
    ("faq.html", "Frequently asked questions | ViewPrep",
     "Is ViewPrep free, do you need an account, what is on the cards, and how the spaced "
     "review scheduling works.", faq_body, faq_jsonld, "0.7"),
    ("privacy.html", "Privacy policy | ViewPrep",
     "What ViewPrep stores, where it goes, which third parties see anything, and how to have "
     "your data deleted.", privacy_body, None, "0.3"),
    ("404.html", "Page not found | ViewPrep",
     "That page does not exist. Browse the topics or start studying 2,000 free finance "
     "interview flashcards.", notfound_body, None, None),
    ("commercial-awareness.html", "Commercial awareness for finance interviews | ViewPrep",
     "How to build commercial awareness for a banking, private equity or investment interview: the "
     "weekly habit, how to talk about a deal, and how rates feed through to valuations.",
     commercial_body, None, "0.7"),
    ("about.html", "About ViewPrep and its editorial standards | ViewPrep",
     "Who ViewPrep is for, how the flashcards are written and checked, the editorial standards they "
     "follow, and how to report a correction.", about_body, None, "0.5"),
    ("terms.html", "Terms of use | ViewPrep",
     "Terms of use for ViewPrep, including the educational content disclaimer and acceptable "
     "use.", terms_body, None, "0.3"),
]
