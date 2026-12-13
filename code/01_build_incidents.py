"""Build one row per crash from the two NHTSA SGO 2021-01 ADS incident report files.

Usage: python3 01_build_incidents.py <data_dir> 
Reads  <data_dir>/SGO-2021-01_Incident_Reports_ADS_archive_2021-2025.csv   (reports filed to 15 June 2025)
       <data_dir>/SGO-2021-01_Incident_Reports_ADS_current_from_2025-06.csv (reports filed from 16 June 2025)
Writes <data_dir>/incidents.csv
"""
import sys, re
import pandas as pd, numpy as np

D = sys.argv[1]
def load(name, regime):
    df = pd.read_csv(f"{D}/{name}", dtype=str, encoding="latin-1", keep_default_na=False)
    df.columns = [c.strip() for c in df.columns]
    df["regime"] = regime
    return df
a = load("SGO-2021-01_Incident_Reports_ADS_archive_2021-2025.csv", "pre")     # second amended order and earlier
c = load("SGO-2021-01_Incident_Reports_ADS_current_from_2025-06.csv", "post")  # third amended order

# harmonise the few fields whose names differ between the two files
c = c.rename(columns={"Any Air Bags Deployed?": "airbag_any", "Was Any Vehicle Towed?": "tow_any"})
a["airbag_any"] = a["SV Any Air Bags Deployed?"].str.strip() + " | " + a["CP Any Air Bags Deployed?"].str.strip()
a["tow_any"] = a["SV Was Vehicle Towed?"].str.strip() + " | " + a["CP Was Vehicle Towed?"].str.strip()
areas = ["Rear Left","Left","Front Left","Rear","Top","Front","Rear Right","Right","Front Right","Bottom","Unknown"]
keep = ["Report ID","Report Version","Reporting Entity","Report Type","Report Submission Date","Make","Model","Model Year",
        "Driver / Operator Type","Automation System Engaged?","Operating Entity","Incident Date","Incident Time (24:00)",
        "Same Incident ID","Same Vehicle ID","City","State","Roadway Type","Crash With","Highest Injury Severity Alleged",
        "CP Pre-Crash Movement","SV Pre-Crash Movement","SV Precrash Speed (MPH)","airbag_any","tow_any",
        "Narrative","Narrative - CBI?","regime"] + [f"CP Contact Area - {x}" for x in areas] + [f"SV Contact Area - {x}" for x in areas]
df = pd.concat([a[keep], c[keep]], ignore_index=True)
for col in df.columns: df[col] = df[col].astype(str).str.strip()
n_rows = len(df)

# 1. latest version of each report
df["ver"] = pd.to_numeric(df["Report Version"], errors="coerce").fillna(0)
df = df[df["Report Type"] != "No New or Updated Incident Reports"]
df = df.sort_values(["Report ID","ver"]).groupby("Report ID", as_index=False).tail(1)
n_reports = len(df)

# 2. one report per crash: several entities (e.g. manufacturer and operator) could file on the same crash
df["cbi"] = df["Narrative - CBI?"].eq("Y") | df["Narrative"].str.contains("REDACTED", case=False)
df["narr_len"] = np.where(df["cbi"], 0, df["Narrative"].str.len())
df["incident_key"] = np.where(df["Same Incident ID"].ne(""), df["Same Incident ID"], "R" + df["Report ID"])
df["n_reports_incident"] = df.groupby("incident_key")["Report ID"].transform("count")
df = df.sort_values(["incident_key","narr_len","ver"], ascending=[True,False,False]).groupby("incident_key", as_index=False).head(1)

# dates
df["date"] = pd.to_datetime(df["Incident Date"], format="%b-%Y", errors="coerce")
df["year"] = df["date"].dt.year

# derived fields
veh = {"Passenger Car","SUV","Van","Pickup Truck","Heavy Truck","Bus","Motorcycle","First Responder Vehicle"}
vru = {"Non-Motorist: Cyclist","Non-Motorist: Pedestrian","Non-Motorist: Other","Non-Motorist: Scooter - Skateboard"}
obj = {"Pole / Tree","Other Fixed Object","Animal"}
def partner(x):
    if x in veh: return "vehicle"
    if x in vru: return "vulnerable road user"
    if x in obj: return "object or animal"
    return "other or unknown"
df["partner"] = df["Crash With"].map(partner)
df["ads_engaged"] = df["Automation System Engaged?"].eq("ADS")
op = df["Driver / Operator Type"]
df["operator"] = np.select([op.eq("None"), op.str.startswith("In-Vehicle"), op.str.startswith("Remote")],
                           ["no human operator","in-vehicle operator","remote operator only"], "other or unknown")
sev = df["Highest Injury Severity Alleged"]
df["injury"] = sev.str.contains("Minor|Moderate|Serious|Fatal", regex=True)
df["severe_report"] = df["Report Type"].isin(["1-Day","5-Day","10-Day Update"])   # the Order's fast-track tier
df["sv_speed"] = pd.to_numeric(df["SV Precrash Speed (MPH)"], errors="coerce")
df["sv_stationary"] = df["SV Pre-Crash Movement"].isin(["Stopped","Parked"])
df["cp_stationary"] = df["CP Pre-Crash Movement"].isin(["Stopped","Parked"])
def flags(prefix):
    return {x: df[f"{prefix} Contact Area - {x}"].eq("Y") for x in areas}
for pfx, tag in [("SV","sv"),("CP","cp")]:
    f = flags(pfx)
    df[f"{tag}_front"] = f["Front"] | f["Front Left"] | f["Front Right"]
    df[f"{tag}_rear"]  = f["Rear"] | f["Rear Left"] | f["Rear Right"]
    df[f"{tag}_side"]  = f["Left"] | f["Right"]
    df[f"{tag}_rear_only"]  = (f["Rear"] | f["Rear Left"] | f["Rear Right"]) & ~(f["Front"]|f["Front Left"]|f["Front Right"]|f["Left"]|f["Right"])
    df[f"{tag}_front_only"] = (f["Front"] | f["Front Left"] | f["Front Right"]) & ~(f["Rear"]|f["Rear Left"]|f["Rear Right"]|f["Left"]|f["Right"])
df = df.drop(columns=[c_ for c_ in df.columns if "Contact Area" in c_] + ["ver"])
df = df.sort_values(["date","incident_key"]).reset_index(drop=True)
df.to_csv(f"{D}/incidents.csv", index=False)
print("report rows", n_rows, "| distinct reports", n_reports, "| distinct crashes", len(df))
print(df.groupby("regime").size().to_string())
print(pd.crosstab(df["partner"], df["regime"], margins=True).to_string())
print(pd.crosstab(df["operator"], df["regime"], margins=True).to_string())
print("ADS engaged", df["ads_engaged"].sum(), "| narrative withheld", df["cbi"].sum())
print(pd.crosstab(df["Reporting Entity"], df["regime"], margins=True).sort_values("All", ascending=False).head(30).to_string())
print(df["date"].min(), df["date"].max())
