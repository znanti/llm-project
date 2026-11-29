import pandas as pd

summaries = pd.read_csv("master_results.csv")
rouge = pd.read_csv("rouge_scores.csv")
geval = pd.read_csv("geval_scores.csv")

final = summaries.merge(rouge, on=["id", "model"]).merge(geval, on=["id", "model"])
final["geval_avg"] = final[["coherence", "relevance", "accuracy"]].mean(axis=1)
final.to_csv("final_results.csv", index=False)

print(f"Saved {len(final)} rows")
print(final.groupby("model")[["rouge1", "rougeL", "coherence", "relevance", "accuracy", "geval_avg"]].mean().round(2))
