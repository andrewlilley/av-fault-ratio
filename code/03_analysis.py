"""Every number, table and figure in the paper.

Usage: python3 -I 03_analysis.py <data_dir> <out_dir>

Reads  <data_dir>/incidents.csv, fault_codes_primary.csv, fault_codes_second_coder.csv
Writes <out_dir>/numbers.tex (LaTeX macros), table1.tex ... table5.tex, tableA1.tex, tableB1.tex, tableC1.tex, tableC2.tex, figure1.pdf,
       and <data_dir>/analysis_sample.csv (one row per coded crash).

Fault share  s = A / (A + H)   (A: automated vehicle at fault, H: other vehicle at fault)
Fault ratio  R = A / H = s / (1 - s)
Intervals are exact (Clopper-Pearson) 95 percent intervals for s, mapped through s/(1-s) for R.
"""
import sys
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

D, OUT = sys.argv[1], sys.argv[2]

# External inputs for the calibration in Section IV. These are NOT computed here.
# Teoh, Kidd and Riexinger (2026, IIHS): police-reportable crashes per million miles,
# Waymo driverless against human drivers in the same areas: rate ratio 0.32 (0.25 to 0.40);
# struck from behind: 0.60 (0.35 to 1.03).
IRR, IRR_LO, IRR_HI = 0.32, 0.25, 0.40
STRUCK_REAR = 0.60

inc = pd.read_csv(f"{D}/incidents.csv", dtype=str, keep_default_na=False)
cod = pd.read_csv(f"{D}/fault_codes_primary.csv", dtype=str, keep_default_na=False)
sec = pd.read_csv(f"{D}/fault_codes_second_coder.csv", dtype=str, keep_default_na=False)
m = cod.merge(inc, left_on="id", right_on="incident_key", how="left", validate="1:1")
assert m["Reporting Entity"].ne("").all()

# five-way outcome
# a passenger of the automated vehicle opening a door into traffic (not a driving error)
door = (m.fault.eq("A") & m.reason.str.contains("door", case=False)
        & m.reason.str.contains("passenger|rider|occupant|customer", case=False))
m["outcome"] = np.select([m.fault.eq("H"), door, m.fault.eq("A"), m.fault.eq("B")],
                         ["other", "door", "av", "both"], "unclear")
# Waymo's vehicles: reports filed by Waymo, and reports filed by another entity which name
# Waymo as the operating entity.
def is_waymo(d):
    return d["Reporting Entity"].eq("Waymo LLC") | d["Operating Entity"].str.contains("waymo", case=False)
m["waymo"] = is_waymo(m)
m["neither_parked"] = m["SV Pre-Crash Movement"].ne("Parked") & m["CP Pre-Crash Movement"].ne("Parked")
m["year"] = m.date.str[:4]

# Crashes with more than two vehicles, read from the narratives (data/multi_vehicle_codes.csv).
# av_position: first_pair = the automated vehicle was party to the first contact;
# later = the first contact was between two other vehicles and the automated vehicle was struck after;
# later_nocontact = the first contact was between two other vehicles and the automated vehicle was not struck.
# Every crash not listed is a two-vehicle crash. The main sample keeps a crash only if the automated
# vehicle was one of the first two vehicles involved.
mvc = pd.read_csv(f"{D}/multi_vehicle_codes.csv", dtype=str, keep_default_na=False)
assert mvc.id.is_unique and mvc.id.isin(m.id).all()
assert set(mvc.av_position) <= {"first_pair", "later", "later_nocontact"}
assert set(mvc.order) <= {"clear", "unclear"}  # unclear: contacts about simultaneous, order taken as narrated
m["av_position"] = m.id.map(dict(zip(mvc.id, mvc.av_position))).fillna("two_vehicle")
m["main_sample"] = ~m.av_position.isin(["later", "later_nocontact"])
m.drop(columns=[c for c in m.columns if c == "Narrative"]).to_csv(f"{D}/analysis_sample.csv", index=False)
mall = m
m = mall[mall.main_sample].copy()

NUM = {}
def put(k, v):
    assert k.isalpha(), k
    assert k not in NUM, k
    NUM[k] = v
def n(x): return f"{int(x):,}"
def pct(x, d=1): return f"{100*x:.{d}f}"
def f2(x, d=2): return f"{x:.{d}f}"

def cp(k, nn, a=0.05):
    lo = 0.0 if k == 0 else stats.beta.ppf(a/2, k, nn-k+1)
    hi = 1.0 if k == nn else stats.beta.ppf(1-a/2, k+1, nn-k)
    return lo, hi

def share(d, num=("av",), den=("av", "other")):
    """fault share and ratio. num: outcomes counted against the automated vehicle."""
    c = d.outcome.value_counts()
    a = sum(c.get(x, 0) for x in num)
    tot = sum(c.get(x, 0) for x in set(den) | set(num))
    s = a / tot
    lo, hi = cp(a, tot)
    return dict(a=a, h=tot-a, n=tot, s=s, lo=lo, hi=hi, R=s/(1-s), Rlo=lo/(1-lo), Rhi=hi/(1-hi),
                p=stats.binomtest(int(a), int(tot), 0.5).pvalue)

ads = m[m["mode"].eq("ads")]
man = m[m["mode"].eq("manual")]

# ---------------------------------------------------------------- sample counts
veh = inc[inc.partner.eq("vehicle")]
vehads = veh[veh.ads_engaged.eq("True")]
put("NReportRows", n(4087))  # printed by 01_build_incidents.py; checked below
raw_rows = sum(len(pd.read_csv(f"{D}/{f}", dtype=str, keep_default_na=False, encoding="latin-1"))
               for f in ["SGO-2021-01_Incident_Reports_ADS_archive_2021-2025.csv",
                         "SGO-2021-01_Incident_Reports_ADS_current_from_2025-06.csv"])
assert raw_rows == 4087, raw_rows
put("NCrashes", n(len(inc)))
put("NFirms", n(inc["Reporting Entity"].nunique()))
put("NVehicle", n(len(veh)))
put("NObject", n(inc.partner.eq("object or animal").sum()))
put("NVRU", n(inc.partner.eq("vulnerable road user").sum()))
put("NOtherPartner", n(inc.partner.eq("other or unknown").sum()))
put("NVehicleADS", n(len(vehads)))
put("NWithheld", n(vehads.cbi.eq("True").sum()))
put("NWithheldTopFirm", n(vehads[vehads.cbi.eq("True")]["Reporting Entity"].value_counts().iloc[0]))
put("NCoded", n(len(mall)))
put("NMain", n(len(m)))
put("NMulti", n(mall.av_position.ne("two_vehicle").sum()))
put("NMultiFirst", n(mall.av_position.eq("first_pair").sum()))
put("NMultiLater", n(mall.av_position.isin(["later", "later_nocontact"]).sum()))
put("NMultiNoContact", n(mall.av_position.eq("later_nocontact").sum()))
put("NDropped", n(len(mall) - len(m)))
put("DroppedPct", pct((len(mall) - len(m)) / len(mall)))
_drop = mall[~mall.main_sample]
put("NDroppedAds", n(_drop["mode"].eq("ads").sum()))
put("NDroppedMan", n(_drop["mode"].eq("manual").sum()))
put("NDroppedOther", n(_drop.outcome.eq("other").sum()))
put("NAds", n(len(ads)))
put("NManual", n(len(man)))
put("NModeUnclear", n(m["mode"].eq("unclear").sum()))
put("FirstMonth", pd.to_datetime(inc.date).min().strftime("%B %Y"))
put("LastMonth", pd.to_datetime(inc.date).max().strftime("%B %Y"))
put("ShareWaymoAll", pct(is_waymo(inc).mean(), 0))

# ---------------------------------------------------------------- Tables 1 and 2
def desc(d):
    return [("Waymo", d.waymo.mean()),
            ("No human operator on board", d.operator.eq("no human operator").mean()),
            ("Automated vehicle stationary at impact", d.sv_moving.eq("N").mean()),
            ("Automated vehicle struck from behind", d.geometry.eq("sv_rear_ended").mean()),
            ("Other vehicle reversed into automated vehicle", d.geometry.eq("backing_cp").mean()),
            ("Automated vehicle struck the rear of another vehicle", d.geometry.eq("sv_rear_ends").mean()),
            ("Any injury reported", d.injury.eq("True").mean()),
            ("Fast-track (one-, five- or ten-day) report", d.severe_report.eq("True").mean()),
            ("Occurred after 16 June 2025", d.regime.eq("post").mean())]
rows = ["\\begin{tabular}{lcc}", "\\toprule",
        " & System driving & Operator driving \\\\", " & at impact & at impact \\\\", "\\midrule",
        "\\multicolumn{3}{l}{\\emph{Panel A. Sample construction}} \\\\",
        f"Report rows in the two files & \\multicolumn{{2}}{{c}}{{{n(raw_rows)}}} \\\\",
        f"Distinct crashes & \\multicolumn{{2}}{{c}}{{{n(len(inc))}}} \\\\",
        f"\\quad with another motor vehicle & \\multicolumn{{2}}{{c}}{{{n(len(veh))}}} \\\\",
        f"\\quad and system engaged within 30 seconds & \\multicolumn{{2}}{{c}}{{{n(len(vehads))}}} \\\\",
        f"\\quad and narrative not withheld & \\multicolumn{{2}}{{c}}{{{n(len(mall))}}} \\\\",
        f"\\quad and automated vehicle one of the first two vehicles & \\multicolumn{{2}}{{c}}{{{n(len(m))}}} \\\\",
        f"Crashes by who was driving at impact & {n(len(ads))} & {n(len(man))} \\\\",
        "\\midrule", "\\multicolumn{3}{l}{\\emph{Panel B. Share of crashes (percent)}} \\\\"]
for (lab, a), (_, b) in zip(desc(ads), desc(man)):
    rows.append(f"{lab} & {pct(a)} & {pct(b)} \\\\")
rows += ["\\bottomrule", "\\end{tabular}"]
open(f"{OUT}/table2.tex", "w").write("\n".join(rows) + "\n")
# Tables 1 and C1: fault group and vehicle position for every coded crash
mall["fgrp"] = np.select([mall.outcome.eq("av"), mall.outcome.eq("other"), mall.outcome.isin(["both", "door"])],
                         ["A", "H", "S"], "U")
_order = dict(zip(mvc.id, mvc.order))
mall["config"] = np.select([mall.av_position.eq("two_vehicle"), mall.id.map(_order).eq("unclear"),
                            mall.av_position.eq("first_pair")], ["two", "unclear", "first"], "later")
cols1 = [mall[mall["mode"].eq("ads")], mall[mall["mode"].eq("manual")]]
def pc(k, N):
    v = 100 * k / N
    return "$<$0.1" if 0 < v < 0.05 else f"{v:.1f}"
def cell(mask_fn):
    return " & ".join(f"{n(mask_fn(d).sum())} ({pc(mask_fn(d).sum(), len(d))})" for d in cols1)
HEAD = ["\\begin{tabular}{lcc}", "\\toprule",
        " & System driving & Operator driving \\\\", " & at impact & at impact \\\\", "\\midrule",
        "\\multicolumn{3}{l}{\\emph{Number of crashes (percent of column total)}} \\\\"]
FL = [("A", "Automated vehicle at fault"), ("H", "Other vehicle at fault"),
      ("S", "Shared fault or passenger door"), ("U", "Fault could not be classified")]
# Table 1: crashes between two vehicles only, by fault
cols1 = [d[d.config.eq("two")] for d in cols1]
rows = list(HEAD)
for fg, fl in FL:
    rows.append(f"{fl} & " + cell(lambda d, g=fg: d.fgrp.eq(g)) + " \\\\")
rows.append("Total, two vehicles & " + " & ".join(f"{n(len(d))} (100.0)" for d in cols1) + " \\\\")
rows += ["\\bottomrule", "\\end{tabular}"]
open(f"{OUT}/table1.tex", "w").write("\n".join(rows) + "\n")
# Table C1: every coded crash (main sample and dropped), by number of vehicles, position and fault
cols1 = [mall[mall["mode"].eq("ads")], mall[mall["mode"].eq("manual")]]
rows = list(HEAD)
rows.append("Two vehicles & " + cell(lambda d: d.config.eq("two")) + " \\\\")
rows.append("Three or more, automated vehicle one of the first two & " + cell(lambda d: d.config.eq("first")) + " \\\\")
for fg, fl in FL:
    rows.append(f"\\quad {fl} & " + cell(lambda d, g=fg: d.config.eq("first") & d.fgrp.eq(g)) + " \\\\")
rows.append("Three or more, automated vehicle later in the chain & " + cell(lambda d: d.config.eq("later")) + " \\\\")
rows.append("Three or more, order of vehicles unclear & " + cell(lambda d: d.config.eq("unclear")) + " \\\\")
rows.append("Three or more, total & " + cell(lambda d: d.config.ne("two")) + " \\\\")
rows.append("Total & " + " & ".join(f"{n(len(d))} (100.0)" for d in cols1) + " \\\\")
rows += ["\\bottomrule", "\\end{tabular}"]
open(f"{OUT}/tableC1.tex", "w").write("\n".join(rows) + "\n")
assert mall[mall.config.isin(["later", "unclear"])].fgrp.eq("H").all()
assert not mall[mall.config.eq("unclear")].main_sample.any()
for cfg, tag in [("two", "Two"), ("first", "First"), ("later", "Later"), ("unclear", "Unclear")]:
    put(f"Cfg{tag}AllPct", pct(mall.config.eq(cfg).mean()))
    put(f"Cfg{tag}AllN", n(mall.config.eq(cfg).sum()))
    for fg in "AHSU":
        put(f"Cfg{tag}{fg}AllPct", pct((mall.config.eq(cfg) & mall.fgrp.eq(fg)).mean(), 2))
        put(f"Cfg{tag}{fg}AllN", n((mall.config.eq(cfg) & mall.fgrp.eq(fg)).sum()))
dd = dict(desc(ads))
put("AdsShareWaymo", pct(dd["Waymo"], 0))
put("AdsShareNoOperator", pct(dd["No human operator on board"], 0))
put("AdsShareStationary", pct(dd["Automated vehicle stationary at impact"], 0))
put("AdsShareRearEnded", pct(dd["Automated vehicle struck from behind"], 0))
put("AdsShareBackedInto", pct(dd["Other vehicle reversed into automated vehicle"], 0))
put("AdsShareInjury", pct(dd["Any injury reported"], 0))
put("AdsNRearEnded", n(ads.geometry.eq("sv_rear_ended").sum()))
put("AdsNRearEnds", n(ads.geometry.eq("sv_rear_ends").sum()))
put("AdsNStationary", n(ads.sv_moving.eq("N").sum()))
put("AdsNMoving", n(ads.sv_moving.eq("Y").sum()))

# ---------------------------------------------------------------- Table 3
order = [("other", "Other vehicle at fault"), ("av", "Automated vehicle at fault, driving error"),
         ("door", "Automated vehicle at fault, passenger door"),
         ("both", "Both at fault"), ("unclear", "Cannot tell")]
ca, cm = ads.outcome.value_counts(), man.outcome.value_counts()
DOUBT = ("av", "door", "both", "unclear")
wa, nwa = ads[ads.waymo], ads[~ads.waymo]
def t2panel(heads, cols, doubt):
    cs = [d.outcome.value_counts() for d in cols]
    bs = [share(d) for d in cols]
    us = [share(d, DOUBT, DOUBT + ("other",)) for d in cols]
    two = lambda f: "".join(f" & \\multicolumn{{2}}{{c}}{{{f(i)}}}" for i in range(2))
    out = ["".join(f" & \\multicolumn{{2}}{{c}}{{{h}}}" for h in heads) + " \\\\",
           "\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}", " & Crashes & Percent & Crashes & Percent \\\\", "\\midrule"]
    for k, lab in order:
        out.append(lab + "".join(f" & {n(c.get(k,0))} & {pct(c.get(k,0)/len(d))}" for c, d in zip(cs, cols)) + " \\\\")
    out.append("Total" + "".join(f" & {n(len(d))} & 100.0" for d in cols) + " \\\\")
    out += ["\\midrule",
            "Fault share, $s=A/(A+H)$" + two(lambda i: f2(bs[i]["s"], 3)) + " \\\\",
            "\\quad 95 percent interval" + two(lambda i: f"[{f2(bs[i]['lo'],3)}, {f2(bs[i]['hi'],3)}]") + " \\\\",
            "Fault ratio, $R=A/H$" + two(lambda i: f2(bs[i]["R"], 3)) + " \\\\",
            "\\quad 95 percent interval" + two(lambda i: f"[{f2(bs[i]['Rlo'],3)}, {f2(bs[i]['Rhi'],3)}]") + " \\\\",
            ]
    if doubt:
        out.append("Fault ratio, all doubtful cases added" + two(lambda i: f2(us[i]["R"], 3)) + " \\\\")
    return out
rows = ["\\begin{tabular}{lcccc}", "\\toprule"]
rows += t2panel(["System driving at impact", "Operator driving at impact"], [ads, man], False)
rows += ["\\bottomrule", "\\end{tabular}"]
ba, bm = share(ads), share(man)
open(f"{OUT}/table3.tex", "w").write("\n".join(rows) + "\n")
# Appendix table: the first pair of columns of Table 3, for Waymo and for all other firms
rows = ["\\begin{tabular}{lcccc}", "\\toprule"]
rows += t2panel(["Waymo", "All other firms"], [wa, nwa], True)
rows += ["\\bottomrule", "\\end{tabular}"]
open(f"{OUT}/tableA1.tex", "w").write("\n".join(rows) + "\n")
for k, nm in [("other", "Other"), ("av", "Av"), ("door", "Door"), ("both", "Both"), ("unclear", "Unclear")]:
    put(f"Ads{nm}", n(ca.get(k, 0))); put(f"Man{nm}", n(cm.get(k, 0)))
    put(f"Ads{nm}Pct", pct(ca.get(k, 0)/len(ads)))
put("BaseS", pct(ba["s"])); put("BaseSlo", pct(ba["lo"])); put("BaseShi", pct(ba["hi"]))
put("BaseR", f2(ba["R"], 3)); put("BaseRlo", f2(ba["Rlo"], 3)); put("BaseRhi", f2(ba["Rhi"], 3))
put("BaseInv", f"{1/ba['R']:.0f}"); put("BaseInvLo", f"{1/ba['Rhi']:.0f}"); put("BaseInvHi", f"{1/ba['Rlo']:.0f}")
put("BaseHperA", f"{ba['h']/ba['a']:.0f}")
put("ManS", pct(bm["s"])); put("ManSlo", pct(bm["lo"])); put("ManShi", pct(bm["hi"]))
put("ManR", f2(bm["R"])); put("ManRlo", f2(bm["Rlo"])); put("ManRhi", f2(bm["Rhi"]))
put("ManOverAds", f"{bm['R']/ba['R']:.0f}")
ct = [[ba["a"], ba["h"]], [bm["a"], bm["h"]]]
put("ManVsAdsP", f"{stats.fisher_exact(ct)[1]:.1e}".replace("e-", "\\times 10^{-") + "}")

# ---------------------------------------------------------------- Table 4
AV_ALL = ("av", "door")
specs = [
 ("Baseline: driving errors, sole fault", ads, ("av",), ("av", "other")),
 ("\\emph{Counting more against the automated vehicle}", None, None, None),
 ("Add passenger-door crashes", ads, AV_ALL, ("av", "door", "other")),
 ("Add shared-fault crashes", ads, ("av", "door", "both"), ("av", "door", "both", "other")),
 ("Add crashes that could not be classified", ads, ("av", "door", "both", "unclear"), ("av", "door", "both", "unclear", "other")),
 ("\\emph{Subsamples (baseline definition)}", None, None, None),
 ("Automated vehicle moving at impact", ads[ads.sv_moving.eq("Y")], ("av",), ("av", "other")),
 ("Moving at impact, all doubtful cases added", ads[ads.sv_moving.eq("Y")], ("av", "door", "both", "unclear"), ("av", "door", "both", "unclear", "other")),
 ("Neither vehicle parked", ads[ads.neither_parked], ("av",), ("av", "other")),
 ("Crashes before 16 June 2025", ads[ads.regime.eq("pre")], ("av",), ("av", "other")),
 ("Crashes from 16 June 2025", ads[ads.regime.eq("post")], ("av",), ("av", "other")),
 ("Fast-track reports only", ads[ads.severe_report.eq("True")], ("av",), ("av", "other")),
 ("Any injury reported", ads[ads.injury.eq("True")], ("av",), ("av", "other")),
 ("No human operator on board", ads[ads.operator.eq("no human operator")], ("av",), ("av", "other")),
 ("Operator on board, system driving", ads[ads.operator.eq("in-vehicle operator")], ("av",), ("av", "other")),
]
rows = ["\\begin{tabular}{lccccc}", "\\toprule",
        " & $A$ & $H$ & Share $s$ & Fault ratio $R$ & 95\\% interval \\\\", "\\midrule"]
T3 = {}
for lab, d, num, den in specs:
    if d is None:
        rows.append(f"\\multicolumn{{6}}{{l}}{{{lab}}} \\\\"); continue
    r = share(d, num, den); T3[lab] = r
    ind = "" if lab.startswith("Baseline") else "\\quad "
    rows.append(f"{ind}{lab} & {n(r['a'])} & {n(r['h'])} & {f2(r['s'],3)} & {f2(r['R'],3)} & [{f2(r['Rlo'],3)}, {f2(r['Rhi'],3)}] \\\\")
rows += ["\\bottomrule", "\\end{tabular}"]
open(f"{OUT}/table4.tex", "w").write("\n".join(rows) + "\n")
T3["Waymo"], T3["All other firms"] = share(wa), share(nwa)   # printed in the appendix table
def put3(prefix, lab):
    r = T3[lab]
    put(prefix + "S", pct(r["s"])); put(prefix + "R", f2(r["R"], 3)); put(prefix + "A", n(r["a"])); put(prefix + "H", n(r["h"]))
    put(prefix + "Rlo", f2(r["Rlo"], 3)); put(prefix + "Rhi", f2(r["Rhi"], 3))
put3("Door", "Add passenger-door crashes")
put3("Shared", "Add shared-fault crashes")
put3("Upper", "Add crashes that could not be classified")
put3("Moving", "Automated vehicle moving at impact")
put3("NoPark", "Neither vehicle parked")
put3("MovingUpper", "Moving at impact, all doubtful cases added")
put("MovingUpperInv", f"{1/T3['Moving at impact, all doubtful cases added']['R']:.0f}")
put3("Pre", "Crashes before 16 June 2025")
put3("Post", "Crashes from 16 June 2025")
put3("Fast", "Fast-track reports only")
put3("Injury", "Any injury reported")
put3("Driverless", "No human operator on board")
put3("OnBoard", "Operator on board, system driving")
put3("Waymo", "Waymo")
put3("NonWaymo", "All other firms")
put("UpperInv", f"{1/T3['Add crashes that could not be classified']['R']:.0f}")
put("MovingInv", f"{1/T3['Automated vehicle moving at impact']['R']:.0f}")
ct = [[T3["Crashes before 16 June 2025"]["a"], T3["Crashes before 16 June 2025"]["h"]],
      [T3["Crashes from 16 June 2025"]["a"], T3["Crashes from 16 June 2025"]["h"]]]
ct_rule = ct
put("PrePostP", f2(stats.fisher_exact(ct)[1]))
ct = [[T3["Waymo"]["a"], T3["Waymo"]["h"]], [T3["All other firms"]["a"], T3["All other firms"]["h"]]]
put("WaymoOtherP", f"{stats.fisher_exact(ct)[1]:.1e}".replace("e-0", "\\times 10^{-").replace("e-", "\\times 10^{-") + "}")

# ---------------------------------------------------------------- Waymo and the other firms
def sci(p):
    return f2(p, 2 if p >= 0.095 else 3) if p >= 0.001 else f"{p:.1e}".replace("e-0", "\\times 10^{-").replace("e-", "\\times 10^{-") + "}"
def fisher(r1, r2):
    return stats.fisher_exact([[r1["a"], r1["h"]], [r2["a"], r2["h"]]])[1]
def putr(prefix, r, d=3):
    put(prefix + "A", n(r["a"])); put(prefix + "H", n(r["h"])); put(prefix + "R", f2(r["R"], d))
wcount, ocount = wa.outcome.value_counts(), nwa.outcome.value_counts()
put("WaymoN", n(len(wa))); put("NonWaymoN", n(len(nwa)))
put("WaymoDoor", n(wcount.get("door", 0))); put("NonWaymoDoor", n(ocount.get("door", 0)))
put("WaymoInv", f"{1/T3['Waymo']['R']:.0f}"); put("NonWaymoInv", f"{1/T3['All other firms']['R']:.0f}")
put("NonWaymoOverWaymo", f2(T3["All other firms"]["R"] / T3["Waymo"]["R"], 1))
put("NNonWaymoFirms", n(nwa["Reporting Entity"].nunique()))
ou = share(nwa, DOUBT, DOUBT + ("other",))
putr("NonWaymoUpper", ou)
put("UpperFirmP", sci(fisher(share(wa, DOUBT, DOUBT + ("other",)), ou)))
wmv, omv = share(wa[wa.sv_moving.eq("Y")]), share(nwa[nwa.sv_moving.eq("Y")])
putr("WaymoMoving", wmv); putr("NonWaymoMoving", omv); put("MovingFirmP", sci(fisher(wmv, omv)))
for nm, d in [("Waymo", wa), ("NonWaymo", nwa)]:
    put(nm + "StationaryPct", pct(d.sv_moving.eq("N").mean(), 0))
    put(nm + "NoOperatorPct", pct(d.operator.eq("no human operator").mean(), 0))
    put(nm + "OperatorPct", pct(d.operator.eq("in-vehicle operator").mean(), 0))
    putr(nm + "Driverless", share(d[d.operator.eq("no human operator")]))
    putr(nm + "OnBoard", share(d[d.operator.eq("in-vehicle operator")]))
# the same split when a human operator was driving
wman, oman = share(man[man.waymo]), share(man[~man.waymo])
putr("WaymoMan", wman, 2); putr("NonWaymoMan", oman, 2); put("ManFirmP", sci(fisher(wman, oman)))
# two of the other firms: the one with the most crashes and the one with the most errors
sizes = nwa["Reporting Entity"].value_counts()
errs = nwa[nwa.outcome.eq("av")]["Reporting Entity"].value_counts()
big_name, err_name = sizes.index[0], errs.index[0]
assert big_name != err_name and sizes.iloc[0] > sizes.iloc[1] and errs.iloc[0] > errs.iloc[1]
big, errf = nwa[nwa["Reporting Entity"].eq(big_name)], nwa[nwa["Reporting Entity"].eq(err_name)]
put("BigFirmN", n(len(big))); putr("BigFirm", share(big))
put("ErrFirmN", n(len(errf))); putr("ErrFirm", share(errf), 2)
assert errf.operator.eq("in-vehicle operator").all()   # the text says all had an operator on board
put("ErrFirmLastYearN", n(errf.year.eq(errf.year.max()).sum())); put("ErrFirmLastYear", errf.year.max())
exa = share(nwa[~nwa["Reporting Entity"].eq(err_name)])
putr("ExErrFirm", exa); put("ExErrFirmRlo", f2(exa["Rlo"], 3)); put("ExErrFirmRhi", f2(exa["Rhi"], 3))
put("ExErrFirmP", sci(fisher(T3["Waymo"], exa)))

# ---------------------------------------------------------------- the reporting rule and the mix of vehicles
# Each firm operates its own vehicles, so holding the firm fixed holds the mix of vehicles fixed.
def strat_exact(d, key):
    """Exact conditional test that the fault share is the same under both rules within each stratum,
    and the Mantel-Haenszel common odds ratio. With one stratum this is Fisher's exact test."""
    d = d[d.outcome.isin(["av", "other"])]
    dist, obs, on, od = np.array([1.0]), 0, 0.0, 0.0
    for _, g in d.groupby(key):
        y, new = g.outcome.eq("av"), g.regime.eq("post")
        N, K, n1, a = len(g), int(y.sum()), int(new.sum()), int((y & new).sum())
        on += a * (N - n1 - (K - a)) / N; od += (n1 - a) * (K - a) / N
        obs += a
        dist = np.convolve(dist, stats.hypergeom.pmf(np.arange(K + 1), N, K, n1))
    return on / od, min(1.0, dist[dist <= dist[obs] * (1 + 1e-9)].sum())
firm_key = pd.Series(np.where(ads.waymo, "Waymo", ads["Reporting Entity"]), index=ads.index)
old, new = ads.regime.eq("pre"), ads.regime.eq("post")
assert (old | new).all()
is_err = ads["Reporting Entity"].eq(err_name) & ~ads.waymo
or_pooled, p_pooled = strat_exact(ads, pd.Series("all", index=ads.index))
assert abs(p_pooled - stats.fisher_exact(ct_rule)[1]) < 1e-9
or_two, p_two = strat_exact(ads, ads.waymo)
or_firm, p_firm = strat_exact(ads, firm_key)
put("RulePooledOR", f2(or_pooled, 1)); put("RuleTwoGroupOR", f2(or_two, 1)); put("RuleTwoGroupP", sci(p_two))
put("RuleFirmOR", f2(or_firm, 1)); put("RuleFirmP", sci(p_firm))
put("RuleOldN", n(old.sum())); put("RuleNewN", n(new.sum()))
put("RuleErrOldN", n((is_err & old).sum())); put("RuleErrNewN", n((is_err & new).sum()))
put("RuleErrNewPct", pct((is_err & new).sum() / new.sum(), 0))
put("RuleWaymoOldPct", pct(ads[old].waymo.mean(), 0)); put("RuleWaymoNewPct", pct(ads[new].waymo.mean(), 0))
onb = ads.operator.eq("in-vehicle operator")
put("RuleOperatorOldPct", pct(onb[old].mean(), 0)); put("RuleOperatorNewPct", pct(onb[new].mean(), 0))
rule_rows = [("All firms", pd.Series(True, index=ads.index), "All"),
             ("Waymo", ads.waymo, "Waymo"),
             ("All other firms", ~ads.waymo, "Other"),
             ("\\quad Firm with the most errors", is_err, "Err"),
             ("\\quad Remaining firms", ~ads.waymo & ~is_err, "Rest"),
             ("All firms, excluding the firm with the most errors", ~is_err, "ExErr"),
             ("Fast-track reports only", ads.severe_report.eq("True"), "Fast")]
rows = ["\\begin{tabular}{lccccccc}", "\\toprule",
        " & \\multicolumn{3}{c}{Old rule} & \\multicolumn{3}{c}{New rule} & \\\\",
        "\\cmidrule(lr){2-4}\\cmidrule(lr){5-7}",
        " & $A$ & $H$ & $R$ & $A$ & $H$ & $R$ & $p$-value \\\\", "\\midrule"]
for lab, mask, nm in rule_rows:
    ro, rn = share(ads[mask & old]), share(ads[mask & new])
    pv = fisher(ro, rn)
    rows.append(f"{lab} & {n(ro['a'])} & {n(ro['h'])} & {f2(ro['R'], 3)} & {n(rn['a'])} & {n(rn['h'])} & {f2(rn['R'], 3)} & {f2(pv)} \\\\")
    if nm != "All":
        put(f"Rule{nm}OldA", n(ro["a"])); put(f"Rule{nm}OldH", n(ro["h"])); put(f"Rule{nm}OldR", f2(ro["R"], 3))
        put(f"Rule{nm}NewA", n(rn["a"])); put(f"Rule{nm}NewH", n(rn["h"])); put(f"Rule{nm}NewR", f2(rn["R"], 3))
        put(f"Rule{nm}P", f2(pv))
rows += ["\\midrule", f"All firms, with the firm held fixed &  &  &  &  &  &  & {f2(p_firm)} \\\\", "\\bottomrule", "\\end{tabular}"]
open(f"{OUT}/tableB1.tex", "w").write("\n".join(rows) + "\n")

# extreme bound: every withheld narrative hides an automated-vehicle error
nw = int(vehads.cbi.eq("True").sum())
u = T3["Add crashes that could not be classified"]
a_ext, n_ext = u["a"] + nw, u["n"] + nw
put("ExtremeS", pct(a_ext / n_ext)); put("ExtremeR", f2(a_ext / (n_ext - a_ext)))
put("WithheldStationaryPct", pct(vehads[vehads.cbi.eq("True")].sv_stationary.eq("True").mean(), 0))
put("CodedStationaryFieldPct", pct(vehads[vehads.cbi.eq("False")].sv_stationary.eq("True").mean(), 0))

# passenger door detail
put("DoorOtherSide", n((m.reason.str.contains("door", case=False) & m.fault.eq("H") & m["mode"].eq("ads")).sum()))
# what the automated vehicle's driving errors look like
av = ads[ads.outcome.eq("av")]
parked_hit = av["CP Pre-Crash Movement"].eq("Parked").sum()
put("AvHitParked", n(parked_hit))
put("AvRearEndTraffic", n((av.geometry.eq("sv_rear_ends") & av["CP Pre-Crash Movement"].ne("Parked")).sum()))
put("AvInjury", n(av.injury.eq("True").sum()))
put("TripleR", f2(3*ba["a"]/ba["h"], 3))
stat = ads[ads.sv_moving.eq("N")]
put("StationaryAgreePct", pct(stat.sv_stationary.eq("True").mean(), 0))

# ---------------------------------------------------------------- Appendix C: crashes with more than two vehicles
# How the multi-vehicle crashes were found (Appendix C). These counts describe the reading of the
# narratives and are NOT computed here: 488 narratives flagged by three keyword screens were read in
# full, and a random sample of 120 of the remaining 1,972 was read for contacts with a third vehicle.
N_SCREEN_READ, N_RANDOM, N_RANDOM_FOUND, N_UNREAD = 488, 120, 0, 1972
miss_hi = 1 - 0.05 ** (1 / N_RANDOM)   # one-sided 95 percent upper bound with none found
put("NScreenRead", n(N_SCREEN_READ)); put("NRandomRead", n(N_RANDOM)); put("NUnread", n(N_UNREAD))
put("MissHiPct", pct(miss_hi)); put("MissHiN", n(round(miss_hi * N_UNREAD)))
mads = mall[mall["mode"].eq("ads")]
mfirst = mads[mads.av_position.eq("first_pair")]
mlater = mads[mads.av_position.isin(["later", "later_nocontact"])]
put("NMultiFirstAds", n(len(mfirst))); put("NMultiFirstAdsA", n(mfirst.outcome.eq("av").sum()))
put("NMultiFirstAdsH", n(mfirst.outcome.eq("other").sum()))
_fs = share(mfirst); put("MultiFirstS", pct(_fs["s"]))
put("NMultiLaterAds", n(len(mlater))); put("NMultiLaterAdsH", n(mlater.outcome.eq("other").sum()))
variants = [("Main sample: automated vehicle one of the first two", m),
            ("Two-vehicle crashes only", m[m.av_position.eq("two_vehicle")]),
            ("All crashes with more than two vehicles added back", mall)]
rows = ["\\begin{tabular}{lccccc}", "\\toprule",
        " & Crashes & $A$ & $H$ & Fault ratio & 95 percent interval \\\\", "\\midrule"]
CV = {}
for panel, mode in [("Panel A. System driving at impact", "ads"), ("Panel B. Operator driving at impact", "manual")]:
    rows.append(f"\\multicolumn{{6}}{{l}}{{\\emph{{{panel}}}}} \\\\")
    for lab, d in variants:
        dd_ = d[d["mode"].eq(mode)]
        r = share(dd_)
        CV[(mode, lab)] = (r, share(dd_, DOUBT, DOUBT + ("other",)))
        rows.append(f"{lab} & {n(len(dd_))} & {n(r['a'])} & {n(r['h'])} & {f2(r['R'], 3)} & [{f2(r['Rlo'], 3)}, {f2(r['Rhi'], 3)}] \\\\")
    if mode == "ads":
        rows.append("\\midrule")
rows += ["\\bottomrule", "\\end{tabular}"]
open(f"{OUT}/tableC2.tex", "w").write("\n".join(rows) + "\n")
for tag, lab in [("Two", variants[1][0]), ("AllMulti", variants[2][0])]:
    r, u = CV[("ads", lab)]
    put(f"{tag}R", f2(r["R"], 3)); put(f"{tag}Rlo", f2(r["Rlo"], 3)); put(f"{tag}Rhi", f2(r["Rhi"], 3))
    put(f"{tag}UpperR", f2(u["R"], 3))
    put(f"{tag}ManR", f2(CV[("manual", lab)][0]["R"]))

# ---------------------------------------------------------------- second coder
j = cod.merge(sec, on="id", suffixes=("_1", "_2"))
po = (j.fault_1 == j.fault_2).mean()
p1, p2 = j.fault_1.value_counts(normalize=True), j.fault_2.value_counts(normalize=True)
pe = sum(p1.get(k, 0) * p2.get(k, 0) for k in set(p1.index) | set(p2.index))
put("NDouble", n(len(j))); put("AgreePct", pct(po)); put("Kappa", f2((po - pe) / (1 - pe)))
put("NDisagree", n((j.fault_1 != j.fault_2).sum()))
put("ModeAgreePct", pct((j.mode_1 == j.mode_2).mean(), 0))

# ---------------------------------------------------------------- calibration (Table 5)
w, wu = T3["Waymo"], share(wa, DOUBT, DOUBT + ("other",))
rows = ["\\begin{tabular}{lcccc}", "\\toprule",
        " & Fault share & Involvement & Error rate & Victim rate \\\\",
        " & $s$ & ratio $I$ & $\\rho = 2sI$ & $\\kappa = 2(1-s)I$ \\\\", "\\midrule"]
for lab, r in [("Baseline fault share", w), ("Upper-bound fault share", wu)]:
    for irr, tag in [(IRR, ""), (IRR_LO, " (lower)"), (IRR_HI, " (upper)")]:
        rows.append(f"{lab if tag=='' else ''} & {f2(r['s'],3) if tag=='' else ''} & {f2(irr)}{tag} & {f2(2*r['s']*irr,3)} & {f2(2*(1-r['s'])*irr)} \\\\")
rows += ["\\bottomrule", "\\end{tabular}"]
open(f"{OUT}/table5.tex", "w").write("\n".join(rows) + "\n")
put("IRR", f2(IRR)); put("IRRlo", f2(IRR_LO)); put("IRRhi", f2(IRR_HI)); put("StruckRear", f2(STRUCK_REAR))
put("WaymoUpperS", pct(wu["s"])); put("WaymoUpperR", f2(wu["R"], 3))
put("Rho", f2(2*w["s"]*IRR, 3)); put("Kap", f2(2*(1-w["s"])*IRR))
put("RhoUpper", f2(2*wu["s"]*IRR, 3)); put("KapUpper", f2(2*(1-wu["s"])*IRR))
put("RhoInv", f"{1/(2*w['s']*IRR):.0f}"); put("RhoUpperInv", f"{1/(2*wu['s']*IRR):.0f}")
put("KapInv", f2(1/(2*(1-w["s"])*IRR), 1)); put("AvoidPct", pct(1-2*(1-w["s"])*IRR, 0)); put("AvoidPctUpper", pct(1-2*(1-wu["s"])*IRR, 0))
put("KapLo", f2(2*(1-w["s"])*IRR_LO)); put("KapHi", f2(2*(1-w["s"])*IRR_HI))
put("AllAv", f2(2*w["s"]*IRR * 2*(1-w["s"])*IRR, 3))   # rho*kappa
put("AllAvUpper", f2(2*wu["s"]*IRR * 2*(1-wu["s"])*IRR, 3))

# ---------------------------------------------------------------- Figure 1
# Chart style: Palatino type, bold axis titles, detached left and bottom axes,
# light dashed grid, legend in a thin black box, blue and crimson series.
BLUE, CRIMSON, GRID = "#0F52BA", "#C8102E", "#D0D0D0"
plt.rcParams.update({
    "font.family": "serif", "font.serif": ["TeX Gyre Pagella", "P052", "Palatino", "DejaVu Serif"],
    "mathtext.fontset": "custom", "mathtext.rm": "serif", "mathtext.it": "serif:italic", "mathtext.bf": "serif:bold",
    "font.size": 10, "axes.labelsize": 11, "axes.labelweight": "bold",
    "xtick.labelsize": 9.5, "ytick.labelsize": 9.5, "legend.fontsize": 9.5,
    "axes.linewidth": 0.9, "pdf.fonttype": 42,
})
yrs = sorted(ads.year.unique())
fig, ax = plt.subplots(figsize=(6.6, 3.9))
xs, ss, los, his = [], [], [], []
for i, y in enumerate(yrs):
    r = share(ads[ads.year.eq(y)], ("av", "door", "both"), ("av", "door", "both", "other"))
    xs.append(i); ss.append(r["s"]); los.append(r["lo"]); his.append(r["hi"])
    put("Yr" + "ABCDEFGH"[i] + "N", n(r["n"]))
xs2, ss2, lo2, hi2 = [], [], [], []
for i, y in enumerate(yrs):
    d = man[man.year.eq(y)]
    c = d.outcome.value_counts()
    if c.get("av", 0) + c.get("door", 0) + c.get("both", 0) + c.get("other", 0) < 10:
        continue
    r = share(d, ("av", "door", "both"), ("av", "door", "both", "other"))
    xs2.append(i); ss2.append(r["s"]); lo2.append(r["lo"]); hi2.append(r["hi"])
ax.grid(True, which="major", color=GRID, lw=0.7, ls=(0, (4, 3)), zorder=0)
ax.set_axisbelow(True)
OFF = 0.07   # the two series sit side by side within each year
def whiskers(x, y, lo, hi, color, label, shift):
    x = [v + shift for v in x]
    err = [[a - b for a, b in zip(y, lo)], [b - a for a, b in zip(y, hi)]]
    ax.errorbar(x, y, yerr=err, fmt="o", color=color, ms=5, lw=0, elinewidth=1.4, capsize=3.5, capthick=1.4, zorder=3, label=label)
whiskers(xs, ss, los, his, BLUE, "System driving at impact", -OFF)
whiskers(xs2, ss2, lo2, hi2, CRIMSON, "Operator driving at impact", OFF)
ax.axhline(0.5, color="#555555", lw=1.1, ls=(0, (5, 3)), zorder=2, label="Benchmark between two human drivers")
ax.set_xticks(range(len(yrs))); ax.set_xticklabels(yrs)
ax.set_xlim(-0.3, len(yrs) - 0.7); ax.set_ylim(0, 1.0)
ax.set_xlabel("Year of crash")
ax.set_ylabel("Share with the automated\nvehicle's side at fault")
ax.spines[["top", "right"]].set_visible(False)
for sp in ("left", "bottom"):
    ax.spines[sp].set_position(("outward", 6)); ax.spines[sp].set_color("#222222")
ax.tick_params(length=3.5, width=0.8, color="#222222")
hs, ls_ = ax.get_legend_handles_labels()
order = sorted(range(len(ls_)), key=lambda i: ls_[i].startswith("Benchmark"))
leg = ax.legend([hs[i] for i in order], [ls_[i] for i in order], loc="upper left", frameon=True, fancybox=False, framealpha=1.0, edgecolor="black", facecolor="white", borderpad=0.6)
leg.get_frame().set_linewidth(0.8)
fig.tight_layout(); fig.savefig(f"{OUT}/figure1.pdf"); plt.close(fig)
put("FirstYear", yrs[0]); put("LastYear", yrs[-1])
put("YrMin", pct(min(ss), 0)); put("YrMax", pct(max(ss), 0))
put("ManYrMin", pct(min(ss2), 0)); put("ManYrMax", pct(max(ss2), 0))

with open(f"{OUT}/numbers.tex", "w") as f:
    for k, v in NUM.items():
        f.write(f"\\newcommand{{\\{k}}}{{{v}}}\n")
for k, v in NUM.items():
    print(f"{k:28s} {v}")
