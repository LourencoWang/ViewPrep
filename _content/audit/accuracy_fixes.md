# Accuracy corrections

Every card whose audit record carries an accuracy fix, with how it was verified. Generated from `audit/records/` by the coordinator.

## Investment banking (21)

- **ibaccounting.19**: Takeaway overstated what an impairment proves; now says it shows the acquisition is worth less than was paid. _(checked)_
- **ibdealprocess.05**: Said the teaser tests interest 'without revealing that the company is for sale'; a teaser does signal that a business is for sale, it just withholds the name. _(checked)_
- **ibdealprocess.06**: Example described a first-round indication of interest as backed by committed funding, which is unusual at that stage; now a buyer funding from its own cash. _(checked)_
- **ibecm.05**: Absorbed card 06, whose research rules were out of date (see 06). _(source: https://www.fca.org.uk/publications/policy-statements/ps26-16-changes-information-flows-uk-equity-ipos)_
- **ibecm.06**: Said analysts from banks not on the deal must be given management access or connected research must wait longer. FCA PS26/16, in force from 5 August 2026, removed the waiting period and the unconnected-analyst requirement; research must still follow an approved prospectus or registration document. _(source: https://www.fca.org.uk/publications/policy-statements/ps26-16-changes-information-flows-uk-equity-ipos)_
- **ibecm.11**: Said the sponsor's 'remaining 90m shares' were worth £900m, which assumes it owned all 150m shares; the assumption is now stated. _(recomputed)_
- **ibecm.23**: Said convertible shares enter 'a diluted share count' only above £13; that is the banker's valuation convention, whereas IAS 33 diluted EPS includes them whenever dilutive. Now qualified. _(recomputed)_
- **iblbo.06**: Said high-yield bonds are "often unsecured or junior"; in European buyouts they are often senior secured alongside the loans, so ranking is now stated as varying. _(recomputed)_
- **iblbo.14**: Year-1 debt is £474.25m, shown as £474.2m, and year-3 debt is £408.15m, shown as £408.1m; corrected to £474.3m and £408.2m in the text and chart. _(recomputed)_
- **iblbo.19**: Year-3 debt £408.1m corrected to £408.2m (£408.15m). _(recomputed)_
- **iblbo.20**: Wrote 1.1 × 2.5 = 2.7 (it is 2.75); now 1.09 × 2.5 = 2.7, matching the unlevered beta of 1.3 ÷ 1.1875 = 1.09. _(recomputed)_
- **ibmarkets.07**: Presented higher rates as always lowering valuation multiples; now qualified as a tendency with exceptions. _(checked)_
- **ibmna.08**: MCQ distractor depended on a figure missing from the question; added "a target with 40m shares". _(recomputed)_
- **ibmna.16**: Write-up asset changed from property to plant and equipment so the ten-year depreciation in card 17 is realistic; tax wording made generic (no relief on the write-up in a share deal). _(recomputed)_
- **ibmna.18**: Added the assumptions needed for the conclusion (flat earnings, no target debt, 9% cost of capital for its risk): value £50m ÷ 9% = £556m against £600m paid, so about £44m destroyed; noted growth or synergies could flip it. _(recomputed)_
- **ibmna.20**: Said the expected earn-out is always fair valued and remeasured through profit; now: a cash (liability) earn-out is, but payments forfeited if the sellers leave are remuneration, an expense, under IFRS 3 B55(a). _(source: https://www.ifrs.org/content/dam/ifrs/supporting-implementation/agenda-decisions/2013/ifrs-3-january-2013.pdf)_
- **ibprecedents.10**: Said Rule 28 requires published synergies to be reported on by accountants and advisers "in many cases"; corrected to: reports are required for statements by the target or by a bidder offering its own shares (not a cash bidder), with all statements prepared with due care. _(source: https://www.frc.org.uk/documents/4147/SIRs_6000_Mar_2020.pdf)_
- **ibsectors.01**: Said EBITDA 'must be adjusted' for rent in retail; since IFRS 16 most lease costs already sit below EBITDA, so the point is consistent treatment of leases across peers. _(checked)_
- **ibsectors.13**: Said 3% LFL growth 'when prices are up 5%' means volumes are falling; that holds only if the retailer's own prices rose 5%. _(recomputed)_
- **ibsectors.14**: Implied reported EBITDA is after rent; under IFRS 16 it is before most lease costs, while US GAAP operating lease costs stay inside EBITDA. _(recomputed)_
- **ibthreestatement.06**: Added the unstated assumption that tax is paid within the year; otherwise cash is unchanged and a tax liability appears. _(recomputed)_

## Sales and trading (24)

- **stbonds.13**: The £7,200 figure at a price of 90 silently assumed modified duration stays at 8; now stated. _(recomputed)_
- **stbonds.14**: Replaced an unrealistic ten-year gilt (price 100, modified duration 6.4) with a consistent low-coupon gilt at 80, modified duration 8: DV01 = 0.80 × 8 × £100 = £640 per £1m. _(recomputed)_
- **stbonds.18**: Coupons compounded in arrears are not fixed at the start of the period, so duration is below the time to the next reset; wording corrected. _(checked)_
- **stcredit.07**: Said the Z-spread is added to every point of the curve of swap rates; it is added to the zero-coupon rates derived from the swap curve. _(recomputed)_
- **stdesk.04**: Said 'rules in the US and Europe' restrict prop trading at deposit-taking banks; the EU structural reform proposal was withdrawn. Now: US rules largely ban it at deposit-taking banking groups, UK ring-fenced banks may not deal in investments as principal. _(source: https://www.bankofengland.co.uk/prudential-regulation/key-initiatives/ring-fencing)_
- **stdesk.11**: Said the gilt hedge 'loses as much as the bond gains'; for a long bond hedged by selling gilts, the hedge gains about as much as the bond loses when yields rise. _(checked)_
- **stdesk.16**: Said trading on inside information is 'market abuse, a criminal and regulatory offence'. Now: insider dealing is a criminal offence and market abuse; passing information on is unlawful disclosure. _(checked)_
- **stequities.03**: Said research and execution can no longer be paid for together; the FCA reintroduced a controlled joint-payment option from August 2024, with research costs still budgeted and identified separately. _(source: https://www.fca.org.uk/publications/policy-statements/ps24-9-payment-for-optionality-investment-research)_
- **stfx.06**: Said most large FX trades settle payment-versus-payment; a substantial share of deliverable FX still settles without it, so now 'a large share'. _(checked)_
- **stfx.17**: Said G10 currencies are 'the ten most traded'; several EM and Asian currencies trade more than some G10 members, so now 'the ten major developed-market currencies'. _(checked)_
- **stmacro.09**: Said fiscal-driven falls in a haven's bonds and currency are associated with emerging markets 'rather than developed ones'; developed markets have seen this too, so now 'more common in emerging markets, though developed markets are not immune'. _(checked)_
- **stmaths.04**: The anchor was given as '£1,000 a year' and then applied to a one-off 5bp trade charge; now the anchor is time-free and the annual case is stated separately. _(recomputed)_
- **stoptions.07**: Claimed every input except volatility is observable; expected dividends are forecasts, so the claim is now qualified. _(checked)_
- **stpitch.08**: Treated the stop distance as the maximum loss; a gap through the stop can make the realised loss larger. _(recomputed)_
- **stprob.24**: Table gave −0.25% log growth for double Kelly; 0.6 ln 1.4 + 0.4 ln 0.6 = −0.24%. _(recomputed)_
- **strates.01**: Claimed rates is 'the largest' part of most markets divisions; now 'one of the largest'. _(source: https://www.dmo.gov.uk/media/eeld14ie/guidebook310725.pdf)_
- **stsales.07**: Gave next week's long-gilt auction as the catalyst for buying 30-year gilts; auctions usually cheapen long gilts beforehand, so the pitch now enters after the auction once the supply is absorbed. _(checked)_
- **stsales.08**: Softer US inflation and lower Treasury yields usually weaken the dollar, yet the update said sterling was weaker; now the dollar is softer and sterling a touch higher against it. _(checked)_
- **stswaps.01**: Described SONIA as the rate at which banks borrow from each other; it also covers borrowing from other financial firms and institutional investors. _(source: https://www.bankofengland.co.uk/markets/sonia-benchmark/sonia-key-features-and-policies)_
- **stswaps.03**: Said SONIA is published each business day; it is published the following business day for the previous day's transactions. _(source: https://www.bankofengland.co.uk/markets/sonia-benchmark/sonia-key-features-and-policies)_
- **stswaps.04**: Imprecise: the par rate is a weighted average of forward rates, not of zero rates; (0.96 × 4.17% + 0.92 × 4.35%) ÷ 1.88 = 4.26%. _(recomputed)_
- **stswaps.07**: The 'swaps are tied to bank funding rates' rationale is LIBOR-era; updated for SONIA. _(checked)_
- **stswaps.10**: Said investors hedging dollar bonds back to pounds benefit from a negative basis; they are synthetic dollar borrowers and pay it. _(recomputed)_
- **stswaps.17**: Said the CCP uses the mutualised default fund before its own capital; the CCP's dedicated own resources come after the defaulter's margin and fund contribution and before other members' contributions. _(source: https://www.legislation.gov.uk/eur/2012/648/article/45)_

## Private equity (6)

- **pediligence.07**: Conversion was defined as operating cash flow (before capex) over EBITDA, yet the card said capitalised costs explain weak conversion; capitalised spending sits in investing cash flow, so it would not show in that ratio. Conversion is now measured after capex and working capital, where capitalised costs do appear. _(recomputed)_
- **pediligence.09**: Said completing at a seasonal low is expensive for the buyer; with a twelve-month average peg the buyer is compensated pound for pound for a low completion balance. The real risks are a peg set from one month or from balances flattered by delayed payments. _(recomputed)_
- **pelbo.14**: Claimed leverage raises the return without condition and said the example ignored only paydown; now says it works only while the business earns more than the debt costs, and that interest is also ignored. 1.5x, 2.0x, 2.67x and the £100m downside recompute. _(recomputed)_
- **pelbo.15**: Attributed the effect to timing (a lower exit only trims proceeds later), which is wrong for a single-cash-flow IRR; the reason is proportion: one entry turn is 25% of a £400m cheque, one exit turn 12.5% of £1,200m. Now says this holds when the deal de-levers and the effects are roughly equal when it does not. _(recomputed)_
- **pesourcing.15**: Said the bidder's financial adviser must confirm the money; Rule 24.8 requires confirmation by an appropriate third party, usually the financial adviser or bank, and certain funds are needed before the firm offer is announced. _(source: https://code.thetakeoverpanel.org.uk/tp/rules/rule-24/rule-24-8.html)_
- **pevaluation.02**: Said only that IFRS 16 flatters EBITDA; without the matching EV adjustment the multiple is not like for like. _(checked)_

## Private credit (8)

- **pccashflow.19**: Said on-balance-sheet lease accounting applied to listed groups under IFRS 16 only; UK GAAP (FRS 102) adopted a similar lessee model for accounting periods beginning on or after 1 January 2026, so most private UK borrowers now report it too. _(source: https://media.frc.org.uk/documents/FRS_102_updates_explainer_June_2026.pdf (FRC explainer as summarised by web search; page not fetched directly))_
- **pccovenants.11**: The 20 to 25% cap is now attributed to expected savings and synergy add-backs rather than to all add-backs. _(recomputed)_
- **pcfit.16**: Said interest 'takes 60% of earnings'; at 6x EBITDA and 10% it is 60% of EBITDA, so a 40% EBITDA fall leaves interest equal to EBITDA. _(recomputed)_
- **pcratios.02**: Referred only to finance leases; under IFRS 16 lessees no longer split finance and operating leases, so the loan agreement decides which lease liabilities count. _(recomputed)_
- **pcrecovery.08**: Said that if juniors argued value was £250m they would become the fulcrum; at £250m the revolver (£20m), senior (£180m) and junior (£50m) are all paid in full, so the junior would not be the fulcrum. Now £225m, where the junior recovers half and is the fulcrum. _(recomputed)_
- **pcstructure.20**: Did not say that the deficit claimed on insolvency (the section 75 debt) is calculated on a buy-out basis, usually far larger than the accounting deficit, which understates the claim ranking alongside suppliers. _(source: https://www.ppf.co.uk/-/media/PPF-Website/Files/Trustees-and-advisers/Insolvency-and-restructuring/Guidance-Note-10---Claims.pdf (as summarised by web search; page not fetched directly))_
- **pcterms.12**: Listed only HMRC taxes and the prescribed part as paid ahead of the floating charge holder; now also includes insolvency costs and preferential employee claims, and dates HMRC secondary preference to December 2020. _(source: https://legislation.gov.uk/ukpga/2006/46/section/859H/2024-03-04)_
- **pcterms.20**: Takeaway overstated the consent needed to release security; now consistent with "all lenders or a super-majority". _(checked)_

## Hedge funds (12)

- **hfcatalysts.04**: Said the straddle price is 'roughly the size of move expected' without qualification; it approximates the expected absolute move and includes non-event volatility. _(recomputed)_
- **hfmodelling.04**: Defined net interest margin as the gap between loan and deposit rates (that is the spread); the glossary entry gives net interest income as a share of interest-earning assets. _(checked)_
- **hfmodelling.07**: The £200m fare sensitivity assumed all £10bn of revenue is ticket revenue without saying so; assumption now stated. _(recomputed)_
- **hfmodelling.09**: Said a 5% buyback lifts EPS 5.3% unconditionally; true only if profit is unchanged, before the interest cost of funding it. _(recomputed)_
- **hfmodelling.12**: Described inside information as information that 'would move the price'; UK MAR's test is precise, non-public information likely to have a significant effect on the price if made public. _(source: https://www.fca.org.uk/markets/market-abuse/inside-information-how-to-identify-control-disclose)_
- **hfperformance.10**: Symmetric-case downside deviation was given as about 6% (Sortino 1.0); for normal returns it is about 5.5% (Sortino about 1.1). _(recomputed)_
- **hfpitch.09**: Stated the missing assumptions (EPS £1.00, 15x) so the £1.20 a share follows from the text. _(recomputed)_
- **hfrisk.11**: The original implied a stop limits losses apart from a passing mention of gaps; now states plainly that a gap can take the loss far beyond the stop level. _(checked)_
- **hfshort.03**: Called interest on short proceeds 'the short rebate' and said the rebate turns negative, while the fee was counted separately; now the rebate is defined as that interest net of the fee, which can be negative on a hard borrow. _(recomputed)_
- **hfstrategies.01**: Takeaway said the fund is 'paid largely on performance'; the intro now says the manager takes a share of profits on top of a management fee. _(source: https://www.fca.org.uk/firms/aifmd/apply-authorised-aifm)_
- **hfstrategies.15**: Said the volatility was always 'bought cheaply'; the trade is attractive only when the embedded option is priced below what the share's volatility justifies. _(checked)_
- **hfvaluation.08**: Said a retailer that leases looks more cash-generative than one that owns; the precise point is that operating cash flow minus capex omits lease payments (largely financing under IFRS 16), overstating a lessee's free cash flow. _(checked)_

## Equity research (10)

- **ercalls.19**: Removed a specific claim about UK MAR's treatment of research and estimates that could not be checked against an FCA source; restated as the general inside information test. _(source: https://www.fca.org.uk/markets/market-abuse/inside-information-how-to-identify-control-disclose)_
- **erearnings.05**: Said organic growth is 'also called like-for-like growth'; like-for-like is the narrower retail measure for stores open in both periods, now stated as such. _(recomputed)_
- **erforecast.08**: Claimed costs to achieve are 'often similar in size to the first year's savings', a generalisation with no basis; now asks how large they are and when they fall. _(recomputed)_
- **erforecast.16**: Asked 'roughly how fast', which made 8.0% as defensible as 8.2%; the question now asks how fast and specifies the average share count falls 3%, and the 2% distractor is explained. _(recomputed)_
- **erindustry.10**: Called £120,000 of shop-level profit on £400,000 a '30% pre-tax return'; shop-level margin is before depreciation and the shop has a finite life, so it is now a 30% annual cash return before tax and before allowing for the lease ending or a refit. _(recomputed)_
- **erindustry.18**: Omitted that UK regulatory asset bases are indexed to inflation (CPIH) with the allowed return set in real terms; added, and the 4% example is now labelled a real, illustrative return. _(source: https://www.ofwat.gov.uk/wp-content/uploads/2023/04/Position-Statement-on-return-on-RCV-calculations-in-the-PR24-Financial-model.pdf)_
- **ermultiples.19**: Takeaway said a higher discount rate 'narrows the gap between required return and growth' and a point said it 'shrinks (cost of equity − growth)'; it widens it (3 to 4 points against 7 to 8). Also added 'all else equal': the result assumes growth expectations do not rise with inflation. _(recomputed)_
- **erquality.21**: Free cash flow was stated without saying the bridge omits interest; now 'before interest'. _(recomputed)_
- **erratings.17**: Stated as UK rules: analysts' pay not linked to specific deals, bankers cannot direct research, and all personal trades need pre-approval. These could not be verified against FCA sources and were removed or softened; the verified rules remain. _(source: https://handbook.fca.org.uk/handbook/COBS/12/2.html)_
- **erratings.18**: Removed two specific claims (quarterly frequency; proportion of each rating category given investment banking services) that could not be verified against an FCA source. _(source: https://handbook.fca.org.uk/handbook/cobs12/cobs12s4)_

## Asset management (14)

- **awmallocation.11**: Lessons listed 'inflation-linked bonds' as a 2022 diversifier without qualification; long linkers fell heavily in 2022, so the card now says short-dated bonds and cash held up and keeps linkers as a diversifier in general. _(checked)_
- **awmassets.08**: Said gold tends to do well when real rates fall without qualification; now notes central bank buying has at times lifted gold even as real rates rose. _(checked)_
- **awmassets.12**: Takeaway said combining assets lowers risk 'without giving up expected return'; corrected to: less volatile than the average of its parts while expected return is the weighted average, not higher return for free. _(checked)_
- **awmbusiness.03**: Card 03 said retail flows follow performance while card 15 said retail money is stickier than institutional; both now say new retail money chases performance while existing retail holders are often inert, and institutions review over years but leave in blocks. _(checked)_
- **awmbusiness.11**: 'Competition between the largest index providers' corrected to 'the largest index fund managers'. _(checked)_
- **awmbusiness.15**: Point said retail money is stickier than institutional without qualification; now distinguishes inert existing holders from performance-chasing new retail money. _(checked)_
- **awmbusiness.19**: Said the manager must publish a full report explaining its conclusions; since the simplified reporting rules came into force on 3 October 2025 the published report can be a summary of the assessment and its conclusion (the assessment itself is unchanged). _(source: https://www.fca.org.uk/publication/policy/ps18-08.pdf (at least two independent directors and 25% of the AFM board; rules from 30 September 2019); https://www.fca.org.uk/publication/handbook/handbook-notice-133.pdf (FCA 2025/46 amending COLL AoV reporting in force 3 October 2025, read via search summaries))_
- **awmfixedincome.17**: Described RPI as the linker index with no mention of the confirmed 2030 alignment with CPIH, which matters for anyone pricing or holding long linkers. _(source: https://uksa.statisticsauthority.gov.uk/news/response-to-the-joint-consultation-on-reforming-the-methodology-of-the-retail-prices-index)_
- **awmfunds.06**: Added the qualification that open-ended funds generally must pay out or reinvest each year's income, which is why only the trust can smooth dividends from reserves. _(checked)_
- **awmfunds.15**: Stated the assumption (a 1% charge levied on assets strictly gives 4.94% net, not 5%) and explained the £5,700 distractor; 1.06^30 = 5.743, 1.05^30 = 4.322, gap about £142,000 confirmed, chart points 179/321 and 163/265 confirmed. _(recomputed)_
- **awmfunds.20**: Diagram now shows 100m shares/£100m/100p becoming 90m/£91.5m/101.7p (£8.5m spent buying 10m shares at 85p). _(recomputed)_
- **awmportfolio.18**: Said AIM shares are exempt without qualification; HMRC exempts securities on a recognised growth market (most AIM shares) and there is now also relief for newly listed companies, so the card says 'most UK share purchases' with 'exemptions such as most shares on AIM'. _(source: https://www.gov.uk/hmrc-internal-manuals/stamp-taxes-shares-manual/stsm031160)_
- **awmstewardship.03**: The card said shareholders vote on major transactions; since the FCA's July 2024 listing reforms, significant and related-party transactions by commercial companies no longer need a vote (reverse takeovers and cancelling the listing still do). _(source: https://www.fca.org.uk/publication/policy/ps24-6.pdf (2024 listing reforms: no vote for significant or related party transactions, reverse takeovers and cancellation still need approval, read via search summaries))_
- **awmstewardship.15**: 'Free allocations for heavy industry are planned to shrink' replaced by the confirmed policy: free allocation for sectors covered by the UK carbon border levy is due to be phased down from 2027. _(source: https://www.gov.uk/government/consultations/uk-emissions-trading-scheme-free-allocation-review (November 2025 response: free allocation for UK CBAM sectors phased down from 2027))_

## Wealth management (18)

- **awmclients.12**: Stated annual review as a fixed rule without noting it is being replaced by periodic reviews from June 2027. _(source: https://www.fca.org.uk/publications/policy-statements/ps26-27-simplifying-pensions-and-investment-advice-rules)_
- **awmclients.16**: Distractor 40% matched no explained mistake. _(recomputed)_
- **awmplanning.07**: Diagram x-axis spacing distorted the projection; now evenly spaced ages. _(checked)_
- **awmplanning.09**: Lifetime ISA described as a continuing product; at the time of writing the government plans to replace it for new savers. _(source: https://www.gov.uk/government/consultations/first-time-buyer-isa-consultation/first-time-buyer-isa-consultation (First Time Buyer ISA to replace the Lifetime ISA for new savers from April 2029, confirmed at the 28 October 2026 Budget, read via search summaries))_
- **awmplanning.20**: Implied the inheritance could go into a pension freely; relief is capped at 100% of relevant earnings and by the annual allowance. _(checked)_
- **awmregulation.07**: Said only that regulators were consulting; phase 1 changes took effect in April 2026 and removal of certification depends on legislation. _(source: https://www.fca.org.uk/publications/policy-statements/ps26-6-senior-managers-certification-regime-review)_
- **awmregulation.09**: Described opting up via quantitative tests on trading activity, portfolio size and experience; from 1 December 2026 these are replaced by an expertise assessment, with a £10m wealth route and reassessment of existing clients by May 2028. _(source: https://www.fca.org.uk/publications/policy-statements/ps26-23-client-categorisation-conflicts-interest)_
- **awmretirement.04**: Distractor £36,000 had no explained error; replaced with a genuine mistake. _(recomputed)_
- **awmretirement.15**: Referred to "the allowance for tax-free lump sums"; the relevant cap on tax-free death benefits is the lump sum and death benefit allowance. _(source: https://www.gov.uk/government/publications/inheritance-tax-unused-pension-funds-and-death-benefits/inheritance-tax-unused-pension-funds-and-death-benefits)_
- **awmretirement.17**: Said full business/agricultural relief is capped at £1m per person from April 2026; the allowance was raised to £2.5m before it took effect. _(source: https://www.gov.uk/government/news/inheritance-tax-reliefs-threshold-to-rise-to-25m-for-farmers-and-businesses)_
- **wmbusiness.08**: Said a £2m client pays twice a £1m client; with tiered fees it is close to, not exactly, twice. _(checked)_
- **wmbusiness.16**: Said regulators "are reforming" the advice-guidance boundary; the targeted support regime has applied since 6 April 2026. _(source: https://www.fca.org.uk/publications/policy-statements/ps25-22-supporting-consumers-pensions-investment-decisions-rules-targeted-support)_
- **wmfit.12**: Added the regulatory complaint route: the firm must give a final response within eight weeks, after which the client can go to the Financial Ombudsman Service free of charge. _(source: FCA DISP 1.6 (eight-week final response) and the Financial Ombudsman Service)_
- **wmfit.16**: Pension IHT change now dated precisely (deaths on or after 6 April 2027) and marked 'at the time of writing'; the advice-gap point now names targeted support, which firms may offer from April 2026. _(source: gov.uk policy paper, Inheritance Tax on unused pension funds and death benefits; FCA PS25/22 (targeted support, rules from 6 April 2026))_
- **wmhnw.03**: Takeaway implied 14% applied to every sale before 6 April 2026; it applied only in 2025/26 (10% before April 2025). Added the 2026 Budget cut in the lifetime limit from £1m to £500,000 for disposals from 6 April 2027. _(source: https://www.gov.uk/government/publications/capital-gains-tax-reduction-in-the-business-asset-disposal-relief-lifetime-limit/capital-gains-tax-new-business-asset-disposal-relief-lifetime-limit)_
- **wmhnw.04**: Added the announced £500,000 lifetime limit from 6 April 2027, which changes the answer for any sale after that date. _(recomputed)_
- **wmhnw.05**: Said full Business and agricultural relief is limited to a £1m allowance per person from April 2026; the allowance was raised to £2.5m (announced 23 December 2025) before it took effect. _(source: https://www.gov.uk/hmrc-internal-manuals/inheritance-tax-manual/ihtm25520)_
- **wmprotection.22**: Said only that the FCA 'has examined' commission; its market study reported in 2026, finding competition generally working for existing customers while examining commission-driven switching and fair value. _(source: https://www.fca.org.uk/publications/market-studies/ms24-1-market-distribution-pure-protection)_

## Quick maths (6)

- **amquickmaths.03**: Said the all-in figure 'expressed per year for longer bonds' is the yield to maturity, which implies simple averaging; corrected to say YTM spreads the pull to par across the years with compounding. _(recomputed)_
- **quickmaths.07**: The question gave no revenue figure while the choices quoted profit as £21 to £26 and the answer used £100m and £26m; it now states £100m of revenue and quotes the choices in £m. _(recomputed)_
- **quickmaths.10**: The pre-rendered table labelled the industrial target 'the hedge fund', so the image was removed; the takeaway and answer now state that the test compares the P/E actually paid. _(recomputed)_
- **stquickmaths.04**: Takeaway formula now scales price as a fraction of par. _(recomputed)_
- **stquickmaths.13**: Put delta is −0.60, not 0.60; wording corrected. _(recomputed)_
- **stquickmaths.14**: Said 16% ÷ 12 = 1.3% is a monthly volatility; monthly volatility is 16% ÷ √12 ≈ 4.6%. _(recomputed)_
