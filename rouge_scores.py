import pandas as pd
from rouge_score import rouge_scorer

df = pd.read_csv("master_results.csv")
scorer = rouge_scorer.RougeScorer(["rouge1", "rouge2", "rougeL"], use_stemmer=True)

rows = []
for _, r in df.iterrows():
    s = scorer.score(r["reference_summary"], r["summary"])
    rows.append({
        "id": r["id"], "model": r["model"],
        "rouge1": s["rouge1"].fmeasure,
        "rouge2": s["rouge2"].fmeasure,
        "rougeL": s["rougeL"].fmeasure,
    })

out = pd.DataFrame(rows)
out.to_csv("rouge_scores.csv", index=False)
print(out.groupby("model")[["rouge1", "rouge2", "rougeL"]].mean().round(3))