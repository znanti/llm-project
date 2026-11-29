from datasets import load_dataset
import pandas as pd

N = 120  # start small, change to 150 once everything works

data = load_dataset("abisee/cnn_dailymail", "3.0.0", split="test")
df = pd.DataFrame(data).head(N * 2)  # grab extra in case some get removed

# Clean it
df = df.rename(columns={"highlights": "reference_summary"})
df["article"] = df["article"].str.strip()
df["reference_summary"] = df["reference_summary"].str.strip()
df = df.drop_duplicates(subset="article")
df = df.dropna()
df = df.head(N)

df[["id", "article", "reference_summary"]].to_csv("articles.csv", index=False)
print(f"Saved {len(df)} articles")
print(df.head())