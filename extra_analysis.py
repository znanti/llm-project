import numpy as np
import pandas as pd
from itertools import combinations
from scipy.stats import wilcoxon

df = pd.read_csv("final_results.csv")
articles = pd.read_csv("articles.csv").set_index("id")
df["words"] = df["summary"].astype(str).str.split().str.len()

print("=== 1. SUMMARY LENGTH (words) ===")
print(df.groupby("model")["words"].agg(["mean", "std", "median", "min", "max"]).round(1))
ref_words = df.drop_duplicates("id")["reference_summary"].astype(str).str.split().str.len().mean()
print("Average reference summary length:", round(ref_words, 1))
print("Correlation of length with G-Eval average:", round(df["words"].corr(df["geval_avg"]), 2))
print("Correlation of length with accuracy:", round(df["words"].corr(df["accuracy"]), 2))
print("Correlation of length with ROUGE-1:", round(df["words"].corr(df["rouge1"]), 2))
for m, g in df.groupby("model"):
    print(f"  {m}: length vs accuracy {g['words'].corr(g['accuracy']):.2f}")

print("\n=== 2. 95% BOOTSTRAP CONFIDENCE INTERVALS (G-Eval average) ===")
rng = np.random.default_rng(42)
for m, g in df.groupby("model"):
    v = g["geval_avg"].values
    boots = [rng.choice(v, len(v)).mean() for _ in range(5000)]
    lo, hi = np.percentile(boots, [2.5, 97.5])
    print(f"{m}: mean {v.mean():.2f}, 95% CI [{lo:.2f}, {hi:.2f}]")

for metric in ["geval_avg", "accuracy", "rouge1"]:
    print(f"\n=== PAIRED TESTS: {metric} (Wilcoxon signed-rank, Holm-adjusted) ===")
    wide = df.pivot(index="id", columns="model", values=metric)
    res = []
    for a, b in combinations(wide.columns, 2):
        try:
            p = wilcoxon(wide[a], wide[b]).pvalue
        except ValueError:
            p = 1.0
        res.append((a, b, (wide[a] - wide[b]).mean(), p))
    order = sorted(range(len(res)), key=lambda k: res[k][3])
    adj, prev = {}, 0
    for rank, k in enumerate(order):
        prev = max(prev, min(1, (len(res) - rank) * res[k][3]))
        adj[k] = prev
    for k, (a, b, d, p) in enumerate(res):
        print(f"{a} vs {b}: mean difference {d:+.3f}, p = {p:.4f}, adjusted p = {adj[k]:.4f}")

print("\n=== 3. EXAMPLE SUMMARIES ===")
def show(row, title):
    art = str(articles.loc[row["id"], "article"])
    print(f"\n--- {title} ---")
    print(f"Model: {row['model']} | article id: {row['id']}")
    print(f"Coherence {row['coherence']}, relevance {row['relevance']}, accuracy {row['accuracy']}, average {row['geval_avg']:.2f}")
    print("ARTICLE (first 600 characters):", art[:600].replace("\n", " "))
    print("SUMMARY:", str(row["summary"]).replace("\n", " "))
    print("REFERENCE:", str(row["reference_summary"]).replace("\n", " "))

for _, r in df.nsmallest(2, "geval_avg").iterrows():
    show(r, "LOWEST OVERALL SCORES")
show(df[df.model == "gemini"].nsmallest(1, "accuracy").iloc[0], "GEMINI LOWEST ACCURACY")
show(df[df.model == "gptoss"].nsmallest(1, "accuracy").iloc[0], "GPT-OSS LOWEST ACCURACY")
show(df[df.model == "claude"].nlargest(1, "geval_avg").iloc[0], "A HIGH-SCORING EXAMPLE")