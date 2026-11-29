import os, json
import pandas as pd
from dotenv import load_dotenv
import anthropic

load_dotenv()
JUDGE_MODEL = "claude-sonnet-5-5"

print("Key found:", bool(os.getenv("ANTHROPIC_API_KEY")))

results = pd.read_csv("master_results.csv")
articles = pd.read_csv("articles.csv")[["id", "article"]]
df = results.merge(articles, on="id")
print("Merged rows:", len(df))

row = df.iloc[0]
prompt = f"""Rate this summary of the article from 1 to 10 for coherence, relevance, accuracy.
Reply with ONLY JSON like {{"coherence": 7, "relevance": 8, "accuracy": 9}}

ARTICLE:
{row['article']}

SUMMARY:
{row['summary']}"""

try:
    client = anthropic.Anthropic()
    r = client.messages.create(
        model=JUDGE_MODEL, max_tokens=200,
        messages=[{"role": "user", "content": prompt}])
    print("RAW REPLY:", r.content[0].text)
except Exception as e:
    print("ERROR TYPE:", type(e).__name__)
    print("ERROR MESSAGE:", e)