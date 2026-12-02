import os, time
import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI
import anthropic
from groq import Groq

load_dotenv()

CLAUDE_MODEL = "claude-sonnet-5-5"
DEEPSEEK_MODEL = "deepseek-chat"
GROQ_MODEL = "openai/gpt-oss-120b"
GEMINI_MODEL = "gemini-3.5-flash-lite"

claude_client = anthropic.Anthropic()
deepseek_client = OpenAI(api_key=os.getenv("DEEPSEEK_API_KEY"), base_url="https://api.deepseek.com")
groq_client = Groq()
gemini_client = OpenAI(api_key=os.getenv("GEMINI_API_KEY"),
                       base_url="https://generativelanguage.googleapis.com/v1beta/openai/")

def make_prompt(article):
    return f"Summarize the following news article in 3 sentences.\n\n{article}"

def ask_claude(prompt):
    r = claude_client.messages.create(
        model=CLAUDE_MODEL, max_tokens=500,
        messages=[{"role": "user", "content": prompt}])
    return "".join(b.text for b in r.content if b.type == "text")

def ask_deepseek(prompt):
    r = deepseek_client.chat.completions.create(
        model=DEEPSEEK_MODEL, messages=[{"role": "user", "content": prompt}])
    return r.choices[0].message.content

def ask_groq(prompt):
    r = groq_client.chat.completions.create(
        model=GROQ_MODEL, messages=[{"role": "user", "content": prompt}])
    return r.choices[0].message.content

def ask_gemini(prompt):
    r = gemini_client.chat.completions.create(
        model=GEMINI_MODEL, messages=[{"role": "user", "content": prompt}])
    return r.choices[0].message.content

models = {"claude": ask_claude, "deepseek": ask_deepseek,
          "gptoss": ask_groq, "gemini": ask_gemini}

ONLY = ["None"]
if ONLY:
    models = {k: v for k, v in models.items() if k in ONLY}

articles = pd.read_csv("articles.csv")

done, seen = set(), set()
if os.path.exists("master_results.csv"):
    old = pd.read_csv("master_results.csv")
    done = set(zip(old["id"], old["model"]))
    seen = set(old["summary"].astype(str))

for _, row in articles.iterrows():
    prompt = make_prompt(row["article"])
    for name, ask in models.items():
        if (row["id"], name) in done:
            continue
        summary = None
        for attempt in range(3):
            try:
                summary = ask(prompt)
                break
            except Exception as e:
                print(f"Error on {name}, article {row['id']} (try {attempt + 1}/3): {e}")
                time.sleep(5 * (attempt + 1))
        if summary is None or not str(summary).strip():
            print(f"SKIPPED {name}, article {row['id']} (will retry next run)")
            continue
        if str(summary) in seen:
            print(f"SKIPPED {name}, article {row['id']}: repeated earlier text")
            continue
        seen.add(str(summary))
        out = pd.DataFrame([{
            "id": row["id"], "model": name, "summary": summary,
            "reference_summary": row["reference_summary"]}])
        out.to_csv("master_results.csv", mode="a",
                   header=not os.path.exists("master_results.csv"), index=False)
        print(f"Done: {name}, article {row['id']}")
        time.sleep(8)