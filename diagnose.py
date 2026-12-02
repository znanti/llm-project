import pandas as pd

m = pd.read_csv("master_results.csv")
m["summary"] = m["summary"].astype(str)
dup = m.duplicated(subset="summary", keep="first")
print("Total rows:", len(m))
print("Rows with ERROR/empty text:", int(m["summary"].str.strip().isin(["", "nan", "ERROR"]).sum()))
print("Rows that copy an earlier summary:", int(dup.sum()))

orig = m[~dup].set_index("summary")[["id", "model"]]
copies = m[dup].copy()
copies["copied_from_model"] = copies["summary"].map(orig["model"])
copies["same_article"] = copies["id"] == copies["summary"].map(orig["id"])
print(copies.groupby(["model", "copied_from_model", "same_article"]).size())