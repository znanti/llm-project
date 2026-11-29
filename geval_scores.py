import os, json, time
import pandas as pd
from dotenv import load_dotenv
import anthropic

load_dotenv()
JUDGE_MODEL = "claude-sonnet-5-5"
client = anthropic.Anthropic()

results = pd.read_csv("master_results.csv")
articles = pd.read_csv("articles.csv")[["id", "article"]]
df = results.merge(articles, on="id")

TEST_ROWS = None  # test first, then set to None for everything
if TEST_ROWS:
    df = df.head(TEST_ROWS)

# Resume where we left off
done = set()
if os.path.exists("geval_scores.csv"):
    old = pd.read_csv("geval_scores.csv")
    done = set(zip(old["id"], old["model"]))

def judge(article, summary):
    prompt = f"""Rate this summary of the article from 1 to 10 for coherence, relevance, accuracy.
Reply with ONLY JSON like {{"coherence": 7, "relevance": 8, "accuracy": 9}}

ARTICLE:
{article}

SUMMARY:
{summary}"""
    r = client.messages.create(
        model=JUDGE_MODEL, max_tokens=1000,
        messages=[{"role": "user", "content": prompt}])
    text = "".join(b.text for b in r.content if b.type == "text")
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError(f"No JSON in reply: {text[:150]!r}")
    return json.loads(text[start:end + 1])

for _, row in df.iterrows():
    if (row["id"], row["model"]) in done:
        continue
    scores = None
    for attempt in range(3):
        try:
            scores = judge(row["article"], row["summary"])
            break
        except Exception as e:
            print(f"Error on {row['model']}, article {row['id']} (try {attempt + 1}/3): {type(e).__name__}: {e}")
            time.sleep(5 * (attempt + 1))
    if scores is None:
        continue
    out = pd.DataFrame([{
        "id": row["id"], "model": row["model"],
        "coherence": scores["coherence"],
        "relevance": scores["relevance"],
        "accuracy": scores["accuracy"]}])
    out.to_csv("geval_scores.csv", mode="a",
               header=not os.path.exists("geval_scores.csv"), index=False)
    print(f"Scored: {row['model']}, article {row['id']}")
    time.sleep(0.5)