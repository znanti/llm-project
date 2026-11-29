import os
from dotenv import load_dotenv
from openai import OpenAI
from groq import Groq

load_dotenv()

print("--- GROQ models ---")
try:
    for m in Groq().models.list().data:
        print(m.id)
except Exception as e:
    print("Groq error:", e)

print("\n--- GEMINI models ---")
try:
    g = OpenAI(api_key=os.getenv("GEMINI_API_KEY"),
               base_url="https://generativelanguage.googleapis.com/v1beta/openai/")
    for m in g.models.list().data:
        print(m.id)
except Exception as e:
    print("Gemini error:", e)

print("\n--- DEEPSEEK connection ---")
try:
    d = OpenAI(api_key=os.getenv("DEEPSEEK_API_KEY"),
               base_url="https://api.deepseek.com")
    for m in d.models.list().data:
        print(m.id)
except Exception as e:
    print("DeepSeek error:", e)