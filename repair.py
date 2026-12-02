import os, shutil
import pandas as pd

shutil.copy("master_results.csv", "master_results_backup.csv")
m = pd.read_csv("master_results.csv")
m["summary"] = m["summary"].astype(str)
bad = m["summary"].str.strip().isin(["", "nan", "ERROR"]) | m.duplicated(subset="summary", keep="first")
removed = set(zip(m[bad]["id"], m[bad]["model"]))
m[~bad].to_csv("master_results.csv", index=False)
print("Removed", int(bad.sum()), "bad rows; kept", int((~bad).sum()))

if os.path.exists("geval_scores.csv"):
    g = pd.read_csv("geval_scores.csv")
    keep = [(i, mo) not in removed for i, mo in zip(g["id"], g["model"])]
    g[keep].to_csv("geval_scores.csv", index=False)
    print("geval_scores.csv now has", sum(keep), "rows")