#!/bin/sh
# Rebuilds every number, table and figure in the paper, then the PDF.
# Needs python3 with pandas, numpy, scipy, matplotlib, and latexmk with pdflatex.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
python3 -I "$HERE/code/01_build_incidents.py" "$HERE/data"
python3 -I "$HERE/code/02_merge_fault_codes.py" "$HERE/data"
python3 -I "$HERE/code/03_analysis.py" "$HERE/data" "$HERE/paper/generated"
cd "$HERE/paper"
latexmk -pdf -interaction=nonstopmode -halt-on-error fault_ratio_paper.tex
latexmk -c fault_ratio_paper.tex
