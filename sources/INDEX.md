# Source check for the quoted figures

Checked on 14 December 2026 against `paper/fault_ratio_paper.tex`. Line numbers refer to that file. Nothing in the paper was changed.

The draft cites 16 works and quotes 16 figures or factual claims from them. Every number matches its source. Two points differ and one is worth a look; they are listed first. Three old papers could not be read.

## What differs

1. **Reference list, line 275.** The insurance-claims working paper lists its fifth author as Ruoshu Chen. The draft has "Rui Chen". The draft's own Kusano et al. (2024) entry already has a Ruoshu Chen. See `dilillo2024_p01_authors_abstract_88_and_92_percent.jpg`.
2. **Reporting deadline, line 130.** The draft says the fast deadline "was one day, with an update after ten days, under the original Order, and has been five days since June 16, 2025". Both ends are right. The middle is skipped: the Second Amended Order of April 5, 2023 already moved tow-away and air-bag crashes to five days, and kept one day plus a tenth-day update for deaths, hospital transports and vulnerable road users. See `sgo_second_amended_2023_p16_one_day_ten_day_and_five_day_reports.jpg`.

## Worth a look

Line 209 says that the Teoh, Kidd and Riexinger estimate of 0.32 "covers all crashes, rather than only those between two vehicles". That is true of the 0.32. The same table also has a row for two-vehicle crashes: 51 crashes, rate ratio 0.36, interval 0.28 to 0.48. See `teoh2026_p19_table5_rate_ratios_0.32_and_0.60.jpg`.

The Forbes column reports, from the same reports and a language model's reading of them, that Waymo caused about 12 percent of roughly 1,000 crashes between June 2025 and June 2026. The draft does not quote this. The period, the treatment of shared fault and the inclusion of single-vehicle crashes all differ from the draft's ratio, but a referee who knows the column may ask.

## The quoted figures

All screenshots are in `screenshots/`.

| # | Draft line | What the draft says | Source and page | Screenshot | Result |
|---|---|---|---|---|---|
| 1 | 64 | About 60 percent of property-damage-only crashes are never reported to the police | Blincoe et al. (2023), report p. 3 (PDF p. 17): "Approximately 60 percent of property-damage-only crashes ... are not reported to the police" | `blincoe2023_p03_...` | Match |
| 2 | 68 | Levitt and Porter infer relative risk from the mix of drinking and sober drivers in two-car fatal crashes, and need two equations for two unknowns | Levitt and Porter (2001), pp. 1200 and 1206 (footnote 5: "only two parameters can be identified") | `levittporter2001_p1200_...`, `levittporter2001_p1206_...` | Match |
| 3 | Abstract and 76 | Drivers with alcohol in their blood are seven times as likely to cause a fatal crash; legally drunk drivers 13 times | Levitt and Porter (2001), abstract p. 1198. The body, p. 1200, says "at least" seven and "at least" 13 | `levittporter2001_p1198_...`, `levittporter2001_p1200_...` | Match |
| 4 | 86 | "Following Levitt and Porter, we make two assumptions" (equal mixing; one driver's error) | Levitt and Porter (2001), pp. 1202 to 1203. They state five assumptions; these are their second and third | `levittporter2001_p1202_...`, `levittporter2001_p1203_...` | Match |
| 5 | 68 | The ratio is known as quasi-induced exposure (Thorpe; Carr; Stamatiadis and Deacon) | Papers not readable online. Jang (2026), section 7.3, uses the term and cites Stamatiadis and Deacon | `jang2026_p06_...` | Could not check |
| 6 | 80 | Fault shares have been reported since the first California test fleets | Dixit et al. (2016): one of twelve at fault. Favarò et al. (2017): not at fault in 22 of 26. Pokorny and Høye (2022), abstract | `dixit2016_...`, `favaro2017_...`, `pokornyhoye2022_abstract_...` | Match |
| 7 | 80 | A recent study codes the likely primary contributor to each crash | Teoh et al. (2026), PDF p. 15 | `teoh2026_p15_...` | Match |
| 8 | 80 | Templeton argues that crashes in which a robotaxi is struck scale with its mileage, and so reveal the gap in at-fault crashes | Templeton (2026): not-at-fault crashes "is a proxy for miles driven"; counting all involved crashes shows 2.5 times where the at-fault gap is 7 times | `templeton2026_not_at_fault_...`, `templeton2026_involved_...` | Match |
| 9 | 80 | Jang computes, for rear-end crashes, how often the automated vehicle strikes rather than is struck, and says this is composition, not rate | Jang (2026), section 7.3 (p. 6) and section 10 (p. 8): "Composition, not rate" | `jang2026_p06_...`, `jang2026_p08_...` | Match |
| 10 | 80 | A large literature compares crash rates per mile | Kusano et al. (2024), Kusano et al. (2025), the insurance-claims paper, Teoh et al. (2026): all per-mile comparisons | `kusano2024_p01_...`, `kusano2025_p01_...` | Match |
| 11 | 128 | Order issued June 2021, amended three times, about one hundred named firms, public road, 30 seconds, definition of a crash | Third Amended Order, p. 1 (footnote 2 gives June 29, 2021 and the amendments of August 2021, April 2023 and 2025), p. 4, p. 12. Its service list has about 106 entries | `sgo_third_amended_p01_...`, `sgo_third_amended_p04_...`, `sgo_third_amended_p12_...` | Match |
| 12 | 130, 255 | Fast-track triggers; one day plus ten-day update originally, five days since June 16, 2025; other crashes monthly; the $1,000 rule | Original Order p. 13; Second Amended Order p. 16; Third Amended Order pp. 12 to 14 | `sgo_original_2021_p13_...`, `sgo_second_amended_2023_p16_...`, `sgo_third_amended_p12_...`, `..._p13_...`, `..._p14_...` | Match, except the April 2023 step is left out (see above) |
| 13 | 209, Table 4 note | Rate ratio 0.32, interval 0.25 to 0.40, police-reportable crashes, Waymo driverless against humans in the same areas and years | Teoh et al. (2026), Table 5 (PDF p. 19) and p. 10 | `teoh2026_p19_...`, `teoh2026_p10_...` | Match |
| 14 | 219 | Third-party liability claims per mile at 0.12 of the human rate for property damage and 0.08 for bodily injury; claims also cover pedestrians, cyclists and property | Insurance-claims paper, p. 10: 0.36 against 3.08 and 0.08 against 1.04 claims per million miles (ratios 0.117 and 0.077; the abstract gives 88 and 92 percent reductions). Coverage defined on pp. 6 to 7 | `dilillo2024_p10_...`, `dilillo2024_p01_...`, `dilillo2024_p06_...` | Match |
| 15 | 221 | In simulated reconstructions of fatal crashes, the system avoided 82 percent in the responder role | Scanlon et al. (2021), abstract: collision prevented in "an estimated 82% of simulations" | `scanlon2021_p01_...` | Match |
| 16 | 221 | Struck-from-behind rate ratio 0.60, interval narrowly includes one | Teoh et al. (2026), Table 5: 0.60, interval 0.35 to 1.03 | `teoh2026_p19_...` | Match |

## The reference list

Thirteen of the 16 entries were checked against the work itself. The other three are the old papers below. Apart from the author name above, they agree. Small notes:

- Kusano et al. (2024): title, authors and journal confirmed from the accepted manuscript. The volume and pages, 25 (sup1): S66 to S77, could not be confirmed because the publisher's page did not open.
- Carr (1969): title, journal, year, volume and issue confirmed from a library index. Pages and the author's first name not confirmed.
- Thorpe (1964): confirmed only from a later paper's reference list.
- Stamatiadis and Deacon (1997): confirmed from an index page. The full text is behind a paywall.
- Scanlon et al. (2021): the copy read is the authors' preprint, not the journal's typeset version.

## The papers themselves

The PDFs are not in this folder. This workspace's network refuses downloads from every one of the sites below, so each source was read in a browser and screenshots were saved instead. To add the files, download them from these addresses.

- Blincoe et al. (2023): https://crashstats.nhtsa.dot.gov/Api/Public/ViewPublication/813403.pdf
- Levitt and Porter (2001): https://www.gwern.net/doc/economics/2001-levitt.pdf
- Teoh, Kidd and Riexinger (2026): https://www.iihs.org/api/datastoredocument/bibliography/2374
- Jang (2026): https://arxiv.org/pdf/2610.42121
- Insurance-claims paper (2024): https://waymo.com/research/do-autonomous-vehicles-outperform-latest-generation-human-driven-vehicles-25-million-miles/
- Scanlon et al. (2021), preprint: https://gwern.net/doc/reinforcement-learning/model/2021-scanlon.pdf
- Kusano et al. (2024): https://arxiv.org/pdf/2312.12675
- Kusano et al. (2025): https://arxiv.org/pdf/2505.01515
- Third Amended Order (2025): https://www.nhtsa.gov/sites/nhtsa.gov/files/2025-04/third-amended-SGO-2021-01_2025.pdf
- Second Amended Order (2023): https://www.nhtsa.gov/sites/nhtsa.gov/files/2023-04/Second-Amended-SGO-2021-01_2023-04-05_2.pdf
- Original Order (2021): https://www.nhtsa.gov/sites/nhtsa.gov/files/2021-06/Standing_General_Order_2021_01-digital-06292021.pdf
- Dixit, Chand and Nair (2016): https://pmc.ncbi.nlm.nih.gov/articles/PMC5173339/
- Favarò et al. (2017): https://pmc.ncbi.nlm.nih.gov/articles/PMC5607180/
- Pokorny and Høye (2022): https://doi.org/10.55329/xydm4000
- Templeton (2026): Forbes, 5 August 2026. Find it by the title in the paper's reference list.
- Carr (1969), Thorpe (1964), Stamatiadis and Deacon (1997): no open copy found.

## Notes

The screenshots show each source as printed. Some of them show the names of firms other than Waymo, because the sources name them. Several of the sources are under copyright, so check before this folder goes to a public repository.
