"""Merge the narrative fault codes into one file per coder pass.

Usage: python3 -I 02_merge_fault_codes.py <data_dir>

Inputs  : <data_dir>/coder_outputs/codes_1.csv ... codes_13.csv
          (batches 1-6 and 8-13 are the primary pass over every crash with a
          narrative; batch 7 is an independent second reading of 150 crashes)
Outputs : <data_dir>/fault_codes_primary.csv, <data_dir>/fault_codes_second_coder.csv
"""
import sys
import pandas as pd

D = sys.argv[1]
PRIMARY = [1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13]
VALID = {"fault": {"H", "A", "B", "U"}, "mode": {"ads", "manual", "unclear"},
         "geometry": {"sv_rear_ended", "sv_rear_ends", "backing_cp", "backing_sv", "other"},
         "sv_moving": {"Y", "N", "U"}}

def load(i):
    d = pd.read_csv(f"{D}/coder_outputs/codes_{i}.csv", dtype=str, keep_default_na=False)
    for c in d.columns:
        d[c] = d[c].astype(str).str.strip()
    d["batch"] = str(i)
    return d

main = pd.concat([load(i) for i in PRIMARY], ignore_index=True)
second = load(7)
for name, d in (("primary", main), ("second", second)):
    assert d.id.is_unique, name
    for c, ok in VALID.items():
        bad = d[~d[c].isin(ok)]
        assert bad.empty, (name, c, bad[[ "id", c]].head().to_dict("records"))
inc = pd.read_csv(f"{D}/incidents.csv", dtype=str, keep_default_na=False)
target = inc[(inc.partner == "vehicle") & (inc.ads_engaged == "True") & (inc.cbi == "False")]
assert set(main.id) == set(target.incident_key), (len(set(main.id) ^ set(target.incident_key)))
assert set(second.id) <= set(main.id)
main.to_csv(f"{D}/fault_codes_primary.csv", index=False)
second.to_csv(f"{D}/fault_codes_second_coder.csv", index=False)
print("primary", len(main), "second", len(second))
for c in VALID:
    print(c, main[c].value_counts().to_dict())
