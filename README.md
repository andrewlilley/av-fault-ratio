# Who Hits Whom? Replication package

Paper: `paper/fault_ratio_paper.pdf` (source `paper/fault_ratio_paper.tex`).
Run `sh run_all.sh` to rebuild every number, table, figure and the PDF from the raw files.

## Data

- `data/SGO-2021-01_Incident_Reports_ADS_archive_2021-2025.csv` and
  `data/SGO-2021-01_Incident_Reports_ADS_current_from_2025-06.csv`: NHTSA's two public files of
  crash reports for automated driving systems under Standing General Order 2021-01, as downloaded
  on 12 December 2026. They are unchanged apart from the file names.
- `data/incidents.csv`: one row per crash (latest report version), built by `code/01_build_incidents.py`.
- `data/coder_outputs/`: the raw classification of each narrative, in 13 batches. Batch 7 is the
  second, independent pass on 150 crashes.
- `data/fault_codes_primary.csv`, `data/fault_codes_second_coder.csv`: merged classifications,
  built by `code/02_merge_fault_codes.py`.
- `data/analysis_sample.csv`: the 2,460 classified crashes with the outcome used in the paper.

## Code

1. `code/01_build_incidents.py` reads the two NHTSA files and keeps one row per crash.
2. `code/02_merge_fault_codes.py` merges and validates the classifications.
3. `code/03_analysis.py` writes `paper/generated/numbers.tex` (every number quoted in the text),
   `table1.tex` to `table4.tex`, `tableA1.tex` and `figure1.pdf`.

`code/fault_coding_rubric.md` is the written rubric the classifier applied.

## What a reader should know

- The reports are written by the firms. NHTSA does not investigate them and they hold no fault
  field. Fault is our classification of each narrative.
- The classification was done by a large language model applying the rubric, not by people. A
  second model pass on 150 crashes agreed on fault in 97.3 percent (kappa 0.89). No human has
  audited the codes. A human audit of a sample is the obvious next step before submission.
- 229 narratives are withheld as confidential business information and 281 crashes with crash
  partner "Other, see Narrative" were not classified. The paper bounds the first and omits the second.
- Waymo's crashes include 52 reported by another entity, which name Waymo as the operating
  entity. The paper names no other firm, and reports the rest as "all other firms".
- Three numbers come from outside the data and are typed into `03_analysis.py`: the per-mile
  crash rate ratio 0.32 (0.25 to 0.40) and the struck-from-behind ratio 0.60 from Teoh, Kidd and
  Riexinger (2026). The text also quotes figures from Di Lillo et al. (2024), Scanlon et al. (2021)
  and Blincoe et al. (2023). These and all bibliographic details should be checked against the
  original papers; they were not read in full when the draft was written.
- The drunk-driving risk ratios quoted from Levitt and Porter (2001), 7 and 13 times, were
  checked against the published abstract.
- Author affiliations and acknowledgments are blank.
