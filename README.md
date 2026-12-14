# Who Hits Whom? Replication package

Paper: `paper/fault_ratio_paper.pdf` (source `paper/fault_ratio_paper.tex`).
Run `sh run_all.sh` to rebuild the pdf from the raw files.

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
- `data/multi_vehicle_codes.csv`: the 121 crashes with more than two vehicles, read from the
  narratives, and whether the automated vehicle was one of the first two vehicles involved.
- `data/analysis_sample.csv`: the 2,460 classified crashes with the outcome used in the paper;
  `main_sample` marks the 2,364 in which the automated vehicle was one of the first two vehicles.

## Code

1. `code/01_build_incidents.py` reads the two NHTSA files and keeps one row per crash.
2. `code/02_merge_fault_codes.py` merges and validates the classifications.
3. `code/03_analysis.py` writes `paper/generated/numbers.tex` (every number quoted in the text),
   `table1.tex` to `table5.tex`, `tableA1.tex`, `tableB1.tex`, `tableC1.tex`, `tableC2.tex` and `figure1.pdf`.

`code/fault_coding_rubric.md` is the written rubric the classifier applied.

## What a reader should know

- The reports are written by the firms. NHTSA does not investigate them and they hold no fault
  field. Fault is our classification of each narrative.
- The classification was done by a large language model applying the rubric, not by people. A
  second model pass on 150 crashes agreed on fault in 97.3 percent (kappa 0.89). 
- Three numbers come from outside the data and are typed into `03_analysis.py`: the per-mile
  crash rate ratio 0.32 (0.25 to 0.40) and the struck-from-behind ratio 0.60 from Teoh, Kidd and
  Riexinger (2026). The text also quotes figures from Di Lillo et al. (2024), Scanlon et al. (2021)
  and Blincoe et al. (2023). 