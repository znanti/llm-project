import os
import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("final_results.csv")
os.makedirs("figures", exist_ok=True)

print("=== Mean and spread of G-Eval average ===")
print(df.groupby("model")["geval_avg"].agg(["mean", "std", "median", "min"]).round(2))

print("\n=== Share of summaries with accuracy of 6 or below (%) ===")
low = (df["accuracy"] <= 6).groupby(df["model"]).mean() * 100
print(low.round(1))

def win_rate(col):
    best = df.groupby("id")[col].transform("max")
    won = (df[col] == best).astype(float)
    n_winners = won.groupby(df["id"]).transform("sum")
    share = won / n_winners
    return (share.groupby(df["model"]).sum() / df["id"].nunique() * 100).round(1)

print("\n=== Win rate by G-Eval (%, ties share the win) ===")
print(win_rate("geval_avg"))
print("\n=== Win rate by ROUGE-1 (%, ties share the win) ===")
print(win_rate("rouge1"))

print("\n=== Do ROUGE-1 and G-Eval agree? (correlation) ===")
print("Overall:", round(df["rouge1"].corr(df["geval_avg"]), 2))
for m, g in df.groupby("model"):
    print(m, round(g["rouge1"].corr(g["geval_avg"]), 2))

order = df.groupby("model")["geval_avg"].mean().sort_values(ascending=False).index

# Chart 1: average G-Eval score
plt.figure(figsize=(6, 4))
means = df.groupby("model")["geval_avg"].mean().loc[order]
plt.bar(means.index, means.values)
plt.ylabel("Average G-Eval score (1-10)")
plt.ylim(0, 10)
plt.title("Average G-Eval score by model")
plt.tight_layout()
plt.savefig("figures/geval_average.png", dpi=200)
plt.close()

# Chart 2: consistency
plt.figure(figsize=(6, 4))
plt.boxplot([df[df["model"] == m]["geval_avg"] for m in order])
plt.xticks(range(1, len(order) + 1), order)
plt.ylabel("G-Eval average per summary")
plt.title("Score spread by model")
plt.tight_layout()
plt.savefig("figures/geval_spread.png", dpi=200)
plt.close()

# Chart 3: criteria breakdown
crit = df.groupby("model")[["coherence", "relevance", "accuracy"]].mean().loc[order]
crit.plot(kind="bar", figsize=(7, 4))
plt.ylabel("Average score (1-10)")
plt.ylim(0, 10)
plt.title("Scores by criterion")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("figures/criteria_breakdown.png", dpi=200)
plt.close()

print("\nSaved 3 charts in the figures folder")