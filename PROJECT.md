# Neta report card: idea, process and next steps

Last updated 22 December 2026. For refresh commands and file locations, see [README.md](README.md).

## The idea
A website that shows how an elected MP or MLA is performing. You pick a constituency on a map or in a list, or search for a politician, and see what they have done. It brings together official records, attendance, funds and news, with AI doing the consolidation.

**Long-term vision:** a report card that informs voters, and so pushes representatives to improve. That is distant, but it sets the direction.

**Approach agreed**
- Start with one constituency in Kerala, see if it makes sense, then expand.
- Start with an offline HTML dashboard to prove the data collection works.
- Refresh each politician every one to three months to keep AI token use low.

## Status
Live since 23 December 2026 at https://hafizyunus.github.io/NetaReportCard/ as an unreviewed pilot. The Kovalam pilot is built: M Vincent (MLA) and Shashi Tharoor (MP for Thiruvananthapuram, which includes Kovalam). The map lists the other six Assembly constituencies in the seat, but their MLAs' data is not collected.

Kovalam was chosen because its MLA was re-elected in 2026, so there is a full past term as well as the new one. Nemom was considered first, but its MLA is new and had little record to show.

## Sources tested (22 December 2026)
| Source | Used for | Result |
|---|---|---|
| [PRS MP Track](https://prsindia.org/mptrack/18th-lok-sabha) | MP attendance, debates, questions, bills | Works. CC BY 4.0. Asks for 10 seconds between requests |
| [PRS MLA Track](https://prsindia.org/mlatrack) | MLA attendance and questions, 2021-26 | Works. No activity data yet for the 2026 Assembly |
| [Kerala Assembly](https://niyamasabha.org/) | MLA questions since May 2026 | Works. In Malayalam, two page layouts. Asks for 10 seconds between requests |
| [MyNeta](https://www.myneta.info/Kerala2026/) | Assets, education, court cases | Works. Reuse terms not confirmed |
| Google News feed | Headlines and links | Works. Some matches mention the person only in passing. Reuse terms not checked |
| [LAC-ADS portal](https://ads.kerala.gov.in/) | MLA development fund | Partial. Nothing for M Vincent after 2017-18 |
| [Official MPLADS dashboard](https://mplads.mospi.gov.in/digigov/dashboard.html) | MP development fund | Not collected. Its code is deliberately obscured, so we chose not to work around it. Reading it by browser failed because the Chrome extension was not connected |
| [YouthPOWER](https://youthpower.in/mp/shashi-tharoor) | MP fund, as a stand-in | Works. Third party, not checked against the official figures |
| sansad.in API | Question PDFs, member details | Works but slow and undocumented. Its member filter did not work. Not used: PRS had what we needed |
| Election Commission results | Votes and margin | The two addresses tried were not found. Not collected |
| [DataMeet](https://github.com/datameet/maps) | Map boundaries | Works. CC BY 2.5 India. `map_make.py` needs its `India_AC.shp` and `.dbf` in `data/raw/datameet` |

## Process followed
1. Searched for sources, then sent real requests to each to see what could be fetched.
2. Wrote scripts that save each source page and extract the numbers.
3. Downloaded all 123 Assembly question lists for sessions 1 to 3 and counted questions for every MLA: 8,464 of the 8,465 numbered questions were read, across 116 MLAs.
4. Checked M Vincent's count of 80 with a separate text search, which also gave 80.
5. Used AI (Claude, by hand in a chat session) to translate 80 question titles, label topics and places, match MLAs to parties, summarise headlines and write the case notes.
6. Built one HTML file from the data, then tested the filters, search, map and layout in Chrome.

## Decisions, and why
- **AI never produces a statistic.** Numbers come from scripts. AI judgement is kept apart in `data/curated` so a person can review it.
- **No overall grade.** Counts show activity, not quality.
- **Compare like with like.** M Vincent is 98th of 116 MLAs on questions, but 36th of 49 among Congress MLAs. All 25 CPI(M) MLAs counted, now in opposition, have 141 or more. One overall rank would mislead.
- **Ministers are not ranked on questions,** because they do not ask them.
- **Gaps are shown, not hidden.** Each page lists what it cannot tell you.
- **Court cases are worded neutrally.** Pending cases are described as allegations, convictions are listed separately, and a reported denial is included. One headline is withheld because it makes a serious allegation without saying who it is about.

## Risks
- **Defamation and accuracy.** Case notes and news summaries need human, ideally legal, review and have not had it, although the pilot page is now public.
- **Wrong attribution.** Nemom's 2024-25 fund works belong to the previous MLA, not the current one. Tie records to a person and a term.
- **Boundary changes.** Delimitation bills [reportedly received assent](https://www.newsdrum.in/national/prez-murmu-gives-assent-to-delimitation-bills-know-which-states-have-ratified-12902614) on 12 December 2026, so constituencies may be redrawn.
- **Even-handedness.** Both pilot politicians are from Congress. The page is untested on other parties.
- **Fragile sources.** Scripts will break when a site changes its layout.

## Cost
Not measured. The early guess was under $1 of AI use per politician per refresh, or up to about $160 for Kerala's 140 MLAs and 20 Lok Sabha MPs. Measure it once the AI step is automated.

## Similar projects
- [MLATrack](https://mlatrack.com/): Kerala MLAs for 2021-26, with a 2026 version announced. Worth contacting about sharing data.
- [Praja Foundation](https://praja.org/about_us): Mumbai MLA report cards since 2011, with a published scoring method.

What this project adds: MP and MLA together, plus funds, news and plain-language summaries.

## Next steps
Suggested order; none of these is decided yet.
1. Review the Kovalam page: is it useful, and what is missing?
2. Add Nemom (Rajeev Chandrasekhar, BJP) to test another party. Its fund data is in an [Assembly answer](https://niyamasabha.org/codes/16kla/session_1/ans/23.06.26/Home/u00391-230626-01-16.pdf).
3. Make adding a politician easier: the build script and page are currently written around these two people.
4. Automate the AI step, and measure its cost.
5. Fill the gaps: official MPLADS figures, MLA fund works since 2018 (Assembly answers or an RTI request), current MLA attendance, votes, committees and election results.
6. Expand to the rest of the Thiruvananthapuram seat, then Kerala.
7. Do soon, since the page is public: legal review, reuse terms, and a proper way for politicians to request corrections (for now, GitHub issues). Before promoting it, decide on permanent hosting.

## Open questions
- Should there ever be a score, and who decides the weights?
- How can results on the ground be measured, not just activity in the legislature?
- Should the site be in Malayalam as well as English?
